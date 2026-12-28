// GET /api/progress?name=…  Which Hören tests this name has finished (best score per test), so the portal can show
// them as done on another device. Matching is by the typed name only – it's just test ticks and scores, nothing private.
import { cleanName, json } from '../../lib/track.js';

export async function onRequestGet({ request, env }) {
  if (!env.DB) return json({ tests: [] });
  const name = cleanName(new URL(request.url).searchParams.get('name'));
  if (name.length < 2) return json({ tests: [] });
  const { results } = await env.DB.prepare(`SELECT vid, score, max, MAX(at) AS at FROM (
      SELECT vid, score, max, at, ROW_NUMBER() OVER (PARTITION BY vid ORDER BY (CASE WHEN max > 0 THEN 1.0 * score / max ELSE -1 END) DESC, at DESC) AS rk
      FROM events WHERE type = 'test' AND LOWER(name) = LOWER(?1)) WHERE rk = 1 GROUP BY vid`).bind(name).all();
  return json({ tests: results });
}
