// Cadastro e interesse da AXIS Lab -> Cloudflare D1 (binding "DB").
const CORS={'content-type':'application/json'};
const FIELDS=['type','nome','especialidade','crm','cidade','whatsapp','email','ferramenta','nota'];
export async function onRequestPost({request,env,waitUntil}){
  let b;try{b=await request.json()}catch{return new Response('{"ok":false}',{status:400,headers:CORS})}
  const row={};for(const k of FIELDS){const v=b[k];if(v!==undefined&&v!==null)row[k]=String(v).slice(0,200)}
  if(!row.type||!/^(cadastro|interesse|raiox|diagnostico|agendamento)$/.test(row.type))return new Response('{"ok":false}',{status:400,headers:CORS});
  if(!env.DB)return new Response('{"ok":false,"stored":false}',{status:503,headers:CORS});
  await env.DB.prepare(`CREATE TABLE IF NOT EXISTS leads (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT DEFAULT (datetime('now')), type TEXT, nome TEXT, especialidade TEXT, crm TEXT, cidade TEXT, whatsapp TEXT, email TEXT, ferramenta TEXT, nota TEXT, ua TEXT)`).run();
  const saved=await env.DB.prepare(`INSERT INTO leads (type,nome,especialidade,crm,cidade,whatsapp,email,ferramenta,nota,ua) VALUES (?,?,?,?,?,?,?,?,?,?)`)
    .bind(row.type,row.nome||null,row.especialidade||null,row.crm||null,row.cidade||null,row.whatsapp||null,row.email||null,row.ferramenta||null,row.nota||null,(request.headers.get('user-agent')||'').slice(0,160)).run();
  if(!saved.success||saved.meta?.changes!==1)return new Response('{"ok":false,"stored":false}',{status:503,headers:CORS});
  // Notificação opcional: se o projeto tiver LEAD_WEBHOOK_URL configurada (segredo no painel
  // da Cloudflare), cada cadastro é enviado pra esse destino na hora. Sem a variável, nada muda:
  // o cadastro fica gravado no D1 (tabela leads) como sempre.
  if(env.LEAD_WEBHOOK_URL){
    const payload=JSON.stringify({origem:'axismed.app.br',tipo:row.type,nome:row.nome||null,crm:row.crm||null,whatsapp:row.whatsapp||null,email:row.email||null,ferramenta:row.ferramenta||null,quando:new Date().toISOString()});
    const send=fetch(env.LEAD_WEBHOOK_URL,{method:'POST',headers:{'content-type':'application/json'},body:payload}).catch(()=>{});
    if(waitUntil)waitUntil(send);
  }
  return new Response('{"ok":true,"stored":true}',{headers:CORS});
}
export async function onRequest(){return new Response('{"ok":false}',{status:405,headers:CORS})}
