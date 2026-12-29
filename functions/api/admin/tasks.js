// Tarefas de clientes (Axis Sentinela de Clientes). Só para administradores — mesmo gate de /api/admin/report.
// GET: lista as tarefas da tabela client_tasks (D1), incluindo o controle de resposta (resposta_status/respondido_em).
// POST {id, status}: marca a TAREFA pendente/concluida. POST {id, resposta_status}: marca a RESPOSTA (respondido/aguardando_resposta).
// Resposta e conclusão da tarefa são controles separados: responder o cliente não conclui a tarefa.
const ADMINS = ['caioramos.comercial@gmail.com'];
const J = (s, b, h = {}) => new Response(typeof b === 'string' ? b : JSON.stringify(b), { status: s, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', ...h } });
function readCookie(req) { const m = (req.headers.get('cookie') || '').match(/(?:^|;\s*)axl_s=([a-f0-9]{64})/); return m ? m[1] : null; }

const CREATE = `CREATE TABLE IF NOT EXISTS client_tasks (id TEXT PRIMARY KEY, cliente TEXT NOT NULL, tipo TEXT, tarefa TEXT NOT NULL, detalhe TEXT, origem TEXT, recebido_em TEXT, prazo TEXT, prioridade TEXT DEFAULT 'normal', status TEXT NOT NULL DEFAULT 'pendente', resposta_status TEXT DEFAULT 'aguardando_resposta', respondido_em TEXT, created_at TEXT DEFAULT (datetime('now')), updated_at TEXT)`;

async function ensureCols(db) {
  await db.prepare(CREATE).run();
  const { results } = await db.prepare(`PRAGMA table_info(client_tasks)`).all();
  const cols = new Set((results || []).map((r) => r.name));
  if (!cols.has('resposta_status')) await db.prepare(`ALTER TABLE client_tasks ADD COLUMN resposta_status TEXT DEFAULT 'aguardando_resposta'`).run();
  if (!cols.has('respondido_em')) await db.prepare(`ALTER TABLE client_tasks ADD COLUMN respondido_em TEXT`).run();
}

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
  await ensureCols(db);
  const { results } = await db.prepare(
    `SELECT id, cliente, tipo, tarefa, detalhe, origem, recebido_em, prazo, prioridade, status,
            COALESCE(resposta_status, 'aguardando_resposta') AS resposta_status, respondido_em, created_at, updated_at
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
  if (!id) return J(400, { ok: false, error: 'Informe o id da tarefa.' });
  const db = env.DB;
  await ensureCols(db);
  const now = new Date().toISOString();

  if (body.resposta_status !== undefined) {
    const rs = body.resposta_status === 'respondido' ? 'respondido' : body.resposta_status === 'aguardando_resposta' ? 'aguardando_resposta' : null;
    if (!rs) return J(400, { ok: false, error: 'resposta_status deve ser respondido|aguardando_resposta.' });
    const r = await db.prepare('UPDATE client_tasks SET resposta_status = ?, respondido_em = ?, updated_at = ? WHERE id = ?')
      .bind(rs, rs === 'respondido' ? now : null, now, id).run();
    if (!r.meta || r.meta.changes === 0) return J(404, { ok: false, error: 'Tarefa não encontrada.' });
    return J(200, { ok: true, id, resposta_status: rs, respondido_em: rs === 'respondido' ? now : null });
  }

  const status = body.status === 'concluida' ? 'concluida' : body.status === 'pendente' ? 'pendente' : null;
  if (!status) return J(400, { ok: false, error: 'Informe status (pendente|concluida) ou resposta_status.' });
  const r = await db.prepare('UPDATE client_tasks SET status = ?, updated_at = ? WHERE id = ?')
    .bind(status, now, id).run();
  if (!r.meta || r.meta.changes === 0) return J(404, { ok: false, error: 'Tarefa não encontrada.' });
  return J(200, { ok: true, id, status });
}
