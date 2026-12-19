import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pt import *
"""Invite a relative: the button on the person page, the WhatsApp message and link, and the "Is this you?" question when the link is opened."""
INV='Assalamu alaikum. I found %s page in our Itoo family tree (Qom-i-ITOO Vessu). Please open it, check the details, and add anyone or anything that is missing:\n'
def stored(p):return p.evaluate("k=>localStorage.getItem(k)",ME_KEY)
def hash_(p):return p.evaluate("location.hash")
def is_you_open(p):return p.evaluate("document.getElementById('choiceDlg').open&&document.getElementById('chTitle').textContent==='Is this you?'")
def question_open(p):return p.evaluate("(()=>{const d=document.getElementById('picker');return d.open&&document.getElementById('pkTitle').textContent==='Who are you?'})()")
def open_tree(b,w,hash='',size=PH,**kw):
    ctx,p=newpage(b,w,size,**kw);p.goto(BASE+'tree.html'+hash);p.wait_for_selector('.hero');p.wait_for_timeout(900);return ctx,p
def world():
    w=fx_world();L=w.data['people']
    def clone(src,id,name,**k):
        x=dict(next(v for v in L if v['id']==src));x.update(id=id,name=name,**k);L.append(x)
    clone('bro','mohd','Mohd Ahad Itoo');clone('bro','unk','Name_Not_Known');clone('bro','late','Late Itoo',deceased=True,died=1990);clone('bro','latef','Latef Itoo',deceased=True,g='f')
    return w
def info(p):
    a=p.locator('[data-invite]');u=urlparse(a.get_attribute('href'));return a.inner_text().strip(),u.netloc,parse_qs(u.query)['text'][0]
