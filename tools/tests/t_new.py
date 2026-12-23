import sys,os,datetime;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pt import *
"""New in the tree: the day a person is added, the menu list, the dot and the "New" tag in the list."""
def day(n):return (datetime.date.today()-datetime.timedelta(days=n)).isoformat()
def world(dates):
    """dates: id -> days ago (None = no date). Everyone else has no date."""
    w=fx_world()
    for pp in w.data['people']:
        if pp['id'] in dates and dates[pp['id']] is not None: pp['added']=day(dates[pp['id']])
    return w
def dot(p):return p.evaluate("[document.getElementById('menuBtn').classList.contains('has-new-people'),document.getElementById('mNewP').classList.contains('has-new-people')]")
def open_new(p):
    p.click('#menuBtn');p.click('#mNewP');p.wait_for_selector('#newPDlg[open]');p.wait_for_timeout(150)
def rows(p):return p.evaluate("[...document.querySelectorAll('#npList .row')].map(r=>[r.querySelector('.nm').textContent,...[...r.querySelectorAll('.sub')].map(s=>s.textContent),r.dataset.id])")
def start(b,w,size=PH,**kw):
    ctx,p=newpage(b,w,size,**kw);p.goto(BASE+'tree.html');p.wait_for_selector('.hero');p.wait_for_timeout(500);return ctx,p
