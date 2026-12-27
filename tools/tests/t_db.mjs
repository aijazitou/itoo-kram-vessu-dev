/* The real worker.js with a test database: the tree kept in D1. */
import { DatabaseSync } from 'node:sqlite';
import { readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
const copy = tmpdir() + '/w.mjs';
writeFileSync(copy, readFileSync('worker/worker.js'));
const W = (await import('file://' + copy)).default, db = new DatabaseSync(':memory:');
const stmt = (sql, a = []) => ({ bind: (...b) => stmt(sql, b), first: async () => db.prepare(sql).get(...a) || null,
  all: async () => ({ results: db.prepare(sql).all(...a) }), run: async () => ({ meta: { changes: Number(db.prepare(sql).run(...a).changes) } }) });
const env = { KV: {}, ADMIN_KEY: 'k', TREE_URL: 'https://x/tree.json', DB: { prepare: s => stmt(s), batch: async l => { const o = []; for (const s of l) o.push(await s.run()); return o; } } };
const people = Array.from({ length: 30 }, (_, i) => ({ id: 'p' + i }));
globalThis.fetch = async () => new Response(JSON.stringify({ people }));
const call = async (path, body, key = 'k') => { const r = await W.fetch(new Request('https://w' + path, body ? { method: 'POST', headers: { 'X-Admin-Key': key }, body: JSON.stringify(body) } : {}), env); return [r.status, await r.json()]; };
let fail = 0, n = 0;
const ck = (name, ok) => { n++; if (!ok) { fail++; console.log('FAIL ' + name); } };
let [s, j] = await call('/tree'); ck('first read copies the file in', s === 200 && j.ver === 1 && j.people.length === 30);
[s] = await call('/admin/tree', { ver: 1, people }, 'no'); ck('wrong key refused', s === 401);
[s, j] = await call('/admin/tree', { ver: 1, people: [...people, { id: 'new' }] }); ck('save', s === 200 && j.ver === 2);
[s] = await call('/admin/tree', { ver: 1, people }); ck('old version refused', s === 409);
[s] = await call('/admin/tree', { ver: 2, people: people.slice(0, 3) }); ck('mass removal refused', s === 400);
[s, j] = await call('/tree'); ck('saved tree is read back', j.ver === 2 && j.people.length === 31);
ck('earlier version kept', db.prepare('SELECT COUNT(*) c FROM tree_old').get().c === 1);
console.log(`Database: ${n} checks, ${fail} failed`);
process.exit(fail ? 1 : 0);
