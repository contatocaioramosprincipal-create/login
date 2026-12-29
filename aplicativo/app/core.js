
const $=(s,r=document)=>r.querySelector(s);
var main=$('#main');
const ls={get(k,d){try{const v=localStorage.getItem(k);return v?JSON.parse(v):d}catch{return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch{}},del(k){try{localStorage.removeItem(k)}catch{}}};
const brl=n=>isFinite(n)?n.toLocaleString('pt-BR',{style:'currency',currency:'BRL',maximumFractionDigits:0}):'—';
const brl2=n=>isFinite(n)?n.toLocaleString('pt-BR',{style:'currency',currency:'BRL'}):'—';
const num=v=>{const n=parseFloat(String(v).replace(/\./g,'').replace(',','.'));return isFinite(n)?n:0};
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function toast(t){const e=$('#toast');e.textContent=t;e.classList.add('on');clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove('on'),2200)}
async function api(body){try{await fetch('/api/lead',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)})}catch{}}
/* Ícones 3D das ferramentas — TODOS na paleta Axis (verdes floresta/sálvia/menta
   e creme): placa com degradê, brilho no topo, sombra do símbolo e símbolo temático. */
const TILE=(id,a,b,gc,sc,g,over)=>`<defs><linearGradient id="gt-${id}" x1="0" y1="0" x2="0.35" y2="1"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient></defs><rect x="4.5" y="4.5" width="39" height="39" rx="12.5" fill="url(#gt-${id})"/><path d="M4.5 16.5v-1A11 11 0 0 1 15.5 4.5h17A11 11 0 0 1 43.5 15.5v1z" fill="#fff" opacity=".15"/><g transform="translate(0 1.5)" opacity=".22">${g.split('§').join(sc)}</g><g>${g.split('§').join(gc)}</g>${over||''}`;
const ICON={
 kit:TILE('kit','#93C7AC','#5FA383','#0F2A22','#EAF5EE',`<rect x="13" y="19.5" width="22" height="14.5" rx="3.5" fill="§"/><path d="M19 19.5v-2.4A2.9 2.9 0 0 1 21.9 14.2h4.2A2.9 2.9 0 0 1 29 17.1v2.4" fill="none" stroke="§" stroke-width="2.7" stroke-linecap="round"/>`,`<path d="M24 23v7.5M20.2 26.8h7.6" stroke="#F2EBDD" stroke-width="3" stroke-linecap="round"/>`),
 mic:TILE('mic','#2E7D64','#123B2A','#F2EBDD','#04150E',`<rect x="20.4" y="10.5" width="7.2" height="14.5" rx="3.6" fill="§"/><path d="M16.2 20.5a7.8 7.8 0 0 0 15.6 0M24 28.3v4.4M19.3 33.6h9.4" fill="none" stroke="§" stroke-width="2.7" stroke-linecap="round"/><path d="M34.6 9.8l.95 2.45 2.45.95-2.45.95-.95 2.45-.95-2.45-2.45-.95 2.45-.95z" fill="§"/>`),
 doc:TILE('doc','#3E9B78','#17573F','#F2EBDD','#04150E',`<path d="M17.5 11h8.2l5.3 5.3V35a2 2 0 0 1-2 2H17.5a2 2 0 0 1-2-2V13a2 2 0 0 1 2-2z" fill="§"/>`,`<path d="M25.7 11l5.3 5.3h-3.8a1.5 1.5 0 0 1-1.5-1.5z" fill="#BFE0CF"/><path d="M19.3 22.5h8.4M19.3 26.8h8.4M19.3 31.1h5.6" stroke="#17573F" stroke-width="2.3" stroke-linecap="round" opacity=".6"/>`),
 calc:TILE('calc','#B9D9C7','#8FBEA6','#0F2A22','#EAF5EE',`<rect x="16" y="10.5" width="16" height="27" rx="3.2" fill="§"/>`,`<rect x="19.2" y="14" width="9.6" height="5.2" rx="1.3" fill="#17573F" opacity=".5"/><g fill="#17573F" opacity=".5"><circle cx="21" cy="24" r="1.35"/><circle cx="24" cy="24" r="1.35"/><circle cx="27" cy="24" r="1.35"/><circle cx="21" cy="28.6" r="1.35"/><circle cx="24" cy="28.6" r="1.35"/><circle cx="27" cy="28.6" r="1.35"/><circle cx="21" cy="33.2" r="1.35"/><circle cx="24" cy="33.2" r="1.35"/><circle cx="27" cy="33.2" r="1.35"/></g>`),
 radar:TILE('radar','#1D6A4C','#0C2B21','#F2EBDD','#04150E',`<circle cx="24" cy="24" r="10.6" fill="none" stroke="§" stroke-width="2.7"/><circle cx="24" cy="24" r="5.4" fill="none" stroke="§" stroke-width="2.4"/><path d="M24 24L31.2 15.2" stroke="§" stroke-width="2.7" stroke-linecap="round"/><circle cx="24" cy="24" r="1.9" fill="§"/><circle cx="28.8" cy="20.2" r="2" fill="§"/>`),
 coin:TILE('coin','#57B98F','#1D6A4C','#F2EBDD','#04150E',`<circle cx="24" cy="24" r="11.2" fill="§"/>`,`<circle cx="24" cy="24" r="8.1" fill="none" stroke="#0F2A22" stroke-width="1.6" opacity=".35"/><path d="M24 17.6v12.8M27.7 20.7c-.7-1.3-2-2-3.7-2-2.2 0-3.7 1.1-3.7 2.7 0 3.5 7.4 1.9 7.4 4.9 0 1.6-1.6 2.7-3.7 2.7-1.7 0-3.1-.8-3.8-2" fill="none" stroke="#0F2A22" stroke-width="2.2" stroke-linecap="round" opacity=".55"/>`),
 audit:TILE('audit','#A9C8B8','#7FB89A','#0F2A22','#EAF5EE',`<rect x="16.5" y="24.5" width="4.2" height="8" rx="1.1" fill="§"/><rect x="22" y="19.5" width="4.2" height="13" rx="1.1" fill="§"/><rect x="27.5" y="22.5" width="4.2" height="10" rx="1.1" fill="§"/><path d="M14.5 35h19" stroke="§" stroke-width="2.7" stroke-linecap="round"/><circle cx="30.8" cy="15.8" r="4.7" fill="none" stroke="§" stroke-width="2.5"/><path d="M34.2 19.2l3.6 3.6" stroke="§" stroke-width="2.7" stroke-linecap="round"/>`),
 mega:TILE('mega','#256B4F','#0F2A22','#F2EBDD','#04150E',`<path d="M13.5 21.2v5.6l3.2.7v-7z" fill="§"/><path d="M16.7 20.3L30.5 13.8v20.4L16.7 27.7z" fill="§"/><path d="M19.2 27.6l1.1 6.2h3.6l-1-6.2" fill="§"/><path d="M34 19.2a6.2 6.2 0 0 1 0 9.6M37 16.2a10.6 10.6 0 0 1 0 15.6" fill="none" stroke="§" stroke-width="2.5" stroke-linecap="round"/>`),
 headset:TILE('headset','#2F8F6B','#134A33','#F2EBDD','#04150E',`<path d="M15.8 27.2v-3.4a8.2 8.2 0 0 1 16.4 0v3.4" fill="none" stroke="§" stroke-width="2.9" stroke-linecap="round"/><rect x="13.4" y="25.4" width="5.2" height="8.4" rx="2.4" fill="§"/><rect x="29.4" y="25.4" width="5.2" height="8.4" rx="2.4" fill="§"/><path d="M32.6 33.8c-.2 2.9-2.7 4.3-6.2 4.3" fill="none" stroke="§" stroke-width="2.7" stroke-linecap="round"/><circle cx="24.6" cy="38.2" r="2" fill="§"/>`),
 scale:TILE('scale','#C4DCCE','#9CC3AB','#0F2A22','#EAF5EE',`<path d="M24 14.5V33M17.5 35.5h13" stroke="§" stroke-width="2.7" stroke-linecap="round" fill="none"/><circle cx="24" cy="11.8" r="2.1" fill="§"/><path d="M11.5 17h25" stroke="§" stroke-width="2.7" stroke-linecap="round"/><path d="M11.5 17L7.8 25h7.4z" fill="§"/><path d="M36.5 17l-3.7 8h7.4z" fill="§"/><path d="M7.2 25h8.6c-.6 1.9-2.2 3-4.3 3s-3.7-1.1-4.3-3zM32.2 25h8.6c-.6 1.9-2.2 3-4.3 3s-3.7-1.1-4.3-3z" fill="§"/>`),
 book:TILE('book','#2E7D64','#123B2A','#F2EBDD','#04150E',`<path d="M16.5 12.5h13a2 2 0 0 1 2 2v19a2 2 0 0 1-2 2h-13z" fill="§"/><path d="M16.5 12.5a2 2 0 0 0-2 2v19a2 2 0 0 1 2 2z" fill="§" opacity=".65"/>`,`<path d="M26.8 12.5v8.2l-2.6-2.1-2.6 2.1v-8.2z" fill="#7FB89A"/>`),
 heart:TILE('heart','#1E5B44','#0B2A20','#F2EBDD','#04150E',`<path d="M24 35.8S13.2 28.7 13.2 20.8c0-3.4 2.5-5.9 5.6-5.9 2.1 0 4 1.2 5.2 3.1 1.2-1.9 3.1-3.1 5.2-3.1 3.1 0 5.6 2.5 5.6 5.9 0 7.9-10.8 15-10.8 15z" fill="§"/>`,`<path d="M16.8 24.2h3.9l1.8-3.5 2.7 5.6 1.9-2.1h4.2" fill="none" stroke="#0F2A22" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" opacity=".45"/>`),
 money:TILE('money','#57B98F','#1D6A4C','#F2EBDD','#04150E',`<circle cx="24" cy="24" r="11.2" fill="§"/>`,`<circle cx="24" cy="24" r="8.1" fill="none" stroke="#0F2A22" stroke-width="1.6" opacity=".35"/><path d="M24 17.6v12.8M27.7 20.7c-.7-1.3-2-2-3.7-2-2.2 0-3.7 1.1-3.7 2.7 0 3.5 7.4 1.9 7.4 4.9 0 1.6-1.6 2.7-3.7 2.7-1.7 0-3.1-.8-3.8-2" fill="none" stroke="#0F2A22" stroke-width="2.2" stroke-linecap="round" opacity=".55"/>`),
 chart:TILE('chart','#2E7D64','#123B2A','#F2EBDD','#04150E',`<rect x="15" y="25" width="4.4" height="8" rx="1.1" fill="§"/><rect x="21.8" y="19" width="4.4" height="14" rx="1.1" fill="§"/><rect x="28.6" y="22" width="4.4" height="11" rx="1.1" fill="§"/><path d="M13.5 35.5h21" stroke="§" stroke-width="2.7" stroke-linecap="round"/>`),
 scan:TILE('scan','#57B98F','#1D6A4C','#F2EBDD','#04150E',`<path d="M10.5 17V13a2.5 2.5 0 0 1 2.5-2.5h4.5M30.5 10.5H35A2.5 2.5 0 0 1 37.5 13v4M37.5 31v4a2.5 2.5 0 0 1-2.5 2.5h-4.5M17.5 37.5H13A2.5 2.5 0 0 1 10.5 35v-4M14 24h20" fill="none" stroke="§" stroke-width="2.8" stroke-linecap="round"/>`),
 chat:TILE('chat','#A9C8B8','#7FB89A','#0F2A22','#EAF5EE',`<path d="M12.5 14.5h23a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H24l-7.2 5.2v-5.2h-4.3a2 2 0 0 1-2-2v-11a2 2 0 0 1 2-2z" fill="§"/>`,`<path d="M17.5 20h13M17.5 24h9" stroke="#17573F" stroke-width="2.3" stroke-linecap="round" opacity=".6"/>`),
 shield:TILE('shield','#1D6A4C','#0C2B21','#F2EBDD','#04150E',`<path d="M24 10.5l9.5 3.4v8c0 7.3-4 12.4-9.5 15.6C18.5 34.3 14.5 29.2 14.5 21.9v-8z" fill="§"/>`,`<path d="M19.8 23.6l3 3 5.4-5.8" fill="none" stroke="#7FB89A" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>`),
 users:TILE('users','#3E9B78','#17573F','#F2EBDD','#04150E',`<circle cx="19" cy="19.5" r="4.6" fill="§"/><path d="M10.8 34.6a8.6 8.6 0 0 1 16.4 0z" fill="§"/><circle cx="31.5" cy="21" r="3.6" fill="§"/><path d="M30.4 26.4a7.4 7.4 0 0 1 6.9 7.2l-.1 1h-6.4a10.4 10.4 0 0 0-.4-8.2z" fill="§"/>`),
 search:TILE('search','#8FBEA6','#5FA383','#0F2A22','#EAF5EE',`<circle cx="21.5" cy="21.5" r="8" fill="none" stroke="§" stroke-width="3"/><path d="M27.5 27.5L35 35" stroke="§" stroke-width="3.2" stroke-linecap="round"/>`),
 check:TILE('check','#2E7D64','#123B2A','#F2EBDD','#04150E',`<circle cx="24" cy="24" r="11" fill="§"/>`,`<path d="M18.5 24.4l3.8 3.8 7.2-7.6" fill="none" stroke="#A9C8B8" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>`)
};
const ic=k=>`<span class="ic" aria-hidden="true"><svg viewBox="0 0 48 48">${ICON[k]||''}</svg></span>`;
/* ---------- login / cadastro ---------- */
async function auth(path,body){const r=await fetch('/api/auth/'+path,{method:'POST',headers:{'content-type':'application/json'},credentials:'same-origin',body:JSON.stringify(body)});let j={};try{j=await r.json()}catch{}if(!r.ok||!j.ok)throw new Error(j.error||'Não foi possível agora. Tente de novo.');return j.user}
function onboarding(mode){
  mode=mode||(new URLSearchParams(location.search).has('invite')?'signup':(ls.get('axl_had_account',false)?'login':'signup'));
  const inviteToken=new URLSearchParams(location.search).get('invite');
  $('#bar').hidden=true;$('#foot').hidden=true;
  const pw=(id,ac)=>`<div class="pw"><input id="${id}" name="senha" type="password" required autocomplete="${ac}" minlength="8" placeholder="Mínimo 8 caracteres"><button type="button" class="eye" aria-label="Mostrar senha" data-eye="${id}">Mostrar</button></div>`;
  main.innerHTML=`<div class="onb">
  <div class="onb-l">
    <a class="brand" href="/lab/" aria-label="Voltar ao Axis"><svg width="30" height="34" viewBox="0 0 44 50" aria-hidden="true"><polygon points="21,2 0,46 15,46" fill="#F2EBDD"/><polygon points="22,5 42,46 28,46 20.5,19" fill="#7FB89A"/></svg><b>AXIS</b><span>LAB</span></a>
    <div>
      <div class="eyebrow" style="color:var(--sage)">Ferramentas para médicos</div>
      <h1>Ferramentas para o dia a dia do médico.</h1>
      <ul><li>Consulta com IA: grave e receba a evolução pronta</li><li>Documentos, calculadoras clínicas e novidades da sua área</li><li>Financeiro, glosas de convênio e marketing dentro do CFM</li><li>Secretária, jurídico e a sua vida fora do consultório</li></ul>
    </div>
    <p style="font-size:13px;color:rgba(242,235,221,.5)">Feito pela AXIS · marketing, IA e sistemas para médicos</p>
  </div>
  <div class="onb-r"><div style="width:100%;max-width:480px;margin:0 auto">
    <div class="tabs" role="tablist" aria-label="Acesso">
      <button class="opt" type="button" role="tab" data-mode="login" aria-pressed="${mode==='login'}">Entrar</button>
      <button class="opt" type="button" role="tab" data-mode="signup" aria-pressed="${mode==='signup'}">Criar conta</button>
    </div>
    ${mode==='login'?`<form id="authF" novalidate style="display:grid;gap:16px">
      <div><h2 style="font-size:28px">Bem-vindo(a) de volta.</h2></div>
      <div class="field"><label for="l-mail">E-mail</label><input id="l-mail" name="email" type="email" required autocomplete="email" placeholder="voce@clinica.com.br"></div>
      <div class="field"><label for="l-pw">Senha</label>${pw('l-pw','current-password')}</div>
      <p class="hint" id="authErr" role="alert" style="color:var(--red)"></p>
      <button class="btn" type="submit">Entrar</button>
      <p class="hint">Esqueceu a senha? Fale com a AXIS no <a href="https://instagram.com/axismed_marketing" target="_blank" rel="noopener">Instagram</a> que liberamos um novo acesso.</p>
    </form>`:`<form id="authF" novalidate style="display:grid;gap:16px">
      <div><h2 style="font-size:28px">${inviteToken?"Ative seu presente de 1 ano.":"Crie seu acesso."}</h2><p class="muted" style="margin-top:4px">${inviteToken?"Convite promocional Axis. Confirme seus dados abaixo.":"Leva menos de um minuto. Só nome, e-mail e senha são obrigatórios — telefone e Instagram você preenche se quiser."}</p></div>
      <div class="field"><label for="f-nome">Seu nome</label><input id="f-nome" name="nome" required autocomplete="name" placeholder="Dra. Ana Souza"></div>
      <div class="field"><label for="f-wa">Telefone com DDD <span class="muted">(opcional)</span></label><input id="f-wa" name="whatsapp" type="tel" autocomplete="tel" placeholder="(48) 99999-9999"></div>
      <div class="field"><label for="f-mail">E-mail</label><input id="f-mail" name="email" type="email" required autocomplete="email" placeholder="voce@clinica.com.br"></div>
      <div class="field"><label for="f-insta">Instagram do médico <span class="muted">(opcional)</span></label><input id="f-insta" name="instagram" maxlength="80" placeholder="@seuperfil"></div>
      <div class="field"><label for="f-pw">Crie uma senha</label>${pw('f-pw','new-password')}</div>
      <label class="consent"><input type="checkbox" id="f-ok" name="consent"> <span>Concordo com o uso dos meus dados cadastrais para manter a conta e comunicar sobre o serviço. Não informe dados de pacientes.</span></label>
      <p class="hint" id="authErr" role="alert" style="color:var(--red)"></p>
      <button class="btn" type="submit">Criar conta e entrar</button>
    </form>`}
  </div></div></div>
  <div id="invite-note" class="sr" aria-live="polite"></div>`;
  if(inviteToken && mode==='signup'){
    fetch('/api/auth/invite-info?token='+encodeURIComponent(inviteToken)).then(r=>r.json()).then(j=>{
      const err=$('#authErr');if(!err)return;
      if(!j.ok){err.textContent=j.error||'Convite indisponível.';return}
      const field=$('#f-mail');if(field){field.value=j.email;field.readOnly=true;}
    }).catch(()=>{});
  }
  main.addEventListener('click',e=>{const t=e.target.closest('[data-mode]');if(t){onboarding(t.dataset.mode)}
    const eye=e.target.closest('[data-eye]');if(eye){const i=$('#'+eye.dataset.eye);const sh=i.type==='password';i.type=sh?'text':'password';eye.textContent=sh?'Ocultar':'Mostrar'}});
  $('#authF').addEventListener('submit',async e=>{
    e.preventDefault();const f=Object.fromEntries(new FormData(e.target).entries());const err=$('#authErr');err.textContent='';
    const btn=e.target.querySelector('[type=submit]');btn.disabled=true;const old=btn.textContent;btn.textContent='Aguarde…';
    try{
      if(mode==='signup'){
        if(!f.nome||!f.email)throw new Error('Preencha seu nome e e-mail para criar o acesso.');
        if(f.whatsapp&&String(f.whatsapp).replace(/\D/g,'').length<10)throw new Error('Confira o WhatsApp com DDD — ou apague o campo, ele é opcional.');
        if(String(f.senha||'').length<8)throw new Error('A senha precisa ter pelo menos 8 caracteres.');
        if(!$('#f-ok').checked)throw new Error('Marque a autorização para continuar.');
        f.consent=true;
        if(inviteToken)f.invite_token=inviteToken;
      }
      const u=await auth(mode,f);ls.set('axl_had_account',true);const nx=new URLSearchParams(location.search).get('next');if(nx&&/^\/[a-z]/.test(nx)){location.href=nx;return}user=u;if(inviteToken && mode==='login'){try{await auth('redeem',{invite_token:inviteToken})}catch(x){toast(x.message)}}if(inviteToken){history.replaceState(null,'',location.pathname+'#/')}location.hash='#/';route();
    }catch(x){err.textContent=x.message;btn.disabled=false;btn.textContent=old}
  });
}