from urllib.parse import urlparse,parse_qs
with sync_playwright() as pw:
    b=pw.chromium.launch()
    # ---------- the button ----------
    for size,n in ((PH,'phone'),(LP,'laptop')):
        for who,kw in (('visitor',{}),('member',{'member':True}),('admin',{'admin':True})):
            w=world();ctx,p=newpage(b,w,size,**kw);p.goto(BASE+'tree.html#/p/dad');p.wait_for_selector('.hero');tag=n+' '+who
            ck(tag+': invite button visible',p.locator('[data-invite]').is_visible())
            ck(tag+': one Share on WhatsApp button still there',p.locator('[data-share]').count()==1)
            lab,host,text=info(p)
            ck(tag+': label has the first name',lab=='Ask Dad to check this page',lab)
            ck(tag+': goes to WhatsApp',host=='wa.me')
            ck(tag+': message and invite link',text==INV%'your'+BASE+'tree.html#/invite/dad',text)
            ck(tag+': no sideways scroll',p.evaluate("document.documentElement.scrollWidth<=innerWidth"))
            ck(tag+': no errors',not errs(p),errs(p));ctx.close()
    w=world();ctx,p=newpage(b,w,PH);p.goto(BASE+'tree.html#/p/dad');p.wait_for_selector('.hero')
    g=p.evaluate("(()=>{const a=document.querySelector('[data-share]').getBoundingClientRect(),i=document.querySelector('[data-invite]').getBoundingClientRect();return {aw:a.width,iw:i.width,gap:i.top-a.bottom,vis:i.bottom<=innerHeight+2000}})()")
    ck('phone: both buttons the same width, with a gap',abs(g['aw']-g['iw'])<2 and 8<=g['gap']<=14,g)
    ck('person page order unchanged (five parts, both buttons inside the share bar)',p.evaluate("document.querySelector('.inner').children.length")==5 and p.evaluate("document.querySelector('.sharebar').children.length")==2)
    for id,lab in (('mohd','Ask Mohd Ahad to check this page'),('nabi','Ask Gh. Nabi to check this page'),('unk','Ask this person to check this page'),('late','Ask the family to check this page')):
        goto(p,id);ck('label for %s'%id,info(p)[0]==lab,info(p)[0])
    goto(p,'late');lab,host,text=info(p)
    ck('deceased: message is for the family and the link is a plain page link',text==INV%'Late Itoo’s'+BASE+'tree.html#/p/late',text)
    ctx.close()
    # ---------- opening an invite link ----------
    w=world();ctx,p=open_tree(b,w,'#/invite/dad',me=None)
    ck('invite link: opens that person and cleans the address',hash_(p)=='#/p/dad' and p.inner_text('.hero h2')=='Dad Itoo',hash_(p))
    ck('invite link: asks "Is this you?" with the name',is_you_open(p) and 'Are you Dad Itoo?' in p.inner_text('#chMsg'),p.inner_text('#chMsg'))
    ck('invite link: the first-time "Who are you?" does not open over it',not question_open(p))
    ck('invite link: has Yes and No',p.locator('#chBtns button').all_inner_texts()==['Yes, this is me','No'])
    p.locator('#chBtns button',has_text='No').click();p.wait_for_timeout(300)
    ck('No: nothing saved, the page stays open',stored(p) is None and hash_(p)=='#/p/dad' and not is_you_open(p),(stored(p),hash_(p)))
    p.goto(BASE+'tree.html');p.wait_for_selector('.hero');p.wait_for_timeout(900)
    ck('No: the usual "Who are you?" is still asked on the next visit',question_open(p));ctx.close()
    w=world();ctx,p=open_tree(b,w,'#/invite/dad',me=None);p.keyboard.press('Escape');p.wait_for_timeout(300)
    ck('Esc counts as No',stored(p) is None and not is_you_open(p));ctx.close()
    w=world();ctx,p=open_tree(b,w,'#/invite/kidc',me=None);p.locator('#chBtns button',has_text='Yes').click();p.wait_for_timeout(400)
    ck('Yes: saved as my person, message shown',stored(p)=='kidc' and 'You are Kidc Itoo' in toast_text(p),(stored(p),toast_text(p)))
    ck('Yes: nothing sent to the Worker for a guest',w.mebodies==[])
    p.goto(BASE+'tree.html');p.wait_for_selector('.hero');p.wait_for_timeout(900)
    ck('Yes: next visit opens on me, no question',hash_(p)=='#/p/kidc' and not question_open(p),hash_(p))
    goto(p,'dad');p.click('#home');p.wait_for_timeout(300);ck('Yes: leaf button goes to me',hash_(p)=='#/p/kidc')
    ck('no errors',not errs(p),errs(p));ctx.close()
    # people who had answered before
    for me,tag in (('-','after Not now'),('bro','with another person chosen')):
        w=world();ctx,p=open_tree(b,w,'#/invite/dad',me=me)
        ck(tag+': the invite still asks',is_you_open(p))
        p.locator('#chBtns button',has_text='Yes').click();p.wait_for_timeout(300);ck(tag+': Yes replaces the choice',stored(p)=='dad',stored(p));ctx.close()
    w=world();ctx,p=open_tree(b,w,'#/invite/dad',me='dad')
    ck('already me: no question, page opens',not is_you_open(p) and hash_(p)=='#/p/dad');ctx.close()
    # a person who has passed away, a link made by hand, an unknown id, the unknown-name page
    w=world();ctx,p=open_tree(b,w,'#/invite/late',me=None)
    ck('invite link of a deceased person: page opens, no question',hash_(p)=='#/p/late' and not is_you_open(p));ctx.close()
    w=world();ctx,p=newpage(b,w,PH,me=None);p.goto(BASE+'tree.html#/invite/nobody');p.wait_for_selector('#list .row');p.wait_for_timeout(900)
    ck('unknown id: opens the list, no question, no error',not is_you_open(p) and hash_(p)=='#/' and not errs(p),(hash_(p),errs(p)));ctx.close()
    w=world();ctx,p=open_tree(b,w,'#/invite/unk',me=None)
    ck('unknown name: question without a name',is_you_open(p) and 'Are you' not in p.inner_text('#chMsg'),p.inner_text('#chMsg'));ctx.close()
    # members
    w=world();ctx,p=open_tree(b,w,'#/invite/bach',member=True,me=None)
    ck('member: asked',is_you_open(p));p.locator('#chBtns button',has_text='Yes').click();p.wait_for_timeout(500)
    ck('member Yes: saved here and on the Worker with the code',stored(p)=='bach' and w.me=='bach' and w.mebodies[-1]['code']=='AAAAA-BBBBB',(stored(p),w.me));ctx.close()
    # laptop
    w=world();ctx,p=open_tree(b,w,'#/invite/dad',LP,me=None)
    ck('laptop: asked, and the person opens',is_you_open(p) and hash_(p)=='#/p/dad');p.locator('#chBtns button',has_text='Yes').click();p.wait_for_timeout(300)
    ck('laptop: Yes saves',stored(p)=='dad');ctx.close()
    # Worker off
    ctx,p=open_tree(b,world(),'#/invite/dad',me=None,patch=lambda t:re.sub(r"const WORKER_URL='[^']*'","const WORKER_URL=''",t))
    ck('WORKER_URL empty: the question works, no errors',is_you_open(p) and not errs(p),errs(p));ctx.close()
    b.close()
sys.exit(summary('t_invite'))
