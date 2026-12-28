// /admin – private overview of who uses the site. Password: Pages secret ADMIN_PASSWORD (any user name).
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const day = s => (s ? s.slice(0, 16).replace('T', ' ') : '');

async function sha(s) { return new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s))); }
async function allowed(request, env) {
  if (!env.ADMIN_PASSWORD) return false;
  const h = request.headers.get('Authorization') || '';
  if (!h.startsWith('Basic ')) return false;
  let pass = '';
  try { pass = atob(h.slice(6)).split(':').slice(1).join(':'); } catch { return false; }
  const [a, b] = await Promise.all([sha(pass), sha(env.ADMIN_PASSWORD)]);
  let diff = 0; for (let i = 0; i < a.length; i++) diff |= a[i] ^ b[i];
  return diff === 0;
}

function table(head, rows) {
  if (!rows.length) return '<p class="m">Nothing yet.</p>';
  return `<table><thead><tr>${head.map(h => `<th>${h}</th>`).join('')}</tr></thead><tbody>${
    rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
}

export async function onRequestGet({ request, env }) {
  if (!(await allowed(request, env)))
    return new Response('Password required', { status: 401, headers: { 'WWW-Authenticate': 'Basic realm="Deutsch admin", charset="UTF-8"', 'Cache-Control': 'no-store' } });
  const db = env.DB;
  const [people, dl, dlRecent, recent] = await Promise.all([
    db.prepare(`SELECT MAX(v.name) AS name, GROUP_CONCAT(DISTINCT v.country) AS country, MIN(v.first_seen) AS first_seen,
        MAX(v.last_seen) AS last_seen, SUM(v.visits) AS visits, COUNT(*) AS devices,
        (SELECT COUNT(DISTINCT e.vid) FROM events e WHERE LOWER(e.name) = LOWER(v.name) AND e.type = 'test') AS tests,
        (SELECT ROUND(AVG(100.0 * score / max)) FROM events e WHERE LOWER(e.name) = LOWER(v.name) AND e.type = 'test' AND max > 0) AS pct,
        (SELECT COUNT(*) FROM downloads d WHERE LOWER(d.name) = LOWER(v.name)) AS dls
      FROM visitors v GROUP BY LOWER(v.name) ORDER BY MAX(v.last_seen) DESC LIMIT 500`).all(),
    db.prepare(`SELECT deck, COUNT(*) AS n, SUM(at >= datetime('now', '-7 days')) AS week, COUNT(DISTINCT COALESCE(visitor, name, country)) AS people
      FROM downloads GROUP BY deck ORDER BY deck`).all(),
    db.prepare('SELECT deck, name, country, at FROM downloads ORDER BY id DESC LIMIT 30').all(),
    db.prepare("SELECT name, type, vid, score, max, at FROM events WHERE type = 'test' ORDER BY id DESC LIMIT 40").all(),
  ]);
  const deck = d => esc(d.replace(/^German_|_Vocab\.apkg$/g, ''));
  const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>Who uses the site</title><style>
body{font:15px/1.5 system-ui,sans-serif;margin:0;padding:24px;background:#f7f6f2;color:#1c2230}main{max-width:1000px;margin:auto}
h1{margin:0 0 4px}h2{margin:28px 0 8px;font-size:1.15rem}.m{color:#5d6474}
table{border-collapse:collapse;width:100%;background:#fff;border:1px solid #e4e1d9;border-radius:10px;overflow:hidden;font-size:14px}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid #e4e1d9}th{background:#f1efe9;font-size:12px;text-transform:uppercase;color:#5d6474}
@media (prefers-color-scheme:dark){body{background:#12151c;color:#e8eaf0}table{background:#1a1e27;border-color:#2c3240}th{background:#212633}th,td{border-color:#2c3240}.m{color:#a2a9b8}}
</style></head><body><main>
<h1>Who uses the site</h1><p class="m">de.amitpant.com.np · names are what visitors typed themselves · times in UTC</p>
<h2>Downloads</h2>${table(['Deck', 'Total', 'Last 7 days', 'People'], dl.results.map(r => [deck(r.deck), r.n, r.week ?? 0, r.people]))}
<h2>People (${people.results.length})</h2>${table(['Name', 'Country', 'First seen', 'Last seen', 'Visits', 'Devices', 'Hören tests', 'Avg score', 'Downloads'],
    people.results.map(r => [esc(r.name), esc(r.country), day(r.first_seen), day(r.last_seen), r.visits, r.devices, r.tests, r.pct == null ? '–' : r.pct + '%', r.dls]))}
<h2>Latest Hören tests</h2>${table(['When', 'Name', 'Test', 'Score'],
    recent.results.map(r => [day(r.at), esc(r.name), `<a href="https://www.youtube.com/watch?v=${esc(r.vid)}" target="_blank" rel="noopener">${esc(r.vid)}</a>`, r.score == null ? 'no key' : `${r.score} / ${r.max}`]))}
<h2>Latest downloads</h2>${table(['When', 'Name', 'Deck', 'Country'], dlRecent.results.map(r => [day(r.at), esc(r.name) || '<span class="m">–</span>', deck(r.deck), esc(r.country)]))}
</main></body></html>`;
  return new Response(html, { headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex' } });
}
