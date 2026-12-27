/* Qom-i-ITOO Vessu: suggestions relay (Cloudflare Worker)

   What it does
   - Family members who have a personal code can send a suggestion (add a person or edit details).
   - Guests (no code) can send one too, giving a name. Their suggestions are limited per day and per
     device, and wait for approval in the same way. Guests have no history.
   - Suggestions wait in a private pending list (Workers KV). They never touch the family tree.
   - A member can also save which person in the tree they are ("Who are you?"), so the site opens on them on any device.
   - Only the admin (who knows ADMIN_KEY) can read the pending list, manage member codes, and remove
     a suggestion after approving or rejecting it. Approving is done in the site, which saves the change
     to data/tree.json on GitHub with the admin's own GitHub token. This Worker never sees that token.

   Setup (see worker/SETUP.md)
   - KV namespace bound as:   KV
   - Variable:                SITE_ORIGIN  (for example https://aijazitou.github.io)
   - Secret:                  ADMIN_KEY    (a long phrase only you know)
*/

const MAX_BODY = 30000;          /* bytes: a suggestion is only text, so this is generous */
const MAX_PER_MEMBER = 20;       /* pending suggestions one member may have at a time */
const MAX_PENDING = 300;         /* pending suggestions in total */
const MAX_GUEST_PENDING = 150;   /* pending guest suggestions at a time */
const MAX_GUEST_PER_DAY = 30;    /* guest suggestions one device (address) may send per day */
const MAX_GUEST_ALL_DAY = 150;   /* guest suggestions from everyone per day: keeps the free KV write limit for the admin */
const KEEP_DAYS = 90;            /* an unreviewed suggestion disappears after this long */
const ALPHABET = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';   /* no look-alike letters or digits */
const ID = /^[\w-]{1,60}$/;

const cors = (env, req) => {
  const o = req.headers.get('Origin');
  return {
    'Access-Control-Allow-Origin': o && o === env.SITE_ORIGIN ? o : (env.SITE_ORIGIN || 'null'),
    'Access-Control-Allow-Headers': 'Content-Type, X-Admin-Key, Authorization',
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Max-Age': '86400',
    'Vary': 'Origin'
  };
};
const reply = (env, req, data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { 'Content-Type': 'application/json', ...cors(env, req) } });

const same = (a, b) => {                       /* compare two secrets without leaking where they differ */
  a = String(a || ''); b = String(b || '');
  let d = a.length ^ b.length;
  for (let i = 0; i < Math.max(a.length, b.length); i++) d |= (a.charCodeAt(i) || 0) ^ (b.charCodeAt(i) || 0);
  return d === 0;
};
const isAdmin = (env, req) => !!env.ADMIN_KEY && same(req.headers.get('X-Admin-Key'), env.ADMIN_KEY);
const normCode = c => String(c || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
const prettyCode = c => c.slice(0, 5) + '-' + c.slice(5);
/* A member's id stays the same when the code is reset, so the history follows the person.
   Codes made before ids existed get one worked out from the code itself. */
const midOf = async (code, meta) => (meta && meta.mid) || Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(code))).slice(0, 8), x => x.toString(16).padStart(2, '0')).join('');
async function history(env, prefix) {          /* approved suggestions, newest first */
  const out = [];
  let cursor;
  do {
    const l = await env.KV.list({ prefix, cursor });
    for (const k of l.keys) if (k.metadata) out.push({ mid: k.name.split(':')[1], id: k.name.split(':')[2], name: k.metadata.name, title: k.metadata.title, at: k.metadata.at });
    cursor = l.list_complete === false ? l.cursor : undefined;
  } while (cursor);
  return out.sort((a, b) => b.at.localeCompare(a.at));
}
/* what one approval changed: old and new values, kept in the entry itself */
const changes = a => (Array.isArray(a) ? a : []).slice(0, 20).map(c => ({ f: str(c && c.f, 40), old: str(c && c.old, 8000), new: str(c && c.new, 8000), note: str(c && c.note, 100) })).filter(c => c.f);
async function detail(env, mid, id) {
  if (!ID.test(String(mid)) || !ID.test(String(id))) return [];
  try { const v = JSON.parse(await env.KV.get('h:' + mid + ':' + id)); return Array.isArray(v) ? v : []; } catch (e) { return []; }
}
/* guest limits: a counter per device and per day. The address is only kept as a short hash, for one to two days. */
async function guestLimit(env, req) {
  const day = new Date().toISOString().slice(0, 10);
  const ip = req.headers.get('CF-Connecting-IP') || 'unknown';
  const h = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode('g' + ip))).slice(0, 8), x => x.toString(16).padStart(2, '0')).join('');
  const keys = [['r:' + h + ':' + day, MAX_GUEST_PER_DAY], ['r:all:' + day, MAX_GUEST_ALL_DAY]];
  const counts = await Promise.all(keys.map(async ([k]) => parseInt(await env.KV.get(k), 10) || 0));
  if (counts[0] >= MAX_GUEST_PER_DAY) return 'You have sent many suggestions today. Please try again tomorrow.';
  if (counts[1] >= MAX_GUEST_ALL_DAY) return 'Too many suggestions were sent today. Please try again tomorrow.';
  await Promise.all(keys.map(([k], i) => env.KV.put(k, String(counts[i] + 1), { expirationTtl: 2 * 86400 })));
  return '';
}
const newCode = () => {
  const b = crypto.getRandomValues(new Uint8Array(10));
  return Array.from(b, x => ALPHABET[x % ALPHABET.length]).join('');
};

