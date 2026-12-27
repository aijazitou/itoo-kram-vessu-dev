/* The Daily quiz: the questions (also copied into the Worker) and the window. Loaded by tree.html after its own script. */
/* ================= quiz questions (used by the Daily quiz Worker) ================= */
const QUIZ_KEY=MEMBER_KEY+'-quiz', QUIZ_LEN=5, QUIZ_MEMORY=300;   /* QUIZ_KEY is built from MEMBER_KEY, so dev and live stay apart */
const quizDlg=$id('quizDlg'), qzBody=$id('qzBody');
quizDlg.querySelector('[data-close]').onclick=()=>quizDlg.close();
let qzRand=Math.random;   /* the tests swap this for a seeded generator */
let QZ=null;   /* facts about the tree for one round */
const QZ_ERRORS=[];
const qzInt=n=>Math.floor(qzRand()*n);
const qzPick=a=>a.length?a[qzInt(a.length)]:null;
const qzShuffle=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=qzInt(i+1);[a[i],a[j]]=[a[j],a[i]]}return a};
const qzCap=s=>s.charAt(0).toUpperCase()+s.slice(1);

/* ---- names that could be mixed up are never offered together ---- */
const QZ_ALIAS={mohammad:'mohd',mohammed:'mohd',muhammad:'mohd',muhammed:'mohd',md:'mohd',gh:'ghulam',ab:'abdul',abd:'abdul',ah:'ahmad'};
const qzTok=s=>String(s).toLowerCase().replace(/[._,]/g,' ').split(/\s+/).filter(Boolean).map(t=>QZ_ALIAS[t]||t);
const qzKey=s=>qzTok(s).join(' ');
function qzDist(a,b){
  if(!a.length)return b.length;if(!b.length)return a.length;
  let prev=Array.from({length:b.length+1},(_,j)=>j);
  for(let i=1;i<=a.length;i++){const cur=[i];for(let j=1;j<=b.length;j++)cur[j]=Math.min(prev[j]+1,cur[j-1]+1,prev[j-1]+(a[i-1]===b[j-1]?0:1));prev=cur}
  return prev[b.length];
}
function qzSimilar(a,b){
  const ta=qzTok(a),tb=qzTok(b);
  if(!ta.length||!tb.length)return true;
  const fa=ta[0],fb=tb[0];
  if(fa===fb||qzDist(fa,fb)<=(Math.max(fa.length,fb.length)>5?2:1))return true;                 /* same or nearly the same first name */
  if(Math.min(fa.length,fb.length)>=3&&(fa.startsWith(fb)||fb.startsWith(fa)))return true;
  return qzDist(ta.join(' '),tb.join(' '))<=2;                                                    /* nearly the same full name */
}
/* two meanings where one is inside the other (brother, wife’s brother) could both be right */
const qzClash=(a,b)=>a.includes(b)||b.includes(a);

/* ---- the Kashmiri words (RULES_PEOPLE.md): word, English, who it can be for (m, f or -), group ---- */
const QZ_WORDS=[
  ['Mol','father','m','line'],['Moj','mother','f','line'],['Nechuv','son','m','line'],['Koor','daughter','f','line'],
  ['Bidibab','grandfather','m','line'],['Naien','grandmother','f','line'],['Badih Bidibab','great-grandfather','m','line'],['Badih Naien','great-grandmother','f','line'],
  ['Zur','grandson or granddaughter','-','line'],['Jad','any ancestor further back than a great-grandparent','-','line'],
  ['Boi','brother','m','side'],['Beni','sister','f','side'],
  ['Petir','father’s brother','m','side'],['Pechin','father’s brother’s wife','f','side'],['Pof','father’s sister','f','side'],['Pofuv','father’s sister’s husband','m','side'],
  ['Maam','mother’s brother','m','side'],['Maamin','mother’s brother’s wife','f','side'],['Maas','mother’s sister','f','side'],['Maasuv','mother’s sister’s husband','m','side'],
  ['Baapethir','brother’s son','m','side'],['Baavzi','brother’s daughter','f','side'],['Benthir','sister’s son','m','side'],['Benz','sister’s daughter','f','side'],
  ['Bidibab sund Boi','grandfather’s brother','m','side'],['Bidibab sund Beni','grandfather’s sister','f','side'],
  ['Pitur Boi','first cousin, father’s brother’s son','m','cousin'],['Pitir Beni','first cousin, father’s brother’s daughter','f','cousin'],
  ['Poftur Boi','first cousin, father’s sister’s son','m','cousin'],['Poftir Beni','first cousin, father’s sister’s daughter','f','cousin'],
  ['Maamtur Boi','first cousin, mother’s brother’s son','m','cousin'],['Maamtir Beni','first cousin, mother’s brother’s daughter','f','cousin'],
  ['Maastur Boi','first cousin, mother’s sister’s son','m','cousin'],['Maastir Beni','first cousin, mother’s sister’s daughter','f','cousin'],
  ['Khaandaar','husband','m','marriage'],['Khaandaarin','wife','f','marriage'],['Hehribab','father-in-law','m','marriage'],['Hash','mother-in-law','f','marriage'],
  ['Zaamtur','daughter’s husband','m','marriage'],['Nosh','son’s wife','f','marriage'],['Drui','husband’s brother','m','marriage'],['Zaam','husband’s sister','f','marriage'],
  ['Hehar','wife’s brother','m','marriage'],['Saal','wife’s sister','f','marriage'],['Bayikakin','brother’s wife','f','marriage'],['Baimi','sister’s husband','m','marriage'],
  ['Sajuv','wife’s sister’s husband','m','marriage'],['Dirikaakin','husband’s brother’s wife','f','marriage'],['Soni','parent of a son’s wife or a daughter’s husband','-','marriage']
];
const qzGrp=ks=>(QZ_WORDS.find(w=>w[0]===ks)||[])[3];

