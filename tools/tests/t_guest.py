import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pt import *
"""Guests (not signed in) can suggest changes. Part 1 runs the real worker.js with test storage. Part 2 drives the site."""
WORKER=open(os.path.join(SITE,'worker','worker.js'),encoding='utf-8').read()
JS="""async src=>{
  const W=(await import(URL.createObjectURL(new Blob([src],{type:'text/javascript'})))).default, m=new Map();
  const KV={get:async k=>m.has(k)?m.get(k).v:null,getWithMetadata:async k=>({value:m.has(k)?m.get(k).v:null,metadata:m.has(k)?m.get(k).md:null}),
    put:async(k,v,o={})=>{m.set(k,{v,md:o.metadata})},delete:async k=>{m.delete(k)},
    list:async({prefix})=>({list_complete:true,keys:[...m.keys()].filter(k=>k.startsWith(prefix)).sort().map(name=>({name,metadata:m.get(name).md}))})};
  const env={KV,ADMIN_KEY:'k',SITE_ORIGIN:'x'};
  const call=async(path,body,admin)=>{const r=await W.fetch(new Request('https://w'+path,{method:body?'POST':'GET',headers:admin?{'X-Admin-Key':'k'}:{},body:body&&JSON.stringify(body)}),env);return {s:r.status,...await r.json()}};
  const link={type:'link',rel:'spouse',a:'a',b:'b'}, o={};
  o.ok=(await call('/submit',{guest:'Ali',proposal:link})).s;
  o.noname=(await call('/submit',{proposal:link})).s;
  o.blank=(await call('/submit',{guest:'   ',proposal:link})).s;
  o.badprop=(await call('/submit',{guest:'Ali',proposal:{type:'add',data:{name:'X'}}})).s;
  o.wrongcode=(await call('/submit',{code:'NOPE-NOPE1',guest:'Ali',proposal:link})).s;
  o.nopublic=(await call('/admin/pending')).s;
  let pend=(await call('/admin/pending',null,true)).items;
  o.pend=[pend.length,pend[0].guest,pend[0].name];
  o.keyname=Object.keys(pend[0]).includes('code');
  await call('/admin/decide',{key:pend[0].key,approved:true,title:'Link A and B',changes:[{f:'x',old:'a',new:'b'}]},true);
  o.after=(await call('/admin/pending',null,true)).items.length;
  o.hist=(await call('/admin/history',null,true)).items.length;
  const c=(await call('/admin/codes',{name:'Mem'},true)).code;
  o.member=(await call('/submit',{code:c,proposal:link})).s;
  pend=(await call('/admin/pending',null,true)).items;o.mpend=[pend.length,pend[0].guest,pend[0].name];
  await call('/admin/decide',{key:pend[0].key,approved:true,title:'Member link'},true);
  o.mhist=(await call('/admin/history',null,true)).items.length;
  let ok=0,last;for(let i=0;i<35;i++){last=await call('/submit',{guest:'Bob',proposal:link});if(last.s===200)ok++}
  o.limit=[ok,last.s,last.error];
  o.mine=(await call('/submit',{code:c,proposal:link})).s;      /* members are not limited by the guest counter */
  return o}"""
