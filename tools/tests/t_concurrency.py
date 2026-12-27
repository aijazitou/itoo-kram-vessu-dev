"""Two admin sessions (phone and laptop) saving to the same data/tree.json.
Standalone: python t_concurrency.py [folder holding tree.html and style.css]
Fake GitHub with a real version check (409 when the sha is old). No real commit is made."""
import sys, os, json, base64, threading, http.server, socketserver, functools, shutil, tempfile
from playwright.sync_api import sync_playwright

SRC = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
SITE = tempfile.mkdtemp()
for f in ('tree.html', 'style.css', 'quiz.js', 'index.html', 'install.js', 'manifest.webmanifest'):
    if os.path.exists(os.path.join(SRC, f)): shutil.copy(os.path.join(SRC, f), SITE)
os.makedirs(SITE + '/data')

def person(i, parents=(), bio=''):
    return {"id": i, "name": "Person " + i, "g": "m", "born": 1950 + len(i), "died": None, "deceased": False,
            "parents": list(parents), "spouses": [], "bio": bio, "photo": None}
BASE_PEOPLE = [person("p109")] + [person("k%d" % n, ["p109"]) for n in range(1, 25)]

class GH:
    def __init__(s): s.set(BASE_PEOPLE); s.puts = 0; s.rejected = 0
    def set(s, people):
        s.people = people; s.n = getattr(s, 'n', 0) + 1; s.sha = "sha%d" % s.n
    def text(s): return json.dumps({"app": "itoo-family-tree", "version": 1, "people": s.people})
gh = GH()
open(SITE + '/data/tree.json', 'w').write(gh.text())

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=SITE))
PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

def github(route):
    r = route.request
    if r.method == "GET":
        if "raw" in r.headers.get("accept", ""):
            return route.fulfill(status=200, content_type="application/json", body=gh.text())
        return route.fulfill(status=200, content_type="application/json", body=json.dumps(
            {"sha": gh.sha, "content": base64.b64encode(gh.text().encode()).decode(), "encoding": "base64"}))
    body = json.loads(r.post_data)
    if body.get("sha") != gh.sha:
        gh.rejected += 1
        return route.fulfill(status=409, content_type="application/json", body="{}")
    gh.puts += 1
    gh.set(json.loads(base64.b64decode(body["content"]).decode())["people"])
    route.fulfill(status=200, content_type="application/json", body=json.dumps({"content": {"sha": gh.sha}}))

def worker(route):
    r = route.request
    def J(d, st=200): route.fulfill(status=st, content_type="application/json", headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body=json.dumps(d))
    if r.method == "OPTIONS": return J({})
    if r.url.endswith("/tree") and r.method == "GET": return J({"ver": gh.n, "people": gh.people})
    if r.url.endswith("/admin/tree"):
        b = json.loads(r.post_data)
        if b["ver"] != gh.n: gh.rejected += 1; return J({}, 409)
        gh.puts += 1; gh.set(b["people"]); return J({"ver": gh.n})
    J([])

fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ((" - " + str(extra)) if (extra and not ok) else ""))
    if not ok: fails.append(name)

def session(br):
    ctx = br.new_context()
    ctx.add_init_script("localStorage.setItem('itoo-dev-admin-token','test-token')")
    ctx.route("https://api.github.com/**", github)
    ctx.route("**/*workers.dev/**", worker)
    ctx.route("**/fonts.g*", lambda rt: rt.abort())
    pg = ctx.new_page(); pg.goto("http://127.0.0.1:%d/tree.html" % PORT)
    pg.wait_for_function("typeof P!=='undefined' && P.length>0")
    return pg

def add(pg, pid):
    pg.evaluate("""id=>{const p=norm({id,name:'Person '+id,g:'m',born:2000,parents:['p109'],spouses:[]});P.push(p);reindex();persist()}""", pid)
    pg.wait_for_function("!dirty && (typeof saving==='undefined'||!saving)")