/* ---------- IA (Cloudflare Workers AI via /api/ai) ---------- */
async function ai(task, payload){
  const r=await fetch('/api/ai',{method:'POST',headers:{'content-type':'application/json'},credentials:'same-origin',body:JSON.stringify({task,...payload})});
  let j={};try{j=await r.json()}catch{}
  if(!r.ok||!j.ok)throw new Error(j.error||'A IA não respondeu agora. Tente de novo em instantes.');
  return j;
}
function md(s){ // markdown simples -> html seguro (com tabelas)
  const lines=esc(s||'').split('\n');let out='',ul=false,tbl=null;
  const flushTbl=()=>{if(!tbl||!tbl.length)return;const head=tbl[0],rows=tbl.slice(1);out+='<div class="tscroll"><table class="mdt"><thead><tr>'+head.map(x=>`<th>${x}</th>`).join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+head.map((_,i)=>`<td>${r[i]||''}</td>`).join('')+'</tr>').join('')+'</tbody></table></div>';tbl=null};
  const flushUl=()=>{if(ul){out+='</ul>';ul=false}};
  for(let l of lines){
    l=l.replace(/\*\*(.+?)\*\*/g,'<b>$1</b>');
    if(/^\s*\|.*\|\s*$/.test(l)){flushUl();const cells=l.trim().replace(/^\||\|$/g,'').split('|').map(x=>x.trim());if(cells.every(x=>/^:?-{2,}:?$/.test(x)))continue;(tbl=tbl||[]).push(cells);continue}
    flushTbl();
    if(/^\s*[-•*]\s+/.test(l)){if(!ul){out+='<ul>';ul=true}out+='<li>'+l.replace(/^\s*[-•*]\s+/,'')+'</li>';continue}
    flushUl();
    if(/^#{1,4}\s/.test(l))out+='<h4>'+l.replace(/^#{1,4}\s/,'')+'</h4>';
    else if(l.trim())out+='<p>'+l+'</p>';
  }
  flushTbl();flushUl();
  return out;
}
function aiBox(id){return `<div class="aiout" id="${id}" aria-live="polite"></div>`}
function aiLoading(el,txt){el.innerHTML=`<div class="aiload"><span class="spin" aria-hidden="true"></span>${txt||'A IA está trabalhando…'}</div>`}
function aiResult(el,text,opts={}){
  el.innerHTML=`<div class="aires">${md(text)}</div><div class="airow"><button class="btn ghost sm" type="button" data-copy>Copiar</button>${opts.print?'<button class="btn ghost sm" type="button" onclick="print()">Imprimir / PDF</button>':''}</div><p class="hint">Gerado por IA. Revise antes de usar: a decisão é sempre do médico.</p>`;
  el.querySelector('[data-copy]').onclick=()=>navigator.clipboard?.writeText(text).then(()=>toast('Copiado'));
  el._text=text;
}
function aiError(el,e){el.innerHTML=`<p class="err">${esc(e.message)}</p>`}

