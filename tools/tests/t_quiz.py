"""Family quiz. Part 1 builds many rounds from the real data/tree.json and checks every question against the raw data with its own
logic (not the page's): one right answer, no similar or duplicate names, no years, the numbers right, the Kashmiri words right,
variety and no repeats. Part 2 plays the quiz on a phone and a laptop: menu, start, answers, score, share, streak, keys, closing."""
from pt import *
import json,re,collections
MUL="(s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296})"
QK=MEMBER_KEY+'-quiz'

# ---------------- the raw data, read here in Python ----------------
D=json.loads(RAW);PE={p['id']:p for p in D['people']}
def parents(i):return [x for x in PE[i]['parents'] if x in PE][:2]
def spouses(i):return [x for x in PE[i]['spouses'] if x in PE]
def kids(i):return [x for x,p in PE.items() if i in parents(x)]
def sib(i):
    ps=set(parents(i));return {x for x in PE if x!=i and ps&set(parents(x))}
def prt(i,g):return next((x for x in parents(i) if PE[x]['g']==g),None)
def gens():
    g={}
    def get(i,seen):
        if i in g:return g[i]
        if i in seen:return 0
        seen.add(i);ps=parents(i)
        if ps:v=max(get(x,seen) for x in ps)+1
        else:
            sp=next((s for s in spouses(i) if parents(s)),None);v=get(sp,seen) if sp else 0
        g[i]=v;return v
    for i in PE:get(i,set())
    return g
GEN=gens()
ALIAS={'mohammad':'mohd','mohammed':'mohd','muhammad':'mohd','muhammed':'mohd','md':'mohd','gh':'ghulam','ab':'abdul','abd':'abdul','ah':'ahmad'}
def toks(s):return [ALIAS.get(t,t) for t in re.sub(r'[._,]',' ',s.lower()).split()]
def lev(a,b):
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        cur=[i]
        for j,y in enumerate(b,1):cur.append(min(prev[j]+1,cur[j-1]+1,prev[j-1]+(x!=y)))
        prev=cur
    return prev[-1]
def similar(a,b):
    ta,tb=toks(a),toks(b)
    if not ta or not tb:return True
    fa,fb=ta[0],tb[0]
    if fa==fb or lev(fa,fb)<=(2 if max(len(fa),len(fb))>5 else 1):return True
    if min(len(fa),len(fb))>=3 and (fa.startswith(fb) or fb.startswith(fa)):return True
    return lev(' '.join(ta),' '.join(tb))<=2
NAMECOUNT=collections.Counter(' '.join(toks(p['name'])) for p in PE.values())
def uniq(i):return NAMECOUNT[' '.join(toks(PE[i]['name']))]==1 and not re.search(r'not.?known|unnamed|confirm|\(',PE[i]['name'],re.I)
# the Kashmiri words as the owner gave them (RULES_PEOPLE.md), typed again here on purpose
MEAN={'Mol':'father','Moj':'mother','Nechuv':'son','Koor':'daughter','Bidibab':'grandfather','Naien':'grandmother','Badih Bidibab':'great-grandfather','Badih Naien':'great-grandmother',
 'Zur':'grandson or granddaughter','Jad':'any ancestor further back than a great-grandparent','Boi':'brother','Beni':'sister','Petir':'father’s brother','Pechin':'father’s brother’s wife',
 'Pof':'father’s sister','Pofuv':'father’s sister’s husband','Maam':'mother’s brother','Maamin':'mother’s brother’s wife','Maas':'mother’s sister','Maasuv':'mother’s sister’s husband',
 'Baapethir':'brother’s son','Baavzi':'brother’s daughter','Benthir':'sister’s son','Benz':'sister’s daughter','Bidibab sund Boi':'grandfather’s brother','Bidibab sund Beni':'grandfather’s sister',
 'Pitur Boi':'first cousin, father’s brother’s son','Pitir Beni':'first cousin, father’s brother’s daughter','Poftur Boi':'first cousin, father’s sister’s son','Poftir Beni':'first cousin, father’s sister’s daughter',
 'Maamtur Boi':'first cousin, mother’s brother’s son','Maamtir Beni':'first cousin, mother’s brother’s daughter','Maastur Boi':'first cousin, mother’s sister’s son','Maastir Beni':'first cousin, mother’s sister’s daughter',
 'Khaandaar':'husband','Khaandaarin':'wife','Hehribab':'father-in-law','Hash':'mother-in-law','Zaamtur':'daughter’s husband','Nosh':'son’s wife','Drui':'husband’s brother','Zaam':'husband’s sister',
 'Hehar':'wife’s brother','Saal':'wife’s sister','Bayikakin':'brother’s wife','Baimi':'sister’s husband','Sajuv':'wife’s sister’s husband','Dirikaakin':'husband’s brother’s wife','Soni':'parent of a son’s wife or a daughter’s husband'}
