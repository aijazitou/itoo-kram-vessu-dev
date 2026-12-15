"""What's new: menu item, dot, notes for each kind of user, the last three notes only, and notes held until VERSION reaches them.
The notes come from a made-up list (put into the page by the test), so the result does not change when real releases are added."""
from pt import *
FAKE="""const NEWS=[
{v:'2.99.0',date:'1 January 2099',all:['Future note']},
{v:'2.10.0',date:'15 December 2026',all:['All note A']},
{v:'2.9.0',date:'14 December 2026',edit:['Editor note B'],member:['Member note B'],admin:['Admin note B']},
{v:'2.8.0',date:'13 December 2026',all:['All note C']},
{v:'2.7.0',date:'12 December 2026',all:['All note D']},
{v:'2.6.0',date:'9 December 2026',all:['All note E']},
];"""
def fake(h,version=None):
    h=re.sub(r"const NEWS=\[.*?\r?\n\];",lambda m:FAKE,h,count=1,flags=re.S)
    if version:h=h.replace("VERSION='%s'"%VERSION,"VERSION='%s'"%version)
    return h
with sync_playwright() as pw:
    b=pw.chromium.launch()
    def open_(size=PH,patch=fake,**kw):
        w=World();ctx,p=newpage(b,w,size,patch=patch,**kw);p.goto(BASE+'tree.html');p.wait_for_timeout(700);return ctx,p
    dot=lambda p:p.evaluate("document.getElementById('menuBtn').classList.contains('has-news')")
    def news(p):
        p.click('#menuBtn');p.click('#mNews');return p.inner_text('#nwList')
    for size,n in ((PH,'phone'),(LP,'laptop')):
        for who,kw,has,hasnt in (
              ('visitor',{},['All note A','All note C','All note D'],['Editor note B','Member note B','Admin note B','All note E','Future note']),
              ('member',{'member':True},['All note A','Editor note B','Member note B','All note C'],['Admin note B','All note D','All note E','Future note']),
              ('admin',{'admin':True},['All note A','Editor note B','Admin note B','All note C'],['Member note B','All note D','All note E','Future note'])):
            ctx,p=open_(size,**kw);tag=n+' '+who
            ck(tag+': dot before reading',dot(p))
            t=news(p)
            ck(tag+': own notes (everyone\u2019s, and for this kind of user)',all(x in t for x in has),t)
            ck(tag+': no other kind\u2019s notes, nothing older than the last three, nothing from a future version',not any(x in t for x in hasnt),t)
            ck(tag+': newest first',t.find('2.10.0')<t.find('2.8.0'),t)
            ck(tag+': dot gone',not dot(p))
            ck(tag+': fits width',p.evaluate("(e=>e.scrollWidth<=e.clientWidth)(document.getElementById('nwList'))"))
            p.click('#newsDlg [data-close]');p.reload();p.wait_for_timeout(700)
            ck(tag+': stays read after reload',not dot(p));ck(tag+': no errors',not errs(p),errs(p));ctx.close()
    ctx,p=open_(patch=lambda h:fake(h,'2.9.0'),member=True);t=news(p)
    ck('notes of a later version are held while VERSION is older','All note A' not in t and 'Version 2.10.0' not in t and 'Version 2.9.0' in t,t);ctx.close()
    ctx,p=open_(patch=lambda h:fake(h,'2.99.0'),member=True);t=news(p)
    ck('a note appears once VERSION reaches it','Future note' in t,t);ctx.close()
    # the real notes in tree.html: they open, list at least one release, and fit
    ctx,p=open_(patch=None)
    t=news(p);ck('real notes: What\u2019s new opens and lists a release','Version ' in t and len(t)>40,t)
    v=lambda x:tuple(int(i) for i in x.split('.'));m=re.search(r'Version (\d+\.\d+\.\d+)',t)
    ck('real notes: the newest note is for a version that has been reached',bool(m) and v(m.group(1))<=v(VERSION),t[:80])
    ck('real notes: fits width, no errors',p.evaluate("(e=>e.scrollWidth<=e.clientWidth)(document.getElementById('nwList'))") and not errs(p),errs(p));ctx.close()
    b.close()
sys.exit(summary('t_news'))
