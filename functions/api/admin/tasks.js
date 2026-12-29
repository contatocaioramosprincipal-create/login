// Tarefas de clientes (Axis Sentinela de Clientes). Só para administradores — mesmo gate de /api/admin/report.
// GET: lista as tarefas da tabela client_tasks (D1). POST {id, status}: marca pendente/concluida.
const ADMINS = ['caioramos.comercial@gmail.com'];
const J = (s, b, h = {}) => new Response(typeof b === 'string' ? b : JSON.stringify(b), { status: s, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', ...h } });
function readCookie(req) { const m = (req.headers.get('cookie') || '').match(/(?:^|;\s*)axl_s=([a-f0-9]{64})/); return m ? m[1] : null; }

const CREATE = `CREATE TABLE IF NOT EXISTS client_tasks (id TEXT PRIMARY KEY, cliente TEXT NOT NULL, tipo TEXT, tarefa TEXT NOT NULL, detalhe TEXT, origem TEXT, recebido_em TEXT, prazo TEXT, prioridade TEXT DEFAULT 'normal', status TEXT NOT NULL DEFAULT 'pendente', created_at TEXT DEFAULT (datetime('now')), updated_at TEXT)`;

async function adminUser(request, env) {
  const db = env.DB;
  const tok = readCookie(request);
  const me = tok && await db.prepare('SELECT u.email FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token = ? AND s.expires_at > ?').bind(tok, new Date().toISOString()).first();
  if (!me) return { error: J(401, { ok: false, error: 'Entre com a sua conta.' }) };
  const admins = [...ADMINS, ...String(env.ADMIN_EMAILS || '').split(',')].map((x) => x.trim().toLowerCase()).filter(Boolean);
  if (!admins.includes(me.email.toLowerCase())) return { error: J(403, { ok: false, error: 'Esta conta não tem acesso ao painel.' }) };
  return { me };
}

export async function onRequestGet({ request, env }) {
  const { error } = await adminUser(request, env);
  if (error) return error;
  const db = env.DB;
  await db.prepare(CREATE).run();
  const { results } = await db.prepare(
    `SELECT id, cliente, tipo, tarefa, detalhe, origem, recebido_em, prazo, prioridade, status, created_at, updated_at
     FROM client_tasks
     ORDER BY (status = 'concluida') ASC, recebido_em DESC`
  ).all();
  return J(200, { ok: true, tasks: results || [] });
}

export async function onRequestPost({ request, env }) {
  const { error } = await adminUser(request, env);
  if (error) return error;
  let body;
  try { body = await request.json(); } catch { return J(400, { ok: false, error: 'JSON inválido.' }); }
  const id = String(body.id || '');
  const status = body.status === 'concluida' ? 'concluida' : body.status === 'pendente' ? 'pendente' : null;
  if (!id || !status) return J(400, { ok: false, error: 'Informe id e status (pendente|concluida).' });
  const db = env.DB;
  await db.prepare(CREATE).run();
  const r = await db.prepare('UPDATE client_tasks SET status = ?, updated_at = ? WHERE id = ?')
    .bind(status, new Date().toISOString(), id).run();
  if (!r.meta || r.meta.changes === 0) return J(404, { ok: false, error: 'Tarefa não encontrada.' });
  return J(200, { ok: true, id, status });
}
