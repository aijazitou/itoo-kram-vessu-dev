"""Shared toolkit for the simulated-browser tests (Chromium via Playwright).

Serves the repository folder locally, replaces GitHub and the Cloudflare Worker with test copies
(nothing real is committed or sent), signs the test browser in as visitor, member or admin, and keeps score.
Run the tests with:  python tools/tests/run_all.py
"""
import json,re,os,sys,threading,http.server,socketserver
from playwright.sync_api import sync_playwright
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
HERE=os.path.dirname(os.path.abspath(__file__))
SITE=os.path.abspath(os.path.join(HERE,'..','..'))          # the repository folder (where tree.html is)
OUT=os.path.join(HERE,'output');os.makedirs(OUT,exist_ok=True)   # screenshots go here (add tools/tests/output/ to .gitignore)
_html=open(os.path.join(SITE,'tree.html'),encoding='utf-8').read()
def _const(name):
    m=re.search(name+r"='([^']*)'",_html);assert m,'tree.html has no '+name;return m.group(1)
TOKEN_KEY,KEY_KEY,MEMBER_KEY=_const('TOKEN_KEY'),_const('KEY_KEY'),_const('MEMBER_KEY')   # read from tree.html, so dev and live both work
ME_KEY=MEMBER_KEY+'-me'     # who the browser's person is: a person id, '-' for "Not now", missing when not asked yet
WURL=_const('WORKER_URL').rstrip('/')
HOME_ID=_const('HOME_ID');VERSION=_const('VERSION')
class _Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*a,**k):super().__init__(*a,directory=SITE,**k)
    def log_message(self,*a):pass
socketserver.TCPServer.allow_reuse_address=True
_srv=socketserver.TCPServer(('127.0.0.1',8765),_Q);threading.Thread(target=_srv.serve_forever,daemon=True).start()
BASE='http://127.0.0.1:8765/'
RAW=open(os.path.join(SITE,'data','tree.json'),encoding='utf-8').read()
res=[]
VERBOSE=os.environ.get('VERBOSE')=='1' or '--verbose' in sys.argv
def ck(n,c,extra=''):
    res.append((n,bool(c)))
    if not c: print('FAIL',n,extra)
    elif VERBOSE: print('ok  ',n)
def summary(name):
    bad=[n for n,c in res if not c];print('%s: %d checks, %d failed'%(name,len(res),len(bad)));return 1 if bad else 0
class World:
    def __init__(s):
        s.data=json.loads(RAW);s.puts=[];s.posts=[];s.decided=[];s.codes=[{'code':'AAAAA-BBBBB','name':'Test','at':''}]
        s.pending=[];s.hist=[];s.bodies=[];s.me='';s.mebodies=[]    # s.me: the person the test member saved on the Worker
    def people(s):return {p['id']:p for p in s.data['people']}
