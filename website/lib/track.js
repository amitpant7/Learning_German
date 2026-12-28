// Shared helpers for the tracking endpoints. The visitor id + name come from the visitor's own browser
// (localStorage + cookies dv_id / dv_name, set the first time they're asked for their name).
export const now = () => new Date().toISOString();

export function cleanName(s) {
  return String(s ?? '').replace(/[\u0000-\u001f\u007f<>]/g, '').replace(/\s+/g, ' ').trim().slice(0, 40);
}

export function cleanId(s) {
  const v = String(s ?? '');
  return /^[A-Za-z0-9-]{8,64}$/.test(v) ? v : '';
}

export function cookies(request) {
  const out = {};
  for (const part of (request.headers.get('Cookie') || '').split(';')) {
    const i = part.indexOf('=');
    if (i > 0) {
      try { out[part.slice(0, i).trim()] = decodeURIComponent(part.slice(i + 1).trim()); } catch { /* ignore bad cookie */ }
    }
  }
  return out;
}

export async function touchVisitor(db, id, name, country) {
  const t = now();
  await db.prepare(`INSERT INTO visitors (id, name, country, first_seen, last_seen, visits) VALUES (?1, ?2, ?3, ?4, ?4, 1)
      ON CONFLICT(id) DO UPDATE SET name = ?2, country = COALESCE(?3, country), last_seen = ?4, visits = visits + 1`)
    .bind(id, name, country, t).run();
}

export const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