/* ---------- checking a suggestion ---------- */
const str = (v, max) => (typeof v === 'string' ? v.trim().slice(0, max) : '');
const year = v => {                                    /* null = empty, undefined = not a valid year */
  if (v === null || v === undefined || v === '') return null;
  const n = Number(v);
  return Number.isInteger(n) && n >= 1000 && n <= new Date().getFullYear() ? n : undefined;
};
const ids = (a, max) => Array.isArray(a) ? [...new Set(a.filter(x => typeof x === 'string' && ID.test(x)))].slice(0, max) : [];

/* a link between people who are already in the tree: no details, so no year of birth is needed */
function checkLink(p) {
  const one = v => (typeof v === 'string' && ID.test(v) ? v : null);
  if (p.rel === 'spouse') {
    const a = one(p.a), b = one(p.b);
    if (!a || !b || a === b) return { error: 'Choose two different people.' };
    return { value: { type: 'link', rel: 'spouse', a, b } };
  }
  if (p.rel === 'parents') {
    const child = one(p.child), parents = ids(p.parents, 2);
    if (!child || !parents.length || parents.includes(child)) return { error: 'Choose a person and a parent.' };
    return { value: { type: 'link', rel: 'parents', child, parents } };
  }
  return { error: 'Unknown kind of link.' };
}

function check(p) {
  if (!p || typeof p !== 'object') return { error: 'Nothing was sent.' };
  if (p.type === 'link') return checkLink(p);
  if (p.type !== 'add' && p.type !== 'edit') return { error: 'Unknown kind of suggestion.' };
  /* photos are not accepted: only the fields listed below are copied */
  const d = p.data || {};
  const name = str(d.name, 100);
  if (!name) return { error: 'Enter a name.' };
  const born = year(d.born), died = year(d.died);
  if (born === undefined || died === undefined) return { error: 'A year must be four digits and not in the future. If you are not sure of the year of birth, enter an approximate year.' };
  if (born === null) return { error: 'Please enter the year of birth. It is never shown on the site and is used only to keep the family in chronological order. If you are not sure, enter an approximate year.' };
  if (born !== null && died !== null && died < born) return { error: 'The year of death can’t be before the year of birth.' };
  const data = {
    name, g: d.g === 'f' ? 'f' : 'm', born, died, deceased: !!d.deceased,
    bio: str(d.bio, 5000), place: str(d.place, 100), diedPlace: str(d.diedPlace, 100), job: str(d.job, 100),
    parents: ids(d.parents, 2), spouses: ids(d.spouses, 6)
  };
  let id = null;
  if (p.type === 'edit') {
    id = str(p.id, 60);
    if (!ID.test(id)) return { error: 'Missing person to edit.' };
  } else if (!data.parents.length && !data.spouses.length) {
    /* a new person must be a son or daughter (father or mother already in the tree) or a spouse.
       A new father or mother is never added: parents are linked from people already in the tree. */
    return { error: 'A new person must be a son or daughter of someone in the tree, or a spouse.' };
  }
  return { value: { type: p.type, id, data, ctx: {} } };
}

