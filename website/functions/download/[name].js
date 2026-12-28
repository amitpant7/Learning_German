// /download/<deck>.apkg – the decks are bigger than Cloudflare Pages' 25 MiB file limit, so build.py stores
// each one as 20 MiB parts under /files/. This joins them back into one normal download (streamed, never in memory).
export async function onRequest({ request, params, env, waitUntil }) {
  if (!['GET', 'HEAD'].includes(request.method)) return new Response('Method not allowed', { status: 405 });
  const asset = path => env.ASSETS.fetch(new URL(path, request.url));
  const manifest = await (await asset('/files/manifest.json')).json();
  const file = manifest[params.name];
  if (!file) return new Response('No such deck.', { status: 404 });
  const headers = {
    'Content-Type': 'application/octet-stream',
    'Content-Disposition': `attachment; filename="${params.name}"`,
    'Content-Length': String(file.size),
    'Cache-Control': 'public, max-age=3600',
  };
  if (request.method === 'HEAD') return new Response(null, { headers });
  const { readable, writable } = new FixedLengthStream(file.size);
  waitUntil((async () => {
    try {
      for (const part of file.parts) {
        const res = await asset('/files/' + part);
        if (!res.ok) throw new Error('missing part ' + part);
        await res.body.pipeTo(writable, { preventClose: true });
      }
      await writable.close();
    } catch (e) {
      await writable.abort(e);
    }
  })());
  return new Response(readable, { headers });
}
