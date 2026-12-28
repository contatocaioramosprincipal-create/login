/* Guias Axis: os PDFs e as imagens ficam no repo como texto base64
   (guias-b64/) e esta função entrega o arquivo binário decodificado. */
const TYPES = { pdf: 'application/pdf', jpg: 'image/jpeg', png: 'image/png' };
export async function onRequest(context) {
  const { request, env, params } = context;
  const path = (params.path || []).join('/');
  if (!path) return env.ASSETS.fetch(request);
  const m = path.match(/^([a-z0-9\-\/]+)\.(pdf|jpg|png)$/i);
  if (!m) return env.ASSETS.fetch(request);
  const res = await env.ASSETS.fetch(new URL('/guias-b64/' + path + '.b64', request.url));
  if (!res.ok) return new Response('Arquivo não encontrado', { status: 404 });
  const b64 = (await res.text()).replace(/\s+/g, '');
  const bin = atob(b64);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  const ext = m[2].toLowerCase();
  const headers = { 'content-type': TYPES[ext], 'cache-control': 'public, max-age=86400' };
  if (ext === 'pdf') headers['content-disposition'] = 'inline; filename="' + path.split('/').pop() + '"';
  return new Response(bytes, { headers });
}
