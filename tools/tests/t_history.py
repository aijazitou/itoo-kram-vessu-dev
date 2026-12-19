import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pt import *
"""Approved suggestions history and Reset code. Part 1 runs the real worker.js with test storage."""
WORKER=open(os.path.join(SITE,'worker','worker.js'),encoding='utf-8').read()
JS="""async src=>{
  const W=(await import(URL.createObjectURL(new Blob([src],{type:'text/javascript'})))).default, m=new Map();
  const KV={get:async k=>m.has(k)?m.get(k).v:null,getWithMetadata:async k=>({value:m.has(k)?m.get(k).v:null,metadata:m.has(k)?m.get(k).md:null}),
    put:async(k,v,o={})=>{m.set(k,{v,md:o.metadata})},delete:async k=>{m.delete(k)},
    list:async({prefix})=>({list_complete:true,keys:[...m.keys()].filter(k=>k.startsWith(prefix)).sort().map(name=>({name,metadata:m.get(name).md}))})};
  const env={KV,ADMIN_KEY:'k',SITE_ORIGIN:'x'};
  const call=async(path,body,admin)=>{const r=await W.fetch(new Request('https://w'+path,{method:body?'POST':'GET',headers:admin?{'X-Admin-Key':'k'}:{},body:body&&JSON.stringify(body)}),env);return {s:r.status,...await r.json()}};
  const link={type:'link',rel:'spouse',a:'a',b:'b'}, o={};
  m.set('c:OLDCODE234',{v:'1',md:{name:'Old',at:''}});          /* a code made by the previous Worker */
  const send=async code=>{await call('/submit',{code,proposal:link});return (await call('/admin/pending',null,true)).items.at(-1).key};
  let key=await send('OLDCODE234');
  await call('/admin/decide',{key,approved:true,title:'First',changes:[{f:'Bio',old:'a',new:'b'}]},true);
  await call('/admin/decide',{key,approved:true,title:'First'},true);
  key=await send('OLDCODE234');await call('/admin/decide',{key},true);        /* reject */
  key=await send('OLDCODE234');
  const n=(await call('/admin/codes/reset',{code:'OLDCO-DE234'},true)).code;
  await call('/admin/decide',{key,approved:true,title:'Second'},true);        /* sent before the reset */
  o.old=(await call('/history',{code:'OLDCODE234'})).s;
  o.mine=(await call('/history',{code:n})).items.map(x=>x.title).sort();
  const other=(await call('/admin/codes',{name:'Other'},true)).code;
  o.other=(await call('/history',{code:other})).items.length;
  o.all=(await call('/admin/history',null,true)).items.length;
  o.mids=(await call('/admin/codes',null,true)).codes.map(c=>c.mid);
  const id=(await call('/history',{code:n})).items.find(x=>x.title==='First').id;
  o.det=(await call('/history/detail',{code:n,id})).changes;
  o.peek=(await call('/history/detail',{code:other,id})).changes.length;
  o.noadmin=(await call('/admin/history')).s;
  return o}"""
