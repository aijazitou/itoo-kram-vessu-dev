"""Photos are saved as files in photos/, not inside data/tree.json."""
import base64,json,sys
from pt import *
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg==')
bad=0
def ck(name,ok):
    global bad
    if not ok: bad=1;print('FAIL',name)
    elif os.environ.get('VERBOSE'): print('ok',name)
def save(p,id,photo=True,bio=None):
    goto(p,id);open_edit_menu(p);em_click(p,'Edit details')
    if photo: p.set_input_files('#photoIn',files=[{'name':'a.png','mimeType':'image/png','buffer':PNG}])
    if bio: p.fill('#fBio',bio)
    p.wait_for_timeout(300);p.click('#editor button[type=submit]');p.wait_for_timeout(1200)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for size in (PH,LP):
        w=World();w.data['people']=fixture();ups=[];state={'fail':True}
        ctx,p=newpage(b,w,size,admin=True)
        def photos(route,req):
            if state['fail']: return route.fulfill(status=500,body='')
            ups.append(req.url);route.fulfill(status=201,content_type='application/json',body='{}')
        ctx.route('https://api.github.com/**/contents/photos/**',photos)
        p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
        saved=lambda id:next(x for x in w.data['people'] if x['id']==id)['photo']
        save(p,'kidm')
        ck('failed upload saves nothing',not w.puts and 'not saved' in toast_text(p))
        state['fail']=False;save(p,'kidm',False,'Retry')
        ck('retry uploads once',len(ups)==1 and len(w.puts)==1)
        ck('data holds the path',str(saved('kidm')).startswith('photos/kidm-') and 'data:' not in json.dumps(w.data))
        ck('new photo shows at once',p.evaluate("[...document.querySelectorAll('img[alt^=\"Photo of\"]')].some(i=>i.src.startsWith('data:'))"))
        save(p,'kidm',False,'Again')
        ck('not uploaded twice',len(ups)==1 and len(w.puts)==2)
    b.close()
sys.exit(bad)
