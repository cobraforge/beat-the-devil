// Vesper Hall's backup route between phones that cannot connect directly: a
// short-lived mailbox in a D1 database bound to the project as VESPER. It is
// separate from the Beat the Devil scoreboard (DB). Messages are encrypted
// between each player and the host before they get here, and are deleted
// within a few minutes. Without the binding it answers 503 and the game does
// without it. The table creates itself on first use.
//
//   POST /vesper-hall/relay { t, m }          leave message m in box t
//   GET  /vesper-hall/relay?t=…[&after=id]    wait (up to ~18 s) for messages

const BOX = /^vesperhall1\/[A-Z]{4}\/(h|c\/[a-f0-9]{16})$/;
const MAX = 64 * 1024, KEEP_MS = 120e3, STEP_MS = 600, STEPS = 30;

let ready = null;
const table = db => ready ||= db.prepare('CREATE TABLE IF NOT EXISTS mail (id INTEGER PRIMARY KEY AUTOINCREMENT, t TEXT NOT NULL, m TEXT NOT NULL, at INTEGER NOT NULL)').run().catch(e => { ready = null; throw e; });
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });

export async function onRequestPost({ request, env }) {
  if (!env.VESPER) return json({ error: 'no relay' }, 503);
  const text = await request.text();
  if (text.length > MAX) return json({ error: 'too big' }, 413);
  let b; try { b = JSON.parse(text); } catch { return json({ error: 'bad request' }, 400); }
  if (!b || !BOX.test(b.t) || !b.m || typeof b.m !== 'object') return json({ error: 'bad request' }, 400);
  await table(env.VESPER);
  const now = Date.now();
  await env.VESPER.prepare('INSERT INTO mail (t, m, at) VALUES (?, ?, ?)').bind(b.t, JSON.stringify(b.m), now).run();
  if (Math.random() < 0.03) await env.VESPER.prepare('DELETE FROM mail WHERE at < ?').bind(now - KEEP_MS).run();
  return json({ ok: true });
}

export async function onRequestGet({ request, env }) {
  if (!env.VESPER) return json({ error: 'no relay' }, 503);
  const q = new URL(request.url).searchParams, t = q.get('t') || '', after = parseInt(q.get('after'), 10);
  if (!BOX.test(t)) return json({ error: 'bad request' }, 400);
  await table(env.VESPER);
  if (!Number.isFinite(after)) {
    const r = await env.VESPER.prepare('SELECT MAX(id) AS id FROM mail').first();
    return json({ last: (r && r.id) || 0, m: [] });
  }
  for (let i = 0; i < STEPS; i++) {
    const { results } = await env.VESPER.prepare('SELECT id, m FROM mail WHERE id > ? AND t = ? ORDER BY id LIMIT 40').bind(after, t).all();
    if (results.length) return json({ last: results[results.length - 1].id, m: results.map(r => JSON.parse(r.m)) });
    await new Promise(r => setTimeout(r, STEP_MS));
  }
  return json({ last: after, m: [] });
}
