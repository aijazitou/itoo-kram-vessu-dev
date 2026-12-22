import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
"""Checks of data/tree.json itself (no browser). Run this after every batch of manuscript entries.
The same rules are first proved on a tiny tree: a clean tree passes, and each deliberate mistake is caught by its rule."""
import json,re,copy,datetime
from pt import SITE,HOME_ID,ck,summary
THIS_YEAR=datetime.date.today().year
ACCEPTED={}   # rule -> person ids the owner has decided to accept, for example {'parent not younger than child':{'p10'}}
RULES=['ids are unique','fields are valid','years are sensible','links point to people who exist','no one is their own parent or spouse','spouse links go both ways',
       'at most one father and one mother','father and mother are husband and wife','no one is their own ancestor','parent not younger than child',
       'everyone belongs to the tree','the root person exists',
       'birth parents are valid']
def check(people,root=HOME_ID):
    bad={r:[] for r in RULES};ids=[p.get('id') for p in people];B={p['id']:p for p in people if isinstance(p,dict) and p.get('id')}
    seen=set()
    for i in ids:
        if i in seen:bad['ids are unique'].append(i)
        seen.add(i)
    for p in people:
        i=p.get('id');pid=i or '?'
        if not (isinstance(i,str) and i and isinstance(p.get('name'),str) and p.get('g') in('m','f') and isinstance(p.get('parents',[]),list) and isinstance(p.get('spouses',[]),list)):bad['fields are valid'].append(pid);continue
        bo,di=p.get('born'),p.get('died')
        if (bo is not None and not (isinstance(bo,int) and 1000<=bo<=THIS_YEAR)) or (di is not None and not (isinstance(di,int) and 1000<=di<=THIS_YEAR)) or (bo is not None and di is not None and isinstance(bo,int) and isinstance(di,int) and di<bo):bad['years are sensible'].append(pid)
        ex=p.get('ex',[])                         # former husbands or wives (divorced)
        for x in p.get('parents',[])+p.get('spouses',[])+ex:
            if x not in B:bad['links point to people who exist'].append(f'{pid}->{x}')
        if i in p.get('parents',[]) or i in p.get('spouses',[]) or i in ex:bad['no one is their own parent or spouse'].append(pid)
        for s in p.get('spouses',[]):
            if s in B and i not in B[s].get('spouses',[]):bad['spouse links go both ways'].append(f'{pid}->{s}')
        for s in ex:
            if s in B and i not in B[s].get('ex',[]):bad['spouse links go both ways'].append(f'{pid}->{s} (former)')
        ps=[B[x] for x in p.get('parents',[]) if x in B]
        if len(p.get('parents',[]))>2 or sum(x['g']=='m' for x in ps)>1 or sum(x['g']=='f' for x in ps)>1:bad['at most one father and one mother'].append(pid)
        elif len(ps)==2 and p.get('apart') is not True and ps[1]['id'] not in ps[0].get('spouses',[])+ps[0].get('ex',[]):bad['father and mother are husband and wife'].append(pid)
        for q in ps:
            if isinstance(q.get('born'),int) and isinstance(bo,int) and q['born']>bo:bad['parent not younger than child'].append(f"{q['id']} is younger than {pid}")
        br=p.get('birth',[])                      # birth parents of an adopted person: each optional
        bs=[B[x] for x in br if x in B] if isinstance(br,list) else []
        if not isinstance(br,list) or len(bs)!=len(br) or i in br or set(br)&set(p.get('parents',[])) or sum(x['g']=='m' for x in bs)>1 or sum(x['g']=='f' for x in bs)>1 \
           or any(isinstance(x.get('born'),int) and isinstance(bo,int) and x['born']>bo for x in bs):bad['birth parents are valid'].append(pid)
    for i in B:                                   # loops: someone who is their own ancestor
        st=[x for x in B[i].get('parents',[]) if x in B];seen2=set()
        while st:
            x=st.pop()
            if x==i:bad['no one is their own ancestor'].append(i);break
            if x in seen2:continue
            seen2.add(x);st+=[y for y in B[x].get('parents',[]) if y in B]
    if root not in B:bad['the root person exists'].append(root)
    else:                                         # everyone descends from the root or married into someone who does
        kids={};[kids.setdefault(x,[]).append(p['id']) for p in B.values() for x in p.get('parents',[]) if x in B]
        D={root};st=[root]
        while st:
            for c in kids.get(st.pop(),[]):
                if c not in D:D.add(c);st.append(c)
        ok=set(D)|{s for d in D for s in B[d].get('spouses',[])+B[d].get('ex',[])}
        bad['everyone belongs to the tree']=[i for i in B if i not in ok]
    for r,ids_ in ACCEPTED.items():
        if r in bad:bad[r]=[x for x in bad[r] if not any(x.startswith(a) for a in ids_)]
    return bad
