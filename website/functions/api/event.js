// POST /api/event {id, name, type: 'test', vid, score, max}: a Hören test was submitted.
import { cleanId, cleanName, json, now } from '../../lib/track.js';

export async function onRequestPost({ request, env }) {
  if (!env.DB) return json({ ok: false }, 503);
  let b; try { b = await request.json(); } catch { return json({ ok: false }, 400); }
  const id = cleanId(b.id), name = cleanName(b.name);
  if (!id || !name || b.type !== 'test' || !/^[A-Za-z0-9_-]{6,20}$/.test(b.vid || '')) return json({ ok: false }, 400);
  const int = v => (Number.isInteger(v) && v >= 0 && v <= 100 ? v : null);
  const t = now();
  await env.DB.batch([
    env.DB.prepare('INSERT INTO events (visitor, name, type, vid, score, max, country, at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8)')
      .bind(id, name, 'test', b.vid, int(b.score), int(b.max), request.cf?.country || null, t),
    env.DB.prepare('UPDATE visitors SET last_seen = ?2, name = ?3 WHERE id = ?1').bind(id, t, name),
  ]);
  return json({ ok: true });
}
