import {DatabaseSync} from 'node:sqlite';import fs from 'fs';
process.chdir(new URL('../..',import.meta.url).pathname.replace(/^\/([A-Za-z]:)/,'$1'));
const w=(await import('data:text/javascript;base64,'+fs.readFileSync('worker/worker.js').toString('base64'))).default, db=new DatabaseSync(':memory:'), tree=JSON.parse(fs.readFileSync('data/tree.json'));
const st=(s,a=[])=>({bind:(...b)=>st(s,b),run:async()=>({meta:{changes:Number(db.prepare(s).run(...a).changes)}}),first:async()=>db.prepare(s).get(...a)??null,all:async()=>({results:db.prepare(s).all(...a)})});
const env={DB:{prepare:s=>st(s),batch:async l=>{for(const x of l)await x.run()}},KV:{getWithMetadata:async()=>({value:null})},TREE_URL:'x',SITE_ORIGIN:'o',ADMIN_KEY:'k'};
globalThis.fetch=async()=>new Response(JSON.stringify(tree));
const call=async(p,b)=>(await w.fetch(new Request('http://w'+p,{method:'POST',body:JSON.stringify(b)}),env)).json();
const ok=(c,m)=>{console.log(c?'PASS':'FAIL',m);if(!c)process.exitCode=1};
const living=tree.people.filter(p=>!p.deceased&&!p.died);
let max=0,fails=0;
for(let i=0;i<40;i++){
  const {key}=await call('/quiz/claim',{pid:living[i].id}); const t=performance.now();
  let r={more:true};while(r.more)r=await call('/quiz/start',{key});
  if(!r.questions||r.questions.length!==5||JSON.stringify(r).includes('"ans"'))fails++;
  if(i===0){
    ok((await call('/quiz/claim',{pid:living[0].id})).error,'second phone refused');
    ok((await call('/quiz/start',{key})).error,'one try a day');
    const qs=JSON.parse(db.prepare('SELECT qs FROM tries').get().qs);
    await call('/quiz/submit',{key,day:r.day,picks:qs.map(q=>q.ans)});
    const s=await call('/quiz/state',{key});ok(s.result.score===5&&s.board[0].pid===living[0].id,'marked and ranked');
  }
}
ok(!fails,'40 rounds of 5, no answers sent ('+fails+' bad)');