def tiny():
    m=lambda i,n,g,b,par=(),sp=():dict(id=i,name=n,g=g,born=b,died=None,deceased=False,bio='',parents=list(par),spouses=list(sp))
    return [m(HOME_ID,'Root Itoo','m',1900,(),['w']),m('w','Wife Begum','f',1905,(),[HOME_ID]),m('a','A Itoo','m',1930,[HOME_ID,'w'],['aw']),m('aw','Awife Begum','f',1935,(),['a']),m('k','K Itoo','m',1960,['a','aw'])]
def mutate(rule):
    t=tiny();B={p['id']:p for p in t}
    if rule=='ids are unique':t.append(dict(B['k']))
    elif rule=='fields are valid':B['k']['g']='x'
    elif rule=='years are sensible':B['k']['born']=2999
    elif rule=='links point to people who exist':B['k']['parents']=['a','ghost']
    elif rule=='no one is their own parent or spouse':B['k']['spouses']=['k']
    elif rule=='spouse links go both ways':B['aw']['spouses']=[]
    elif rule=='at most one father and one mother':B['k']['parents']=['a',HOME_ID]
    elif rule=='father and mother are husband and wife':B['k']['parents']=['a','w']
    elif rule=='no one is their own ancestor':B[HOME_ID]['parents']=['k']
    elif rule=='parent not younger than child':B['k']['born']=1925
    elif rule=='everyone belongs to the tree':t.append(dict(id='stray',name='Stray Itoo',g='m',born=1950,parents=[],spouses=[]))
    elif rule=='birth parents are valid':B['k']['birth']=['ghost']
    elif rule=='the root person exists':t=[p for p in t if p['id']!=HOME_ID]
    return t
# 1. the checker itself
clean=check(tiny());ck('checker: a clean tiny tree has no problems',not any(clean.values()),{k:v for k,v in clean.items() if v})
for r in RULES:
    got=check(mutate(r));ck('checker catches: '+r,bool(got[r]),{k:v for k,v in got.items() if v})
ACCEPTED['parent not younger than child']={'a'};skipped=check(mutate('parent not younger than child'))['parent not younger than child'];ACCEPTED.clear()
ck('checker: an accepted exception is skipped',skipped==[],skipped)
t=tiny();t[4]['parents']=['a','w'];t[4]['apart']=True
ck('checker: divorced parents need not be husband and wife',not check(t)['father and mother are husband and wife'])
t=tiny();t[4]['birth']=['w']
ck('checker: one birth parent alone is fine',not check(t)['birth parents are valid'])
t=tiny();B={p['id']:p for p in t};B['a'].update(spouses=[],ex=['aw']);B['aw'].update(spouses=[],ex=['a'])
got={k:v for k,v in check(t).items() if v};ck('checker: a divorced couple with a child has no problems',not got,got)
B['aw']['ex']=[]
ck('checker catches: a former spouse link one way only',bool(check(t)['spouse links go both ways']))
# 2. the real file
path=os.path.join(SITE,'data','tree.json');raw=open(path,encoding='utf-8').read()
try:j=json.loads(raw);ok=True
except Exception as e:j=None;ok=False;print('data/tree.json is not valid JSON:',e)
ck('data file is valid JSON',ok)
if ok:
    people=j['people'] if isinstance(j,dict) else j
    ck('data file: has the "people" list in the expected format',isinstance(j,dict) and j.get('app')=='itoo-family-tree' and isinstance(people,list) and len(people)>0)
    bad=check(people)
    for r in RULES:ck('data: '+r,not bad[r],'%d found, first: %s'%(len(bad[r]),bad[r][:8]))
    no=sum(1 for p in people if p.get('born') is None);kb=len(raw)/1048576
    print('INFO: %d people, %d without a year of birth, file %.2f MB%s'%(len(people),no,kb,' (over 1 MB: move photos out, see PROJECT_RULES.md)' if kb>1 else ''))
# 3. no secret in any repository file
pat=re.compile(r'github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|ADMIN_KEY\s*[:=]\s*[\'"][^\'"]{8,}[\'"]')
hits=[]
for d,dirs,fs in os.walk(SITE):
    dirs[:]=[x for x in dirs if x not in('.git','node_modules','live-build','tests','output')]
    for f in fs:
        if f.endswith(('.html','.css','.js','.md','.json','.py','.txt')):
            try:t=open(os.path.join(d,f),encoding='utf-8').read()
            except Exception:continue
            if pat.search(t):hits.append(os.path.relpath(os.path.join(d,f),SITE))
ck('no token or ADMIN_KEY in any repository file',not hits,hits)
sys.exit(summary('Data'))
