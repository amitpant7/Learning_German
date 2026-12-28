// POST /api/visit {id, name, page}: the Hören portal (or a download dialog) says who's here.
import { cleanId, cleanName, json, now, touchVisitor } from '../../lib/track.js';

export async function onRequestPost({ request, env }) {
  if (!env.DB) return json({ ok: false }, 503);
  let b; try { b = await request.json(); } catch { return json({ ok: false }, 400); }
  const id = cleanId(b.id), name = cleanName(b.name);
  if (!id || name.length < 2) return json({ ok: false }, 400);
  const country = request.cf?.country || null;
  await touchVisitor(env.DB, id, name, country);
  if (b.page === 'hoeren') {
    await env.DB.prepare('INSERT INTO events (visitor, name, type, country, at) VALUES (?1, ?2, ?3, ?4, ?5)')
      .bind(id, name, 'visit', country, now()).run();
  }
  return json({ ok: true });
}
