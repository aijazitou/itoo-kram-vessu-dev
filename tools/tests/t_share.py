"""Share on WhatsApp: shown to everyone, correct message and link, and the link opens that person."""
from pt import *
from urllib.parse import urlparse,parse_qs
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for size,n in ((PH,'phone'),(LP,'laptop')):
        for who,kw in (('visitor',{}),('member',{'member':True}),('admin',{'admin':True})):
            w=World();ctx,p=newpage(b,w,size,**kw);p.goto(BASE+'tree.html');p.wait_for_selector('.hero');tag=n+' '+who
            a=p.locator('[data-share]');ck(tag+': button visible',a.is_visible())
            u=urlparse(a.get_attribute('href'));text=parse_qs(u.query)['text'][0];name=p.inner_text('.hero h2')
            ck(tag+': goes to WhatsApp',u.netloc=='wa.me')
            ck(tag+': message',text==name+' in the Qom-i-ITOO Vessu family tree:\n'+BASE+'tree.html#/p/'+HOME_ID,text)
            q=ctx.new_page();q.goto(text.split('\n')[1]);q.wait_for_selector('.hero')
            ck(tag+': link opens that person',q.inner_text('.hero h2')==name)
            ck(tag+': no sideways scroll',p.evaluate("document.documentElement.scrollWidth<=innerWidth"))
            ck(tag+': no errors',not errs(p),errs(p));ctx.close()
    b.close()
sys.exit(summary('t_share'))