/* ---------- Daily quiz (D1 database bound as DB) ---------- */
/* QUIZ ENGINE START: made by tools/build_worker.py from tree.html. Do not edit by hand. */
function quizMaker(people){
let P=[],BY={};const qzLoad=()=>({seen:[]});
const yr=v=>{const n=parseInt(v,10);return Number.isFinite(n)?n:null};
function norm(p){
  return {id:String(p.id), name:String(p.name||'Unnamed'), g:p.g==='f'?'f':'m',
    born:yr(p.born), died:yr(p.died), deceased:p.deceased!=null?!!p.deceased:p.died!=null,
    parents:Array.isArray(p.parents)?p.parents.filter(Boolean):[],
    spouses:Array.isArray(p.spouses)?p.spouses.filter(Boolean):(p.spouse?[p.spouse]:[]),
    bio:String(p.bio||''), photo:p.photo||null,
    ...(Array.isArray(p.birth)&&p.birth.length?{birth:p.birth.filter(Boolean).slice(0,2)}:{}),   /* birth parents of an adopted child */
    ...(p.adopted===true?{adopted:true}:{}),   /* older mark, turned into adoptedBy on load */
    ...(Array.isArray(p.adoptedBy)&&p.adoptedBy.length?{adoptedBy:p.adoptedBy.filter(Boolean).slice(0,2)}:{}),   /* which parents adopted this person */
    ...(Array.isArray(p.ex)&&p.ex.length?{ex:p.ex.filter(Boolean)}:{}),   /* former husbands or wives (divorced) */
    ...(p.apart===true?{apart:true}:{}),   /* both parents are listed but are no longer married */
    ...(/^\d{4}-\d{2}-\d{2}$/.test(p.added||'')?{added:p.added}:{})};   /* the day a person was added: only for people added from now on */
}
const isEx=(a,b)=>!!a&&!!b&&!!(a.ex||[]).includes(b.id);
const isApart=p=>p.parents.length===2&&isEx(BY[p.parents[0]],BY[p.parents[1]]);
const TOKEN_KEY='itoo-dev-admin-token', OLD_KEY='itoo-family-tree-v2', KEY_KEY='itoo-dev-admin-key', MEMBER_KEY='itoo-dev-member';
/* Address of the suggestions Worker on Cloudflare (see worker/SETUP.md). Leave empty to switch suggestions off. */
let token='';try{token=localStorage.getItem(TOKEN_KEY)||''}catch(e){}
let member=null;try{const m=JSON.parse(localStorage.getItem(MEMBER_KEY)||'null');if(m&&m.code)member=m}catch(e){}
const isAdmin=()=>!!token;
let dirty=false, chain=Promise.resolve();
const kids=id=>P.filter(c=>c.parents.includes(id));
const gone=p=>p.deceased;
const first=p=>p.name.split(' ')[0];
function descendants(id){const out=new Set(),q=[id];while(q.length){const c=q.pop();kids(c).forEach(k=>{if(!out.has(k.id)){out.add(k.id);q.push(k.id)}})}return out}
function genMap(){
  const g={};
  const get=(p,seen)=>{
    if(g[p.id]!=null) return g[p.id];
    if(seen.has(p.id)) return 0; seen.add(p.id);
    const ps=p.parents.map(i=>BY[i]).filter(Boolean);
    let v;
    if(ps.length) v=Math.max(...ps.map(x=>get(x,seen)))+1;
    else{const sp=[...p.spouses,...(p.ex||[])].map(i=>BY[i]).find(s=>s&&s.parents.length); v=sp?get(sp,seen):0}
    return g[p.id]=v;
  };
  P.forEach(p=>get(p,new Set()));
  return g;
}
const byBorn=(a,b)=>(a.born??9999)-(b.born??9999)||a.name.localeCompare(b.name);
const rootId=()=>{if(!P.length)return null;const g=genMap();return [...P].sort((a,b)=>g[a.id]-g[b.id]||byBorn(a,b))[0].id};
const adminYears=p=>isAdmin()?[p.born!=null?'Born '+p.born:'',p.died!=null?'Died '+p.died:''].filter(Boolean).join(' · '):'';
const sub=p=>[gone(p)?'Passed away':'',adminYears(p)].filter(Boolean).join(' · ');
const when=iso=>{const d=new Date(iso);return isNaN(d)?'':d.toLocaleDateString(undefined,{day:'numeric',month:'short'})};
const names=list=>list.slice(0,3).map(p=>p.name).join(', ')+(list.length>3?' and '+(list.length-3)+' more':'');
const sexed=(p,m,f)=>p.g==='f'?f:m;
const greats=n=>'great-'.repeat(Math.max(0,n));
const ordinal=n=>['','first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth'][n]||n+'th';
/* every ancestor (and the person) with the steps to reach them */
const UL=new Map();const upLines=a=>UL.get(a)||UL.set(a,upLines0(a)).get(a);
function upLines0(id){
  const m=new Map([[id,[id]]]), q=[id];
  while(q.length){const x=q.shift();for(const y of BY[x].parents)if(BY[y]&&!m.has(y)){m.set(y,[...m.get(x),y]);q.push(y)}}
  return m;
}
/* Kashmiri names: the Kashmiri word first, the English in brackets. A relation with no Kashmiri word shows the English only. */
const kd=(ks,en)=>ks?`${ks} (${en})`:en;
/* what b is to a by blood, or null. term: English word; ks: Kashmiri word ('' if none); en: English for the brackets; k: key used for in-law words */
function blood(a,b){
  const A=upLines(a), B=upLines(b);let best=null;
  for(const [c,up] of A){const down=B.get(c);if(down&&(!best||up.length+down.length<best.up.length+best.down.length))best={up,down}}
  if(!best)return null;
  const x=best.up.length-1, y=best.down.length-1, p=BY[b], M=p.g!=='f';
  const line=(n,word)=>n===1?word:greats(n-2)+'grand'+word;
  let term,ks='',en='',k='';
  if(!x&&!y)return null;
  else if(!x){
    term=line(y,sexed(p,'son','daughter'));
    if(y===1){ks=sexed(p,'Nechuv','Koor');k=sexed(p,'son','daughter')}
    else if(y===2)ks='Zur';
  }
  else if(!y){
    term=line(x,sexed(p,'father','mother'));
    if(x===1){ks=sexed(p,'Mol','Moj');k=sexed(p,'father','mother')}
    else if(x===2)ks=sexed(p,'Bidibab','Naien');
    else if(x===3)ks=sexed(p,'Badih Bidibab','Badih Naien');
    else ks='Jad';
  }
  else if(x===1&&y===1){
    const pa=BY[a].parents, pb=p.parents;
    term=(pa.length===2&&pb.length===2&&pa.filter(i=>pb.includes(i)).length===1?'half-':'')+sexed(p,'brother','sister');
    ks=sexed(p,'Boi','Beni');k=sexed(p,'brother','sister');
  }
  else if(x===1){
    term=(y>2?greats(y-3)+'grand':'')+sexed(p,'nephew','niece');
    if(y===2){const sis=BY[best.down[1]].g==='f';ks=sis?sexed(p,'Benthir','Benz'):sexed(p,'Baapethir','Baavzi');en=(sis?'sister’s ':'brother’s ')+sexed(p,'son','daughter')}
  }
  else if(y===1){
    term=greats(x-2)+sexed(p,'uncle','aunt');
    if(x===2){const mo=BY[best.up[1]].g==='f';ks=M?(mo?'Maam':'Petir'):(mo?'Maas':'Pof');k=ks.toLowerCase();en=(mo?'mother’s ':'father’s ')+sexed(p,'brother','sister')}
    else if(x===3&&BY[best.up[2]].g!=='f'){ks='Bidibab sund '+sexed(p,'Boi','Beni');en='grandfather’s '+sexed(p,'brother','sister')}
  }
  else{
    const r=Math.abs(x-y);term=ordinal(Math.min(x,y)-1)+' cousin'+(r?' ('+(['','one','two','three','four','five'][r]||r)+' generation'+(r>1?'s':'')+' apart)':'');
    if(x===2&&y===2){
      const mo=BY[best.up[1]].g==='f', sis=BY[best.down[1]].g==='f';
      ks=(mo?(sis?'Maas':'Maam'):(sis?'Pof':'Pi'))+(M?'tur Boi':'tir Beni');
      en='first cousin, '+(mo?'mother’s ':'father’s ')+(sis?'sister’s ':'brother’s ')+sexed(p,'son','daughter');
    }
  }
  return {term,ks,en:en||term,k,path:[...best.up,...best.down.slice(0,-1).reverse()]};
}
/* shortest chain through any family link, for people connected only by marriage */
function linkPath(a,b){
  const seen=new Map([[a,[a]]]), q=[a];
  while(q.length){
    const x=q.shift();if(x===b)return seen.get(x);
    const path=seen.get(x),from=path[path.length-2];
    const up=isApart(BY[x])&&BY[x].parents.includes(from)?[]:BY[x].parents;   /* never step from one divorced parent to the other */
    for(const y of [...up,...BY[x].spouses,...kids(x).map(k=>k.id)])if(BY[y]&&!seen.has(y)){seen.set(y,[...seen.get(x),y]);q.push(y)}
  }
  return null;
}
/* words for the relatives of a husband or wife: s is the husband or wife, k what the person is to them */
const inLawKs=(s,k)=>({father:'Hehribab',mother:'Hash',brother:s.g==='f'?'Hehar':'Drui',sister:s.g==='f'?'Saal':'Zaam'})[k]||'';
/* words for the husband or wife of a blood relative: k what the relative is to me, g the gender of the husband or wife */
const spouseKs=(k,g)=>{const m={son:['Nosh','f'],daughter:['Zaamtur','m'],brother:['Bayikakin','f'],sister:['Baimi','m'],petir:['Pechin','f'],pof:['Pofuv','m'],maam:['Maamin','f'],maas:['Maasuv','m']}[k];return m&&m[1]===(g==='f'?'f':'m')?m[0]:''};
function relation(a,b){
  const A=BY[a].name, B=BY[b].name, say=t=>`${B} is ${A}’s ${t}.`;
  if(BY[a].spouses.includes(b))return {text:say(kd(sexed(BY[b],'Khaandaar','Khaandaarin'),sexed(BY[b],'husband','wife'))),path:[a,b]};
  const r=blood(a,b);if(r)return {text:say(kd(r.ks,r.en)),path:r.path};
  for(const s of BY[a].spouses){const t=BY[s]&&blood(s,b);if(t){
    const sp=sexed(BY[s],'husband','wife'), ks=inLawKs(BY[s],t.k);
    return {text:ks?say(kd(ks,sp+'’s '+t.term)):`${B} is the ${t.term} of ${A}’s ${sp}, ${BY[s].name}.`,path:[a,...t.path]}}}
  for(const c of kids(a))for(const cs of c.spouses)if(BY[cs]&&BY[cs].parents.includes(b))   /* the parents of my son's wife or my daughter's husband */
    return {text:say(kd('Soni','parent of '+sexed(c,'son’s','daughter’s')+' '+sexed(BY[cs],'husband','wife'))),path:[a,c.id,cs,b]};
  for(const s of BY[b].spouses){const t=BY[s]&&blood(a,s);if(t){
    const ks=spouseKs(t.k,BY[b].g), sp=sexed(BY[b],'husband','wife');
    return {text:ks?say(kd(ks,t.en+'’s '+sp)):`${B} is the ${sp} of ${A}’s ${t.term}, ${BY[s].name}.`,path:[...t.path,b]}}}
  for(const w of BY[a].spouses)for(const s of BY[b].spouses){const t=BY[w]&&BY[s]&&blood(w,s);   /* wife's sister's husband, husband's brother's wife */
    if(t&&t.k==='sister'&&BY[w].g==='f'&&BY[b].g!=='f')return {text:say(kd('Sajuv','wife’s sister’s husband')),path:[a,...t.path,b]};
    if(t&&t.k==='brother'&&BY[w].g!=='f'&&BY[b].g==='f')return {text:say(kd('Dirikaakin','husband’s brother’s wife')),path:[a,...t.path,b]};}
  const path=linkPath(a,b);
  return path?{text:`${A} and ${B} are connected through marriage.`,path}:{text:`No connection is recorded between ${A} and ${B}.`,path:[]};
}
const QUIZ_KEY=MEMBER_KEY+'-quiz', QUIZ_LEN=5, QUIZ_MEMORY=300;   /* QUIZ_KEY is built from MEMBER_KEY, so dev and live stay apart */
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
P=people.map(norm);BY=Object.fromEntries(P.map(p=>[p.id,p]));
return {make:(have,pid)=>({qs:qzBuild(have,have.length+1,pid),errors:QZ_ERRORS}),about:qzAbout};
}
/* the family links worked out for one request are kept for the next ones, while the tree is the same */
let QM=null,QMfor=null;
function quizEngine(people){if(QMfor!==people){QM=quizMaker(people);QMfor=people}return QM}
/* QUIZ ENGINE END */
const LIMIT = 60000, GRACE = 5000;
/* the page's own time, if it is believable (at least 2 s, never more than the Worker measured). Older pages send none. */
const quizTime = (sent, took) => Math.min(Number.isInteger(sent) && sent >= 2000 ? sent : took, took, LIMIT);
const dayOf = t => new Date(t - 2.5 * 3600000).toISOString().slice(0, 10);   /* a new quiz at 8:00 AM India time */
let ready = false, tree = null, treeAt = 0;
async function people(env) {
  if (!tree || Date.now() - treeAt > 60000) {
    tree = JSON.parse((await treeRow(env)).data); treeAt = Date.now();
  }
  return tree;
}
const q = (env, sql, ...a) => env.DB.prepare(sql).bind(...a);
async function setup(env) {
  if (ready) return;
  await env.DB.batch([
    q(env, 'CREATE TABLE IF NOT EXISTS claims (pid TEXT PRIMARY KEY, key TEXT, name TEXT, mid TEXT)'),
    q(env, 'CREATE TABLE IF NOT EXISTS tries (day TEXT, pid TEXT, name TEXT, start INTEGER, qs TEXT, picks TEXT, score INTEGER, ms INTEGER, PRIMARY KEY (day, pid))')
  ]);
  ready = true;
}
/* most right first, then the shortest time, then whoever started first. A quiz never sent counts as 0 in the full time. */
const ranked = async (env, day) => (await q(env, 'SELECT pid, name, COALESCE(score,0) score, COALESCE(ms,?2) ms FROM tries WHERE day=?1 AND start IS NOT NULL ORDER BY 3 DESC, 4, start', day, LIMIT).all()).results;
const result = t => ({ score: t.score || 0, ms: t.ms == null ? LIMIT : t.ms,
  answers: JSON.parse(t.qs).map((x, i) => ({ q: x.text, ctx: x.ctx, right: x.options[x.ans], mine: x.options[JSON.parse(t.picks || '[]')[i]] || '', ok: JSON.parse(t.picks || '[]')[i] === x.ans, why: x.why })) });