/* ---------- registro das 10 ferramentas ---------- */
const TOOLS=[
 {id:'tools',ic:'kit',t:'Ferramentas da Axis',d:'Checklists, repasses e acesso rápido aos documentos, calculadoras e plantões.',mods:[['inicio','Visão geral',()=>window.axToolsHome],['check','Axis Check',()=>window.axToolsCheck],['repasse','Axis Repasse',()=>window.axToolsRepasse]]},
 {id:'consulta',ic:'mic',t:'Consulta IA',d:'Grave ou dite a consulta e receba evolução, orientações ao paciente e documentos prontos.',mods:[['gravar','Consulta',()=>window.mConsulta]]},
 {id:'documentos',ic:'doc',t:'Central de Documentos',d:'Atestado, relatórios, justificativas, termos e encaminhamentos em segundos.',mods:[['modelos','Modelos rápidos',()=>documentos],['ia','Escrever com IA',()=>window.mDocIA]]},
 {id:'calc',ic:'calc',t:'Calculadoras Clínicas',d:'IMC, função renal, idade gestacional, dose por peso, escores e conversões.',mods:[['imc','IMC e superfície',()=>window.cIMC],['renal','Função renal',()=>window.cRenal],['ig','Idade gestacional',()=>window.cIG],['dose','Dose por peso',()=>window.cDose],['escores','Escores',()=>window.cEscores],['conv','Conversões',()=>window.cConv]]},
 {id:'radar',ic:'radar',t:'Radar Médico',d:'Novidades da sua especialidade e resumo prático de qualquer artigo.',mods:[['novidades','Novidades',()=>window.mRadar],['artigo','Resumir artigo',()=>window.mArtigo],['revisao','Revisão para prova',()=>window.mRevisao]]},
 {id:'financeiro',ic:'coin',t:'Financeiro do Consultório',d:'Quanto cobrar, convênios, PF ou PJ, meta do mês, reajuste e equipamentos.',mods:[['cobrar','Quanto cobrar',()=>cobrar],['convenios','Convênios',()=>convenios],['meta','Meta do mês',()=>window.fMeta],['pfpj','PF ou PJ',()=>window.fPFPJ],['reajuste','Reajuste',()=>window.fReajuste],['equip','Equipamento',()=>window.fEquip]]},
 {id:'auditor',ic:'audit',t:'Auditor de Convênios',d:'Cole o demonstrativo: veja as glosas, o dinheiro parado e o recurso pronto.',mods:[['glosas','Glosas e recurso',()=>window.mGlosas],['receber','A receber',()=>window.mReceber]]},
 {id:'estudio',ic:'mega',t:'Estúdio de Marketing Ético',d:'Raio-X, ideias de posts, roteiros, verificador CFM e respostas a avaliações.',mods:[['raiox','Raio-X',()=>raiox],['posts','Ideias de posts',()=>window.mPosts],['cfm','Verificador CFM',()=>window.mCFM],['avaliacoes','Responder avaliação',()=>window.mAval],['datas','Datas da saúde',()=>window.mDatas]]},
 {id:'secretaria',ic:'headset',t:'Central da Secretária',d:'Scripts, treino com paciente difícil, mensagens delicadas e rotinas.',mods:[['scripts','Scripts',()=>scripts],['treino','Treino com IA',()=>window.mTreino],['mensagem','Mensagem difícil',()=>window.mMsg],['rotina','Abertura e fechamento',()=>window.mRotina]]},
 {id:'juridico',ic:'scale',t:'Escudo Jurídico',d:'LGPD, termos, modelos de contrato e dúvidas sobre as regras do CFM.',mods:[['lgpd','Checklist LGPD',()=>lgpd],['posso','Posso fazer isso?',()=>window.mPosso],['modelos','Modelos',()=>window.mModelosJur]]},
 {id:'guias',ic:'book',t:'Guias Axis',d:'Guias práticos para baixar: vídeo, Instagram, WhatsApp da clínica, Google e regras do CFM.',mods:[['baixar','Guias para baixar',()=>window.mGuias]]},
 {id:'vida',ic:'heart',t:'Vida do Médico',d:'Plantões, cardápio, treino, sono pós-plantão, pausa e finanças pessoais.',mods:[['plantoes','Plantões',()=>window.vPlantoes],['cardapio','Cardápio',()=>window.vCardapio],['treino','Corrida e treino',()=>window.vTreino],['sono','Sono e plantão',()=>window.vSono],['pausa','Pausa de 3 minutos',()=>window.vPausa],['futuro','Liberdade financeira',()=>window.vFuturo]]}
];
let CUR={tool:null,mod:null};

