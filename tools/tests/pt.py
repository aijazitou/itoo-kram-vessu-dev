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
def ck(n,c,extra=''):
    res.append((n,bool(c)))
    if not c: print('FAIL',n,extra)
def summary(name):
    bad=[n for n,c in res if not c];print('%s: %d checks, %d failed'%(name,len(res),len(bad)));return 1 if bad else 0
class World:
    def __init__(s):
        s.data=json.loads(RAW);s.puts=[];s.posts=[];s.decided=[];s.codes=[{'code':'AAAAA-BBBBB','name':'Test','at':''}]
        s.pending=[]
    def people(s):return {p['id']:p for p in s.data['people']}
def setup(ctx,w,admin=False,member=False,worker=True,patch=None):
    init=[]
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
        if path=='/check': return J({'ok':True,'name':'Test'})
        if path=='/submit': w.posts.append(body);return J({'ok':True})
        if path=='/admin/pending': return J({'ok':True,'items':w.pending})
        if path=='/admin/decide':
            w.decided.append(body['key']);w.pending=[x for x in w.pending if x['key']!=body['key']];return J({'ok':True})
        if path=='/admin/codes': return J({'ok':True,'codes':w.codes})
        J({'error':'nf'},404)
    ctx.route(WURL+'/**',wk)
    if patch:
        def pg(route,req):
            r=route.fetch();route.fulfill(response=r,body=patch(r.text()))
        ctx.route(BASE+'tree.html',pg)
def newpage(b,w,size,**kw):
    ctx=b.new_context(viewport=size,has_touch=size['width']<900,is_mobile=size['width']<900)
    setup(ctx,w,**kw);p=ctx.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)));p.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    p.on('dialog',lambda d:d.accept());p.errs=errs;return ctx,p
PH={'width':390,'height':800};LP={'width':1280,'height':800}
