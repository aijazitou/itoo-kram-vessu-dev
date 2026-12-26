import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pt import *
"""Linking rules: spouses, the Edit form, the rule checks, member suggestions, approvals, saving failures, delete rule and backup."""
def pe(w,id):return w.people()[id]
def sp(w,id):return sorted(pe(w,id)['spouses'])
def edit(p,id):
    goto(p,id);open_edit_menu(p);em_click(p,'Edit details');p.wait_for_selector('#editor[open]')
def save(p):p.click('#editor button[type=submit]');p.wait_for_timeout(1400)
def err(p):return p.inner_text('#err')
def dlg_open(p,id):return p.evaluate(f"document.getElementById('{id}').open")
with sync_playwright() as pw:
    b=pw.chromium.launch()
    # ---------- spouse list rules ----------
    w=fx_world();ctx,p=fx_page(b,w,admin=True);open_add(p,'bach','Add spouse');ids=pick_ids(p);nm=pick_names(p)
    ck('spouse list: women who are not close family',sorted(nm)==['Cousin Itoo','Ext Begum','Mum Begum','Mumtwo Begum','Wife One','Wife Uncle'],nm)
    ck('spouse list: hides ancestors (his mother), sisters and daughters','Gulla Begum' not in nm and 'Sis Itoo' not in nm and 'Dau Itoo' not in nm)
    ck('spouse list: no men',all(pe(w,i)['g']=='f' for i in ids))
    ck('spouse list: a cousin is allowed','Cousin Itoo' in nm)
    ck('spouse list: no years in the text',not re.search(r'\b(1[0-9]{3}|20[0-2][0-9])\b',p.inner_text('#pkList')))
    ck('spouse list: rows say whose daughter or wife','Daughter of Uncle Itoo' in p.inner_text('#pkList'))
    # one person, no question
    p.click('#pkList [data-pk=ext]');p.wait_for_timeout(1500)
    ck('picking a free person links at once: no question, no year, one commit, both sides',len(w.puts)==1 and sp(w,'bach')==['ext'] and sp(w,'ext')==['bach'] and not dlg_open(p,'choiceDlg') and not dlg_open(p,'editor'))
    em=open_edit_menu(p);ck('after one spouse the menu says "Add another spouse"',em[1]=='Add another spouse',em);em_click(p,'Add another');p.wait_for_selector('#picker[open]')
    p.click('#pkList [data-pk=wifeu]');p.wait_for_selector('#choiceDlg[open]');t=p.inner_text('#chMsg')
    ck('a spouse who is already married: asks first, and says who is married to whom','already married' in t and 'Uncle Itoo' in t and 'Ext Begum' in t,t)
    p.locator('#chBtns button',has_text='Cancel').click();p.wait_for_timeout(300)
    ck('Cancel: list stays open, nothing saved',dlg_open(p,'picker') and len(w.puts)==1 and sp(w,'bach')==['ext'])
    p.click('#pkList [data-pk=wifeu]');p.wait_for_selector('#choiceDlg[open]');p.locator('#chBtns button',has_text='Yes, add').click();p.wait_for_timeout(1500)
    ck('Yes, add: additional spouse saved on both sides, one more commit',len(w.puts)==2 and sp(w,'bach')==['ext','wifeu'] and 'bach' in pe(w,'wifeu')['spouses'] and 'uncle' in pe(w,'wifeu')['spouses'])
    t=p.inner_text('#detail');ck('two spouses show First wife and Second wife','First wife' in t and 'Second wife' in t)
    ck('spouse flow: no console errors',not errs(p),errs(p));ctx.close()
    # ---------- new spouse through the form ----------
    w=fx_world();ctx,p=fx_page(b,w,admin=True);open_add(p,'bro','Add spouse');p.fill('#pkQ','Newbride Begum');p.click('#pkNew');p.wait_for_selector('#editor[open]')
    ck('new spouse form: name filled, female chosen, no Spouses list, no Father or Mother',p.input_value('#fName')=='Newbride Begum' and p.is_checked('#gf') and p.locator('#spList,#fFa,#fMo').count()==0)
    p.fill('#fBorn','');save(p);ck('new spouse: year of birth is required','year' in err(p).lower() and len(w.puts)==0)
    p.fill('#fBorn','1941');save(p);c=[v for v in w.data['people'] if v['name']=='Newbride Begum']
    ck('new spouse saved, linked on both sides, one commit',len(c)==1 and c[0]['spouses']==['bro'] and pe(w,'bro')['spouses']==[c[0]['id']] and len(w.puts)==1);ctx.close()
    # ---------- the Edit form ----------
    w=fx_world();ctx,p=fx_page(b,w,admin=True);edit(p,'kidm')
    ck('Edit form shows the father and mother',p.inner_text('#fFa').startswith('Dad Itoo') and p.inner_text('#fMo').startswith('Mum Begum'))
    p.click('#fFaX');p.click('#fMo');p.wait_for_selector('#picker[open]');p.click('#pkClose')
    p.click('#fFa');p.wait_for_selector('#picker[open]')
    ck('with the mother chosen, only her husbands can be the father',pick_names(p)==['Dad Itoo'],pick_names(p));p.click('#pkClose')
    p.click('#fMoX');p.click('#fFa');p.wait_for_selector('#picker[open]');ck('with neither chosen, any man can be the father',len(pick_ids(p))>5 and all(pe(w,i)['g']=='m' for i in pick_ids(p)))
    p.click('#pkList [data-pk=dad]');p.click('#fMo');p.wait_for_selector('#picker[open]')
    ck('with the father chosen, only his wives can be the mother',pick_names(p)==['Mum Begum','Mumtwo Begum'],pick_names(p))
    p.click('#pkList [data-pk=mum2]');save(p)
    ck('saving keeps the new parents, one commit',sorted(pe(w,'kidm')['parents'])==['dad','mum2'] and len(w.puts)==1)
    edit(p,'kidm');p.fill('#fBorn','1939');save(p)
    ck('editing so a parent is younger than the child is refused, nothing saved','younger than their child' in err(p) and len(w.puts)==1,err(p))
    p.fill('#fBorn','1940');save(p);ck('same year as the parent is allowed',len(w.puts)==2 and pe(w,'kidm')['born']==1940)
    edit(p,'dad');p.fill('#fBorn','1962');save(p);ck('editing a parent so he is younger than his children is refused','younger than their child' in err(p) and len(w.puts)==2 and pe(w,'dad')['born']==1930);p.click('#editor [data-close]')
    edit(p,'old1');p.fill('#fBio','Added later');save(p)
    ck('an old entry that already breaks the age rule can still be edited for other fields',len(w.puts)==3 and pe(w,'old1')['bio']=='Added later',err(p))
    edit(p,'sis');p.click('#fFaX');p.click('#fMoX');save(p)
    ck('removing every link from a person with no spouse or children is refused','left without parents' in err(p) and len(w.puts)==3 and pe(w,'sis')['parents']==['p109','gm'],err(p));p.click('#editor [data-close]')
    edit(p,'bach');p.click('#fFaX');p.click('#fMoX');save(p)
    ck('removing parents is refused even when the person has a child','left without parents' in err(p) and len(w.puts)==3 and pe(w,'bach')['parents']==['p109','gm'],err(p));p.click('#editor [data-close]')
    ck('Edit form: no console errors',not errs(p),errs(p));ctx.close()
    # ---------- the rule checks, called directly ----------
    w=fx_world();ctx,p=fx_page(b,w,admin=True);cp=lambda a,b_:p.evaluate("([a,b])=>checkParents(a,b)",[a,b_]);cs=lambda a,b_:p.evaluate("([a,b])=>checkSpouse(a,b)",[a,b_])
    ck('rule: father and mother must be husband and wife',cp('kida',['ext'])==p.evaluate('PAIR_MSG'))
    ck('rule: only two parents',cp('kidm',['bro'])=='A person can have only two parents.')
    ck('rule: no one can be their own ancestor','ancestor' in cp('p109',['kida']))
    ck('rule: already a parent','already a parent' in cp('kida',['dad']))
    ck('rule: parent younger than child',cp('old1',['mum'])==p.evaluate('AGE_MSG'))
    ck('rule: someone no longer in the tree',cp('kida',['ghost'])==p.evaluate('STALE'))
    ck('rule: husband and wife must be a man and a woman','man and a woman' in cs('bach','bro'))
    ck('rule: brother and sister can\u2019t marry','close family' in cs('bach','sis'))
    ck('rule: already married','already married' in cs('single','wife1'))
    ck('rule: cousins may marry',cs('bach','cousin')=='');ctx.close()
    # ---------- member spouse link ----------
    w=fx_world();ctx,p=fx_page(b,w,member=True);open_add(p,'bach','Add spouse');p.click('#pkList [data-pk=ext]');p.wait_for_timeout(1500)
    ck('member: spouse link is sent as a "link" suggestion, nothing committed, tree unchanged',len(w.posts)==1 and w.posts[0]['proposal']=={'rel':'spouse','a':'bach','b':'ext','type':'link'} and len(w.puts)==0 and sp(w,'bach')==[],w.posts)
    ck('member: message says sent for approval','sent for approval' in toast_text(p).lower());ctx.close()
    # ---------- admin approves suggestions ----------
    def item(k,pr):return {'key':k,'name':'Tester','at':'2026-12-09T10:00:00Z','proposal':pr}
    link=lambda child,par:{'type':'link','rel':'parents','child':child,'parents':par}
    newkid={'type':'add','id':None,'ctx':{},'data':dict(name='Approved Kid',g='m',born=1970,died=None,deceased=False,bio='',place='',diedPlace='',job='',parents=['dad','mum'],spouses=[])}
    w=fx_world();w.pending=[item('p:1',link('kida',['mum'])),item('p:2',{'type':'link','rel':'spouse','a':'bach','b':'ext'}),item('p:3',link('kidb',['ghost'])),
        item('p:4',link('kidc',['ext'])),item('p:5',{'type':'add','id':None,'ctx':{'childId':'kidd'},'data':dict(newkid['data'],name='Old Parent')}),item('p:6',newkid)]
    ctx,p=fx_page(b,w,admin=True);p.click('#menuBtn');p.click('#mReview');p.wait_for_selector('#reviewDlg[open] .rv');card=lambda t:p.locator('#rvList .rv',has_text=t)
    ck('review: six cards shown',p.locator('#rvList .rv').count()==6)
    for t,why in [('of Kidb Itoo','no longer in the tree'),('of Kidc Itoo','husband and wife'),('Add Old Parent as a parent','Please reject')]:
        c=card(t);ck('review: card "%s" can\u2019t be approved, says why, no Approve button'%t,'be approved' in c.inner_text() and why in c.inner_text() and c.locator('[data-app]').count()==0,c.inner_text())
    card('mother of Kida').locator('[data-app]').click();p.wait_for_timeout(1500)
    ck('approve a parent link: one commit, link saved, card removed',len(w.puts)==1 and sorted(pe(w,'kida')['parents'])==['dad','mum'] and w.decided==['p:1'] and p.locator('#rvList .rv').count()==5)
    card('Link Bach Itoo and Ext Begum').locator('[data-app]').click();p.wait_for_timeout(1500)
    ck('approve a spouse link: one more commit, both sides linked',len(w.puts)==2 and sp(w,'bach')==['ext'] and sp(w,'ext')==['bach'])
    card('Add Approved Kid').locator('[data-app]').click();p.wait_for_timeout(1500)
    ck('approve a new person: one more commit, person added with both parents',len(w.puts)==3 and any(v['name']=='Approved Kid' and sorted(v['parents'])==['dad','mum'] for v in w.data['people']))
    n=len(w.puts);card('Add Old Parent').locator('[data-rej]').click();p.wait_for_timeout(800)
    ck('reject an old "add a parent" suggestion: removed, nothing changed',len(w.puts)==n and 'p:5' in w.decided);ctx.close()
    # ---------- saving to GitHub fails, then works ----------
    w=fx_world();ctx,p=fx_page(b,w,admin=True);fail=[True]
    def gh(route,req):
        if req.method=='PUT' and fail[0]:return route.fulfill(status=500,content_type='application/json',body='{}')
        route.fallback()
    ctx.route('https://api.github.com/**',gh)
    open_add(p,'bach','Add spouse');p.click('#pkList [data-pk=ext]')
    try:p.wait_for_function("document.querySelector('#toast').textContent.includes('Could not save')",timeout=5000);ok=True
    except Exception:ok=False
    ck('failed save: a clear error message appears',ok,toast_text(p))
    ck('failed save: nothing committed, but the change is shown on the page',len(w.puts)==0 and 'Ext Begum' in p.inner_text('#ftwrap'))
    fail[0]=False;open_add(p,'loner','Add spouse');p.click('#pkList [data-pk=cousin]');p.wait_for_timeout(2000)
    ck('next change retries: one commit holding both changes',len(w.puts)==1 and sp(w,'bach')==['ext'] and sp(w,'loner')==['cousin'],len(w.puts));ctx.close()
    # ---------- delete rule ----------
    w=fx_world();ctx,p=fx_page(b,w,admin=True);msgs=[];p.on('dialog',lambda d:msgs.append(d.message))
    edit(p,'bach');p.click('#del');p.wait_for_timeout(600)
    ck('delete of the only parent is refused and names the child, nothing committed',len(w.puts)==0 and msgs and 'Dau Itoo' in msgs[-1] and 'bach' in [v['id'] for v in w.data['people']],msgs)
    p.click('#editor [data-close]')
    edit(p,'dau');p.click('#del');p.wait_for_timeout(1500)
    ck('delete the child first: confirmation says it can\u2019t be undone, one commit, child gone','cannot be undone' in msgs[-1] and len(w.puts)==1 and 'dau' not in [v['id'] for v in w.data['people']],msgs[-1] if msgs else '')
    edit(p,'bach');p.click('#del');p.wait_for_timeout(1500)
    ck('then the parent can be deleted: second commit',len(w.puts)==2 and 'bach' not in [v['id'] for v in w.data['people']])
    edit(p,'mum');p.click('#del');p.wait_for_timeout(600)
    ck('delete of a mother is refused even when the child has another parent, nothing committed',len(w.puts)==2 and 'Kidm Itoo' in msgs[-1] and 'mum' in w.people() and sorted(pe(w,'kidm')['parents'])==['dad','mum'] and sp(w,'dad')==['mum','mum2'],msgs[-1])
    p.click('#editor [data-close]')
    edit(p,'wife1');p.click('#del');p.wait_for_timeout(1500);ids=set(w.people())
    ck('delete a wife with no children: allowed, one commit',len(w.puts)==3 and 'wife1' not in ids)
    ck('no broken links anywhere after deletes',all(x in ids for v in w.data['people'] for x in v['parents']+v['spouses']))
    ck('the deleted wife is gone from her husband',sp(w,'single')==[]);ctx.close()
    # ---------- backup ----------
    w=fx_world();ctx,p=fx_page(b,w,admin=True);p.click('#menuBtn')
    open_group(p,'gBackup')
    with p.expect_download() as dl:p.click('#mExport')
    j=json.load(open(dl.value.path(),encoding='utf-8'))
    ck('backup download: readable file with everyone in it',len(j['people'])==len(w.data['people']) and {x['id'] for x in j['people']}=={x['id'] for x in w.data['people']})
    j['people']=[x for x in j['people'] if x['id']!='dau']
    p.set_input_files('#importFile',{'name':'b.json','mimeType':'application/json','buffer':json.dumps(j).encode()});p.wait_for_timeout(1800)
    ck('backup load: tree replaced, one commit',len(w.puts)==1 and 'dau' not in [v['id'] for v in w.data['people']] and len(w.data['people'])==len(j['people']))
    p.set_input_files('#importFile',{'name':'x.json','mimeType':'application/json','buffer':b'{"nope":1}'});p.wait_for_timeout(600)
    ck('backup load: a wrong file is refused and nothing changes','not a family tree backup' in toast_text(p) and len(w.puts)==1);ctx.close()
    b.close()
sys.exit(summary('Links'))