/* ---------- início ---------- */
function home(p){
  const first=(p.nome||'').replace(/^(dra?\.?\s*)/i,'').split(' ')[0];
  main.innerHTML=`<div class="wrap">
  <section class="hello"><h1>Olá, ${esc(first||'doutor(a)')}.</h1><p>O que vamos resolver hoje?</p></section>
  ${p.is_admin?'<div style="margin:0 0 20px"><a href="#/admin" class="btn" style="text-decoration:none;background:var(--forest);color:var(--cream)">Gerenciar convites promocionais</a></div>':''}
    <a href=\"#/axis\" style=\"position:relative;display:flex;gap:14px;align-items:center;text-decoration:none;margin:0 0 20px;background:linear-gradient(120deg,var(--forest) 0%,#0B2A20 100%);color:var(--cream);border-radius:20px;padding:15px 18px;overflow:hidden;box-shadow:0 10px 26px rgba(7,32,24,.25)\">
    <span style=\"flex:1;min-width:0\"><span class=\"eyebrow\" style=\"color:var(--sage-2);white-space:nowrap\">IA própria da Axis · grátis</span>
    <span style=\"display:block;font-family:var(--display);font-size:21px;line-height:1.15;margin-top:3px\">Fale com o robô Axis</span>
    <span style=\"display:block;opacity:.75;font-size:13px;margin-top:3px\">Texto, áudio ou foto — e imagens de volta.</span>
    <span style=\"display:inline-block;margin-top:10px;background:var(--sage-2);color:var(--forest);font-weight:700;font-size:13.5px;border-radius:999px;padding:8px 16px\">Conversar</span></span>
    <span style=\"position:relative;flex:none;width:112px;align-self:flex-end;margin:0 -2px -15px 0;filter:drop-shadow(0 10px 16px rgba(0,0,0,.4));animation:axfloat 3.4s ease-in-out infinite\"><span style=\"display:block;position:relative;transform-origin:50% 88%;animation:axtilt 9s ease-in-out infinite\"><img src=\"/guias/img/robo-card-base.png?v=2\" alt=\"Robô Axis\" style=\"display:block;width:100%;height:auto\"><span style=\"position:absolute;inset:0;animation:axlook 8s ease-in-out infinite\"><img src=\"/guias/img/robo-card-eyes.png?v=2\" alt=\"\" style=\"display:block;width:100%;height:100%;transform-origin:50% 25%;animation:axblink 5.2s ease-in-out infinite\"></span></span></span>
  </a>
  <div class="tools">${TOOLS.map((t,i)=>`<a class="tool${i===0?' hero-tool':''}" href="#/${t.id}">${ic(t.ic)}<h3>${t.t}</h3><p>${t.d}</p><span class="tag">${t.mods.length>1?t.mods.length+' ferramentas':'Abrir'}</span></a>`).join('')}</div>
  <div class="card" style="margin:20px 0 48px;display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between;background:var(--forest);color:var(--cream);border:0">
    <div style="max-width:560px"><div class="eyebrow" style="color:var(--sage-2)">Quer que a gente faça por você?</div><p style="margin-top:8px;font-size:17px">A AXIS cuida do site, do Google, do Instagram, dos anúncios e da secretária de IA do seu consultório.</p></div>
    <a class="btn" style="background:var(--cream);color:var(--forest)" href="https://instagram.com/axismed_marketing" target="_blank" rel="noopener">Falar com a AXIS</a>
  </div></div>`;
}
/* cabeçalho de cada módulo: volta, nome da ferramenta e abas */
function head(t,s){
  const tool=TOOLS.find(x=>x.id===CUR.tool);
  const tabs=tool&&tool.mods.length>1?`<nav class="mtabs" aria-label="${esc(tool.t)}">${tool.mods.map(([id,nm])=>`<a href="#/${tool.id}/${id}" class="${id===CUR.mod?'on':''}" ${id===CUR.mod?'aria-current="page"':''}>${nm}</a>`).join('')}</nav>`:'';
  return `<div class="wrap"><div class="view-h noprint"><a class="back" href="#/">‹ Todas as ferramentas</a>${tool?`<div class="eyebrow">${esc(tool.t)}</div>`:''}${tabs}<h1>${t}</h1>${s?`<p class="muted" style="max-width:680px">${s}</p>`:''}</div>`;
}