async function quiz(env, req, path, body) {
  if (!env.DB || !env.TREE_URL) return reply(env, req, { error: 'The daily quiz is not set up yet.' }, 500);
  await setup(env);
  const say = (d, s) => reply(env, req, d, s);
  const now = Date.now(), day = dayOf(now);
  const me = body.key ? await q(env, 'SELECT pid, name FROM claims WHERE key=?', String(body.key)).first() : null;
  const mine = me && await q(env, 'SELECT * FROM tries WHERE day=? AND pid=?', day, me.pid).first();
  if (path === '/quiz/state') {
    const y = (await ranked(env, dayOf(now - 86400000)))[0];
    return say({ ok: true, day, me, about: me ? await people(env).then(p => quizEngine(p).about(me.pid)).catch(() => '') : '', result: mine && mine.start ? result(mine) : null, board: await ranked(env, day), yesterday: y && y.score ? y : null });
  }
  if (path === '/quiz/claim') {
    const p = (await people(env)).find(x => x.id === body.pid);
    if (!p || p.deceased || p.died) return say({ error: 'Only living people in the tree can play.' }, 400);
    let mid = '';
    const code = normCode(body.code);
    if (code) { const r = await env.KV.getWithMetadata('c:' + code); if (r.value) mid = await midOf(code, r.metadata); }
    const key = crypto.randomUUID();
    await q(env, 'INSERT OR IGNORE INTO claims VALUES (?,?,?,?)', p.id, key, p.name, mid).run();
    if (mid) await q(env, 'UPDATE claims SET key=? WHERE pid=? AND mid=?', key, p.id, mid).run();   /* a member can move to a new phone */
    const c = await q(env, 'SELECT key FROM claims WHERE pid=?', p.id).first();
    return c.key === key ? say({ ok: true, key }) : say({ error: 'This name is already used on another phone. Ask the admin to release it.' }, 409);
  }
  if (!me) return say({ error: 'Please choose your name again.', again: true }, 401);
  if (path === '/quiz/start') {
    /* one question is made per request, to stay inside the free plan's processing limit. The clock starts only when all five are ready. */
    if (mine && mine.start) return say({ error: 'You have already played today.' }, 409);
    let made = mine ? JSON.parse(mine.qs) : [];
    if (made.length < 5) {
      const next = quizEngine(await people(env)).make(made, me.pid).qs;
      if (next.length === made.length) return say({ error: 'The quiz could not be made. Please try later.' }, 500);
      await q(env, 'INSERT INTO tries (day,pid,name,qs) VALUES (?,?,?,?) ON CONFLICT(day,pid) DO UPDATE SET qs=excluded.qs WHERE start IS NULL', day, me.pid, me.name, JSON.stringify(next)).run();
      return say({ ok: true, more: true, made: next.length });
    }
    const r = await q(env, 'UPDATE tries SET start=? WHERE day=? AND pid=? AND start IS NULL', Date.now(), day, me.pid).run();
    if (!r.meta.changes) return say({ error: 'You have already played today.' }, 409);
    return say({ ok: true, day, limit: LIMIT, questions: made.map(x => ({ q: x.text, ctx: x.ctx, options: x.options, sub: x.sub })) });
  }
  if (path === '/quiz/submit') {
    const d = String(body.day), t = await q(env, 'SELECT * FROM tries WHERE day=? AND pid=?', d, me.pid).first();
    if (!t || !t.start) return say({ error: 'Start the quiz first.' }, 400);
    if (t.score == null) {
      const took = now - t.start, late = took > LIMIT + GRACE;
      const picks = JSON.stringify(late || !Array.isArray(body.picks) ? [] : body.picks.slice(0, 5));
      const score = JSON.parse(t.qs).filter((x, i) => JSON.parse(picks)[i] === x.ans).length;
      await q(env, 'UPDATE tries SET picks=?, score=?, ms=? WHERE day=? AND pid=? AND score IS NULL', picks, score, quizTime(body.ms, took), d, me.pid).run();
    }
    return say({ ok: true });
  }
  return say({ error: 'Not found.' }, 404);
}