def setup(ctx,w,admin=False,member=False,worker=True,patch=None,me='-'):
    """me='-' means the browser already answered "Who are you?" with Not now, so the question does not open over the test. me=None leaves it unanswered; me='<id>' sets that person."""
    init=[]
    if me is not None: init.append("if(localStorage.getItem(%s)===null)localStorage.setItem(%s,%s);"%(json.dumps(ME_KEY),json.dumps(ME_KEY),json.dumps(me)))
    if admin: init.append("localStorage.setItem(%s,'x');localStorage.setItem(%s,'y');"%(json.dumps(TOKEN_KEY),json.dumps(KEY_KEY)))
    if member: init.append("localStorage.setItem(%s,JSON.stringify({code:'AAAAA-BBBBB',name:'Test'}));"%json.dumps(MEMBER_KEY))
    if init: ctx.add_init_script(''.join(init))
    def gh(route,req):
        if req.method=='GET':
            if 'raw' in req.headers.get('accept',''): return route.fulfill(status=200,content_type='application/json',body=json.dumps(w.data))
            return route.fulfill(status=200,content_type='application/json',body=json.dumps({'sha':'abc%d'%len(w.puts)}))
        if req.method=='PUT':
            b=json.loads(req.post_data);import base64
            w.data=json.loads(base64.b64decode(b['content']).decode());w.puts.append(b)
            return route.fulfill(status=200,content_type='application/json',body='{}')
        route.fulfill(status=404,body='')
    ctx.route('https://api.github.com/**',gh)
    def wk(route,req):
        cors={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
        if req.method=='OPTIONS': return route.fulfill(status=204,headers=cors)
        path=req.url.replace(WURL,'')
        body=json.loads(req.post_data) if req.post_data else {}
        def J(d,st=200):route.fulfill(status=st,content_type='application/json',headers=cors,body=json.dumps(d))
        if path=='/tree': return J({'ver':len(w.puts),'people':w.data['people'] if isinstance(w.data,dict) else w.data})
        if path=='/admin/tree':
            import base64
            d={'app':'itoo-family-tree','version':1,'people':body['people']}
            w.puts.append({'message':'Update family tree','content':base64.b64encode(json.dumps(d).encode()).decode()}); w.data=d
            return J({'ok':True,'ver':len(w.puts)})
        if path=='/check': return J({'ok':True,'name':'Test','me':w.me})
        if path=='/me': return J({'ok':True,'me':w.me})
        if path=='/me/set': w.mebodies.append(body);w.me=body.get('me','');return J({'ok':True,'me':w.me})
        if path=='/submit': w.posts.append(body);return J({'ok':True})
        if path=='/admin/pending': return J({'ok':True,'items':w.pending})
        if path=='/admin/decide':
            w.bodies.append(body);w.decided.append(body['key']);w.pending=[x for x in w.pending if x['key']!=body['key']];return J({'ok':True})
        if path=='/history': return J({'ok':True,'items':[{'id':x.get('id',''),'title':x['title'],'at':x['at']} for x in w.hist if x['mid']=='m1']})
        if path in('/history/detail','/admin/history/detail'): return J({'ok':True,'changes':[{'f':'Bio','old':'Old words','new':'New words'}]})
        if path=='/admin/history': return J({'ok':True,'items':w.hist})
        if path=='/admin/codes/reset': w.bodies.append(body);return J({'ok':True,'code':'CCCCC-DDDDD','name':'Test'})
        if path=='/admin/codes': return J({'ok':True,'codes':w.codes})
        J({'error':'nf'},404)
    ctx.route(WURL+'/**',wk)
    def tj(route,req): route.fulfill(status=200,content_type='application/json',body=json.dumps(w.data))
    ctx.route(BASE+'data/tree.json*',tj)      # visitors and members read the test world, so tests can use their own small tree
    if patch:
        def pg(route,req):
            r=route.fetch();route.fulfill(response=r,body=patch(r.text()))
        ctx.route(BASE+'tree.html',pg)
def newpage(b,w,size,**kw):
    ctx=b.new_context(viewport=size,has_touch=size['width']<900,is_mobile=size['width']<900)
    setup(ctx,w,**kw);p=ctx.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)));p.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    p.on('dialog',lambda d:d.accept());p.errs=errs;return ctx,p
PH={'width':390,'height':800};LP={'width':1280,'height':800}

# ---------- helpers shared by the test files ----------
FONT='ERR_NAME_NOT_RESOLVED'
CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
def errs(p):return [e for e in p.errs if FONT not in e]
def goto(p,id):
    p.evaluate(f"location.hash='#/p/{id}'");p.wait_for_timeout(250)
def open_edit_menu(p):
    p.click('[data-menu]');p.wait_for_selector('#editMenu[open]')
    return p.evaluate("[...document.querySelectorAll('#emItems button')].map(e=>e.textContent.trim())")
def em_click(p,txt):
    p.locator('#emItems button',has_text=txt).first.click();p.wait_for_timeout(300)