function adminInvites(){
  main.innerHTML='<div class="wrap"><div class="view-h"><a class="back" href="#/">‹ Voltar às ferramentas</a><div class="eyebrow">Administração Axis</div><h1>Convites promocionais</h1><p class="muted">Gere um acesso gratuito de 365 dias, vinculado ao e-mail do médico.</p></div><form id="promo-form" class="card form-sec" style="max-width:700px;margin-bottom:18px"><div class="field"><label for="promo-email">E-mail de quem vai receber</label><input id="promo-email" name="email" type="email" required placeholder="medico@exemplo.com"></div><button class="btn" type="submit">Criar convite e enviar</button><p class="hint">O link é válido por 7 dias e só pode ser usado com o e-mail indicado. O benefício começa na ativação e dura 365 dias.</p></form><div id="promo-result" aria-live="polite"></div><div class="card" style="margin:18px 0 40px"><h3>Últimos convites</h3><div id="promo-list" style="margin-top:12px">Carregando…</div></div></div>';
  const status=()=>fetch('/api/auth/invites',{credentials:'same-origin'}).then(r=>r.json()).then(j=>{
    const box=$('#promo-list');if(!box)return;
    box.innerHTML=j.ok?(j.invites.length?j.invites.map(i=>'<div style="padding:12px 0;border-bottom:1px solid #ddd"><b>'+esc(i.email)+'</b><br><span class="muted">'+(i.redeemed_at?'Ativado em '+esc(i.redeemed_at):i.email_sent_at?'E-mail enviado · aguardando ativação':'Aguardando envio/ativação')+' · Convite criado '+esc(i.created_at)+'</span></div>').join(''):'Nenhum convite criado.'):esc(j.error||'Falha ao carregar.');
  }).catch(()=>{});
  status();
  $('#promo-form').addEventListener('submit',async e=>{
    e.preventDefault();const b=e.target.querySelector('button');b.disabled=true;b.textContent='Criando…';
    const result=$('#promo-result');
    try{
      const r=await fetch('/api/auth/invite',{method:'POST',credentials:'same-origin',headers:{'content-type':'application/json'},body:JSON.stringify({email:e.target.elements.email.value})});
      const j=await r.json();if(!r.ok||!j.ok)throw new Error(j.error||'Falha no convite.');
      result.innerHTML='<div class="card" style="margin-top:12px"><b>'+esc(j.sent?'Convite enviado por e-mail':'Convite criado — envio automático não configurado')+'</b><p class="muted" style="margin-top:8px">Link único para o destinatário:</p><input id="promo-link" readonly style="width:100%" value="'+esc(j.url)+'"><div style="display:flex;gap:8px;margin-top:12px;flex-wrap:wrap"><button class="opt" type="button" id="promo-copy">Copiar link</button><a class="opt" id="promo-manual" href="mailto:'+encodeURIComponent(j.email)+'?subject='+encodeURIComponent('Convite Axis — acesso promocional de 1 ano')+'&body='+encodeURIComponent('Você recebeu um convite do Axis para acesso promocional por 1 ano. Ative em até 7 dias: '+j.url)+'">Enviar pelo meu e-mail</a></div></div>';
      $('#promo-copy').onclick=()=>navigator.clipboard.writeText(j.url).then(()=>toast('Link copiado'));
      status();
    }catch(x){result.innerHTML='<p class="err">'+esc(x.message)+'</p>'}
    finally{b.disabled=false;b.textContent='Criar convite e enviar'}
  });
}