with sync_playwright() as pw:
    b=pw.chromium.launch()
    w=fx_world();ctx,p=fx_page(b,w);o=p.evaluate(JS,WORKER);ctx.close()
    ck('worker: a guest with a name is accepted',o['ok']==200,o)
    ck('worker: a guest with no name or a blank name is refused',o['noname']==400 and o['blank']==400,o)
    ck('worker: a bad suggestion from a guest is refused',o['badprop']==400,o)
    ck('worker: a wrong code is still refused (not treated as a guest)',o['wrongcode']==401,o)
    ck('worker: the pending list is for the admin only',o['nopublic']==401,o)
    ck('worker: pending shows the guest flag and name',o['pend']==[1,True,'Ali'] and not o['keyname'],o)
    ck('worker: approving a guest suggestion removes it and leaves no history',o['after']==0 and o['hist']==0,o)
    ck('worker: a member suggestion still works, is not a guest, and is counted',o['member']==200 and o['mpend']==[1,False,'Mem'] and o['mhist']==1,o)
    ck('worker: a device is limited to 30 guest suggestions a day (one was sent earlier, so 29 more)',o['limit'][0]==29 and o['limit'][1]==429 and 'tomorrow' in o['limit'][2],o)
    ck('worker: members are not limited by the guest counter',o['mine']==200,o)
    for size,n in ((PH,'phone'),(LP,'laptop')):
        w=fx_world();ctx,p=fx_page(b,w,size);track_toasts(p);goto(p,'bach')
        ck(n+' guest: Edit button visible',p.locator('[data-menu]').is_visible())
        em=open_edit_menu(p);ck(n+' guest: Edit menu is the same three items',em==['Edit details','Add spouse','Add offspring'],em)
        em_click(p,'Edit details');p.wait_for_selector('#editor[open]')
        ck(n+' guest: no Delete, no photo buttons, Save says Send for approval',p.locator('#del,#photoPick,#photoRm').evaluate_all('e=>e.filter(x=>x.offsetParent!==null).length')==0 and 'Send for approval' in p.inner_text('#editor'))
        p.fill('#fBio','Guest bio');p.click('#editor button[type=submit]');p.wait_for_selector('#guestDlg[open]')
        p.click('#gdCancel');p.wait_for_timeout(300)
        ck(n+' guest: Cancel in the name box sends nothing and keeps the form open',len(w.posts)==0 and p.evaluate("document.getElementById('editor').open"))
        p.click('#editor button[type=submit]');p.wait_for_selector('#guestDlg[open]')
        p.click('#guestDlg button[type=submit]');ck(n+' guest: an empty name is refused, nothing sent','name' in p.inner_text('#gdErr').lower() and len(w.posts)==0)
        p.fill('#gdName','Ali');p.click('#guestDlg button[type=submit]');p.wait_for_timeout(800)
        b0=w.posts[0] if w.posts else {}
        ck(n+' guest: suggestion sent with the name, no code',len(w.posts)==1 and b0.get('guest')=='Ali' and 'code' not in b0 and b0['proposal']['type']=='edit' and b0['proposal']['id']=='bach',w.posts)
        ck(n+' guest: nothing committed, tree unchanged, form closed',len(w.puts)==0 and w.people()['bach']['bio']!='Guest bio' and not p.evaluate("document.getElementById('editor').open"))
        ck(n+' guest: message says sent for approval, as the name','sent for approval as ali' in all_toasts(p).lower(),all_toasts(p))
        goto(p,'bach');open_edit_menu(p);em_click(p,'Edit details');p.wait_for_selector('#editor[open]');p.fill('#fBio','Another');p.click('#editor button[type=submit]');p.wait_for_timeout(800)
        ck(n+' guest: the second time the saved name is used, no question asked',len(w.posts)==2 and w.posts[1]['guest']=='Ali' and not p.evaluate("document.getElementById('guestDlg').open"),len(w.posts))
        open_add(p,'bach','Add spouse');p.click('#pkList [data-pk=ext]');p.wait_for_timeout(800)
        ck(n+' guest: a spouse link is sent at once with the saved name',len(w.posts)==3 and w.posts[2]['guest']=='Ali' and w.posts[2]['proposal']=={'rel':'spouse','a':'bach','b':'ext','type':'link'} and 'code' not in w.posts[2],w.posts[-1])
        p.click('#menuBtn');ck(n+' guest: menu offers Change my name, with the name',p.is_visible('#mGuestName') and 'Ali' in p.inner_text('#mGuestName'))
        p.click('#mGuestName');p.wait_for_selector('#guestDlg[open]');ck(n+' guest: Change my name opens the box with the name filled in',p.input_value('#gdName')=='Ali')
        p.fill('#gdName','Bo');p.click('#guestDlg button[type=submit]');p.wait_for_timeout(300)
        goto(p,'bach');open_edit_menu(p);em_click(p,'Edit details');p.wait_for_selector('#editor[open]');p.fill('#fBio','Third');p.click('#editor button[type=submit]');p.wait_for_timeout(800)
        ck(n+' guest: after changing it, the new name is used',len(w.posts)==4 and w.posts[3]['guest']=='Bo',len(w.posts))
        open_add(p,'mum');[p.click(f'#pkList [data-pk={i}]') for i in ('kida','kidb','kidc')];p.click('#pkAdd');p.wait_for_timeout(1200)
        ck(n+' guest: three children go at once with the saved name, three suggestions',len(w.posts)==7 and all(x['guest']=='Bo' for x in w.posts[4:]) and not p.evaluate("document.getElementById('guestDlg').open"),len(w.posts))
        p.click('#menuBtn');ck(n+' guest: no My changes, no member history',not p.is_visible('#mMine') and not p.is_visible('#mHistory'))
        ck(n+' guest: no console errors',not errs(p),errs(p));ctx.close()
    # a name typed by a guest never breaks the review screen, and guests are marked
    w=fx_world();w.pending=[{'key':'p:1','name':'<b>Ali</b>','guest':True,'at':'2026-12-15T10:00:00Z','proposal':{'type':'link','rel':'spouse','a':'bach','b':'ext'}},
                            {'key':'p:2','name':'Mem','at':'2026-12-15T10:00:00Z','proposal':{'type':'link','rel':'spouse','a':'loner','b':'wifeu'}}]
    ctx,p=fx_page(b,w,PH,admin=True);p.click('#menuBtn');p.click('#mReview');p.wait_for_selector('#reviewDlg[open] .rv')
    t=p.inner_text('#rvList');ck('review: a guest suggestion says "Guest: name", a member one says "From name"','Guest: <b>Ali</b>' in t and 'From Mem' in t,t)
    ck('review: a guest name is shown as text, not as markup',p.locator('#rvList b',has_text='Ali').count()==0 or p.locator('#rvList .rv-h span b').count()==0)
    p.locator('#rvList .rv').first.locator('[data-app]').click();p.wait_for_timeout(1500)
    ck('review: approving a guest suggestion saves one commit and removes it',len(w.puts)==1 and 'p:1' in w.decided and w.people()['bach']['spouses']==['ext'],w.decided)
    ck('review: no console errors',not errs(p),errs(p));ctx.close()
    # the Worker switched off: no guest editing
    ctx,p=newpage(b,World(),PH,patch=lambda t:re.sub(r"const WORKER_URL='[^']*'","const WORKER_URL=''",t));p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
    ck('WORKER_URL empty: no Edit button for visitors',not p.locator('[data-menu]').is_visible());ctx.close()
    b.close()
sys.exit(summary('Guests'))
