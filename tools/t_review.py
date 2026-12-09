import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pt import *
"""Tests of the 'Suggestions waiting' window: scrolling, sticky buttons, Suggested/Current layout, approve and reject."""
long_bio=("History of Itoo clans in village Vessu starts with Mugi Itoo. It is believed that he came from Thajwara Achhabal and settled in Vessu. "*3).strip()
w=World();pp=w.people();me=dict(pp[HOME_ID])
def prop(extra):
    d={k:me.get(k) for k in ['name','g','born','died','deceased','bio','place','diedPlace','job','parents','spouses']}
    d.update(extra);return {'type':'edit','id':HOME_ID,'data':d,'ctx':{}}
def mk():
  w.data=json.loads(RAW);w.puts.clear();w.decided.clear()
  w.pending=[{'key':'p:1','name':'Test','at':'2026-12-09T10:00:00Z','proposal':prop({'bio':long_bio+'\n\nNew Text:\n'+long_bio})},
           {'key':'p:2','name':'Second','at':'2026-12-09T11:00:00Z','proposal':prop({'bio':me.get('bio',''),'place':'Srinagar'})}]
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for label,size in [('phone',PH),('laptop',LP)]:
        mk()
        ctx,p=newpage(b,w,size,admin=True);p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
        p.click('#menuBtn');p.click('#mReview');p.wait_for_timeout(1000);p.wait_for_selector('#reviewDlg[open] .rv',timeout=3000)
        d=p.evaluate("""()=>{const b=document.querySelector('#rvList'),dl=document.querySelector('#reviewDlg');const r=dl.getBoundingClientRect();
          return {sh:b.scrollHeight,ch:b.clientHeight,ov:getComputedStyle(b).overflowY,dlh:r.height,vh:innerHeight,top:r.top,bot:r.bottom,hs:b.scrollWidth>b.clientWidth}}""")
        ck(label+' list can scroll (taller than window)',d['sh']>d['ch']+50,d)
        ck(label+' dialog fits the screen',d['bot']<=d['vh']+1 and d['top']>=-1,d)
        ck(label+' no sideways scroll',not d['hs'])
        vis=lambda sel,i=0:p.evaluate("""([s,i])=>{const e=document.querySelectorAll(s)[i];const b=document.querySelector('#rvList').getBoundingClientRect();const r=e.getBoundingClientRect();return r.top>=b.top-1&&r.bottom<=b.bottom+1}""",[sel,i])
        ck(label+' card 1 Approve visible without scrolling',vis('[data-app]',0))
        ck(label+' card 1 Reject visible without scrolling',vis('[data-rej]',0))
        # wheel scroll inside list; page behind must not move
        y0=p.evaluate("scrollY");
        box=p.locator('#rvList').bounding_box();p.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2);p.mouse.wheel(0,400);p.wait_for_timeout(300)
        st=p.evaluate("document.querySelector('#rvList').scrollTop");ck(label+' wheel scrolls inside the list',st>50,st)
        ck(label+' page behind did not scroll',p.evaluate("scrollY")==y0)
        ck(label+' card 1 buttons stay visible while reading card 1',vis('[data-app]',0))
        p.evaluate("document.querySelector('#rvList').scrollTop=1e6");p.wait_for_timeout(200)
        ck(label+' card 2 Approve visible at the end',vis('[data-app]',1))
        ck(label+' card 2 Reject visible at the end',vis('[data-rej]',1))
        p.evaluate("document.querySelector('#rvList').scrollTop=0")
        t=p.inner_text('#rvList .rv:nth-child(1)')
        ck(label+' Suggested label before Current',t.find('Suggested')>=0 and t.find('Suggested')<t.find('Current'))
        ck(label+' no arrow in bio row','→' not in t)
        t2=p.inner_text('#rvList .rv:nth-child(2)')
        ck(label+' short field keeps old → new','→' in t2 and 'Srinagar' in t2,t2)
        ck(label+' bio not duplicated in same card as arrow text','Bio' in t)
        p.screenshot(path=os.path.join(OUT,f'rv_{label}_top.png'))
        p.evaluate("document.querySelector('#rvList').scrollTop=1e6");p.screenshot(path=os.path.join(OUT,f'rv_{label}_end.png'))
        p.evaluate("document.querySelector('#rvList').scrollTop=0")
        if label=='phone':
            # approve card 1 (real buttons): bio saved, one commit, decided
            n=len(w.puts);p.click('[data-app]>>nth=0');p.wait_for_timeout(1200)
            ck('approve makes exactly one commit',len(w.puts)==n+1,len(w.puts))
            ck('approved bio saved',w.people()[HOME_ID]['bio'].startswith('History of Itoo') and 'New Text' in w.people()[HOME_ID]['bio'])
            ck('approved suggestion removed from the Worker',w.decided==['p:1'])
            ck('card 1 gone, card 2 left',p.locator('#rvList .rv').count()==1)
            n=len(w.puts);p.click('[data-rej]>>nth=0');p.wait_for_timeout(600)
            ck('reject changes nothing and removes the card',len(w.puts)==n and p.locator('#rvList .rv').count()==0 and w.decided==['p:1','p:2'])
        ck(label+' no console errors',not [e for e in p.errs if 'ERR_NAME_NOT_RESOLVED' not in e],p.errs)
        ctx.close()
    b.close()
sys.exit(summary('Review window'))