/* ---------- the family tree, kept in D1 ---------- */
async function treeRow(env) {
  await env.DB.batch([
    q(env, 'CREATE TABLE IF NOT EXISTS trees (id TEXT PRIMARY KEY, ver INTEGER, data TEXT, at TEXT)'),
    q(env, 'CREATE TABLE IF NOT EXISTS tree_old (id TEXT, ver INTEGER, data TEXT, at TEXT)')
  ]);
  const read = () => q(env, "SELECT ver, data FROM trees WHERE id='itoo'").first();
  let row = await read();
  if (!row) {                                  /* first use: copy data/tree.json in */
    const r = await fetch(env.TREE_URL + '?v=' + Date.now());
    if (!r.ok) throw new Error('no tree');
    const j = await r.json();
    await q(env, "INSERT OR IGNORE INTO trees VALUES ('itoo', 1, ?, ?)", JSON.stringify(j.people || j), new Date().toISOString()).run();
    row = await read();
  }
  return row;
}
async function saveTree(env, req, body) {
  const list = body.people;
  if (!Array.isArray(list) || !list.length || !list.every(p => p && ID.test(p.id))) return reply(env, req, { error: 'That is not a family tree.' }, 400);
  const row = await treeRow(env), old = JSON.parse(row.data);
  if (old.length >= 20 && list.length < old.length / 2) return reply(env, req, { error: 'This would remove more than half of the people, so it was stopped.' }, 400);
  const done = await env.DB.batch([
    q(env, "INSERT INTO tree_old SELECT id, ver, data, at FROM trees WHERE id='itoo' AND ver=?", body.ver),
    q(env, "UPDATE trees SET ver=ver+1, data=?, at=? WHERE id='itoo' AND ver=?", JSON.stringify(list), new Date().toISOString(), body.ver)
  ]);
  if (!done[1].meta.changes) return reply(env, req, { error: 'The tree changed. Try again.' }, 409);
  await q(env, "DELETE FROM tree_old WHERE id='itoo' AND ver<=?", body.ver - 100).run();
  return reply(env, req, { ok: true, ver: body.ver + 1 });
}

