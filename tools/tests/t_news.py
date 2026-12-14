"""What's new: menu item, dot, notes for each kind of user, and notes held until VERSION reaches them."""
from pt import *
with sync_playwright() as pw:
    b=pw.chromium.launch()
    def open_(size=PH,**kw):
        w=World();ctx,p=newpage(b,w,size,**kw);p.goto(BASE+'tree.html');p.wait_for_timeout(700);return ctx,p
    dot=lambda p:p.evaluate("document.getElementById('menuBtn').classList.contains('has-news')")
    def news(p):
        p.click('#menuBtn');p.click('#mNews');return p.inner_text('#nwList')
    for size,n in ((PH,'phone'),(LP,'laptop')):
        for who,kw,has,hasnt in (('visitor',{},'full name',['My changes','Reset code','several children']),
              ('member',{'member':True},'My changes',['Reset code']),
              ('admin',{'admin':True},'Reset code',['My changes'])):
            ctx,p=open_(size,**kw);tag=n+' '+who
            ck(tag+': dot before reading',dot(p))
            t=news(p)
            ck(tag+': own notes',has in t,t);ck(tag+': no other notes',not any(x in t for x in hasnt),t)
            ck(tag+': 2.8.0 note shown','How are we related' in t,t)
            ck(tag+': dot gone',not dot(p))
            ck(tag+': fits width',p.evaluate("(e=>e.scrollWidth<=e.clientWidth)(document.getElementById('nwList'))"))
            p.click('#newsDlg [data-close]');p.reload();p.wait_for_timeout(700)
            ck(tag+': stays read after reload',not dot(p));ck(tag+': no errors',not errs(p),errs(p));ctx.close()
    ctx,p=open_(patch=lambda h:h.replace("VERSION='%s'"%VERSION,"VERSION='2.7.0'"))
    ck('2.8.0 note hidden while VERSION is older','How are we related?”' not in news(p));ctx.close()
    b.close()
sys.exit(summary('t_news'))
