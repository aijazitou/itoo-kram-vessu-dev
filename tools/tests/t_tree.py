"""The family tree box scrolls to the person who was opened, also among many brothers and sisters."""
from pt import *
def many():
    w=fx_world();w.data['people']+=[dict(id='kidf'+c,name='Kidf%s Itoo'%c,g='m',born=1960,died=None,deceased=False,bio='',photo=None,place='',diedPlace='',job='',parents=['dad'],spouses=[]) for c in 'xyz']
    return w
OFF="(()=>{const f=document.getElementById('ftwrap').getBoundingClientRect(),m=document.querySelector('#ftwrap .me').getBoundingClientRect();return {c:Math.round(m.left+m.width/2-(f.left+f.width/2)),l:Math.round(m.left-f.left),r:Math.round(f.right-m.right),who:document.querySelector('#ftwrap .me .n').textContent}})()"
with sync_playwright() as pw:
    b=pw.chromium.launch()
    w=many();ctx,p=fx_page(b,w,PH);goto(p,'kida')
    ck('many siblings: the box scrolls sideways',p.evaluate("(f=>f.scrollWidth>f.clientWidth+50)(document.getElementById('ftwrap'))"))
    for who,mid in (('kidc',True),('kidd',True),('kidfx',True),('kidfz',False),('kidb',False)):
        if who!='kidb':   # open by tapping the tile, as a visitor does
            goto(p,'kida' if who!='kidb' else 'kidc');p.locator('#ftwrap [data-id=%s]'%who).click();p.wait_for_timeout(300)
        else:goto(p,who)
        o=p.evaluate(OFF);nm=w.people()[who]['name']
        ck('phone %s: the tree shows the person opened (not the eldest)'%who,o['who']==nm and o['l']>=-1 and o['r']>=-1,o)
        if mid:ck('phone %s: and he is in the middle of the box'%who,abs(o['c'])<=3,o)
    goto(p,'kidfz');o=p.evaluate(OFF);ck('phone: youngest at the right end is fully in view',o['who']=='Kidfz Itoo' and o['r']>=-1 and o['l']>=0,o)
    p.reload();p.wait_for_selector('.ft-node.me');o=p.evaluate(OFF);ck('phone: opening by link also scrolls to the person',o['who']=='Kidfz Itoo' and o['r']>=-1,o)
    ck('phone: no errors',not errs(p),errs(p));ctx.close()
    ctx,p=fx_page(b,many(),LP);goto(p,'kidfx');o=p.evaluate(OFF)
    ck('laptop: the person opened is shown in the box',o['who']=='Kidfx Itoo' and o['l']>=-1 and o['r']>=-1,o)
    ck('laptop: no errors',not errs(p),errs(p));ctx.close();b.close()
# ---------- the grey line under each name in the list ----------
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for size,n in ((PH,'phone'),(LP,'laptop')):
        w=fx_world();ctx,p=fx_page(b,w,size)
        if n=='phone':p.click('#listBtn');p.wait_for_selector('#list .row')
        row=lambda i:p.evaluate("id=>{const e=document.querySelector('#list [data-id=\"'+id+'\"] .rel');return e?e.textContent:null}",i)
        ck(n+' list: both parents known',row('kidm')=='Parents: Dad Itoo and Mum Begum',row('kidm'))
        ck(n+' list: father and mother of the root couple\u2019s son',row('dad')=='Parents: Mugi Itoo and Gulla Begum',row('dad'))
        ck(n+' list: one parent known',row('kida')=='Parent: Dad Itoo',row('kida'))
        ck(n+' list: only a husband known',row('mum')=='Husband: Dad Itoo',row('mum'))
        ck(n+' list: only a wife known',row('p109')=='Wife: Gulla Begum',row('p109'))
        p.evaluate("BY['p109'].spouses.push('ext');renderList(null)")
        ck(n+' list: two wives are both named',row('p109')=='Wife: Gulla Begum, Ext Begum',row('p109'))
        ck(n+' list: nobody known, no line',row('ext') is None,row('ext'))
        ck(n+' list: parents win over spouse',row('uncle')=='Parents: Mugi Itoo and Gulla Begum',row('uncle'))
        ck(n+' list: no years shown to a visitor',not re.search(r'\b(1[0-9]{3}|20[0-2][0-9])\b',p.inner_text('#list')))
        p.fill('#q','Kidm');p.wait_for_timeout(300)
        ck(n+' list: line stays under the name while searching','Parents: Dad Itoo and Mum Begum' in p.inner_text('#list'))
        ck(n+' list: no sideways scroll',p.evaluate("document.documentElement.scrollWidth<=innerWidth"));ck(n+' list: no errors',not errs(p),errs(p));ctx.close()
    ctx,p=fx_page(b,fx_world(),PH,admin=True);p.click('#listBtn');p.wait_for_selector('#list .row')
    r=p.evaluate("(e=>[e.querySelector('.rel').textContent,e.querySelector('.rel').nextElementSibling.textContent])(document.querySelector('#list [data-id=kidm]'))")
    ck('admin list: parents line, then the years in grey below',r[0].startswith('Parents:') and 'Born 1960' in r[1],r)
    ctx.close();b.close()
# ---------- no years in the family tree, not even for the admin ----------
with sync_playwright() as pw:
    b=pw.chromium.launch()
    ctx,p=fx_page(b,fx_world(),PH,admin=True);goto(p,'dad')
    ck('admin: years are not in the family tree tiles',not re.search(r'\b(1[0-9]{3}|20[0-2][0-9])\b',p.inner_text('#ftwrap')) and p.locator('#ftwrap .yr').count()==0,p.inner_text('#ftwrap'))
    ck('admin: years are still on the person page',re.search(r'Born 1930',p.inner_text('.hero')) is not None)
    ck('phone: the photo is small, so the tree starts higher',p.evaluate("document.querySelector('.hero .av').getBoundingClientRect().width")<=100)
    ck('phone: the family tree starts within 280px of the top',p.evaluate("document.querySelector('#ftwrap').getBoundingClientRect().top")<=280,p.evaluate("document.querySelector('#ftwrap').getBoundingClientRect().top"))
    ctx.close();b.close()
sys.exit(summary('Tree'))