/* ---------- roteador ---------- */
let user;
async function loadUser(){try{const r=await fetch('/api/auth/me',{credentials:'same-origin'});const j=await r.json();return j.user||null}catch{return null}}
async function route(){
  const fresh=main.cloneNode(false);main.replaceWith(fresh);main=fresh;
  if(user===undefined){main.innerHTML='<div class="wrap" style="padding:80px 0;color:var(--mute)">Carregando…</div>';user=await loadUser()}
  if(!user){onboarding();return}
  {const nx=new URLSearchParams(location.search).get('next');if(nx&&/^\/[a-z]/.test(nx)){location.replace(nx);return}}
  $('#bar').hidden=false;$('#foot').hidden=false;
  const [tid,mid]=location.hash.replace(/^#\/?/,'').split('/');
  const ALIAS={calculadoras:'calc',calculadora:'calc',financas:'financeiro',financa:'financeiro',marketing:'estudio',escudo:'juridico',ferramentas:'tools',glosas:'auditor'};
  if(ALIAS[tid]){location.replace('#/'+ALIAS[tid]+(mid?'/'+mid:''));return}
  if(tid==='admin' && user.is_admin){CUR={tool:null,mod:null};adminInvites();return}
  if(tid==='axis'){CUR={tool:null,mod:null};window.mAxis(user);document.title='Axis · IA da Axis';scrollTo(0,0);return}
  const tool=TOOLS.find(t=>t.id===tid);
  if(!tool){CUR={tool:null,mod:null};home(user);document.title='Axis';scrollTo(0,0);return}
  const mod=tool.mods.find(m=>m[0]===mid)||tool.mods[0];
  CUR={tool:tool.id,mod:mod[0]};
  const fn=mod[2]();
  if(typeof fn==='function')fn(user);else main.innerHTML=head(mod[1],'Em breve.')+'</div>';
  document.title=`${mod[1]} · ${tool.t} · Axis`;scrollTo(0,0);
}
$('#logout').addEventListener('click',async()=>{try{await fetch('/api/auth/logout',{method:'POST',credentials:'same-origin'})}catch{}user=null;location.hash='';route()});
addEventListener('hashchange',()=>route());
document.addEventListener('DOMContentLoaded',()=>route());
