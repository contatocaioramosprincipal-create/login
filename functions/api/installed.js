// Marca durável de "aplicativo já instalado" neste aparelho/navegador.
// Cookie de primeira parte gravado pelo servidor (sobrevive onde o
// armazenamento via JavaScript é apagado, ex.: Safari/iPhone).
const COOKIE = 'axisAppInstalled=1; Max-Age=31536000; Path=/; SameSite=Lax; Secure';
const CLEAR = 'axisAppInstalled=; Max-Age=0; Path=/; SameSite=Lax; Secure';

export async function onRequestPost() {
  return new Response(null, {
    status: 204,
    headers: { 'Set-Cookie': COOKIE, 'Cache-Control': 'no-store' }
  });
}

export async function onRequestDelete() {
  return new Response(null, {
    status: 204,
    headers: { 'Set-Cookie': CLEAR, 'Cache-Control': 'no-store' }
  });
}

export async function onRequestGet({ request }) {
  const has = /(?:^|;\s*)axisAppInstalled=1(?:;|$)/.test(request.headers.get('Cookie') || '');
  return Response.json({ installed: has }, { headers: { 'Cache-Control': 'no-store' } });
}