cap=lambda s:s[:1].upper()+s[1:]

def kc_ids(a,k):   # the people a is "k" to, worked out from the raw links only (None if this check does not know k)
    fa,mo=prt(a,'m'),prt(a,'f')
    if k=='Petir':return {x for x in sib(fa) if PE[x]['g']=='m'} if fa else set()
    if k=='Pof':return {x for x in sib(fa) if PE[x]['g']=='f'} if fa else set()
    if k=='Maam':return {x for x in sib(mo) if PE[x]['g']=='m'} if mo else set()
    if k=='Maas':return {x for x in sib(mo) if PE[x]['g']=='f'} if mo else set()
    if k=='Boi':return {x for x in sib(a) if PE[x]['g']=='m'}
    if k=='Beni':return {x for x in sib(a) if PE[x]['g']=='f'}
    if k=='Mol':return {fa} if fa else set()
    if k=='Moj':return {mo} if mo else set()
    if k=='Nechuv':return {x for x in kids(a) if PE[x]['g']=='m'}
    if k=='Koor':return {x for x in kids(a) if PE[x]['g']=='f'}
    if k in('Bidibab','Naien'):return {x for p in parents(a) for x in parents(p) if PE[x]['g']==('m' if k=='Bidibab' else 'f')}
    cous={'Pitur Boi':(fa,'m','m'),'Pitir Beni':(fa,'m','f'),'Poftur Boi':(fa,'f','m'),'Poftir Beni':(fa,'f','f'),'Maamtur Boi':(mo,'m','m'),'Maamtir Beni':(mo,'m','f'),'Maastur Boi':(mo,'f','m'),'Maastir Beni':(mo,'f','f')}
    if k in cous:
        who,sg,cg=cous[k]
        return {c for s in sib(who) if PE[s]['g']==sg for c in kids(s) if PE[c]['g']==cg} if who else set()
    nep={'Baapethir':('m','m'),'Baavzi':('m','f'),'Benthir':('f','m'),'Benz':('f','f')}
    if k in nep:
        sg,cg=nep[k];return {c for s in sib(a) if PE[s]['g']==sg for c in kids(s) if PE[c]['g']==cg}
    return None