with sync_playwright() as pw:
    b=pw.chromium.launch()
    w=fx_world();ctx,p=fx_page(b,w);o=p.evaluate(JS,WORKER)
    ck('old code refused after reset',o['old']==401,o)
    ck('history follows the reset code; rejected and repeated not counted',o['mine']==['First','Second'],o)
    ck('another member sees nothing',o['other']==0 and o['all']==2,o)
    ck('old and new kept',o['det'][0]['old']=='a' and o['det'][0]['new']=='b',o)
    ck('a member cannot read another member\u2019s details',o['peek']==0,o)
    ck('admin history needs the key',o['noadmin']==401,o);ctx.close()
    for label,size in [('phone',PH),('laptop',LP)]:
        w=fx_world();w.codes=[{'code':'AAAAA-BBBBB','name':'Test','mid':'m1','at':''}]
        w.hist=[{'mid':'m1','name':'Test','title':'Edit Dad Itoo %d'%i,'at':'2026-12-12T10:00:00Z'} for i in range(30)]+[{'mid':'gone','name':'Left','title':'Add X','at':'2026-12-11T10:00:00Z'}]
        ctx,p=fx_page(b,w,size,member=True);p.click('#menuBtn');p.wait_for_timeout(500)
        ck(label+' member count in menu',p.inner_text('#mMine')=='My changes (30)')
        ck(label+' member has no admin history',not p.is_visible('#mHistory'))
        p.click('#mMine');p.wait_for_timeout(500)
        ck(label+' member sees only own',p.locator('#hsList .cd').count()==30 and 'Add X' not in p.inner_text('#hsList'))
        p.locator('.hs-item').first.click();p.wait_for_timeout(400);d=p.locator('.hs-d').first.inner_text()
        ck(label+' member sees old and new','Old words' in d and 'New words' in d,d)
        ck(label+' long list scrolls',p.evaluate("(()=>{const l=document.querySelector('#hsList');l.scrollTop=1e6;return l.scrollTop>0})()"))
        ck(label+' no errors',not errs(p),p.errs);ctx.close()
        ctx,p=fx_page(b,w,size,admin=True);p.click('#menuBtn');open_group(p,'gManage');p.click('#mHistory');p.wait_for_timeout(500)
        t=p.inner_text('#hsList');ck(label+' admin totals',('Test: 30' in t) and ('Left (code removed): 1' in t),t)
        p.click('[data-hs="1"]');ck(label+' one member list','Add X' in p.inner_text('#hsList'))
        p.locator('.hs-item').first.click();p.wait_for_timeout(400);ck(label+' admin sees old and new','New words' in p.inner_text('#hsList'))
        p.click('[data-back]');ck(label+' back',p.locator('[data-hs]').count()==2)
        p.click('#histDlg [data-close]');p.click('#menuBtn');open_group(p,'gManage');p.click('#mCodes');p.wait_for_timeout(500);p.click('[data-reset]');p.wait_for_timeout(500)
        ck(label+' reset sends the code',w.bodies==[{'code':'AAAAA-BBBBB'}],w.bodies)
        ck(label+' codes fit',p.evaluate("(()=>{const l=document.querySelector('#cdList');return l.scrollWidth<=l.clientWidth})()"))
        ck(label+' no errors',not errs(p),p.errs);ctx.close()
    w=fx_world();w.pending=[{'key':'p:1','name':'Test','at':'','proposal':{'type':'link','rel':'spouse','a':'loner','b':'ext'}}]
    ctx,p=fx_page(b,w,admin=True);p.click('#menuBtn');p.click('#mReview');p.wait_for_selector('[data-app]');p.click('[data-app]');p.wait_for_timeout(1500)
    ck('approve sends the title',w.bodies and w.bodies[0].get('approved') and 'Loner' in w.bodies[0].get('title',''),w.bodies);ctx.close()
    w=fx_world();me=w.people()['loner']
    d={k:me[k] for k in ['name','g','born','died','deceased','bio','place','diedPlace','job','parents','spouses']};d.update(bio='Secret text',place='Srinagar',born=1935)
    w.pending=[{'key':'p:2','name':'Test','at':'','proposal':{'type':'edit','id':'loner','data':d,'ctx':{}}}]
    ctx,p=fx_page(b,w,admin=True);p.click('#menuBtn');p.click('#mReview');p.wait_for_selector('[data-app]');p.click('[data-app]');p.wait_for_timeout(1500)
    t=w.bodies[0].get('title') if w.bodies else ''
    ck('edit title names the fields, not the values',t=='Edit Loner Itoo: Year of birth, Bio',t);ctx.close()
    ck('approval sends old and new, never a year',t and w.bodies[0]['changes'][0]['f']=='Year of birth' and w.bodies[0]['changes'][1]['new']=='Secret text' and '1935' not in json.dumps(w.bodies[0]['changes']),w.bodies)
    b.close()
sys.exit(summary('History'))