/* ---------- Google sign-in (owner and admins) and photos, in D1 ---------- */
const CLIENT_ID = '396629349659-csbvj1b1o4dlmojj0u4c252jo0gogdcr.apps.googleusercontent.com';
const DAYS30 = 30 * 86400000;
const hex = async s => Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s))), x => x.toString(16).padStart(2, '0')).join('');
const unb64 = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
async function authSetup(env) {
  await env.DB.batch([
    q(env, 'CREATE TABLE IF NOT EXISTS tree_admins (email TEXT PRIMARY KEY)'),
    q(env, 'CREATE TABLE IF NOT EXISTS tree_sessions (hash TEXT PRIMARY KEY, email TEXT, exp INTEGER)'),
    q(env, 'CREATE TABLE IF NOT EXISTS tree_photos (name TEXT PRIMARY KEY, data TEXT)')
  ]);
}
/* returns the verified email address, or null */
async function googleEmail(token) {
  try {
    const [h, p, sig] = String(token).split('.');
    const read = x => JSON.parse(new TextDecoder().decode(unb64(x)));
    const head = read(h), c = read(p);
    const { keys } = await (await fetch('https://www.googleapis.com/oauth2/v3/certs')).json();
    const jwk = keys.find(k => k.kid === head.kid);
    if (!jwk || head.alg !== 'RS256') return null;
    const key = await crypto.subtle.importKey('jwk', jwk, { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['verify']);
    if (!await crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, unb64(sig), new TextEncoder().encode(h + '.' + p))) return null;
    if (c.aud !== CLIENT_ID || !['accounts.google.com', 'https://accounts.google.com'].includes(c.iss)) return null;
    if (!(c.exp * 1000 > Date.now()) || !(c.email_verified === true || c.email_verified === 'true')) return null;
    return String(c.email).toLowerCase();
  } catch (e) { return null; }
}
/* the role is looked up on every request, so removing an admin takes effect at once */
async function roleOf(env, email) {
  if (email === String(env.OWNER_EMAIL || '').trim().toLowerCase()) return 'owner';
  return (await q(env, 'SELECT email FROM tree_admins WHERE email=?', email).first()) ? 'admin' : null;
}
const bearer = req => (req.headers.get('Authorization') || '').replace(/^Bearer /, '');
async function who(env, req) {
  if (isAdmin(env, req)) return { role: 'owner', email: '' };   /* emergency key: remove after one release */
  if (!env.DB) return { why: 'the database is not connected' };
  if (!bearer(req)) return { why: 'no sign-in was received' };
  await authSetup(env);
  const s = await q(env, 'SELECT email FROM tree_sessions WHERE hash=? AND exp>?', await hex(bearer(req)), Date.now()).first();
  if (!s) return { why: 'this sign-in was not found' };
  const role = await roleOf(env, s.email);
  return role ? { role, email: s.email } : { why: 'this email is not the owner or an admin' };
}
async function signIn(env, req, body) {
  if (!env.DB) return reply(env, req, { error: 'Sign-in is not set up yet.' }, 500);
  await authSetup(env);
  const email = await googleEmail(body.credential);
  if (!email) return reply(env, req, { error: 'Google sign-in failed. Please try again.' }, 401);
  const role = await roleOf(env, email);
  if (!role) return reply(env, req, { error: email + ' is not an admin of this tree.' }, 403);
  const session = Array.from(crypto.getRandomValues(new Uint8Array(32)), x => x.toString(16).padStart(2, '0')).join('');
  await q(env, 'DELETE FROM tree_sessions WHERE exp<=?', Date.now()).run();
  await q(env, 'INSERT INTO tree_sessions VALUES (?, ?, ?)', await hex(session), email, Date.now() + DAYS30).run();
  return reply(env, req, { ok: true, session, role, email });
}
async function admins(env, req, body, me) {
  if (me.role !== 'owner') return reply(env, req, { error: 'Only the owner can manage admins.' }, 403);
  await authSetup(env);
  if (req.method === 'POST') {
    const email = str(body.email, 120).toLowerCase();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return reply(env, req, { error: 'Enter an email address.' }, 400);
    if (body.remove) {
      await q(env, 'DELETE FROM tree_admins WHERE email=?', email).run();
      await q(env, 'DELETE FROM tree_sessions WHERE email=?', email).run();
    } else await q(env, 'INSERT OR IGNORE INTO tree_admins VALUES (?)', email).run();
  }
  return reply(env, req, { ok: true, admins: (await q(env, 'SELECT email FROM tree_admins ORDER BY email').all()).results.map(r => r.email) });
}

