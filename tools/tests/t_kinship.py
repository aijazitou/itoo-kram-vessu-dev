"""Kashmiri kinship names in How are we related? Every word the owner gave, in a made-up family. The Kashmiri word comes first, the English in brackets."""
from pt import *
def fam():
    P={}
    def add(i,g,*par):P[i]=dict(id=i,name=i,g=g,born='1950',parents=list(par),spouses=[],bio='')
    def wed(a,b):P[a]['spouses'].append(b);P[b]['spouses'].append(a)
    # my line back: father f, grandfather gf, great-grandfather ggf, further back gggf; mother mo, her parents mgf mgm
    add('gggf','m');add('ggf','m','gggf');add('ggm','f');wed('ggf','ggm')
    add('gf','m','ggf','ggm');add('gm','f','gmf','gmm');add('gmf','m');add('gmm','f');wed('gmf','gmm');wed('gf','gm')
    add('f','m','gf','gm');add('mgf','m','mgff','mgfm');add('mgff','m');add('mgfm','f');wed('mgff','mgfm');add('mgm','f');wed('mgf','mgm')
    add('mo','f','mgf','mgm');wed('f','mo');add('f2','f');wed('f','f2')
    add('me','m','f','mo');add('bro','m','f','mo');add('sis','f','f','mo');add('hbro','m','f','f2');add('hsis','f','f','f2')
    # father's side and mother's side
    add('fb','m','gf','gm');add('fbw','f');wed('fb','fbw');add('fs','f','gf','gm');add('fsh','m');wed('fs','fsh')
    add('mb','m','mgf','mgm');add('mbw','f');wed('mb','mbw');add('ms','f','mgf','mgm');add('msh','m');wed('ms','msh')
    add('fbs','m','fb','fbw');add('fbd','f','fb','fbw');add('fss','m','fsh','fs');add('fsd','f','fsh','fs')
    add('mbs','m','mb','mbw');add('mbd','f','mb','mbw');add('mss','m','msh','ms');add('msd','f','msh','ms')
    add('fbss','m','fbs')                       # a first cousin's son: English only
    add('gfb','m','ggf','ggm');add('gfs','f','ggf','ggm');add('mgfb','m','mgff','mgfm')   # grandfather's brother and sister, both sides
    add('gmb','m','gmf','gmm')                  # grandmother's brother: English only
    # nephews and nieces
    add('brow','f');wed('bro','brow');add('bros','m','bro','brow');add('brod','f','bro','brow')
    add('sish','m');wed('sis','sish');add('siss','m','sis','sish');add('sisd','f','sis','sish')
    # wife and her family
    add('wife','f','wf','wm');add('wf','m');add('wm','f');wed('wf','wm');wed('me','wife')
    add('wb','m','wf','wm');add('ws','f','wf','wm');add('wsh','m');wed('ws','wsh')
    # children, their spouses and grandchildren
    add('son','m','me','wife');add('dau','f','me','wife')
    add('sonw','f','sonwf','sonwm');add('sonwf','m');add('sonwm','f');wed('sonwf','sonwm');wed('son','sonw')
    add('dauh','m','dauhf','dauhm');add('dauhf','m');add('dauhm','f');wed('dauhf','dauhm');wed('dau','dauh')
    add('dauhb','m','dauhf','dauhm');add('dauhbw','f');wed('dauhb','dauhbw');add('dauhs','f','dauhf','dauhm')
    add('gs','m','son','sonw');add('gd','f','son','sonw');add('ggs','m','gs')
    return list(P.values())
