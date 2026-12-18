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
    'Access-Control-Allow-Headers': 'Content-Type, X-Admin-Key',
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
      if (text.length > MAX_BODY) return reply(env, req, { error: 'That is too large to send.' }, 413);
      try { body = text ? JSON.parse(text) : {}; } catch (e) { return reply(env, req, { error: 'Unreadable request.' }, 400); }
    }

    if (path === '/' && req.method === 'GET') return reply(env, req, { ok: true });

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

    /* ----- admin ----- */
    if (path.startsWith('/admin')) {
      if (!isAdmin(env, req)) return reply(env, req, { error: 'Not allowed.' }, 401);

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