/* ---------- the Worker ---------- */
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const path = url.pathname.replace(/\/+$/, '') || '/';
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors(env, req) });
    if (!env.KV) return reply(env, req, { error: 'The storage is not connected yet.' }, 500);

    let body = {};
    if (req.method === 'POST') {
      const text = await req.text();
      if (text.length > (path === '/admin/tree' || path === '/admin/photo' ? 1800000 : MAX_BODY)) return reply(env, req, { error: 'That is too large to send.' }, 413);
      try { body = text ? JSON.parse(text) : {}; } catch (e) { return reply(env, req, { error: 'Unreadable request.' }, 400); }
    }

    if (path === '/' && req.method === 'GET') return reply(env, req, { ok: true });

    if (path.startsWith('/quiz/') && req.method === 'POST') {
      try { return await quiz(env, req, path, body); } catch (e) { return reply(env, req, { error: 'The daily quiz had a problem. Please try again.' }, 500); }
    }

    if (path === '/tree' && req.method === 'GET') {
      try { const row = await treeRow(env); return reply(env, req, { ver: row.ver, people: JSON.parse(row.data) }); }
      catch (e) { return reply(env, req, { error: 'The family tree is not available.' }, 500); }
    }

    /* ----- members ----- */
    if (path === '/history' && req.method === 'POST') {          /* a member sees only their own */
      const code = normCode(body.code);
      const rec = await env.KV.getWithMetadata('c:' + code);
      if (!rec.value) return reply(env, req, { error: 'Your code is not recognised. Sign in again from the menu.' }, 401);
      const items = await history(env, 'h:' + await midOf(code, rec.metadata) + ':');
      return reply(env, req, { ok: true, items: items.map(x => ({ id: x.id, title: x.title, at: x.at })) });
    }
    if (path === '/history/detail' && req.method === 'POST') {   /* looked up under the member's own id only */
      const code = normCode(body.code);
      const rec = await env.KV.getWithMetadata('c:' + code);
      if (!rec.value) return reply(env, req, { error: 'Your code is not recognised. Sign in again from the menu.' }, 401);
      return reply(env, req, { ok: true, changes: await detail(env, await midOf(code, rec.metadata), body.id) });
    }
    if (path === '/check' && req.method === 'POST') {
      const rec = await env.KV.getWithMetadata('c:' + normCode(body.code));
      if (!rec.value) return reply(env, req, { error: 'That code is not recognised. Check it and try again.' }, 401);
      return reply(env, req, { ok: true, name: rec.metadata && rec.metadata.name || '', me: rec.metadata && rec.metadata.me || '' });
    }
    /* "Who are you?": the person a member chose as themselves (a person id). It lives with the code, so it follows a reset. */
    if (path === '/me' && req.method === 'POST') {
      const rec = await env.KV.getWithMetadata('c:' + normCode(body.code));
      if (!rec.value) return reply(env, req, { error: 'Your code is not recognised. Sign in again from the menu.' }, 401);
      return reply(env, req, { ok: true, me: rec.metadata && rec.metadata.me || '' });
    }
    if (path === '/me/set' && req.method === 'POST') {
      const code = normCode(body.code);
      const rec = await env.KV.getWithMetadata('c:' + code);
      if (!rec.value) return reply(env, req, { error: 'Your code is not recognised. Sign in again from the menu.' }, 401);
      const me = body.me === '' || body.me == null ? '' : String(body.me);
      if (me && !ID.test(me)) return reply(env, req, { error: 'That person is not valid.' }, 400);
      const meta = { ...(rec.metadata || {}) };
      if (me) meta.me = me; else delete meta.me;
      await env.KV.put('c:' + code, '1', { metadata: meta });
      return reply(env, req, { ok: true, me });
    }

    if (path === '/submit' && req.method === 'POST') {
      const code = normCode(body.code);
      let rec = null, guest = '';
      if (code) {                                              /* a member */
        rec = await env.KV.getWithMetadata('c:' + code);
        if (!rec.value) return reply(env, req, { error: 'Your code is not recognised. Sign in again from the menu.' }, 401);
      } else {                                                 /* a guest: no code, but a name */
        guest = str(body.guest, 60);
        if (!guest) return reply(env, req, { error: 'Please enter your name so the admin knows who sent this.' }, 400);
      }
      const r = check(body.proposal);
      if (r.error) return reply(env, req, { error: r.error }, 400);
      const list = await env.KV.list({ prefix: 'p:' });
      if (list.keys.length >= MAX_PENDING) return reply(env, req, { error: 'Too many suggestions are waiting. Try again later.' }, 429);
      const at = new Date().toISOString();
      const key = 'p:' + String(Date.now()).padStart(15, '0') + '-' + newCode().slice(0, 4);
      if (!code) {
        if (list.keys.filter(k => k.metadata && k.metadata.guest).length >= MAX_GUEST_PENDING)
          return reply(env, req, { error: 'Too many suggestions are waiting. Please try again later.' }, 429);
        const limited = await guestLimit(env, req);
        if (limited) return reply(env, req, { error: limited }, 429);
        await env.KV.put(key, JSON.stringify(r.value), { metadata: { guest: true, name: guest, at }, expirationTtl: KEEP_DAYS * 86400 });
        return reply(env, req, { ok: true });
      }
      const mid = await midOf(code, rec.metadata);
      const mine = await Promise.all(list.keys.map(async k => !!k.metadata && !!k.metadata.code && await midOf(k.metadata.code, k.metadata) === mid));
      if (mine.filter(Boolean).length >= MAX_PER_MEMBER)
        return reply(env, req, { error: 'You already have many suggestions waiting. Please wait for the admin to review them.' }, 429);
      const name = (rec.metadata && rec.metadata.name) || 'A member';
      await env.KV.put(key, JSON.stringify(r.value), {
        metadata: { code, mid, name, at },
        expirationTtl: KEEP_DAYS * 86400
      });
      return reply(env, req, { ok: true });
    }

    if (path === '/auth/google' && req.method === 'POST') return signIn(env, req, body);
    if (path === '/auth/out' && req.method === 'POST') {
      if (env.DB) { await authSetup(env); await q(env, 'DELETE FROM tree_sessions WHERE hash=?', await hex(bearer(req))).run(); }
      return reply(env, req, { ok: true });
    }
    if (path.startsWith('/photo/') && req.method === 'GET' && env.DB) {
      await authSetup(env);
      const r = await q(env, 'SELECT data FROM tree_photos WHERE name=?', path.slice(7)).first();
      if (!r) return reply(env, req, { error: 'No such photo.' }, 404);
      return new Response(unb64(r.data), { headers: { 'Content-Type': 'image/jpeg', 'Cache-Control': 'public, max-age=31536000, immutable', ...cors(env, req) } });
    }

    /* ----- admin ----- */
    if (path.startsWith('/admin')) {
      const me = await who(env, req);
      if (!me.role) return reply(env, req, { error: 'Please sign in again: ' + me.why + '.' }, 401);
      if (path === '/admin/me') return reply(env, req, { ok: true, role: me.role, email: me.email });
      if (path === '/admin/admins') return admins(env, req, body, me);
      if (path === '/admin/photo' && req.method === 'POST') {
        const name = str(body.name, 100), data = typeof body.data === 'string' ? body.data : '';
        if (!env.DB || !/^[\w-]+\.jpg$/.test(name) || !data || data.length > 1500000) return reply(env, req, { error: 'That photo could not be saved.' }, 400);
        await authSetup(env);
        await q(env, 'INSERT OR IGNORE INTO tree_photos VALUES (?, ?)', name, data).run();
        return reply(env, req, { ok: true });
      }

      if (path === '/admin/tree' && req.method === 'POST') return saveTree(env, req, body);

      if (path === '/admin/quiz' && env.DB) {
        await setup(env);
        if (req.method === 'POST') await q(env, 'DELETE FROM claims WHERE pid=?', String(body.pid)).run();
        return reply(env, req, { ok: true, claims: (await q(env, 'SELECT pid, name FROM claims ORDER BY name').all()).results });
      }
      if (path === '/admin/pending' && req.method === 'GET') {
        const list = await env.KV.list({ prefix: 'p:' });
        const items = [];
        for (const k of list.keys) {
          const v = await env.KV.get(k.name);
          if (!v) continue;
          try { items.push({ key: k.name, guest: !!(k.metadata && k.metadata.guest), name: k.metadata && k.metadata.name || '', at: k.metadata && k.metadata.at || '', proposal: JSON.parse(v) }); } catch (e) {}
        }
        return reply(env, req, { ok: true, items });
      }
      if (path === '/admin/decide' && req.method === 'POST') {
        if (typeof body.key !== 'string' || !body.key.startsWith('p:')) return reply(env, req, { error: 'Unknown suggestion.' }, 400);
        const title = str(body.title, 200);
        if (body.approved === true && title) {
          const m = (await env.KV.getWithMetadata(body.key)).metadata;
          /* the history key comes from the pending key, so a repeated approval is not counted twice. Guests have no history. */
          if (m && m.code) await env.KV.put('h:' + await midOf(m.code, m) + ':' + body.key.slice(2), JSON.stringify(changes(body.changes)), { metadata: { name: m.name, title, at: new Date().toISOString() } });
        }
        await env.KV.delete(body.key);
        return reply(env, req, { ok: true });
      }
      if (path === '/admin/codes' && req.method === 'GET') {
        const list = await env.KV.list({ prefix: 'c:' });
        const codes = await Promise.all(list.keys.map(async k => ({ code: prettyCode(k.name.slice(2)), mid: await midOf(k.name.slice(2), k.metadata), name: k.metadata && k.metadata.name || '', at: k.metadata && k.metadata.at || '' })));
        return reply(env, req, { ok: true, codes });
      }
      if (path === '/admin/codes' && req.method === 'POST') {
        const name = str(body.name, 60);
        if (!name) return reply(env, req, { error: 'Enter the person’s name.' }, 400);
        const code = newCode();
        await env.KV.put('c:' + code, '1', { metadata: { name, mid: await midOf(code + Date.now()), at: new Date().toISOString() } });
        return reply(env, req, { ok: true, code: prettyCode(code), name });
      }
      if (path === '/admin/codes/reset' && req.method === 'POST') {
        const old = normCode(body.code);
        const rec = await env.KV.getWithMetadata('c:' + old);
        if (!rec.value) return reply(env, req, { error: 'That code no longer exists.' }, 404);
        const code = newCode(), meta = rec.metadata || {};
        await env.KV.put('c:' + code, '1', { metadata: { ...meta, mid: await midOf(old, meta) } });
        await env.KV.delete('c:' + old);
        return reply(env, req, { ok: true, code: prettyCode(code), name: meta.name || '' });
      }
      if (path === '/admin/history' && req.method === 'GET') return reply(env, req, { ok: true, items: await history(env, 'h:') });
      if (path === '/admin/history/detail' && req.method === 'POST') return reply(env, req, { ok: true, changes: await detail(env, body.mid, body.id) });
      if (path === '/admin/codes/delete' && req.method === 'POST') {
        await env.KV.delete('c:' + normCode(body.code));
        return reply(env, req, { ok: true });
      }
    }

    return reply(env, req, { error: 'Not found.' }, 404);
  }
};