def check(q):
    """returns a list of what is wrong with one question, using only the raw data"""
    e=[];t=q['type'];o=q['options'];ids=q['ids'];ans=q['ans'];who=q['who'];a=who[0] if who else None
    if len(o)!=4 or len(set(o))!=4:e.append('not four different answers')
    if not(0<=ans<4):return e+['bad answer index']
    txt=' '.join([q['text'],q['ctx'],q['why']]+o)
    if re.search(r'\b(1[89]\d\d|20\d\d)\b',txt) or re.search(r'\b(born|died|age|aged|years?)\b',txt,re.I):e.append('a year or age is shown')
    if ids[0] is not None:   # answers are people
        for i in ids:
            if not uniq(i):e.append('a name used twice in the tree or not known: '+PE[i]['name'])
        for x in range(4):
            for y in range(x+1,4):
                if similar(PE[ids[x]]['name'],PE[ids[y]]['name']):e.append('similar names: %s / %s'%(PE[ids[x]]['name'],PE[ids[y]]['name']))
        if len({PE[i]['g'] for i in ids})!=1:e.append('answers of both sexes')
        if o[ans]!=PE[ids[ans]]['name']:e.append('answer text is not the person')
    c=ids[ans];others=[x for i,x in enumerate(ids) if i!=ans]
    if t in('father','mother'):
        g='m' if t=='father' else 'f'
        if c!=prt(a,g):e.append(t+': wrong person')
        if q['ctx']:e.append(t+': the parents are shown and give the answer away')
    elif t in('brother','sister','son','daughter','petir','pof','maam','maas'):
        k={'brother':'Boi','sister':'Beni','son':'Nechuv','daughter':'Koor','petir':'Petir','pof':'Pof','maam':'Maam','maas':'Maas'}[t]
        S=kc_ids(a,k)
        if c not in S:e.append(t+': the right answer is not one')
        if any(x in S for x in others):e.append(t+': a wrong answer is also right')
        if t in('son','daughter') and any(set(parents(x))&set(spouses(a)) for x in others):e.append('a stepchild offered as a wrong answer')
    elif t in('grandfather','grandmother'):
        S=kc_ids(a,'Bidibab' if t=='grandfather' else 'Naien')
        if c not in S or any(x in S for x in others):e.append(t+': wrong')
    elif t in('cousin','nephew'):
        ks=re.search(r'’s ([A-Za-z ]+) \(',q['text']).group(1);S=kc_ids(a,ks)
        if S is None or c not in S or any(x in S for x in others):e.append('%s %s: wrong'%(t,ks))
    elif t=='grandchild':
        g='m' if '(grandson)' in q['text'] else 'f'
        S={x for k in kids(a) for x in kids(k) if PE[x]['g']==g}
        if c not in S or any(x in S for x in others):e.append('grandchild: wrong')
    elif t=='spouse':
        if c not in spouses(a) or any(x in spouses(a) for x in others):e.append('spouse: wrong')
        if q['ctx'].startswith(('Husband','Wife')):e.append('spouse: the spouse is shown')
    elif t in('gfpat','gfmat'):
        p=prt(a,'m' if t=='gfpat' else 'f');gf=prt(p,'m') if p else None
        if c!=gf:e.append(t+': wrong person')
        if any(x in kc_ids(a,'Bidibab') for x in others):e.append(t+': another grandfather offered')
    elif t=='odd':
        w='m' if ' son of ' in q['text'] else 'f'
        if c in kids(a) or set(parents(c))&set(spouses(a)):e.append('odd: the odd one is a child or stepchild')
        if any(x not in kids(a) or PE[x]['g']!=w for x in others):e.append('odd: one of the three is not a child of the right sex')
    elif t=='most':
        n=len(kids(c))
        if any(len(kids(x))>=n for x in others):e.append('most: not the most')
    elif t=='root':
        if c!='p109':e.append('root: not Mugi Itoo')
    elif t=='kids':
        m=re.match(r'How many (\w+) does',q['text']);v=m.group(1)
        n={'children':len(kids(a)),'sons':len([x for x in kids(a) if PE[x]['g']=='m']),'daughters':len([x for x in kids(a) if PE[x]['g']=='f']),
           'brothers':len(kc_ids(a,'Boi')),'sisters':len(kc_ids(a,'Beni')),'wives':len(spouses(a))}[v]
        if o[ans]!=str(n):e.append('kids %s: said %s, data %s'%(v,o[ans],n))
    elif t in('mid','first'):
        w=re.search(r'“(\w+)”',q['text']).group(1).lower()
        if t=='mid':n=sum(1 for p in PE.values() if w in [x.lower() for x in re.sub(r'[._,]',' ',p['name']).split()][1:-1])
        else:n=sum(1 for p in PE.values() if re.sub(r'[._,]',' ',p['name']).split()[:1] and re.sub(r'[._,]',' ',p['name']).split()[0].lower()==w)
        if o[ans]!=str(n):e.append('%s %s: said %s, data %s'%(t,w,o[ans],n))
    elif t=='tree':
        n=len(PE) if 'people' in q['text'] else len([p for p in PE.values() if p['g']==('f' if 'women' in q['text'] else 'm')])
        if o[ans]!=str(n):e.append('tree: said %s, data %s'%(o[ans],n))
    elif t=='gen':
        a2=[i for i in PE if PE[i]['name']==re.match(r'In which generation is (.+)\?',q['text']).group(1)]
        if len(a2)!=1 or o[ans]!=str(GEN[a2[0]]+1):e.append('gen: wrong number')
    elif t=='wm':
        ks=re.search(r'“(.+)”',q['text']).group(1)
        if o[ans]!=cap(MEAN[ks]):e.append('wm: wrong meaning for '+ks)
        for x in o:
            if x!=o[ans] and (x.lower() in MEAN[ks] or MEAN[ks] in x.lower()):e.append('wm: two meanings inside each other: '+x)
    elif t=='wf':
        mn=re.match(r'What is the Kashmiri word for (.+)\?',q['text']).group(1)
        if MEAN.get(o[ans])!=mn:e.append('wf: %s does not mean %s'%(o[ans],mn))
        for x in o:
            if x!=o[ans] and (MEAN[x] in mn or mn in MEAN[x]):e.append('wf: %s also means part of %s'%(x,mn))
        for x in range(4):
            for y in range(x+1,4):
                if similar(o[x],o[y]):e.append('wf: similar words %s / %s'%(o[x],o[y]))
    elif t=='what':
        m=re.match(r'What is (.+) to (.+)\?',q['text']);ks=o[ans].split(' (')[0]
        A=[i for i in PE if PE[i]['name']==m.group(2)];B=[i for i in PE if PE[i]['name']==m.group(1)]
        if len(A)!=1 or len(B)!=1:e.append('what: names not found')
        else:
            S=kc_ids(A[0],ks)
            if S is not None and B[0] not in S:e.append('what: %s is not %s'%(m.group(1),ks))
            for x in o:
                kx=x.split(' (')[0]
                if kx!=ks and (kc_ids(A[0],kx) or set()) and B[0] in kc_ids(A[0],kx):e.append('what: a wrong word is also true: '+kx)
        for x in range(4):
            for y in range(x+1,4):
                if similar(o[x].split(' (')[0],o[y].split(' (')[0]):e.append('what: similar words '+o[x]+' / '+o[y])
    else:e.append('unknown type '+t)
    return e