CASES=[
 # direct line
 ('me','f','Mol (father)'),('me','mo','Moj (mother)'),('f','me','Nechuv (son)'),('f','sis','Koor (daughter)'),
 ('me','gf','Bidibab (grandfather)'),('me','gm','Naien (grandmother)'),('me','mgf','Bidibab (grandfather)'),('me','mgm','Naien (grandmother)'),
 ('me','ggf','Badih Bidibab (great-grandfather)'),('me','ggm','Badih Naien (great-grandmother)'),('me','gggf','Jad (great-great-grandfather)'),
 ('me','gs','Zur (grandson)'),('me','gd','Zur (granddaughter)'),
 # brothers and sisters
 ('me','bro','Boi (brother)'),('me','sis','Beni (sister)'),('me','hbro','Boi (half-brother)'),('me','hsis','Beni (half-sister)'),
 # father's and mother's side
 ('me','fb','Petir (father’s brother)'),('me','fbw','Pechin (father’s brother’s wife)'),('me','fs','Pof (father’s sister)'),('me','fsh','Pofuv (father’s sister’s husband)'),
 ('me','mb','Maam (mother’s brother)'),('me','mbw','Maamin (mother’s brother’s wife)'),('me','ms','Maas (mother’s sister)'),('me','msh','Maasuv (mother’s sister’s husband)'),
 # cousins
 ('me','fbs','Pitur Boi (first cousin, father’s brother’s son)'),('me','fbd','Pitir Beni (first cousin, father’s brother’s daughter)'),
 ('me','fss','Poftur Boi (first cousin, father’s sister’s son)'),('me','fsd','Poftir Beni (first cousin, father’s sister’s daughter)'),
 ('me','mbs','Maamtur Boi (first cousin, mother’s brother’s son)'),('me','mbd','Maamtir Beni (first cousin, mother’s brother’s daughter)'),
 ('me','mss','Maastur Boi (first cousin, mother’s sister’s son)'),('me','msd','Maastir Beni (first cousin, mother’s sister’s daughter)'),
 # nephews and nieces
 ('me','bros','Baapethir (brother’s son)'),('me','brod','Baavzi (brother’s daughter)'),('me','siss','Benthir (sister’s son)'),('me','sisd','Benz (sister’s daughter)'),
 # grandfather's brother and sister, both sides
 ('me','gfb','Bidibab sund Boi (grandfather’s brother)'),('me','gfs','Bidibab sund Beni (grandfather’s sister)'),('me','mgfb','Bidibab sund Boi (grandfather’s brother)'),
 # marriage
 ('me','wife','Khaandaarin (wife)'),('wife','me','Khaandaar (husband)'),
 ('me','wf','Hehribab (wife’s father)'),('me','wm','Hash (wife’s mother)'),('dau','dauhf','Hehribab (husband’s father)'),('dau','dauhm','Hash (husband’s mother)'),
 ('me','sonw','Nosh (son’s wife)'),('me','dauh','Zaamtur (daughter’s husband)'),
 ('dau','dauhb','Drui (husband’s brother)'),('dau','dauhs','Zaam (husband’s sister)'),('me','wb','Hehar (wife’s brother)'),('me','ws','Saal (wife’s sister)'),
 ('me','brow','Bayikakin (brother’s wife)'),('me','sish','Baimi (sister’s husband)'),
 ('me','wsh','Sajuv (wife’s sister’s husband)'),('dau','dauhbw','Dirikaakin (husband’s brother’s wife)'),
 ('me','sonwf','Soni (parent of son’s wife)'),('me','dauhf','Soni (parent of daughter’s husband)'),
 # no Kashmiri word: the English only, as before
 ('me','ggs','great-grandson'),('me','gmb','great-uncle'),('me','fbss','first cousin (one generation apart)'),
]
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for size,n in ((PH,'phone'),(LP,'laptop')):
        w=World();w.data['people']=fam();ctx,p=newpage(b,w,size);p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
        say=lambda x,y:p.evaluate('([x,y])=>relation(x,y).text',[x,y])
        for x,y,t in CASES:
            want='%s is %s’s %s.'%(y,x,t)
            ck(n+' %s>%s %s'%(x,y,t),say(x,y)==want,say(x,y))
        # the Soni and in-law answers keep a sensible chain of steps
        ck(n+' Soni chain starts and ends right',p.evaluate("(()=>{const r=relation('me','sonwf').path;return r[0]==='me'&&r[r.length-1]==='sonwf'})()"))
        ck(n+' Sajuv chain goes through the sister',p.evaluate("relation('me','wsh').path.join()")=='me,wife,wf,ws,wsh','%s'%p.evaluate("relation('me','wsh').path.join()"))
        # on screen: the answer and the step words
        p.evaluate("openRelation('me','fb')");p.wait_for_selector('#relDlg[open]')
        ck(n+' answer shown on screen',p.inner_text('#relOut .rel-ans')=='fb is me’s Petir (father’s brother).',p.inner_text('#relOut .rel-ans'))
        steps=p.evaluate("[...document.querySelectorAll('#relOut .rel-path li span')].map(e=>e.textContent)")
        ck(n+' step words in Kashmiri with English',steps==['Start','Mol (Father)','Mol (Father)','Nechuv (Son)'] or steps==['Start','Mol (Father)','Nechuv (Son)'] or 'Mol (Father)' in steps,steps)
        p.evaluate("openRelation('me','wife')");steps=p.evaluate("[...document.querySelectorAll('#relOut .rel-path li span')].map(e=>e.textContent)")
        ck(n+' spouse step word',steps==['Start','Khaandaarin (Wife)'],steps)
        ck(n+' no sideways scroll',p.evaluate("(e=>e.scrollWidth<=e.clientWidth)(document.querySelector('#relDlg .dbody'))"))
        ck(n+' no errors',not errs(p),errs(p));ctx.close()
    b.close()
sys.exit(summary('t_kinship'))