with sync_playwright() as pw:
    b=pw.chromium.launch()
    # ---------- the list ----------
    w=world({'kida':3,'kidb':0,'kidc':1,'kidd':30,'kide':31,'bach':None})
    w.data['people'][[x['id'] for x in w.data['people']].index('kidb')]['added']=day(0)
    ctx,p=start(b,w)
    ck('menu: Recently added people is there, after How are we related? and before Find myself',(lambda t:'Recently added people' in t and t.index('Recently added people')==t.index('How are we related?')+3 and t[t.index('Recently added people')+1]=='Find myself')(p.evaluate("[...document.querySelectorAll('#menu .menuitems > :not(.quizpair), #menu .quizpair > *')].filter(e=>e.offsetParent!==null&&e.textContent.trim()).map(e=>(e.matches('details')?e.querySelector('summary'):e).textContent.trim())") if p.click('#menuBtn') is None else []))
    p.click('#menu [data-close]');p.wait_for_timeout(100)
    open_new(p);r=rows(p);ids=[x[-1] for x in r]
    ck('list: added in the last 30 days, newest first; 31 days and no date left out',ids==['kidb','kidc','kida','kidd'],ids)
    ck('list: the row says Added today / yesterday / 3 days ago / 30 days ago',[x[2] for x in r]==['Added today','Added yesterday','Added 3 days ago','Added 30 days ago'],[x[2] for x in r])
    ck('list: the row says who they are related to',r[0][1]=='Son of Dad Itoo',r[0])
    ck('list: no years',not re.search(r'\b(1[0-9]{3}|20[0-2][0-9])\b',p.inner_text('#npList')))
    p.locator('#npList .row').nth(2).click();p.wait_for_timeout(300)
    ck('tapping a row opens that person and closes the list',p.evaluate("location.hash")=='#/p/kida' and not p.evaluate("document.getElementById('newPDlg').open"))
    ck('no console errors',not errs(p),errs(p));ctx.close()
    # ---------- the New tag in the list ----------
    w=world({'kida':3,'kide':31,'kidb':None})
    for size in (PH,LP):
        ctx,p=start(b,w,size)
        if size==PH: p.click('#listBtn');p.wait_for_timeout(300)
        tags=p.evaluate("[...document.querySelectorAll('#list .row')].filter(r=>r.querySelector('.newtag')).map(r=>r.dataset.id)")
        ck(('phone' if size==PH else 'laptop')+': the New tag shows on people added in the last 30 days only',tags==['kida'],tags)
        ck(('phone' if size==PH else 'laptop')+': the tag is inside the row and the name still fits',p.evaluate("(()=>{const r=document.querySelector('#list .row[data-id=kida]');const t=r.querySelector('.newtag').getBoundingClientRect(),b=r.getBoundingClientRect();return t.right<=b.right+1&&t.width>0})()"))
        ctx.close()
    # ---------- the dot ----------
    w=world({'kida':2});ctx,p=start(b,w)
    ck('dot: shown on the menu button and the menu item when there is someone new',dot(p)==[True,True],dot(p))
    open_new(p);ck('dot: gone after the list is opened',dot(p)==[False,False],dot(p))
    p.reload();p.wait_for_selector('.hero');p.wait_for_timeout(500);ck('dot: stays gone after a reload',dot(p)==[False,False],dot(p))
    [x for x in w.data['people'] if x['id']=='kidb'][0]['added']=day(0)
    p.reload();p.wait_for_selector('.hero');p.wait_for_timeout(500);ck('dot: comes back when someone newer is added',dot(p)==[True,True],dot(p))
    open_new(p);p.click('#newPDlg [data-close]');p.wait_for_timeout(100)
    ck('dot: gone again after opening',dot(p)==[False,False],dot(p));ctx.close()
    w=world({'kida':40});ctx,p=start(b,w);ck('dot: not shown when nobody is new',dot(p)==[False,False]);open_new(p)
    ck('empty list says so',p.inner_text('#npList').startswith('No one has been added in the last 30 days'),p.inner_text('#npList'));ctx.close()
    # ---------- at most 50 ----------
    w=fx_world()
    for i in range(60):
        pp=dict(fixture()[0]);pp.update(id='n%d'%i,name='Newcomer %02d'%i,parents=['p109'],spouses=[],added=day(i%10));w.data['people'].append(pp)
    ctx,p=start(b,w);open_new(p);ck('list: at most 50 people',len(rows(p))==50,len(rows(p)));ctx.close()
    # ---------- bad dates are ignored ----------
    w=fx_world();[x for x in w.data['people'] if x['id']=='kida'][0]['added']='yesterday'
    ctx,p=start(b,w);ck('a date that is not YYYY-MM-DD is ignored',not dot(p)[0]);ctx.close()
    # ---------- the admin: who gets a date ----------
    w=fx_world();ctx,p=fx_page(b,w,PH,admin=True,me='-')
    add_new(p,'bach','Brand New',1990)
    z=[x for x in w.data['people'] if x['name']=='Brand New']
    ck('admin adds offspring: the new person gets today\u2019s date',len(z)==1 and z[0].get('added')==day(0),z)
    ck('admin adds offspring: nobody else gets a date',[x['id'] for x in w.data['people'] if 'added' in x]==[z[0]['id']])
    ck('admin: no dot for what they added themselves',dot(p)==[False,False],dot(p))
    open_new(p);ck('admin: the new person is in the list',[x[-1] for x in rows(p)]==[z[0]['id']],rows(p));p.click('#newPDlg [data-close]');p.wait_for_timeout(100)
    goto(p,z[0]['id']);open_edit_menu(p);em_click(p,'Edit details');p.wait_for_selector('#editor[open]');p.fill('#fBio','Edited words');p.click('#editor button[type=submit]');p.wait_for_timeout(1200)
    z2=[x for x in w.data['people'] if x['id']==z[0]['id']][0]
    ck('editing a person keeps the date',z2.get('added')==day(0) and z2['bio']=='Edited words',z2)
    goto(p,'dau');open_edit_menu(p);em_click(p,'Edit details');p.wait_for_selector('#editor[open]');p.fill('#fBio','Edited old');p.click('#editor button[type=submit]');p.wait_for_timeout(1200)
    ck('editing an old person does not give them a date',[x for x in w.data['people'] if x['id']=='dau'][0].get('added') is None)
    # new spouse through the form
    goto(p,'loner');open_edit_menu(p);em_click(p,'Add spouse');p.wait_for_selector('#picker[open]');p.fill('#pkQ','Newwife');p.click('#pkNew');p.wait_for_selector('#editor[open]');p.fill('#fBorn','1990');p.click('#editor button[type=submit]');p.wait_for_timeout(1500)
    nw=[x for x in w.data['people'] if x['name']=='Newwife']
    ck('a new spouse also gets the date',len(nw)==1 and nw[0].get('added')==day(0),nw)
    # linking someone who is already in the tree gives no date
    before={x['id'] for x in w.data['people'] if 'added' in x}
    goto(p,'mum');open_edit_menu(p);em_click(p,'Add offspring');p.wait_for_selector('#picker[open]');p.fill('#pkQ','kida');p.wait_for_timeout(200)
    ck('(set-up) Mum can be linked to the existing child Kida',pick_ids(p)==['kida'],pick_ids(p))
    p.locator('#pkList .pkrow').first.click();p.click('#pkAdd');p.wait_for_timeout(1500)
    ck('(set-up) the link was made',w.people()['kida']['parents']==['dad','mum'] or 'mum' in w.people()['kida']['parents'],w.people()['kida']['parents'])
    ck('linking someone already in the tree gives no date',{x['id'] for x in w.data['people'] if 'added' in x}==before and w.people()['kida'].get('added') is None)
    ck('admin: no console errors',not errs(p),errs(p));ctx.close()
    # ---------- approving a suggestion ----------
    w=fx_world();pr={'type':'add','id':None,'ctx':{},'data':{'name':'Suggested Itoo','g':'m','born':1995,'died':None,'deceased':False,'bio':'','parents':['bach'],'spouses':[]}}
    w.pending=[{'key':'p:1','name':'T','at':'','proposal':pr}]
    ctx,p=fx_page(b,w,PH,admin=True,me='-');p.click('#menuBtn');p.wait_for_timeout(500);p.click('#mReview');p.wait_for_selector('#reviewDlg[open] .rv');p.click('[data-app]>>nth=0');p.wait_for_timeout(1500)
    s=[x for x in w.data['people'] if x['name']=='Suggested Itoo']
    ck('approving a suggested person gives them today\u2019s date',len(s)==1 and s[0].get('added')==day(0),s);ctx.close()
    b.close()
sys.exit(summary('New in the tree'))