def toast_text(p):return p.evaluate("document.querySelector('#toast').textContent")
def pick_names(p):return p.evaluate("[...document.querySelectorAll('#pkList .pkn')].map(e=>e.textContent)")
def pick_ids(p):return p.evaluate("[...document.querySelectorAll('#pkList [data-pk]')].map(e=>e.dataset.pk)")

def _p(id,name,g,born,parents=(),spouses=(),bio=''):
    return dict(id=id,name=name,g=g,born=born,died=None,deceased=False,bio=bio,photo=None,place='',diedPlace='',job='',parents=list(parents),spouses=list(spouses))
def fixture():
    """A small made-up family used by the rule tests. Fixed on purpose: the tests do not depend on the real data.
    kida..kide and old1 have only a father (dad). dad has two wives. single has one wife. loner has none.
    old1 is older than his father: an old entry that breaks the age rule, so edits of such entries can be tested."""
    R=['p109','gm']
    L=[_p('p109','Mugi Itoo','m',1900,[],['gm']),_p('gm','Gulla Begum','f',1905,[],['p109']),
       _p('dad','Dad Itoo','m',1930,R,['mum','mum2']),_p('mum','Mum Begum','f',1935,[],['dad']),_p('mum2','Mumtwo Begum','f',1940,[],['dad']),
       _p('old1','Oldest Itoo','m',1925,['dad']),_p('kidm','Kidm Itoo','m',1960,['dad','mum']),
       _p('single','Single Itoo','m',1932,R,['wife1']),_p('wife1','Wife One','f',1936,[],['single']),
       _p('loner','Loner Itoo','m',1934,R),_p('bach','Bach Itoo','m',1936,R),_p('sis','Sis Itoo','f',1938,R),_p('bro','Bro Itoo','m',1939,R),
       _p('dau','Dau Itoo','f',1965,['bach']),
       _p('uncle','Uncle Itoo','m',1932,R,['wifeu']),_p('wifeu','Wife Uncle','f',1937,[],['uncle']),_p('cousin','Cousin Itoo','f',1962,['uncle','wifeu']),
       _p('ext','Ext Begum','f',1938),_p('nabi','Gh. Nabi Itoo','m',1941,R)]
    L+=[_p('kid'+c,'Kid%s Itoo'%c,'m',1960,['dad']) for c in 'abcde']
    return L
def fx_world():
    w=World();w.data={'app':'itoo-family-tree','version':1,'people':fixture()};return w
def fx_page(b,w,size=PH,**kw):
    ctx,p=newpage(b,w,size,**kw);p.goto(BASE+'tree.html');p.wait_for_selector('.hero');return ctx,p
def open_add(p,id,what='Add offspring'):
    goto(p,id);open_edit_menu(p);em_click(p,what);p.wait_for_selector('#picker[open]')
def add_new(p,parent,name,born,other=None):
    """Add offspring > + Add as new person > (choose the other parent) > fill the year > save"""
    open_add(p,parent);p.fill('#pkQ',name);p.click('#pkNew')
    if other:
        p.wait_for_selector('#choiceDlg[open]');p.locator('#chBtns button',has_text=other).first.click()
    p.wait_for_selector('#editor[open]');p.fill('#fBorn',str(born));p.click('#editor button[type=submit]');p.wait_for_timeout(1500)
def track_toasts(p):
    """Remember every message shown, because "Saved to the family tree on GitHub" replaces the first message within a moment."""
    p.evaluate("window.__t=[];const o=toast;toast=m=>{window.__t.push(m);o(m)}")
def all_toasts(p):return ' | '.join(str(x) for x in p.evaluate("window.__t"))

def open_group(p,id):
    """Open a menu group (Manage or Backup) if it is closed. Call it after the menu is open."""
    p.evaluate("id=>{document.getElementById(id).open=true}",id);p.wait_for_timeout(100)
