"""How are we related: names of relations, marriage cases, search and the shared link."""
from pt import *
def fam():
    P={}
    def add(i,g,*par):P[i]=dict(id=i,name='N '+i,g=g,born='1950',parents=list(par),spouses=[],bio='')
    def wed(a,b):P[a]['spouses'].append(b);P[b]['spouses'].append(a)
    add('p109','m');add('a','m','p109');add('b','f','p109');add('a1','m','a');add('b1','f','b');add('a2','m','a1');add('a3','f','a2')
    add('w','f');wed('a1','w');add('wb','m');add('h','m');wed('b1','h')
    P['w']['parents']=['wb']
    return list(P.values())
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for size,n in ((PH,'phone'),(LP,'laptop')):
        w=World();w.data['people']=fam();ctx,p=newpage(b,w,size);p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
        say=lambda x,y:p.evaluate('([x,y])=>relation(x,y).text',[x,y])
        for x,y,t in (('p109','a','Nechuv (son)'),('a2','p109','Badih Bidibab (great-grandfather)'),('a','b','Beni (sister)'),('a','b1','Benz (sister’s daughter)'),('b1','a','Maam (mother’s brother)'),
                      ('a2','b','Bidibab sund Beni (grandfather’s sister)'),('a1','b1','Poftir Beni (first cousin, father’s sister’s daughter)'),('a2','b1','first cousin (one generation apart)'),('a3','b1','first cousin (two generations apart)'),('a1','w','Khaandaarin (wife)')):
            ck(n+' %s>%s is %s'%(x,y,t),say(x,y)=='N %s is N %s’s %s.'%(y,x,t),say(x,y))
        ck(n+' through my wife',say('a1','wb')=='N wb is N a1’s Hehribab (wife’s father).',say('a1','wb'))
        ck(n+' spouse of my relative',say('a1','h')=='N h is the husband of N a1’s first cousin, N b1.',say('a1','h'))
        ck(n+' two marriages',('connected through marriage' in say('wb','h')),say('wb','h'))
        p.click('#menuBtn');p.click('#mRel');ck(n+' current person filled in',p.input_value('#rel0')=='N p109')
        p.fill('#rel1','a3');p.click('#relList1 [data-pick]')
        ck(n+' answer shown','great-great-granddaughter' in p.inner_text('#relOut'),p.inner_text('#relOut'))
        ck(n+' no sideways scroll',p.evaluate("(e=>e.scrollWidth<=e.clientWidth)(document.querySelector('#relDlg .dbody'))"))
        p.click('#relOut [data-go="a3"]');p.wait_for_timeout(300);ck(n+' name opens person',p.inner_text('.hero h2')=='N a3')
        q=ctx.new_page();q.goto(BASE+'tree.html#/rel/a1/b1');q.wait_for_selector('#relDlg[open]')
        ck(n+' shared link shows result','first cousin' in q.inner_text('#relOut'))
        ck(n+' no errors',not errs(p),errs(p));ctx.close()
    b.close()
sys.exit(summary('t_related'))