def ids(): return sorted(p["id"] for p in gh.people)
def toasts(pg): return pg.evaluate("document.body.innerText")

with sync_playwright() as pw:
    br = pw.chromium.launch()
    # 1. one session, normal save: one commit, nothing else changes
    a = session(br); add(a, "n1")
    check("single session: one commit", gh.puts == 1 and "n1" in ids() and len(ids()) == 26, (gh.puts, len(ids())))

    # 2. the reported bug: phone saved, laptop opened before that, laptop saves
    gh.set(BASE_PEOPLE); gh.puts = 0
    phone, laptop = session(br), session(br)
    add(phone, "phone1"); add(phone, "phone2")
    add(laptop, "laptop1")
    check("stale laptop save keeps the phone's people", {"phone1", "phone2", "laptop1"} <= set(ids()), ids())
    check("stale laptop save keeps everyone else", len(ids()) == 28, len(ids()))
    check("laptop page now shows the phone's people", laptop.evaluate("!!BY.phone1&&!!BY.phone2&&!!BY.laptop1"))
    add(laptop, "laptop2")
    check("later save from the same page needs no merge", len(ids()) == 29 and "phone1" in ids(), ids())

    # 3. the same person changed on both devices: refuse, overwrite nothing
    gh.set(BASE_PEOPLE); gh.puts = 0
    phone, laptop = session(br), session(br)
    phone.evaluate("()=>{BY.k1.bio='from phone';persist()}"); phone.wait_for_function("!dirty && (typeof saving==='undefined'||!saving)")
    laptop.evaluate("()=>{BY.k1.bio='from laptop';persist()}"); laptop.wait_for_timeout(1500)
    k1 = [p for p in gh.people if p["id"] == "k1"][0]
    check("same person on both devices: the file keeps the phone's text", k1["bio"] == "from phone", k1["bio"])
    check("same person on both devices: the admin is told", "Another device saved changes" in toasts(laptop))
    check("refused save is still waiting (not lost)", laptop.evaluate("dirty") is True)

    # 4. a link to someone the other device deleted
    gh.set(BASE_PEOPLE); gh.puts = 0
    phone, laptop = session(br), session(br)
    phone.evaluate("()=>{deletePerson('k2')}"); phone.wait_for_function("!dirty && (typeof saving==='undefined'||!saving)")
    laptop.evaluate("()=>{const p=norm({id:'orph',name:'Orphan',g:'m',born:2000,parents:['k2'],spouses:[]});P.push(p);reindex();persist()}")
    laptop.wait_for_timeout(1500)
    check("link to a deleted person is refused", "orph" not in ids() and "k2" not in ids(), ids())

    # 5. a save that would wipe most of the tree is stopped
    gh.set(BASE_PEOPLE)
    phone, laptop = session(br), session(br)
    add(phone, "x1")
    laptop.evaluate("()=>{P=P.slice(0,3);reindex();persist()}"); laptop.wait_for_timeout(1500)
    check("wiping most of the tree is stopped", len(ids()) >= 25, len(ids()))

    # 6. an idle admin page picks up the newest tree when used again
    gh.set(BASE_PEOPLE)
    phone, laptop = session(br), session(br)
    add(phone, "fresh1")
    laptop.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    laptop.wait_for_function("!!BY.fresh1", timeout=4000)
    check("idle page refreshes", True)
    # 6b. ...but never while changes are waiting
    gh.set(BASE_PEOPLE)
    phone, laptop = session(br), session(br)
    add(phone, "fresh2")
    laptop.evaluate("dirty=true"); laptop.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); laptop.wait_for_timeout(800)
    check("page with unsaved changes is not reloaded", not laptop.evaluate("!!BY.fresh2"))
    br.close()

print("\n%d failed" % len(fails) if fails else "\nAll passed")
sys.exit(1 if fails else 0)