/* ---- the Daily quiz asks only about the player's part of the tree ---- */
const QZ_MIN=30;   /* a smaller branch is widened by going further up */
/* one step up the family line: the father, or the mother when only her own parents are recorded (a married daughter's children) */
function qzUp(id){
  const ps=BY[id].parents.map(i=>BY[i]).filter(Boolean);
  const best=ps.filter(p=>p.parents.some(i=>BY[i]));
  const l=best.length?best:ps;
  return (l.find(p=>p.g==='m')||l[0]||{}).id;
}
/* the great-grandparent (or the highest recorded), with all descendants and their husbands and wives. null means the whole tree. */
function qzSection(pid){
  if(!BY[pid])return null;
  let start=pid, via='';
  if(!qzUp(start)){const s=BY[pid].spouses.find(i=>BY[i]&&qzUp(i));if(s){start=s;via=BY[s].g==='m'?'husband':'wife'}}
  let top=start, n=0;
  for(;;){
    while(n<3&&qzUp(top)){top=qzUp(top);n++}
    const core=new Set([top]), todo=[top];
    while(todo.length)kids(todo.pop()).forEach(k=>{if(!core.has(k.id)){core.add(k.id);todo.push(k.id)}});
    const all=new Set(core);core.forEach(i=>BY[i].spouses.forEach(s=>{if(BY[s])all.add(s)}));
    if(all.size>=QZ_MIN)return all.size>=P.length?null:{top,n,via,core,all};
    const next=qzUp(top);if(!next)return null;
    top=next;n++;
  }
}
/* the line shown to the player before starting */
function qzAbout(pid){
  const s=qzSection(pid);if(!s)return 'Your questions are about the whole family tree.';
  const f=BY[s.top].g==='f', w=s.n===0?'':s.n===1?(f?'mother':'father'):s.n===2?(f?'grandmother':'grandfather'):s.n===3?(f?'great-grandmother':'great-grandfather'):'ancestor';
  const who=s.n===0?'':`, ${s.via?`your ${s.via}’s`:'your'} ${w}`;
  return `Your questions are about the family of ${BY[s.top].name}${who}: ${f?'her':'his'} descendants and their husbands and wives.`;
}

