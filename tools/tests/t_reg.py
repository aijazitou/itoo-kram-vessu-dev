import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pt import *
"""Regression checks of the existing site: pages, layout, menus, editing, members, approvals."""
def menu_items(p):
    p.click('#menuBtn');p.wait_for_timeout(200)
    t=p.evaluate("[...document.querySelectorAll('#menu .menuitems > :not(.quizpair), #menu .quizpair > *')].filter(e=>e.offsetParent!==null&&e.textContent.trim()).map(e=>(e.matches('details')?e.querySelector('summary'):e).textContent.trim())")
    p.click('#menu [data-close]');p.wait_for_timeout(150);return t
def fresh(b,size,w,**kw):
    ctx,p=newpage(b,w,size,**kw);p.goto(BASE+'tree.html');p.wait_for_selector('.hero');return ctx,p
with sync_playwright() as pw:
    b=pw.chromium.launch();w=World();P=w.people()
    # ---------- Opening site ----------
    ctx,p=newpage(b,w,PH);p.goto(BASE+'index.html');p.wait_for_selector('.cta')
    pos=p.evaluate("(()=>{const a=document.querySelector('.cta').getBoundingClientRect(),i=document.querySelector('[data-install]').getBoundingClientRect();return {ctaTop:a.top,invTop:i.top,ctaBottom:a.bottom,vh:innerHeight,cx:a.x+a.width/2,w:innerWidth}})()")
    ck('welcome: View button above Save as an app',pos['ctaTop']<pos['invTop']);ck('welcome: button visible without scrolling on a phone',pos['ctaBottom']<=pos['vh'])
    ck('welcome: button centred',abs(pos['cx']-pos['w']/2)<3);ck('welcome: maintainer line present','created and maintained by Aijaz Itoo' in p.inner_text('body'))
    p.click('a.cta');p.wait_for_selector('.hero');ck('button opens tree.html on the home person',p.url.endswith('#/p/'+HOME_ID) and P[HOME_ID]['name'] in p.inner_text('.hero h2'),p.url)
    ck('opening: no console errors',not errs(p),errs(p));ctx.close()
    # ---------- phone, visitor ----------
    ctx,p=fresh(b,PH,w)
    ck('phone: no search bar on the person page',p.locator('#qs,.qs').count()==0 and not p.is_visible('#q'))
    ck('phone: search icon in the top bar',p.is_visible('#listBtn') and 'Search' in p.get_attribute('#listBtn','aria-label') and p.locator('#listBtn circle').count()==1)
    ck('phone: little space under the name',p.evaluate("(()=>{const h=document.querySelector('.hero h2').getBoundingClientRect(),s=document.getElementById('ftwrap').getBoundingClientRect();return s.top-h.bottom})()")<=40)
    ck('phone: page fits width',p.evaluate("document.documentElement.scrollWidth<=innerWidth"))
    ck('phone: tree box scrolls sideways itself',p.evaluate("(()=>{const f=document.getElementById('ftwrap');return f.scrollWidth>=f.clientWidth&&getComputedStyle(f).overflowX==='auto'})()"))
    ck('phone: bio does not scroll sideways',p.evaluate("(()=>{const e=document.querySelector('.bio');return e.scrollWidth<=e.clientWidth+1})()"))
    secs=p.evaluate("[...document.querySelector('.inner').children].map(e=>e.className+':'+(e.textContent||'').slice(0,12))")
    ck('person page order: tree (no heading), About, bio, then the buttons',len(secs)==4 and 'ftwrap' in secs[0] and 'About' in secs[1] and secs[2].startswith('bio') and secs[3].startswith('actions') and 'Family tree' not in p.inner_text('#detail'),secs)
    btns=p.evaluate("[...document.querySelectorAll('.inner > .actions > div')].map(e=>e.className.split(' ')[0])")
    ck('the buttons are in the order Family quiz, Share on WhatsApp, Edit',btns==['quizbar','sharebar','editbar'],btns)
    ck('person page: no facts block, no lists, no legends',p.locator('.fact,.facts,.legend,.relist').count()==0)
    txt=p.inner_text('body')
    ck('person page: no Living / Passed away text in the person page',not re.search(r'Living|Passed away',p.inner_text('#detail')))
    ck('visitor: Edit button visible (guests may suggest)',p.locator('[data-menu]').is_visible())
    ck('visitor: no add person button',not p.locator('#addPerson').is_visible())
    ck('visitor menu',menu_items(p)[:8]==['Save as an app','Sign in','How are we related?','Daily quiz','Family quiz','Recently added people','Find myself','About this site'] and menu_items(p)[-1]=='Version '+VERSION,menu_items(p))
    # leaf and back
    tile=p.locator('#ftwrap .ft-node[data-id]').first
    cur=p.evaluate("location.hash");tile.click();p.wait_for_timeout(300);ck('tapping a tree person opens their page',p.evaluate("location.hash")!=cur)
    p.click('#home');p.wait_for_timeout(300);ck('leaf button returns to the home person',p.evaluate("location.hash")=='#/p/'+HOME_ID)
    goto(p,'p10');p.click('#back');p.wait_for_timeout(300);ck('back arrow works',p.evaluate("location.hash")!='#/p/p10')
    p.click('#listBtn');p.wait_for_timeout(300);ck('list button shows everyone on a phone',p.evaluate("document.body.dataset.view")=='list' and p.locator('#list .row').count()>100)
    ck('search icon: search box is at the top of the list and ready to type',p.is_visible('#q') and p.evaluate("document.activeElement.id")=='q' and p.locator('#q').bounding_box()['y']<150)
    p.fill('#q','Ayi');p.wait_for_timeout(300);n=p.locator('#list .row').count();ck('search narrows the list',0<n<20,n)
    ck('privacy: no 4-digit years in the list',not re.search(r'\b(1[0-9]{3}|20[0-2][0-9])\b',p.inner_text('#list')))
    ck('privacy: no years in the header',not re.search(r'\b(1[0-9]{3}|20[0-2][0-9])\b',p.inner_text('.topbar')))
    p.click('#menuBtn');ck('About this site link goes to index.html',p.get_attribute('#menu a[href]','href')=='index.html');ck('phone: no console errors',not errs(p),errs(p));ctx.close()
    # ---------- two wives, half brothers ----------
    ctx,p=fresh(b,PH,w)
    for nm in ['Ismail Itoo','Karim Itoo']:
        pid=[k for k,v in P.items() if v['name']==nm]
        if pid:
            goto(p,pid[0]);t=p.inner_text('#detail');ck(nm+': First wife and Second wife',('First wife' in t and 'Second wife' in t) or len([s for s in P[pid[0]]['spouses']])<2,t[:0])
    ctx.close()
    # ---------- laptop ----------
    ctx,p=fresh(b,LP,w)
    g=p.evaluate("(()=>{const l=document.querySelector('.list-pane').getBoundingClientRect(),d=document.querySelector('.detail-pane').getBoundingClientRect(),h=document.querySelector('.topbar').getBoundingClientRect();return {lx:l.x,dx:d.x,h:h.height}})()")
    ck('laptop: list on the left, person on the right',g['lx']<g['dx']);ck('laptop: compact header',g['h']<=64,g);ck('laptop: opens on home person',p.url.endswith('#/p/'+HOME_ID))
    ck('laptop: no search icon (the list is always there)',not p.is_visible('#listBtn'));ck('laptop: no sideways page scroll',p.evaluate("document.documentElement.scrollWidth<=innerWidth"));ck('laptop: no console errors',not errs(p),errs(p));ctx.close()
    # ---------- data privacy ----------
    # ---------- admin ----------
    ctx,p=fresh(b,PH,w,admin=True)
    mi=menu_items(p);ck('admin menu order',mi[:12]==['Save as an app','Review suggestions','Manage','Backup','How are we related?','Daily quiz','Family quiz','What’s new','Recently added people','Find myself','Sign out of admin','About this site'] and mi[-1]=='Version '+VERSION,mi)
    ck('admin: Edit button visible',p.locator('[data-menu]').is_visible());ck('admin: no "+ Add a person"',not p.locator('#addPerson').is_visible())
    em=open_edit_menu(p);ck('Edit menu exact items',em[0]=='Edit details' and em[1] in('Add spouse','Add another spouse') and em[2]=='Add offspring' and len(em)==3,em)
    # add son: empty year refused, commit, delete
    em_click(p,'Add offspring');p.wait_for_selector('#picker[open]');p.fill('#pkQ','Zed Testing');p.wait_for_timeout(200)
    ck('picker has "+ Add as new person" button','Zed Testing' in p.inner_text('#pkNew'),p.inner_text('#pkNew'))
    p.click('#pkNew');p.wait_for_selector('#editor[open]')
    ck('new person form: name filled in',p.input_value('#fName')=='Zed Testing')
    p.fill('#fBorn','');p.click('#editor button[type=submit]');p.wait_for_timeout(300);ck('empty year of birth refused (never shown / approximate explanation)','never shown' in p.inner_text('#err') or 'year' in p.inner_text('#err').lower(),p.inner_text('#err'))
    ck('form label says Year of birth (required)','Year of birth (required)' in p.inner_text('#editor'))
    p.fill('#fBorn','12');p.click('#editor button[type=submit]');p.wait_for_timeout(300);ck('year not four digits refused','year' in p.inner_text('#err').lower())
    p.fill('#fBorn','2999');p.click('#editor button[type=submit]');p.wait_for_timeout(300);ck('future year refused','year' in p.inner_text('#err').lower())
    p.fill('#fName','');p.fill('#fBorn','1990');p.click('#editor button[type=submit]');p.wait_for_timeout(300);ck('empty name refused','name' in p.inner_text('#err').lower(),p.inner_text('#err'))
    p.fill('#fName','Zed Testing');n=len(w.puts);p.click('#editor button[type=submit]');p.wait_for_timeout(1500)
    ck('add son: exactly one commit',len(w.puts)==n+1);z=[v for v in w.data['people'] if v['name']=='Zed Testing']
    ck('add son: saved with parent p109 and year hidden from page',len(z)==1 and HOME_ID in z[0]['parents']);zid=z[0]['id'] if z else None
    ck('new person appears in the family',p.locator('#ftwrap',has_text='Zed Testing').count()==1)
    goto(p,zid);t=p.inner_text('#detail');ck('admin sees the year of birth on the person page','Born 1990' in t)
    open_edit_menu(p);em_click(p,'Edit details');p.wait_for_selector('#editor[open]');ck('edit form has no birthplace, work or place of death',p.locator('#fPlace,#fJob,#fDiedPlace').count()==0)
    p.fill('#fBorn','');p.click('#editor button[type=submit]');p.wait_for_timeout(300);ck('edit with empty year refused','year' in p.inner_text('#err').lower())
    p.fill('#fBorn','1991');p.fill('#fBio','A test bio');p.click('#editor button[type=submit]');p.wait_for_timeout(1200);ck('edit saves bio and year (one more commit)',len(w.puts)==n+2 and [v for v in w.data['people'] if v['id']==zid][0]['bio']=='A test bio')
    open_edit_menu(p);em_click(p,'Edit details');p.wait_for_selector('#editor[open]');n2=len(w.puts);p.click('#del');p.wait_for_timeout(1500)
    ck('delete (admin, confirmed): one commit and person gone',len(w.puts)==n2+1 and not [v for v in w.data['people'] if v['id']==zid])
    # delete rule
    pid2={v['id'] for v in w.data['people']};only=[]
    for v in w.data['people']:
        for c in w.data['people']:
            if v['id'] in c['parents'] and len(c['parents'])==1 and v['id']!=HOME_ID: only.append(v['id']);break
    if only:
        goto(p,only[0]);open_edit_menu(p);em_click(p,'Edit details');p.wait_for_selector('#editor[open]');n3=len(w.puts);p.click('#del');p.wait_for_timeout(800)
        ck('delete of sole parent refused, nothing committed',len(w.puts)==n3 and any(v['id']==only[0] for v in w.data['people']),'')
        p.click('#editor [data-close]');p.wait_for_timeout(200)
    # spouse link at once
    goto(p,HOME_ID);p.keyboard.press('Escape')
    male=[v for v in w.data['people'] if v['g']=='m' and not v['spouses'] and v['parents']];cand=male[0]
    goto(p,cand['id']);em=open_edit_menu(p);ck('person with no spouse: menu says "Add spouse"',em[1]=='Add spouse',em)
    em_click(p,'Add spouse');p.wait_for_selector('#picker[open]');rows=p.locator('#pkList .pkrow');ck('spouse list not empty and shows "Son/Daughter of" or "Wife of"',rows.count()>0 and re.search(r'(Son|Daughter) of|Wife of|Husband of',p.inner_text('#pkList')) is not None)
    ids=pick_ids(p);ck('spouse list: only people of the other gender',bool(ids) and all(w.people()[i]['g']=='f' for i in ids),ids[:5])
    ck('spouse list: no years or places',not re.search(r'\b(1[0-9]{3}|20[0-2][0-9])\b',p.inner_text('#pkList')))
    n=len(w.puts);rows.first.click();p.wait_for_timeout(1500);ck('picking a person links at once: one commit, both sides linked',len(w.puts)==n+1 and [v for v in w.data['people'] if v['id']==cand['id']][0]['spouses'] and all(cand['id'] in [x for x in v['spouses']] for v in w.data['people'] if v['id'] in [v2 for v2 in [x for x in [y for y in w.data['people'] if y['id']==cand['id']][0]['spouses']]]))
    ck('no Add parent / Add brother anywhere',all('parent' not in x.lower() and 'brother' not in x.lower() for x in open_edit_menu(p)));p.keyboard.press('Escape')
    ck('admin: no console errors',not errs(p),errs(p));ctx.close()
    # ---------- member ----------
    w2=World();ctx,p=fresh(b,PH,w2,member=True)
    mi=menu_items(p);ck('member menu',mi[0]=='Save as an app' and mi[1].startswith('My changes') and mi[2:9]==['How are we related?','Daily quiz','Family quiz','Recently added people','Find myself','Sign out','About this site'],mi)
    ck('member: Edit button visible',p.locator('[data-menu]').is_visible())
    open_edit_menu(p);em_click(p,'Edit details');p.wait_for_selector('#editor[open]')
    ck('member form: no Delete, no photo buttons, Save says Send for approval',p.locator('#del,#photoPick,#photoRm').evaluate_all('e=>e.filter(x=>x.offsetParent!==null).length')==0 and 'Send for approval' in p.inner_text('#editor'))
    keep=p.input_value('#fBorn') or '1950'   # keep the person's own year, so the age rule is not triggered by the test
    p.fill('#fBorn','');p.click('#editor button[type=submit]');p.wait_for_timeout(300);ck('member: suggestion with no year refused in the form, nothing sent',len(w2.posts)==0 and 'year' in p.inner_text('#err').lower())
    p.fill('#fBorn',keep);p.fill('#fBio','Member bio');p.click('#editor button[type=submit]');p.wait_for_timeout(1000)
    ck('member suggestion sent to the Worker, no GitHub commit',len(w2.posts)==1 and len(w2.puts)==0 and w2.posts[0]['proposal']['type']=='edit')
    ck('member: tree unchanged',[v for v in w2.data['people'] if v['id']==HOME_ID][0]['bio']!='Member bio');ctx.close()
    # ---------- admin approvals ----------
    w3=World();me=dict(w3.people()[HOME_ID])
    def prop(**k):
        d={x:me.get(x) for x in ['name','g','born','died','deceased','bio','place','diedPlace','job','parents','spouses']};d.update(k);return {'type':'edit','id':HOME_ID,'data':d,'ctx':{}}
    w3.pending=[{'key':'p:1','name':'T','at':'','proposal':prop(born=None,bio='x')},{'key':'p:2','name':'T','at':'','proposal':{'type':'link','rel':'parents','child':HOME_ID,'parents':['gone-id']}}]
    ctx,p=fresh(b,PH,w3,admin=True);p.click('#menuBtn')
    try:p.wait_for_function("document.querySelector('#menu').textContent.includes('Review suggestions (2)')",timeout=3000);okb=True
    except Exception:okb=False
    ck('admin menu shows Review suggestions (2)',okb)
    p.click('#mReview');p.wait_for_selector('#reviewDlg[open] .rv');n=len(w3.puts);p.click('[data-app]>>nth=0');p.wait_for_timeout(800)
    ck('approving a suggestion with no year is refused and the card stays',len(w3.puts)==n and p.locator('#rvList .rv').count()==2)
    c2=p.locator('#rvList .rv').nth(1)
    ck('link to a missing person: card says it can\u2019t be approved and has no Approve button','be approved' in c2.inner_text() and c2.locator('[data-app]').count()==0,c2.inner_text());ctx.close()
    # ---------- worker switched off ----------
    ctx,p=newpage(b,World(),PH,patch=lambda t:re.sub(r"const WORKER_URL='[^']*'","const WORKER_URL=''",t));p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
    ck('WORKER_URL empty: site works',p.locator('.hero').count()==1)
    p.click('#menuBtn');p.click('#mSignIn');p.wait_for_timeout(300)
    ck('WORKER_URL empty: Sign in goes straight to the admin box, no member question',p.evaluate("document.getElementById('adminDlg').open") and not p.evaluate("document.getElementById('choiceDlg').open"));ctx.close()
    b.close()
sys.exit(summary('Regression'))