with sync_playwright() as pw:
    b=pw.chromium.launch()
    # ================= part 1: the questions =================
    w=World();ctx,p=newpage(b,w,PH);p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
    N=150
    p.evaluate("s=>{qzRand=%s(s)}"%MUL,2026)
    rounds=p.evaluate("""n=>{const out=[];for(let i=0;i<n;i++)out.push(qzBuild().map(q=>({type:q.type,fam:q.fam,key:q.key,text:q.text,ctx:q.ctx,who:q.who,options:q.options,ids:q.ids,ans:q.ans,why:q.why})));return out}""",N)
    ck('%d rounds built with no error inside the page'%N,not p.evaluate("QZ_ERRORS"),p.evaluate("QZ_ERRORS.slice(0,3)"))
    ck('every round has 10 questions',all(len(r)==10 for r in rounds),[len(r) for r in rounds if len(r)!=10][:5])
    allq=[q for r in rounds for q in r]
    bad=collections.OrderedDict()
    for q in allq:
        for m in check(q):bad.setdefault(m,q['text'])
    ck('every question is right against the raw data (%d questions)'%len(allq),not bad,list(bad.items())[:4])
    types=set(p.evaluate("QZ_TYPES.map(t=>t.id)"))
    ck('every question type was made at least once',types<={q['type'] for q in allq},types-{q['type'] for q in allq})
    ck('letters of the right answers are spread (each 18% to 32%)',all(.18<=sum(1 for q in allq if q['ans']==i)/len(allq)<=.32 for i in range(4)),[sum(1 for q in allq if q['ans']==i) for i in range(4)])
    ck('no person is the subject twice in a round',all(len([i for q in r for i in q['who']])==len({i for q in r for i in q['who']}) for r in rounds))
    ck('no question twice in a round',all(len({q['key'] for q in r})==10 for r in rounds))
    ck('at most two of one kind in a round',all(max(collections.Counter(q['type'] for q in r).values())<=2 for r in rounds),[collections.Counter(q['type'] for q in r).most_common(1) for r in rounds if max(collections.Counter(q['type'] for q in r).values())>2][:3])
    ck('every round has at least 4 questions about who is related to whom',all(sum(1 for q in r if q['fam']=='rel')>=4 for r in rounds))
    ck('every round has at most 2 counting, 2 word and 2 tree-shape questions',all(sum(1 for q in r if q['fam']==f)<=2 for r in rounds for f in('count','word','struct')))
    # a question that asks about a person never shows a name twice in its answers, and the question never names a wrong answer
    ck('the subject is not one of the answers',all(q['who'][0] not in q['ids'] for q in allq if q['who'] and q['ids'][0] and q['type']!='most'))
    # speed
    import time;t0=time.time();p.evaluate("for(let i=0;i<20;i++)qzBuild()");dt=(time.time()-t0)/20
    ck('a round is built in under 1 second (%.2f s)'%dt,dt<1)
    # a renamed person shows with the new name at once
    p.evaluate("BY.p109.name='Zzyzx Renamed Itoo';QZ=qzPrep()");rq=p.evaluate("(()=>{const q=qzRoot();return q&&q.options[q.ans]})()")
    ck('a renamed person shows with the new name in the next question',rq=='Zzyzx Renamed Itoo',rq)
    # two people with the same name are never used
    p.evaluate("BY.p109.name='Zzyzx Renamed Itoo';P.find(x=>x.id!=='p109'&&x.g==='m').name='Zzyzx Renamed Itoo';QZ=qzPrep()")
    ck('two people with the same name are both left out',p.evaluate("!QZ.pool.some(x=>x.name==='Zzyzx Renamed Itoo')"))
    ctx.close()

    # ================= memory: no repeats for a long time =================
    ctx,p=newpage(b,w,PH);p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
    p.evaluate("s=>{qzRand=%s(s)}"%MUL,99)
    keys=p.evaluate("""()=>{const all=[];for(let r=0;r<25;r++){qz={qs:qzBuild(),i:0,score:0,miss:[],answered:false};qz.qs.forEach((q,i)=>{qz.i=i;qzShow();all.push(q.key)})}return all}""")
    ck('25 rounds (250 questions) in a row: no question comes twice',len(keys)==250 and len(set(keys))==250,(len(keys),len(set(keys))))
    seen=p.evaluate("JSON.parse(localStorage.getItem(%s)).seen"%json.dumps(QK))
    ck('the browser remembers the last 250 questions asked',seen==keys,len(seen))
    p.evaluate("k=>localStorage.setItem(%s,JSON.stringify({seen:Array.from({length:300},(_,i)=>'old'+i)}))"%json.dumps(QK),0)
    p.evaluate("qz={qs:qzBuild(),i:0,score:0,miss:[],answered:false};qz.qs.forEach((q,i)=>{qz.i=i;qzShow()})")
    seen=p.evaluate("JSON.parse(localStorage.getItem(%s)).seen"%json.dumps(QK))
    ck('the memory never holds more than 300 and forgets the oldest first',len(seen)==300 and seen[0]=='old10' and 'old9' not in seen,(len(seen),seen[:1]))
    ctx.close()

    # ================= part 2: the screens =================
    def ago(p,n):return p.evaluate("n=>{const d=new Date();d.setDate(d.getDate()-n);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}",n)
    def open_quiz(p):
        p.click('#menuBtn');p.wait_for_selector('#menu[open]');p.click('#mQuiz');p.wait_for_selector('#quizDlg[open]');p.wait_for_selector('#qzGo')
    def play(p,pick):
        """answer 10 questions; pick(i,ans) gives the letter number to tap. Returns how many were right."""
        right=0
        for i in range(10):
            p.wait_for_selector('.qz-opt');ans=p.evaluate("qz.qs[qz.i].ans");k=pick(i,ans);right+=k==ans
            p.click('.qz-opt[data-i="%d"]'%k);p.wait_for_selector('#qzNext');p.click('#qzNext')
        return right
    for size,n in ((PH,'phone'),(LP,'laptop')):
        w=World();ctx,p=newpage(b,w,size);p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
        p.evaluate("s=>{qzRand=%s(s)}"%MUL,5)
        p.click('#menuBtn');p.wait_for_selector('#menu[open]')
        items=p.evaluate("[...document.querySelectorAll('#menu .menuitems > button, #menu .menuitems > a')].filter(e=>e.offsetParent!==null).map(e=>e.textContent.trim())")
        ck(n+' menu: Family quiz comes right after How are we related?',items.index('Family quiz')==items.index('How are we related?')+1,items)
        p.evaluate("document.getElementById('menu').close()")
        open_quiz(p)
        ck(n+' start screen: Start the quiz is shown, no streak yet',p.inner_text('#qzGo')=='Start the quiz' and not p.query_selector('.qz-chip'))
        p.screenshot(path=OUT+'/quiz_start_%s.png'%n)
        p.click('#qzGo');p.wait_for_selector('.qz-opt')
        ck(n+' question 1 of 10 with four answers A to D',p.inner_text('.qz-step')=='Question 1 of 10' and p.evaluate("[...document.querySelectorAll('.qz-opt b')].map(e=>e.textContent).join('')")=='ABCD')
        ck(n+' the question is not scrolled out of view and the window fits the screen',p.evaluate("(()=>{const d=document.getElementById('quizDlg').getBoundingClientRect();return d.left>=0&&d.right<=innerWidth+1&&d.top>=0&&d.bottom<=innerHeight+1})()"))
        ck(n+' nothing scrolls sideways',p.evaluate("(e=>e.scrollWidth<=e.clientWidth)(document.getElementById('qzBody'))"))
        ck(n+' answer buttons are easy to tap (44 px or more)',p.evaluate("[...document.querySelectorAll('.qz-opt')].every(b=>b.getBoundingClientRect().height>=44)"))
        p.screenshot(path=OUT+'/quiz_question_%s.png'%n)
        # a right answer
        ans=p.evaluate("qz.qs[qz.i].ans");p.click('.qz-opt[data-i="%d"]'%ans);p.wait_for_selector('#qzNext')
        ck(n+' right answer: green, a tick, Right., Next question',p.evaluate("document.querySelectorAll('.qz-opt.ok').length")==1 and p.evaluate("document.querySelectorAll('.qz-opt.bad').length")==0
           and p.inner_text('.qz-opt.ok b')=='✓' and p.inner_text('#qzFb .rel-ans').startswith('Right.') and p.inner_text('#qzNext')=='Next question')
        ck(n+' after answering, all four buttons are locked',p.evaluate("[...document.querySelectorAll('.qz-opt')].every(b=>b.disabled)"))
        ck(n+' Next question is focused',p.evaluate("document.activeElement.id")=='qzNext')
        other=(ans+1)%4;p.evaluate("document.querySelector('.qz-opt[data-i=\"%d\"]').disabled=false"%other);p.click('.qz-opt[data-i="%d"]'%other)
        ck(n+' a second tap on the same question changes nothing',p.evaluate("qz.score")==1 and p.evaluate("document.querySelectorAll('.qz-opt.bad').length")==0)
        p.screenshot(path=OUT+'/quiz_right_%s.png'%n)
        p.click('#qzNext');p.wait_for_selector('.qz-opt')
        ck(n+' question 2 of 10',p.inner_text('.qz-step')=='Question 2 of 10')
        # a wrong answer
        ans=p.evaluate("qz.qs[qz.i].ans");wr=(ans+2)%4;p.click('.qz-opt[data-i="%d"]'%wr);p.wait_for_selector('#qzNext')
        ck(n+' wrong answer: red cross on the one tapped, green on the right one, the letter given',p.evaluate("document.querySelector('.qz-opt.bad').dataset.i")==str(wr) and p.evaluate("document.querySelector('.qz-opt.ok').dataset.i")==str(ans)
           and p.inner_text('.qz-opt.bad b')=='✗' and ('The answer is '+'ABCD'[ans]+'.') in p.inner_text('#qzFb .rel-ans'),p.inner_text('#qzFb .rel-ans'))
        p.screenshot(path=OUT+'/quiz_wrong_%s.png'%n)
        p.click('#qzNext');p.wait_for_selector('.qz-opt')
        # keys A to D and 1 to 4 (laptop)
        ans=p.evaluate("qz.qs[qz.i].ans");p.keyboard.press('abcd'[ans]);p.wait_for_selector('#qzNext')
        ck(n+' the key for the right letter answers the question',p.evaluate("document.querySelectorAll('.qz-opt.ok').length")==1 and p.evaluate("qz.score")==2)
        p.click('#qzNext');p.wait_for_selector('.qz-opt');ans=p.evaluate("qz.qs[qz.i].ans");p.keyboard.press(str(ans+1));p.wait_for_selector('#qzNext')
        ck(n+' the number key answers the question too',p.evaluate("qz.score")==3)
        # tap outside does not close it
        p.mouse.click(5,5);p.wait_for_timeout(200)
        ck(n+' a tap outside does not close the quiz',p.evaluate("document.getElementById('quizDlg').open"))
        # the rest: 6 more questions, 3 right and 3 wrong, ending on the last question
        p.click('#qzNext');done=0
        for i in range(5,11):
            p.wait_for_selector('.qz-opt');ans=p.evaluate("qz.qs[qz.i].ans");k=ans if i%2==0 else (ans+1)%4;done+=k==ans
            p.click('.qz-opt[data-i="%d"]'%k);p.wait_for_selector('#qzNext')
            if i==10:ck(n+' last question says See my score',p.inner_text('#qzNext')=='See my score')
            p.click('#qzNext')
        p.wait_for_selector('.qz-score');total=3+done
        ck(n+' the score is right (%d out of 10)'%total,p.inner_text('.qz-score').replace('\n',' ').startswith(str(total)) and 'out of 10' in p.inner_text('.qz-score'),p.inner_text('.qz-score'))
        ck(n+' the answers missed are listed with the right answer',p.evaluate("document.querySelectorAll('.qz-miss li').length")==10-total and p.evaluate("[...document.querySelectorAll('.qz-miss li b')].every(b=>b.textContent.length>0)"))
        wa=p.get_attribute('#qzBody a.btn.wa','href')
        from urllib.parse import unquote
        ck(n+' WhatsApp share holds the score and the link to the tree',wa.startswith('https://wa.me/?text=') and ('I scored %d out of 10'%total) in unquote(wa) and 'tree.html' in unquote(wa),unquote(wa))
        ck(n+' streak 1 day, best score kept',p.inner_text('.qz-chip')=='Streak: 1 day in a row' and ('Best score: %d out of 10'%total) in p.inner_text('#qzBody'),p.inner_text('#qzBody')[:120])
        st=p.evaluate("JSON.parse(localStorage.getItem(%s))"%json.dumps(QK))
        ck(n+' saved in the browser: streak 1, best, one round, 10 remembered questions',st['streak']==1 and st['best']==total and st['rounds']==1 and len(st['seen'])==10,st)
        ck(n+' nothing scrolls sideways on the score screen',p.evaluate("(e=>e.scrollWidth<=e.clientWidth)(document.getElementById('qzBody'))"))
        p.screenshot(path=OUT+'/quiz_end_%s.png'%n)
        first=set(st['seen'])
        # play again: ten new questions
        p.click('#qzAgain');p.wait_for_selector('.qz-opt')
        ck(n+' Play again starts question 1 of 10',p.inner_text('.qz-step')=='Question 1 of 10')
        play_keys=[q for q in p.evaluate("qz.qs.map(q=>q.key)")]
        ck(n+' the second round has none of the first round’s questions',not first&set(play_keys))
        # close in the middle, open again: the start screen, nothing kept of the round
        p.click('#quizDlg [data-close]');p.wait_for_timeout(150)
        ck(n+' the cross closes the quiz',not p.evaluate("document.getElementById('quizDlg').open"))
        open_quiz(p)
        ck(n+' opened again it starts from the start screen with the streak and best score',p.inner_text('#qzGo')=='Start the quiz' and 'Streak: 1 day in a row' in p.inner_text('#qzBody') and 'Best score' in p.inner_text('#qzBody'))
        ck(n+' the questions shown before closing are remembered',len(p.evaluate("JSON.parse(localStorage.getItem(%s)).seen"%json.dumps(QK)))==11)
        p.evaluate("document.getElementById('quizDlg').close()")
        ck(n+' no errors',not errs(p) and not p.evaluate("QZ_ERRORS"),errs(p))
        ctx.close()

    # ================= streak =================
    def finish_round(p):
        open_quiz(p);p.click('#qzGo');play(p,lambda i,a:a);p.wait_for_selector('.qz-score')
    for last_ago,streak_before,want,label in ((1,4,5,'played yesterday: 4 becomes 5'),(3,4,1,'missed two days: starts again at 1'),(0,4,4,'already played today: stays 4'),(None,0,1,'first time: 1')):
        w=World();ctx,p=newpage(b,w,PH);p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
        if last_ago is not None:p.evaluate("o=>localStorage.setItem(%s,JSON.stringify(o))"%json.dumps(QK),{'streak':streak_before,'last':ago(p,last_ago),'best':7,'rounds':3,'seen':[]})
        open_quiz(p)
        shown='Streak:' in p.inner_text('#qzBody')
        ck('streak shown on the start screen only while it is alive ('+label+')',shown==(last_ago in(0,1)),p.inner_text('#qzBody')[:80])
        p.click('#qzGo');play(p,lambda i,a:a);p.wait_for_selector('.qz-score')
        st=p.evaluate("JSON.parse(localStorage.getItem(%s))"%json.dumps(QK))
        ck('streak: '+label,st['streak']==want and st['last']==ago(p,0),st)
        ck('best score stays the higher one (10 beats 7)',st['best']==10 and st['rounds']==(4 if last_ago is not None else 1),st)
        ctx.close()
    # a bad or old saved value never breaks the quiz
    w=World();ctx,p=newpage(b,w,PH);p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
    p.evaluate("localStorage.setItem(%s,'{not json')"%json.dumps(QK));open_quiz(p);p.click('#qzGo');p.wait_for_selector('.qz-opt')
    ck('a damaged saved quiz record is ignored',p.inner_text('.qz-step')=='Question 1 of 10' and not errs(p),errs(p));ctx.close()

    # ================= who sees it =================
    for kw,label in (({},'visitor'),({'member':True},'member'),({'admin':True},'admin')):
        w=World();ctx,p=newpage(b,w,PH,**kw);p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
        p.click('#menuBtn');p.wait_for_selector('#menu[open]')
        ck(label+' sees Family quiz in the menu',p.is_visible('#mQuiz'));ctx.close()
    # the dev and live copies keep their own memory
    ck('the quiz memory key is built from MEMBER_KEY',MEMBER_KEY+'-quiz'==QK and QK!='itoo-member-quiz' or not MEMBER_KEY.startswith('itoo-dev'))

    # ================= the Family quiz button on the person page =================
    for size,n in ((PH,'phone'),(LP,'laptop')):
        w=World();ctx,p=newpage(b,w,size);p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
        order=p.evaluate("[...document.querySelectorAll('.sheet .actions > div')].map(d=>d.className.split(' ')[0])")
        ck(n+' person page buttons are in the order Family quiz, Share on WhatsApp, Edit',order==['quizbar','sharebar','editbar'],order)
        txt=p.evaluate("[...document.querySelectorAll('.sheet .actions .btn')].map(e=>e.textContent.trim())")
        ck(n+' the three buttons say what they do',txt==['Family quiz','Share on WhatsApp','Edit'],txt)
        tops=p.evaluate("[...document.querySelectorAll('.sheet .actions .btn')].map(e=>e.getBoundingClientRect().top)")
        ck(n+' they sit one under the other, in that order',tops==sorted(tops) and len(set(tops))==3,tops)
        ck(n+' they sit below the bio',p.evaluate("document.querySelector('.bio').getBoundingClientRect().bottom<=document.querySelector('.quizbar .btn').getBoundingClientRect().top"))
        ck(n+' the three buttons are equally wide and easy to tap (44 px or more)',p.evaluate("(b=>b.every(e=>e.getBoundingClientRect().height>=44)&&new Set(b.map(e=>Math.round(e.getBoundingClientRect().width))).size===1)([...document.querySelectorAll('.sheet .actions .btn')])"))
        ck(n+' the page does not scroll sideways',p.evaluate("document.documentElement.scrollWidth<=innerWidth"))
        p.evaluate("document.querySelector('.quizbar').scrollIntoView()");p.screenshot(path=OUT+'/quiz_buttons_%s.png'%n)
        p.click('.quizbar .btn');p.wait_for_selector('#quizDlg[open]');p.wait_for_selector('#qzGo')
        ck(n+' the Family quiz button opens the quiz at its start screen',p.inner_text('#qzTitle')=='Family quiz' and p.inner_text('#qzGo')=='Start the quiz')
        p.click('#qzGo');p.wait_for_selector('.qz-opt');p.click('#quizDlg [data-close]');p.wait_for_timeout(150)
        ck(n+' closing the quiz leaves the same person page open',p.evaluate("location.hash")=='#/p/p109' or p.evaluate("location.hash")=='',p.evaluate("location.hash"))
        goto(p,'p10');ck(n+' every person page has the three buttons',p.evaluate("document.querySelectorAll('.sheet .actions .btn').length")==3)
        ck(n+' no errors',not errs(p),errs(p));ctx.close()
    for kw,label in (({'member':True},'member'),({'admin':True},'admin')):
        w=World();ctx,p=newpage(b,w,PH,**kw);p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
        ck(label+' sees the same three buttons in the same order',p.evaluate("[...document.querySelectorAll('.sheet .actions .btn')].map(e=>e.textContent.trim())")==['Family quiz','Share on WhatsApp','Edit'])
        ctx.close()
    w=World();ctx,p=newpage(b,w,PH,patch=lambda h:re.sub(r"WORKER_URL='[^']*'","WORKER_URL=''",h));p.goto(BASE+'tree.html');p.wait_for_selector('.hero')
    ck('with suggestions switched off: Family quiz and Share stay, Edit is hidden, no gap left',p.evaluate("[...document.querySelectorAll('.sheet .actions .btn')].filter(e=>e.offsetParent!==null).map(e=>e.textContent.trim())")==['Family quiz','Share on WhatsApp'])
    p.click('.quizbar .btn');p.wait_for_selector('#quizDlg[open]');ck('the quiz still opens when suggestions are off',p.is_visible('#qzGo'));ctx.close()

    # ================= a small or odd tree: no crash =================
    w=fx_world();ctx,p=fx_page(b,w);open_quiz(p);p.click('#qzGo');p.wait_for_timeout(500)
    msg=p.inner_text('#qzBody')
    ck('a very small tree gives a short round or a plain message, never an error',(p.query_selector('.qz-opt') is not None or 'not enough people' in msg) and not errs(p),msg[:100])
    if p.query_selector('.qz-opt'):
        k=p.evaluate("qz.qs.length");ck('the short round says how many questions it has',('of %d'%k) in p.inner_text('.qz-step'),p.inner_text('.qz-step'))
    ctx.close()
    b.close()
sys.exit(summary('t_quiz'))