/* ---- facts about the tree, worked out once per round ---- */
function qzPrep(sec){
  const cnt=new Map(), kc=new Map(), memo=new Map();
  P.forEach(p=>{const k=qzKey(p.name);cnt.set(k,(cnt.get(k)||0)+1)});
  P.forEach(p=>p.parents.forEach(i=>kc.set(i,(kc.get(i)||0)+1)));
  /* a name that appears twice in the tree (or "Name not known", or a name still to be confirmed) is never used, so nobody can be mixed up with someone else */
  const uniq=p=>(!sec||sec.all.has(p.id))&&cnt.get(qzKey(p.name))===1&&!/not.?known|unnamed|confirm|\(/i.test(p.name);
  return {sec,all:sec?P.filter(p=>sec.all.has(p.id)):P,of:sec?`in ${BY[sec.top].name}’s family`:'in this tree',gen:genMap(),uniq,pool:P.filter(uniq),kc:id=>kc.get(id)||0,
    rel(a){let m=memo.get(a);if(!m){m=[];for(const b of P)if(b.id!==a){const r=blood(a,b.id);if(r)m.push({b,r})}memo.set(a,m)}return m}};
}
const qzPar=p=>{const n=p.parents.filter(i=>BY[i]).map(i=>BY[i].name);return n.length?(n.length>1?'Parents: ':'Parent: ')+n.join(' and '):''};

/* three wrong people: same sex as the right one, about the same generation (span), not the right answer, and not like each other by name */
function qzDistract(c,bad,n=3,span=1){
  const g=QZ.gen[c.id];
  const pool=qzShuffle(QZ.pool.filter(d=>d.id!==c.id&&d.g===c.g&&Math.abs(QZ.gen[d.id]-g)<=span));
  pool.sort((x,y)=>Math.abs(QZ.gen[x.id]-g)-Math.abs(QZ.gen[y.id]-g));
  const out=[];
  for(const d of pool){
    if(qzSimilar(d.name,c.name)||out.some(o=>qzSimilar(o.name,d.name))||bad(d))continue;
    out.push(d);if(out.length===n)break;
  }
  return out.length===n?out:null;
}
/* wrong numbers close to the right one but never next to each other by a hair */
function qzNums(c,min=0){
  const s=Math.max(1,Math.round(c*.12)), cand=[];
  for(let k=1;k<=4;k++)cand.push(c-k*s,c+k*s);
  const ok=qzShuffle([...new Set(cand)].filter(x=>x>=min&&x!==c));
  ok.sort((x,y)=>Math.abs(x-c)-Math.abs(y-c));
  return ok.length>=3?ok.slice(0,3):null;
}
/* "how are they related": the chain of links from a to b, one step per line */
function qzHow(a,b){
  const r=relation(a,b);if(r.path.length<3)return r.text;
  const step=(f,t)=>{const p=BY[t];return BY[f].parents.includes(t)?kd(sexed(p,'Mol','Moj'),sexed(p,'Father','Mother')):BY[f].spouses.includes(t)?kd(sexed(p,'Khaandaar','Khaandaarin'),sexed(p,'Husband','Wife')):kd(sexed(p,'Nechuv','Koor'),sexed(p,'Son','Daughter'))};
  return [r.text,'How they are related:','Start: '+BY[a].name,...r.path.slice(1).map((id,i)=>step(r.path[i],id)+': '+BY[id].name)].join('\n');
}
/* the people behind a number, with parents so that the same names can be told apart */
const qzList=ids=>ids.map(i=>'\n• '+BY[i].name+(qzPar(BY[i])?' ('+qzPar(BY[i])+')':'')).join('');
/* the finished question: the right answer is put in a random place */
function qzMake(o){
  const txt=x=>typeof x==='string'||typeof x==='number'?String(x):x.name, id=x=>typeof x==='object'?x.id:null;
  const items=qzShuffle([{t:txt(o.correct),id:id(o.correct),ok:true},...o.wrong.map(w=>({t:txt(w),id:id(w),ok:false}))]);
  return {key:o.key,type:o.type,text:o.text,ctx:o.ctx||'',who:o.who||[],list:o.list||[],options:items.map(x=>x.t),ids:items.map(x=>x.id),ans:items.findIndex(x=>x.ok),why:o.why+qzList(o.list||[])};
}

/* ---- questions: who is related to whom ---- */
const QZ_SPECS=[
  {id:'brother',label:'brother (Boi)',test:r=>r.k==='brother'},
  {id:'sister',label:'sister (Beni)',test:r=>r.k==='sister'},
  {id:'son',label:'son (Nechuv)',test:r=>r.k==='son'},
  {id:'daughter',label:'daughter (Koor)',test:r=>r.k==='daughter'},
  {id:'grandfather',label:'grandfather (Bidibab)',test:r=>r.term==='grandfather'},
  {id:'grandmother',label:'grandmother (Naien)',test:r=>r.term==='grandmother'},
  {id:'petir',label:'father’s brother (Petir)',test:r=>r.ks==='Petir'},
  {id:'pof',label:'father’s sister (Pof)',test:r=>r.ks==='Pof'},
  {id:'maam',label:'mother’s brother (Maam)',test:r=>r.ks==='Maam'},
  {id:'maas',label:'mother’s sister (Maas)',test:r=>r.ks==='Maas'},
  {id:'cousin',dyn:true,test:(r,c)=>/^(Pi|Pof|Maam|Maas)(tur Boi|tir Beni)$/.test(r.ks)&&(!c||r.ks===c.ks)},
  {id:'nephew',dyn:true,test:(r,c)=>/^(Baapethir|Baavzi|Benthir|Benz)$/.test(r.ks)&&(!c||r.ks===c.ks)},
  {id:'grandchild',dyn:true,test:(r,c)=>r.ks==='Zur'&&(!c||r.term===c.term)}
];
const qzRelMake=spec=>()=>{
  const a=qzPick(QZ.pool), c=qzPick(QZ.rel(a.id).filter(x=>QZ.uniq(x.b)&&spec.test(x.r)));
  if(!c)return null;
  const wrong=qzDistract(c.b,d=>{if(d.id===a.id||a.spouses.some(s=>d.parents.includes(s)))return true;const r=blood(a.id,d.id);return !!r&&spec.test(r,c.r)});   /* a stepchild is never offered as a wrong son or daughter */
  if(!wrong)return null;
  const text=spec.dyn?`Which of these is ${a.name}’s ${c.r.ks} (${c.r.en})?`:`Which of these is a ${spec.label} of ${a.name}?`;
  return qzMake({key:spec.id+':'+a.id,type:spec.id,text,who:[a.id],correct:c.b,wrong,why:qzHow(a.id,c.b.id)});
};
function qzSpouse(){
  const ok=i=>BY[i]&&QZ.uniq(BY[i]);
  const a=qzPick(QZ.pool.filter(p=>p.spouses.some(ok)));if(!a)return null;
  const c=BY[qzPick(a.spouses.filter(ok))];
  const wrong=qzDistract(c,d=>d.id===a.id||a.spouses.includes(d.id));if(!wrong)return null;
  const w=a.g==='f'?'husband (Khaandaar)':'wife (Khaandaarin)', one=a.spouses.filter(i=>BY[i]).length===1;
  return qzMake({key:'spouse:'+a.id,type:'spouse',text:one?`Who is the ${w} of ${a.name}?`:`Which of these is a ${w} of ${a.name}?`,who:[a.id],correct:c,wrong,why:qzHow(a.id,c.id)});
}
const qzGrand=side=>()=>{
  const a=qzPick(QZ.pool), par=a.parents.map(i=>BY[i]).find(p=>p&&p.g===(side==='pat'?'m':'f'));
  const gf=par&&par.parents.map(i=>BY[i]).find(p=>p&&p.g==='m');
  if(!gf||!QZ.uniq(gf))return null;
  const wrong=qzDistract(gf,d=>{const r=d.id===a.id?null:blood(a.id,d.id);return d.id===a.id||d.id===gf.id||(!!r&&r.term==='grandfather')});if(!wrong)return null;
  return qzMake({key:'gf'+side+':'+a.id,type:'gf'+side,text:`Who is ${a.name}’s ${side==='pat'?'father’s':'mother’s'} father (Bidibab)?`,who:[a.id],correct:gf,wrong,
    why:qzHow(a.id,gf.id)});
};

/* ---- questions: Kashmiri words ---- */
function qzWhat(){
  const a=qzPick(QZ.pool), c=qzPick(QZ.rel(a.id).filter(x=>QZ.uniq(x.b)&&x.r.ks&&!['Jad','Mol','Moj','Nechuv','Koor','Boi','Beni'].includes(x.r.ks)&&qzGrp(x.r.ks)));if(!c)return null;
  const ks=c.r.ks, g0=qzGrp(ks), words=qzShuffle(QZ_WORDS.filter(w=>w[3]!=='marriage'&&w[0]!=='Jad'&&w[0]!==ks&&(w[2]==='-'||w[2]===c.b.g)));
  words.sort((x,y)=>(x[3]===g0?0:1)-(y[3]===g0?0:1));
  const out=[];for(const w of words){if(qzSimilar(w[0],ks)||out.some(o=>qzSimilar(o[0],w[0])))continue;out.push(w);if(out.length===3)break}
  if(out.length<3)return null;
  return qzMake({key:'what:'+a.id+':'+c.b.id,type:'what',text:`What is ${c.b.name} to ${a.name}?`,who:[a.id,c.b.id],correct:kd(ks,c.r.en),wrong:out.map(w=>kd(w[0],w[1])),why:qzHow(a.id,c.b.id)});
}
function qzWordMeans(){
  const w=qzPick(QZ_WORDS), pool=qzShuffle(QZ_WORDS.filter(x=>x[0]!==w[0]&&!qzClash(x[1],w[1])));
  pool.sort((x,y)=>(x[3]===w[3]?0:1)-(y[3]===w[3]?0:1));
  const out=[];for(const x of pool){if(out.some(o=>qzClash(o[1],x[1])))continue;out.push(x);if(out.length===3)break}
  if(out.length<3)return null;
  return qzMake({key:'wm:'+w[0],type:'wm',text:`What does the Kashmiri word “${w[0]}” mean?`,correct:qzCap(w[1]),wrong:out.map(x=>qzCap(x[1])),why:`${w[0]} means ${w[1]}.`});
}
function qzWordFor(){
  const w=qzPick(QZ_WORDS), pool=qzShuffle(QZ_WORDS.filter(x=>x[0]!==w[0]&&!qzClash(x[1],w[1])&&!qzSimilar(x[0],w[0])));
  pool.sort((x,y)=>(x[3]===w[3]?0:1)-(y[3]===w[3]?0:1));
  const out=[];for(const x of pool){if(out.some(o=>qzSimilar(o[0],x[0])))continue;out.push(x);if(out.length===3)break}
  if(out.length<3)return null;
  return qzMake({key:'wf:'+w[0],type:'wf',text:`What is the Kashmiri word for ${w[1]}?`,correct:w[0],wrong:out.map(x=>x[0]),why:`${w[0]} means ${w[1]}.`});
}

/* ---- questions: counting ---- */
const qzTok0=s=>s.replace(/[._,]/g,' ').trim().split(/\s+/).map(x=>x.toLowerCase());
function qzNames(){
  const mid=new Map(), fst=new Map();
  QZ.all.forEach(p=>{
    const t=qzTok0(p.name);
    new Set(t.slice(1,-1)).forEach(x=>mid.set(x,(mid.get(x)||0)+1));
    if(t[0])fst.set(t[0],(fst.get(t[0])||0)+1);
  });
  return {mid,fst};
}
const qzCount=(m,min,max)=>qzPick([...m].filter(([k,n])=>/^[a-z]{3,}$/.test(k)&&n>=min&&n<=max));
function qzMid(){
  const e=qzCount(qzNames().mid,QZ.sec?2:4,20);if(!e)return null;const wrong=qzNums(e[1],1);if(!wrong)return null;
  return qzMake({key:'mid:'+e[0],type:'mid',list:QZ.all.filter(p=>qzTok0(p.name).slice(1,-1).includes(e[0])).map(p=>p.id),text:`How many people ${QZ.of} have “${qzCap(e[0])}” as a middle name?`,ctx:'A middle name is any name between the first name and the surname. Only this spelling is counted.',correct:e[1],wrong,why:`${e[1]} people have ${qzCap(e[0])} as a middle name.`});
}
function qzFirst(){
  const e=qzCount(qzNames().fst,QZ.sec?2:5,20);if(!e)return null;const wrong=qzNums(e[1],1);if(!wrong)return null;
  return qzMake({key:'first:'+e[0],type:'first',list:QZ.all.filter(p=>qzTok0(p.name)[0]===e[0]).map(p=>p.id),text:`How many people ${QZ.of} have “${qzCap(e[0])}” as their first name?`,ctx:'Only this spelling is counted.',correct:e[1],wrong,why:`${e[1]} people have the first name ${qzCap(e[0])}.`});
}
const QZ_KIDS={
  children:{n:a=>kids(a.id).length,text:a=>`How many children does ${a.name} have in this tree?`,why:(a,n)=>`${a.name} has ${n} children in this tree.`,ok:()=>true},
  sons:{n:a=>kids(a.id).filter(k=>k.g==='m').length,text:a=>`How many sons does ${a.name} have in this tree?`,why:(a,n)=>`${a.name} has ${n} sons in this tree.`,ok:()=>true},
  daughters:{n:a=>kids(a.id).filter(k=>k.g==='f').length,text:a=>`How many daughters does ${a.name} have in this tree?`,why:(a,n)=>`${a.name} has ${n} daughters in this tree.`,ok:()=>true},
  brothers:{n:a=>QZ.rel(a.id).filter(x=>x.r.k==='brother').length,text:a=>`How many brothers does ${a.name} have in this tree?`,ctx:'Half-brothers are counted too.',why:(a,n)=>`${a.name} has ${n} brothers in this tree.`,ok:()=>true},
  sisters:{n:a=>QZ.rel(a.id).filter(x=>x.r.k==='sister').length,text:a=>`How many sisters does ${a.name} have in this tree?`,ctx:'Half-sisters are counted too.',why:(a,n)=>`${a.name} has ${n} sisters in this tree.`,ok:()=>true},
  wives:{n:a=>a.spouses.filter(i=>BY[i]).length,text:a=>`How many wives does ${a.name} have in this tree?`,why:(a,n)=>`${a.name} has ${n} wives in this tree.`,ok:a=>a.g==='m'}
};
function qzKids(){
  const v=qzPick(Object.keys(QZ_KIDS)), d=QZ_KIDS[v], a=qzPick(QZ.pool.filter(d.ok));if(!a)return null;
  const n=d.n(a);if(n<2||n>15)return null;const wrong=qzNums(n,1);if(!wrong)return null;
  return qzMake({key:'kids:'+v+':'+a.id,type:'kids',list:(v==='brothers'||v==='sisters'?QZ.rel(a.id).filter(x=>x.r.k+'s'===v).map(x=>x.b):v==='wives'?a.spouses.map(i=>BY[i]).filter(Boolean):kids(a.id).filter(k=>v==='children'||k.g===(v==='sons'?'m':'f'))).map(p=>p.id),text:d.text(a),ctx:d.ctx||'',who:[a.id],correct:n,wrong,why:d.why(a,n)});
}
function qzTree(){
  const v=qzPick(['total','women','men']), n=v==='total'?QZ.all.length:QZ.all.filter(p=>p.g===(v==='women'?'f':'m')).length;
  const wrong=qzNums(n,1);if(!wrong)return null;
  return qzMake({key:'tree:'+v,type:'tree',text:`How many ${v==='total'?'people':v} are ${QZ.of}?`,correct:n,wrong,why:`There are ${n} ${v==='total'?'people':v} ${QZ.of} today.`});
}

/* ---- questions: the shape of the tree ---- */
function qzMost(){
  const a=qzPick(QZ.pool.filter(p=>QZ.kc(p.id)>=3)); if(!a)return null; const n=QZ.kc(a.id);
  const pool=qzShuffle(QZ.pool.filter(d=>d.id!==a.id&&d.g===a.g&&Math.abs(QZ.gen[d.id]-QZ.gen[a.id])<=1&&QZ.kc(d.id)>=1&&QZ.kc(d.id)<n));
  const out=[];for(const d of pool){if(qzSimilar(d.name,a.name)||out.some(o=>qzSimilar(o.name,d.name)))continue;out.push(d);if(out.length===3)break}
  if(out.length<3)return null;
  return qzMake({key:'most:'+a.id,type:'most',list:kids(a.id).map(p=>p.id),text:'Which of these has the most children in this tree?',who:[a.id],correct:a,wrong:out,
    why:`${a.name} has ${n} children. ${out.map(o=>`${o.name} has ${QZ.kc(o.id)}`).join(', ')}.`});
}
function qzGen(){
  const a=qzPick(QZ.pool.filter(p=>p.parents.length)), g=QZ.gen[a.id]+1;if(g<3)return null;
  const wrong=qzNums(g,2);if(!wrong)return null;const root=BY[rootId()];
  return qzMake({key:'gen:'+a.id,type:'gen',text:`In which generation is ${a.name}?`,ctx:[`${root.name} is generation 1, his or her children are generation 2, and so on.`].filter(Boolean).join('\n'),who:[a.id],correct:g,wrong,
    why:`${a.name} is in generation ${g}.`});
}
function qzRoot(){
  const r=BY[rootId()];if(QZ.sec||!r||!QZ.uniq(r))return null;const wrong=qzDistract(r,()=>false,3,3);   /* the top has few men near him, so the wrong ones may be a few generations down */if(!wrong)return null;
  return qzMake({key:'root',type:'root',text:'Who is at the top of this tree, the one everyone descends from or married into?',correct:r,wrong,why:`${r.name} is the first person of the tree.`});
}
function qzOdd(){
  const a=qzPick(QZ.pool.filter(p=>QZ.kc(p.id)>=3)); if(!a)return null;
  const v=qzPick(['m','f']), w=v==='m'?'son':'daughter', mine=kids(a.id), ks=qzShuffle(mine.filter(k=>k.g===v&&QZ.uniq(k)));
  const three=[];for(const k of ks){if(three.some(o=>qzSimilar(o.name,k.name)))continue;three.push(k);if(three.length===3)break}
  if(three.length<3)return null;
  const g=QZ.gen[three[0].id], odd=qzShuffle(QZ.pool.filter(d=>d.g===v&&QZ.gen[d.id]===g&&!mine.some(k=>k.id===d.id)&&!d.parents.includes(a.id)&&!a.spouses.some(s=>d.parents.includes(s))&&!three.some(o=>qzSimilar(o.name,d.name))))[0];
  if(!odd)return null;
  return qzMake({key:'odd:'+v+':'+a.id,type:'odd',list:mine.filter(k=>k.g===v).map(p=>p.id),text:`Which of these is not a ${w} of ${a.name}?`,ctx:[`Three of them are ${w}s of ${a.name}. One is not.`].filter(Boolean).join('\n'),who:[a.id],correct:odd,wrong:three,
    why:`${odd.name} is not a ${w} of ${a.name}. The ${w}s in this tree include ${three.map(k=>k.name).join(', ')}.`});
}

/* ---- the round ---- */
const QZ_TYPES=[
  ...QZ_SPECS.map(s=>({id:s.id,fam:'rel',w:1,make:qzRelMake(s)})),
  {id:'spouse',fam:'rel',w:1.5,make:qzSpouse},{id:'gfpat',fam:'rel',w:.7,make:qzGrand('pat')},{id:'gfmat',fam:'rel',w:.7,make:qzGrand('mat')},
  {id:'what',fam:'word',w:3,make:qzWhat},{id:'wm',fam:'word',w:1.5,make:qzWordMeans},{id:'wf',fam:'word',w:1.5,make:qzWordFor},
  {id:'mid',fam:'count',w:2,make:qzMid},{id:'first',fam:'count',w:2,make:qzFirst},{id:'kids',fam:'count',w:3,make:qzKids},
  {id:'most',fam:'struct',w:1.5,make:qzMost},{id:'gen',fam:'struct',w:1.5,make:qzGen},{id:'root',fam:'struct',w:.3,make:qzRoot},{id:'odd',fam:'struct',w:1.5,make:qzOdd}
];
const qzWeighted=a=>{let t=a.reduce((s,x)=>s+x.w,0)*qzRand(),i=0;for(;i<a.length-1;i++){t-=a[i].w;if(t<0)break}return a[i]};
function qzLoad(){
  let s={};try{s=JSON.parse(localStorage.getItem(QUIZ_KEY)||'{}')||{}}catch(e){}
  return {seen:Array.isArray(s.seen)?s.seen.filter(k=>typeof k==='string').slice(-QUIZ_MEMORY):[],streak:+s.streak||0,last:/^\d{4}-\d{2}-\d{2}$/.test(s.last||'')?s.last:'',best5:+s.best5||0,rounds:+s.rounds||0};
}
/* Five questions. First choice: none of the last 300 asked, one of each type at first, a varied mix, nobody twice in one round.
   If the tree is too small for that, the rules are relaxed step by step so a round is still made. */
function qzBuild(have=[],upto=QUIZ_LEN,pid=''){   /* the Daily quiz Worker makes one question per request, passing in the ones made so far */
  QZ=qzPrep(pid?qzSection(pid):null);
  const seen=new Set(qzLoad().seen), qs=have.slice(), keys=new Set(qs.map(q=>q.key)), used=new Set(qs.flatMap(q=>q.who)), nT={}, nF={}, CAP={rel:3,word:1,count:1,struct:1};
  qs.forEach(q=>{nT[q.type]=(nT[q.type]||0)+1;nF[q.fam]=(nF[q.fam]||0)+1});
  for(let pass=0;pass<3&&qs.length<upto;pass++){
    let fails=0;
    while(qs.length<upto&&fails<250){
      const ts=QZ_TYPES.filter(t=>(nT[t.id]||0)<(pass<2?1:3)&&(pass>=2||(nF[t.fam]||0)<CAP[t.fam]));
      if(!ts.length)break;
      const t=qzWeighted(ts);let q=null;
      try{q=t.make()}catch(e){QZ_ERRORS.push(t.id+': '+e)}
      if(!q||keys.has(q.key)||(pass===0&&seen.has(q.key))||q.who.some(i=>used.has(i))){fails++;continue}
      if(!q.who.every(i=>qzPar(BY[i]))){fails++;continue}   /* everyone asked about must have parents to show */
      const two=q.who.length>1;
      q.ctx=[...q.who.map(i=>(two?BY[i].name+' – ':'')+qzPar(BY[i])),q.ctx].filter(Boolean).join('\n');
      if(q.type==='most')q.sub=q.ids.map(i=>qzPar(BY[i]));
      q.fam=t.fam;qs.push(q);keys.add(q.key);q.who.forEach(i=>used.add(i));nT[t.id]=(nT[t.id]||0)+1;nF[t.fam]=(nF[t.fam]||0)+1;
    }
  }
  return qs;
}

/* ---- the window ---- */
/* ---- Daily quiz: the Worker picks, times and marks it ---- */
const DQ_KEY=MEMBER_KEY+'-daily';
let dq=null;   /* {key, round} while the daily quiz window is in use */
const dqKey=()=>{try{return localStorage.getItem(DQ_KEY)||''}catch(e){return ''}};
const dqSecs=ms=>(ms/1000).toFixed(1)+' s';
const dqSay=(t,more='')=>{qzBody.innerHTML=`<p class="qz-lead">${esc(t)}</p>${more}`};
const dqBtn=(a,t,c='primary')=>`<button class="btn ${c} wide" type="button" data-dq="${a}">${esc(t)}</button>`;
const DQ_CUPS=[['🏆','First'],['🥈','Second'],['🥉','Third']];
const dqRow=(r,i)=>{const c=r.score>0&&DQ_CUPS[i], mine=r.pid===dq.me;   /* no cup or medal for a score of 0 */
  return `<li class="${[c?'r'+(i+1):'',mine?'me':''].join(' ').trim()}"><button type="button" data-dq="person" data-id="${esc(r.pid)}">${c?`<b role="img" aria-label="${c[1]}">${c[0]}</b>`:`<b>${i+1}</b>`}<span>${esc(r.name)}${mine?' <small>You</small>':''}</span><em>${r.score}/5</em><em>${dqSecs(r.ms)}</em></button></li>`};
async function dqHome(){
  dqSay('Loading…');
  const s=await api('/quiz/state',{body:{key:dqKey()}});
  dq.state=s;dq.me=s.me&&s.me.pid;
  const at=s.board.findIndex(r=>r.pid===dq.me), r=s.result;
  let top;
  if(r) top=`<p class="qz-score">${r.score}<small>out of 5 · ${dqSecs(r.ms)}</small></p><p class="qz-lead">Your rank today: ${at+1} of ${s.board.length}</p>`;
  else if(dq.me) top=`<p class="qz-lead">${esc(s.me.name)}, you haven’t played today. 5 questions, 1 minute, one try.</p>`+(s.about?`<p class="qz-chip">${esc(s.about)}</p>`:'')+dqBtn('start','Start');
  else{const p=myId()&&BY[myId()];top=p?`<p class="qz-lead">Play as ${esc(p.name)}? This phone will be tied to this name.</p>`+dqBtn('claim','Yes, I am '+p.name):'<p class="qz-lead">First choose your own name in the tree. Then open Daily quiz again.</p>'+dqBtn('find','Find myself')}
  qzBody.innerHTML=top
    +(s.yesterday?`<p class="qz-chip">Yesterday’s winner: ${esc(s.yesterday.name)} · ${s.yesterday.score}/5 · ${dqSecs(s.yesterday.ms)}</p>`:'')
    /* the list of players shows only after playing */
    +(r?`<h3 class="qz-h">Top 10 today</h3>`+(s.board.length?`<ol class="dq-board">${s.board.slice(0,10).map(dqRow).join('')}</ol>`:'<p>Nobody has played yet.</p>')
    +(s.board.length>10?dqBtn('all',`See all ${s.board.length} players`,'ghost'):''):'')
    +(r?`<h3 class="qz-h">Your answers</h3><ol class="qz-res">${r.answers.map(a=>`<li class="${a.ok?'ok':'bad'}"><p>${esc(a.q)}</p><p class="qz-ctx">${esc(a.ctx)}</p><b>${a.ok?'✓':'✗'} ${esc(a.right)}</b>${a.ok?'':`<p>You chose: ${esc(a.mine||'nothing')}</p>`}<p>${esc(a.why)}</p></li>`).join('')}</ol>`:'')
    +(isAdmin()&&adminKey?dqBtn('names','Release a name','ghost'):'');
  qzBody.scrollTop=0;
}
function dqShow(){
  const g=dq.round, x=g.questions[g.i];
  qzBody.innerHTML=`<p class="qz-step">Question ${g.i+1} of 5 · <span id="dqLeft"></span></p><h3 class="qz-q">${esc(x.q)}</h3><p class="qz-ctx">${esc(x.ctx)}</p><div class="qz-opts">${x.options.map((o,i)=>`<button class="qz-opt" type="button" data-dq="pick" data-i="${i}"><b>${'ABCD'[i]}</b><span>${esc(o)}${x.sub&&x.sub[i]?`<small>${esc(x.sub[i])}</small>`:''}</span></button>`).join('')}</div>`;
  dqTick();
}
function dqTick(){const el=$id('dqLeft');if(el&&dq&&dq.round)el.textContent=Math.max(0,Math.ceil((dq.round.end-Date.now())/1000))+' s left'}
async function dqSend(){
  const g=dq&&dq.round;if(!g)return;dq.round=null;clearInterval(g.timer);
  /* the time on this phone, from the questions showing to the last answer, so a slow connection does not count */
  const ms=g.picks.length===5?Date.now()-(g.end-g.limit):undefined;
  const send=()=>api('/quiz/submit',{body:{key:dqKey(),day:g.day,picks:g.picks,ms}});
  dqSay('Checking your answers…');
  try{await send().catch(send);await dqHome()}catch(e){dqSay(e.message,dqBtn('home','Try again'))}
}
async function dqAct(a,b){
  if(a==='find'){quizDlg.close();$id('mMe').click();return}
  if(a==='person'){quizDlg.close();if(BY[b.dataset.id])go(b.dataset.id);return}
  if(a==='pick'){const g=dq.round;if(!g)return;g.picks[g.i]=+b.dataset.i;if(++g.i<5)dqShow();else await dqSend();return}
  if(a==='all'){qzBody.innerHTML=dqBtn('home','Back','ghost')+`<ol class="dq-board">${dq.state.board.map(dqRow).join('')}</ol>`;return}
  if(a==='home')return dqHome();
  if(a==='claim'){const r=await api('/quiz/claim',{body:{pid:myId(),code:member?member.code:''}});localStorage.setItem(DQ_KEY,r.key);return dqHome()}
  if(a==='start'){
    b.disabled=true;
    dqSay('Getting your questions ready…');
    let r={more:true};for(let n=0;r.more&&n<8;n++)r=await api('/quiz/start',{body:{key:dqKey()}});
    if(!r.questions)throw new Error('The quiz could not be made. Please try later.');
    if(!dq||!quizDlg.open)return;
    dq.round={...r,i:0,picks:[],end:Date.now()+r.limit};
    dq.round.timer=setInterval(()=>{dqTick();if(dq&&dq.round&&Date.now()>=dq.round.end)dqSend()},250);
    return dqShow();
  }
  if(a==='names'||a==='release'){
    if(a==='release'&&!confirm('Release this name? The next phone to claim it gets it.'))return;
    const r=await api('/admin/quiz',a==='release'?{admin:true,body:{pid:b.dataset.id}}:{admin:true,method:'GET'});
    qzBody.innerHTML=dqBtn('home','Back','ghost')+(r.claims.map(c=>`<button class="btn ghost wide" type="button" data-dq="release" data-id="${esc(c.pid)}">Release ${esc(c.name)}</button>`).join('')||'<p>No names are claimed.</p>');
  }
}
function openDaily(){
  menu.close();dq={};$id('qzTitle').textContent='Daily quiz';quizDlg.showModal();
  dqHome().catch(e=>dqSay(e.message,dqBtn('home','Try again')));
}
qzBody.addEventListener('click',e=>{const b=e.target.closest('[data-dq]');if(b&&dq)dqAct(b.dataset.dq,b).catch(x=>dqSay(x.message,dqBtn('home','Back')))});
quizDlg.addEventListener('close',()=>{if(dq&&dq.round)dqSend()});   /* closing half way sends what was chosen */
document.addEventListener('click',e=>{if(e.target.closest('[data-daily]'))openDaily()});
$id('mDaily').onclick=openDaily;$id('mDaily').hidden=!WORKER_URL;

boot().then(relFromHash);
