/* Módulos com IA (Cloudflare Workers AI via /api/ai) + auxiliares */
const ta=(k,l,ph='',rows=6)=>`<div class="field"><label for="a-${k}">${l}</label><textarea id="a-${k}" data-a="${k}" rows="${rows}" placeholder="${esc(ph)}"></textarea></div>`;
const inp=(k,l,ph='',v='')=>`<div class="field"><label for="a-${k}">${l}</label><input id="a-${k}" data-a="${k}" placeholder="${esc(ph)}" value="${esc(v)}"></div>`;
const opt=(k,l,opts)=>`<div class="field"><label for="a-${k}">${l}</label><select id="a-${k}" data-a="${k}">${opts.map(o=>`<option>${esc(o)}</option>`).join('')}</select></div>`;
function vals(root){const v={};root.querySelectorAll('[data-a]').forEach(i=>v[i.dataset.a]=i.value.trim());return v}

/* página padrão: formulário + botão + resultado */
function aiPage(title,sub,fields,task,o={}){
  main.innerHTML=head(title,sub)+`<form class="card form-sec aiform noprint" id="aif">${fields}<div class="airow"><button class="btn" type="submit">${o.btn||'Gerar'}</button>${o.extra||''}</div><p class="hint">${o.hint||'Não coloque nome, CPF ou outros dados que identifiquem o paciente.'}</p></form>${aiBox('aio')}</div>`;
  const f=$('#aif'),out=$('#aio');
  f.addEventListener('submit',async e=>{e.preventDefault();const v=o.collect?await o.collect(f):vals(f);if(!v)return;
    const b=f.querySelector('[type=submit]');b.disabled=true;aiLoading(out,o.loading);
    try{const j=await ai(task,v);aiResult(out,j.text,{print:o.print});o.after&&o.after(j,out)}catch(err){aiError(out,err)}finally{b.disabled=false}});
  o.init&&o.init(f);
}

/* ---------- 1. Consulta IA ---------- */
/* áudio -> PCM 16 kHz mono -> trechos WAV de 30 s -> /api/ai (stt) em paralelo */
async function toChunks(blob,sec=30){
  const AC=window.AudioContext||window.webkitAudioContext;const ac=new AC();
  const buf=await new Promise((ok,no)=>{blob.arrayBuffer().then(ab=>{const p=ac.decodeAudioData(ab,ok,no);if(p&&p.then)p.then(ok,no)},no)});
  ac.close&&ac.close();
  const n=Math.ceil(buf.duration*16000);const oc=new OfflineAudioContext(1,n,16000);const src=oc.createBufferSource();src.buffer=buf;src.connect(oc.destination);src.start();
  const pcm=(await oc.startRendering()).getChannelData(0);const per=sec*16000,out=[];
  for(let i=0;i<pcm.length;i+=per){const sl=pcm.subarray(i,i+per);if(sl.length<16000*0.8)break;out.push(wav(sl))}
  return out;
}
function wav(f){const b=new ArrayBuffer(44+f.length*2),v=new DataView(b),w=(o,s)=>[...s].forEach((c,i)=>v.setUint8(o+i,c.charCodeAt(0)));
  w(0,'RIFF');v.setUint32(4,36+f.length*2,true);w(8,'WAVE');w(12,'fmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,16000,true);v.setUint32(28,32000,true);v.setUint16(32,2,true);v.setUint16(34,16,true);w(36,'data');v.setUint32(40,f.length*2,true);
  for(let i=0;i<f.length;i++){const x=Math.max(-1,Math.min(1,f[i]));v.setInt16(44+i*2,x<0?x*0x8000:x*0x7fff,true)}
  let s='';const u=new Uint8Array(b);for(let i=0;i<u.length;i+=0x8000)s+=String.fromCharCode.apply(null,u.subarray(i,i+0x8000));return btoa(s)}
async function transcribe(blob,onp){
  const parts=await toChunks(blob);if(!parts.length)throw new Error('A gravação ficou curta demais.');
  const res=new Array(parts.length);let done=0,next=0;
  const worker=async()=>{while(next<parts.length){const i=next++;let t=2;while(t--){try{res[i]=(await ai('stt',{audio:parts[i]})).text;break}catch(e){if(!t)throw e}}onp(++done,parts.length)}};
  await Promise.all([worker(),worker(),worker()]);
  return res.filter(Boolean).join(' ').replace(/\s+/g,' ').trim();
}
window.mConsulta=p=>{
  let rec=null,chunks=[],t0=0,tick=null;
  aiPage('Consulta IA','Grave a consulta (com o consentimento do paciente) ou cole suas anotações. A IA devolve a evolução em SOAP, as orientações ao paciente e os documentos sugeridos. O áudio não é guardado.',
  `<div class="recpanel" id="recPanel">
     <div class="recpanel-ic">${ic('mic')}</div>
     <button class="recbtn2" type="button" id="recB" aria-pressed="false" aria-label="Gravar consulta"><span class="recpulse" aria-hidden="true"></span><svg class="recmic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="2.8" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.8 21h6.4"/></svg></button>
     <div class="recmeta"><div class="rect" id="recT">00:00</div><span id="recL" class="reclabel">Gravar consulta</span></div>
     <div class="wave" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
   </div>
   <p class="hint recstatus" id="recS">Toque no microfone para gravar. Toque de novo para parar: a transcrição aparece abaixo e a documentação é gerada.</p>
   <div class="editor3d">
     <div class="editor3d-h"><span class="editor3d-t"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17 3a2.8 2.8 0 1 1 4 4L8.5 19.5 2 21l1.5-6.5z"/></svg>Transcrição e anotações</span><span class="editor3d-tag">Pode editar</span></div>
     <textarea id="a-texto" data-a="texto" rows="7" placeholder="Ex.: Paciente 54 anos, refere cefaleia há 2 semanas…"></textarea>
     <div class="editor3d-f">Dica: o teclado do celular também dita por voz — toque no microfone do teclado para falar em vez de digitar.</div>
   </div>`,
  'consulta',{btn:'<svg class="btnic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l1.7 4.3L18 9l-4.3 1.7L12 15l-1.7-4.3L6 9l4.3-1.7z"/><path d="M18.6 14.4l.8 2.1 2.1.8-2.1.8-.8 2.1-.8-2.1-2.1-.8 2.1-.8z"/></svg> Gerar documentação',print:true,loading:'Organizando a consulta…',
   hint:'Peça autorização ao paciente antes de gravar. Revise tudo antes de colar no prontuário.',
   collect:async f=>{const v=vals(f);if(!v.texto){toast('Grave ou escreva algo antes');return null}return v},
   init:f=>{const B=$('#recB'),L=$('#recL'),T=$('#recT'),S=$('#recS'),X=$('#a-texto'),P=$('#recPanel');
    if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder){B.disabled=true;S.textContent='Este navegador não grava áudio. Use a caixa de texto (o teclado do celular tem ditado).';return}
    B.onclick=async()=>{
      if(rec&&rec.state==='recording'){rec.stop();return}
      try{const st=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true}});chunks=[];
        const mt=['audio/webm;codecs=opus','audio/mp4','audio/webm'].find(m=>MediaRecorder.isTypeSupported?.(m))||'';
        rec=new MediaRecorder(st,mt?{mimeType:mt}:undefined);
        rec.ondataavailable=e=>e.data.size&&chunks.push(e.data);
        rec.onstop=async()=>{st.getTracks().forEach(x=>x.stop());clearInterval(tick);if(P)P.classList.remove('recording');B.setAttribute('aria-pressed','false');L.textContent='Gravar de novo';B.disabled=true;
          S.textContent='Preparando o áudio…';
          try{const txt=await transcribe(new Blob(chunks,{type:rec.mimeType||'audio/webm'}),(d,n)=>S.textContent=`Transcrevendo… ${Math.round(d/n*100)}%`);
            if(!txt)throw new Error('Não consegui entender o áudio. Tente gravar mais perto do microfone.');
            X.value=(X.value?X.value+'\n\n':'')+txt;S.textContent='Transcrição pronta. Gerando a documentação…';f.requestSubmit()}
          catch(e){S.textContent=e.message||'Não consegui transcrever. Tente de novo.'}finally{B.disabled=false;chunks=[]}};
        rec.start(1000);t0=Date.now();if(P)P.classList.add('recording');B.setAttribute('aria-pressed','true');L.textContent='Parar e gerar';S.textContent='Gravando…';
        tick=setInterval(()=>{const s=Math.floor((Date.now()-t0)/1000);T.textContent=`${String(Math.floor(s/60)).padStart(2,'0')}:${String(s%60).padStart(2,'0')}`;if(s>=3600)rec.stop()},500);
      }catch{S.textContent='Sem acesso ao microfone. Libere a permissão no navegador.'}
    }}});
};

/* ---------- 2. Documentos com IA ---------- */
window.mDocIA=p=>aiPage('Escrever documento com IA','Diga o que precisa e a IA redige no padrão formal. Os campos do paciente ficam entre colchetes para você completar.',
 `${opt('tipo','Documento',['Relatório médico','Laudo','Justificativa para convênio (OPME/procedimento)','Termo de consentimento livre e esclarecido','Encaminhamento','Declaração','Carta para outro médico','Recusa de procedimento'])}${ta('contexto','O que precisa constar','Ex.: justificar ressonância de joelho para convênio, dor há 3 meses, falha do tratamento conservador…')}`,
 'doc',{print:true});

/* ---------- 4. Radar Médico ---------- */
window.mRadar=p=>aiPage('Novidades da sua especialidade','A IA busca no PubMed os estudos dos últimos 90 dias e resume o que muda na prática.',
 `<div class="grid2">${inp('especialidade','Especialidade','',p.especialidade||'')}${inp('tema','Tema (opcional)','Ex.: insuficiência cardíaca, GLP-1')}</div>`,
 'radar',{btn:'Buscar novidades',loading:'Buscando no PubMed e resumindo…',hint:'Fonte: PubMed (NCBI). Confira o artigo original antes de mudar condutas.',
  after:(j,out)=>{if(j.links){const d=document.createElement('div');d.className='card';d.style.marginTop='12px';d.innerHTML=`<div class="eyebrow">Artigos usados</div><ul style="margin:10px 0 0;padding-left:18px">${j.links.map(l=>`<li><a href="${l}" target="_blank" rel="noopener">${l.replace('https://','')}</a></li>`).join('')}</ul><p class="hint">Busca: ${esc(j.busca||'')}</p>`;out.append(d)}}});

window.mArtigo=p=>aiPage('Resumir artigo','Cole o texto do artigo (ou só o resumo) e receba uma leitura crítica pronta.',
 `${ta('texto','Texto do artigo','Cole aqui o abstract ou o artigo completo',10)}<div class="field"><label for="pdfi">Ou envie o PDF</label><input type="file" id="pdfi" accept="application/pdf"></div>`,
 'artigo',{btn:'Resumir',hint:'Artigos muito longos são cortados nas primeiras páginas.',init:f=>{$('#pdfi').onchange=async e=>{const file=e.target.files[0];if(!file)return;toast('Lendo o PDF…');
   try{const t=await pdfText(file);$('#a-texto').value=t.slice(0,16000);toast('PDF carregado')}catch{toast('Não consegui ler esse PDF. Cole o texto.')}}}});

async function pdfText(file){
  if(!window.pdfjsLib){await new Promise((ok,no)=>{const s=document.createElement('script');s.src='https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js';s.onload=ok;s.onerror=no;document.head.append(s)});
    pdfjsLib.GlobalWorkerOptions.workerSrc='https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js'}
  const doc=await pdfjsLib.getDocument({data:await file.arrayBuffer()}).promise;let t='';
  for(let i=1;i<=Math.min(doc.numPages,15);i++){const pg=await doc.getPage(i);const c=await pg.getTextContent();t+=c.items.map(x=>x.str).join(' ')+'\n'}
  return t;
}

window.mRevisao=p=>aiPage('Revisão para prova','Resumo do essencial, questões comentadas e pegadinhas sobre qualquer tema.',
 `${inp('tema','Tema','Ex.: manejo da cetoacidose diabética')}${opt('nivel','Nível',['Residência','Título de especialista','Atualização'])}`,'revisao',{btn:'Montar revisão',print:true});

/* ---------- 6. Auditor de Convênios ---------- */
window.mGlosas=p=>aiPage('Glosas e recurso','Cole o demonstrativo de pagamento ou a lista de glosas (ou envie o PDF). Você recebe o resumo por motivo, o que corrigir e o recurso pronto.',
 `${ta('texto','Demonstrativo / glosas','Cole aqui as linhas do demonstrativo (guia, procedimento, valor, código e motivo da glosa)',10)}<div class="field"><label for="pdfi">Ou envie o PDF do demonstrativo</label><input type="file" id="pdfi" accept="application/pdf"></div>`,
 'glosas',{btn:'Analisar glosas',print:true,hint:'Antes de colar, apague nomes e carteirinhas de pacientes.',init:f=>{$('#pdfi').onchange=async e=>{const file=e.target.files[0];if(!file)return;toast('Lendo o PDF…');try{$('#a-texto').value=(await pdfText(file)).slice(0,14000);toast('PDF carregado')}catch{toast('Não consegui ler esse PDF.')}}}});

window.mReceber=()=>{
  const L=ls.get('axl_receber',[]);
  main.innerHTML=head('A receber dos convênios','Anote o que foi faturado e quando deve cair. Fica salvo só neste aparelho.')+`<form class="card form-sec" id="rf"><div class="grid3"><div class="field"><label for="r-c">Convênio</label><input id="r-c" required></div><div class="field"><label for="r-v">Valor (R$)</label><input id="r-v" inputmode="decimal" required></div><div class="field"><label for="r-d">Previsão de pagamento</label><input id="r-d" type="date" required></div></div><button class="btn" type="submit">Adicionar</button></form><div id="rl" style="margin:16px 0 48px"></div></div>`;
  const draw=()=>{const hoje=new Date().toISOString().slice(0,10);L.sort((a,b)=>a.d.localeCompare(b.d));
    const ab=L.filter(x=>!x.ok),tot=ab.reduce((s,x)=>s+x.v,0),atr=ab.filter(x=>x.d<hoje);
    $('#rl').innerHTML=`<div class="res" style="position:static;margin-bottom:14px"><div class="lbl">Dinheiro parado</div><div class="big">${brl(tot)}</div><p class="note">${atr.length?`${atr.length} pagamento(s) atrasado(s): ${brl(atr.reduce((s,x)=>s+x.v,0))}`:'Nada atrasado.'}</p></div>`+
     (L.length?L.map((x,i)=>`<div class="card rrow${x.ok?' done':''}${!x.ok&&x.d<hoje?' late':''}"><div><b>${esc(x.c)}</b><small>${new Date(x.d+'T12:00').toLocaleDateString('pt-BR')}${!x.ok&&x.d<hoje?' · atrasado':''}</small></div><b>${brl2(x.v)}</b><div class="airow"><button class="btn ghost sm" type="button" data-ok="${i}">${x.ok?'Desfazer':'Recebido'}</button><button class="btn ghost sm" type="button" data-del="${i}" aria-label="Remover">✕</button></div></div>`).join(''):'<p class="muted">Nenhum lançamento ainda.</p>')};
  $('#rf').onsubmit=e=>{e.preventDefault();L.push({c:$('#r-c').value.trim(),v:num($('#r-v').value),d:$('#r-d').value,ok:false});ls.set('axl_receber',L);e.target.reset();draw()};
  $('#rl').onclick=e=>{const o=e.target.closest('[data-ok]'),d=e.target.closest('[data-del]');if(o){L[+o.dataset.ok].ok=!L[+o.dataset.ok].ok}else if(d){L.splice(+d.dataset.del,1)}else return;ls.set('axl_receber',L);draw()};
  draw();
};

/* ---------- 7. Estúdio de Marketing Ético ---------- */
window.mPosts=p=>aiPage('Ideias de posts','Descreva o que quer comunicar e receba 5 ideias com roteiro, legenda e chamada, dentro das regras do CFM.',
 `${ta('pedido','O que você quer comunicar','Ex.: explicar quando a dor no peito é emergência, para público leigo',4)}${opt('formato','Formato',['Carrossel','Reels (roteiro de vídeo)','Post único','Stories'])}`,'posts',{btn:'Gerar ideias',init:f=>{const t=ls.get('axl_post_tema','');if(t){const c=document.querySelector('#a-pedido');if(c&&!c.value)c.value='Quero um post sobre: '+t;ls.del('axl_post_tema')}}});
window.mCFM=p=>aiPage('Verificador CFM','Cole o texto do post ou anúncio. A IA aponta os riscos pela Resolução CFM 2.336/2023 e devolve uma versão segura.',
 ta('texto','Texto do post / anúncio','Cole a legenda, o texto dos slides ou do anúncio',8),'cfm',{btn:'Verificar'});
window.mAval=p=>aiPage('Responder avaliação','Respostas para Google e Doctoralia que não confirmam que a pessoa é paciente (sigilo e LGPD).',
 `${ta('texto','Avaliação recebida','Cole o texto da avaliação',5)}<div class="grid2">${opt('nota','Nota',['5','4','3','2','1'])}${opt('tom','Tom',['Acolhedor','Formal','Breve'])}</div>`,'aval',{btn:'Escrever resposta'});

const DATAS=[['01','Janeiro Branco (saúde mental) · Janeiro Roxo (hanseníase)',[['04','Dia Mundial do Braille'],['20','Dia do Farmacêutico'],['30','Dia Mundial de Combate à Hanseníase (último domingo)']]],
 ['02','Fevereiro Roxo e Laranja (lúpus, Alzheimer, fibromialgia e leucemia)',[['04','Dia Mundial do Câncer'],['28','Dia das Doenças Raras (último dia)']]],
 ['03','Março Lilás (câncer de colo do útero) · Março Azul-Marinho (câncer colorretal)',[['08','Dia da Mulher'],['21','Dia da Síndrome de Down'],['24','Dia Mundial da Tuberculose'],['2ª qui','Dia Mundial do Rim']]],
 ['04','Abril Azul (autismo) · Abril Verde (segurança no trabalho)',[['02','Dia da Conscientização do Autismo'],['07','Dia Mundial da Saúde'],['11','Dia do Parkinson']]],
 ['05','Maio Amarelo (trânsito) · Maio Roxo (doenças inflamatórias intestinais)',[['05','Dia da Higiene das Mãos'],['17','Dia Mundial da Hipertensão'],['31','Dia Mundial sem Tabaco']]],
 ['06','Junho Vermelho (doação de sangue) · Junho Laranja (anemia e leucemia)',[['14','Dia do Doador de Sangue']]],
 ['07','Julho Amarelo (hepatites) · Julho Verde (câncer de cabeça e pescoço)',[['28','Dia Mundial das Hepatites']]],
 ['08','Agosto Dourado (aleitamento) · Agosto Lilás',[['1ª semana','Semana Mundial do Aleitamento']]],
 ['09','Setembro Amarelo (prevenção do suicídio) · Setembro Verde (doação de órgãos)',[['10','Dia de Prevenção do Suicídio'],['21','Dia do Alzheimer'],['29','Dia Mundial do Coração']]],
 ['10','Outubro Rosa (câncer de mama)',[['10','Dia Mundial da Saúde Mental'],['18','Dia do Médico'],['20','Dia Mundial da Osteoporose']]],
 ['11','Novembro Azul (saúde do homem) · Novembro Roxo (prematuridade)',[['14','Dia Mundial do Diabetes'],['17','Dia Mundial da Prematuridade']]],
 ['12','Dezembro Vermelho (HIV/aids) · Dezembro Laranja (câncer de pele)',[['01','Dia Mundial de Luta contra a Aids']]]];
const MES=['Janeiro','Fevereiro','Março','Abril','Maio','Junho','Julho','Agosto','Setembro','Outubro','Novembro','Dezembro'];
window.mDatas=()=>{const m=new Date().getMonth();const ord=[...DATAS.slice(m),...DATAS.slice(0,m)];
  main.innerHTML=head('Datas da saúde','Campanhas e datas para planejar o conteúdo. Começa pelo mês atual.')+`<div class="scr">${ord.map(([n,camp,ds],i)=>`<div class="card"${i===0?' style="border-color:var(--sage-d)"':''}><div class="top"><h3>${MES[+n-1]}${i===0?' · agora':''}</h3><a class="btn ghost sm" href="#/estudio/posts" data-tema="${esc(camp)}">Criar post</a></div><p class="muted" style="margin-bottom:8px">${camp}</p>${ds.map(([d,t])=>`<div class="row2"><b>${d}</b><span>${t}</span></div>`).join('')}</div>`).join('')}</div></div>`;main.querySelectorAll('[data-tema]').forEach(a=>a.addEventListener('click',()=>ls.set('axl_post_tema',a.dataset.tema)))};

/* ---------- 8. Central da Secretária (IA) ---------- */
const CEN=['Paciente irritado porque o médico atrasou 1 hora','Paciente pedindo desconto na consulta particular','Paciente querendo encaixe para hoje com a agenda cheia','Paciente pedindo resultado de exame pelo WhatsApp','Paciente que quer remarcar pela terceira vez','Paciente perguntando se o convênio cobre um procedimento','Paciente que ainda não decidiu se marca (está comparando preços)'];
window.mTreino=p=>{
  let msgs=[],cen=CEN[0];
  main.innerHTML=head('Treino com paciente difícil','A IA faz o papel do paciente, como no WhatsApp. Responda como a secretária. Quando terminar, escreva FIM para receber nota e dicas.')+`<div class="card form-sec"><div class="field"><label for="tc">Cenário</label><select id="tc">${CEN.map(c=>`<option>${c}</option>`).join('')}</select></div><button class="btn ghost sm" type="button" id="tgo" style="justify-self:start">Começar treino</button></div>
   <div class="chatbox" id="chat" aria-live="polite"></div><form class="chatin" id="cf" hidden><input id="cm" placeholder="Sua resposta como secretária…" autocomplete="off"><button class="btn" type="submit">Enviar</button><button class="btn ghost" type="button" id="cfim">FIM</button></form></div>`;
  const C=$('#chat'),draw=()=>{C.innerHTML=msgs.map(m=>`<div class="bub ${m.role==='assistant'?'pt':'me'}">${m.role==='assistant'?md(m.content):esc(m.content)}</div>`).join('');C.scrollTop=C.scrollHeight};
  const send=async()=>{const w=document.createElement('div');w.className='bub pt';w.innerHTML='<span class="spin"></span>';C.append(w);
    try{const j=await ai('treino',{cenario:cen,msgs});msgs.push({role:'assistant',content:j.text})}catch(e){msgs.push({role:'assistant',content:'('+e.message+')'})}draw()};
  $('#tgo').onclick=()=>{cen=$('#tc').value;msgs=[];$('#cf').hidden=false;$('#tgo').textContent='Recomeçar';draw();send()};
  $('#cf').onsubmit=e=>{e.preventDefault();const v=$('#cm').value.trim();if(!v)return;msgs.push({role:'user',content:v});$('#cm').value='';draw();send()};
  $('#cfim').onclick=()=>{msgs.push({role:'user',content:'FIM'});draw();send()};
};
window.mMsg=p=>aiPage('Mensagem difícil','Descreva a situação e receba a mensagem pronta para o WhatsApp.',
 `${ta('situacao','Situação','Ex.: avisar que o médico teve uma emergência e a consulta de amanhã precisa ser remarcada',4)}${opt('tom','Tom',['Acolhedor','Formal','Direto'])}`,'msg',{btn:'Escrever mensagem'});

/* ---------- 9. Escudo Jurídico (IA) ---------- */
window.mPosso=p=>aiPage('Posso fazer isso?','Tire dúvidas sobre publicidade médica, telemedicina, LGPD e relação com o paciente.',
 ta('pergunta','Sua dúvida','Ex.: posso postar foto de antes e depois de um paciente no Instagram?',4),'posso',{btn:'Perguntar',hint:'Orientação geral. Para casos concretos, consulte um advogado.'});

/* ---------- 10. Vida do Médico (IA) ---------- */
window.vCardapio=p=>aiPage('Cardápio da semana','Cardápio simples para a sua rotina, incluindo o que levar para o plantão.',
 `${opt('objetivo','Objetivo',['Comer melhor sem complicar','Perder peso com saúde','Ganhar massa muscular','Mais energia nos plantões'])}${inp('rotina','Rotina','Ex.: consultório 8h–18h, 2 plantões noturnos por semana')}${inp('restricoes','Restrições ou preferências','Ex.: sem lactose, não gosto de peixe')}`,'cardapio',{btn:'Montar cardápio',print:true,hint:'Sugestão geral. Com alguma condição de saúde, procure um nutricionista.'});
window.vTreino=p=>aiPage('Corrida e treino','Plano de 4 semanas que cabe na sua agenda e se ajusta nas semanas de plantão.',
 `<div class="grid2">${opt('modalidade','Modalidade',['Corrida','Musculação','Corrida + musculação','Caminhada','Treino em casa (sem equipamento)'])}${opt('nivel','Nível',['Iniciante','Intermediário','Avançado'])}</div>${inp('objetivo','Objetivo','Ex.: correr 5 km, voltar a treinar, prova de 10 km')}${inp('dias','Dias e tempo','Ex.: 3 vezes por semana, 40 minutos')}`,'fisico',{btn:'Montar plano',print:true});

/* ---------- Axis: IA própria da Axis (chat estilo ChatGPT, identidade Axis) ---------- */
window.mAxis=p=>{
  if(!document.getElementById('axcss')){const st=document.createElement('style');st.id='axcss';st.textContent=`
  .axhead{display:flex;align-items:center;gap:13px;padding:14px 2px 14px;border-bottom:1px solid var(--line)}
  .axava{width:46px;height:46px;flex:none;border-radius:50%;background:var(--forest);overflow:hidden;box-shadow:0 4px 14px rgba(15,42,34,.25)}
  .axava img{width:100%;height:100%;object-fit:cover;display:block}
  .aximg{width:100%;max-width:330px;border-radius:14px;display:block}
  .axdl{display:inline-block;margin-top:9px;font-size:13px;font-weight:700;color:var(--sage-d)}
  @keyframes axfloat{0%,100%{transform:translateY(0) rotate(0deg)}50%{transform:translateY(-4px) rotate(-1.5deg)}}
  .axava:not(.sm){animation:axfloat 3.4s ease-in-out infinite}
  .axface{position:relative;display:block;width:100%;height:100%;transform-origin:50% 88%;animation:axtilt 9s ease-in-out infinite}
  .axface>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
  .axlook{position:absolute;inset:0;animation:axlook 8s ease-in-out infinite}
  .axlook img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform-origin:50% 39%;animation:axblink 5.2s ease-in-out infinite}
  @keyframes axblink{0%,84%,100%{transform:scaleY(1)}88%{transform:scaleY(.06)}92%{transform:scaleY(1)}95%{transform:scaleY(.06)}98%{transform:scaleY(1)}}
  @keyframes axlook{0%,100%{transform:translate(0,0)}18%,38%{transform:translate(2px,0)}52%,70%{transform:translate(-2px,1px)}84%{transform:translate(0,0)}}
  @keyframes axtilt{0%,100%{transform:rotate(0deg)}28%{transform:rotate(1.8deg)}55%{transform:rotate(0deg)}78%{transform:rotate(-1.5deg)}}
  .axava.sm{width:32px;height:32px;font-size:17px;box-shadow:none;margin-top:2px}
  .axname{font-family:var(--display);font-size:21px;line-height:1.1;color:var(--ink)}
  .axstatus{font-size:12.5px;color:var(--sage-d);display:flex;align-items:center;gap:6px;margin-top:3px}
  .axstatus i{width:8px;height:8px;border-radius:50%;background:#2FA36B;display:inline-block}
  .axmsgs{padding:20px 2px 6px;display:flex;flex-direction:column;gap:20px}
  .axrow{display:flex;gap:10px;align-items:flex-start}
  .axrow.me{justify-content:flex-end}
  .axbody{max-width:86%;min-width:0}
  .axwho{font-size:12px;font-weight:700;color:var(--sage-d);margin:3px 0 5px}
  .axtext{background:#fff;border:1px solid var(--line);border-radius:4px 16px 16px 16px;padding:12px 15px;font-size:15.5px;line-height:1.6;color:var(--ink)}
  .axtext p{margin:0 0 9px}.axtext p:last-child{margin-bottom:0}
  .axtext ul,.axtext ol{margin:0 0 9px;padding-left:20px}
  .axbub{background:var(--forest);color:var(--cream);border-radius:16px 4px 16px 16px;padding:11px 15px;font-size:15.5px;line-height:1.55;max-width:86%;white-space:pre-wrap}
  .axdots{display:inline-flex;gap:5px;padding:8px 2px 4px}
  .axdots span{width:7px;height:7px;border-radius:50%;background:var(--sage-d);opacity:.35;animation:axb 1.2s infinite}
  .axdots span:nth-child(2){animation-delay:.15s}.axdots span:nth-child(3){animation-delay:.3s}
  @keyframes axb{0%,60%,100%{transform:translateY(0);opacity:.35}30%{transform:translateY(-5px);opacity:1}}
  .axchips{display:flex;flex-wrap:wrap;gap:8px;padding:0 2px 6px 42px}
  .axchip{border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:999px;padding:9px 14px;font-size:13.5px;cursor:pointer;font-family:inherit;text-align:left}
  .axchip:active{background:var(--sage-2)}
  .axbar{position:sticky;bottom:8px;padding-top:6px}
  .axin{display:flex;gap:9px;align-items:flex-end;background:#fff;border:1.5px solid var(--line);border-radius:24px;padding:7px 7px 7px 18px;box-shadow:0 8px 28px rgba(15,42,34,.10)}
  .axin:focus-within{border-color:var(--sage)}
  .axin textarea{flex:1;border:0;outline:0;resize:none;font:inherit;font-size:15.5px;line-height:1.45;max-height:120px;padding:9px 0;background:transparent;color:var(--ink)}
  .axsend{width:42px;height:42px;flex:none;border:0;border-radius:50%;background:var(--forest);color:var(--cream);display:flex;align-items:center;justify-content:center;cursor:pointer}
  .axsend:disabled{opacity:.35;cursor:default}
  .axhint{text-align:center;font-size:12px;color:var(--mute);margin-top:8px}
  .axmic{width:42px;height:42px;flex:none;border:0;border-radius:50%;background:transparent;color:var(--forest);display:flex;align-items:center;justify-content:center;cursor:pointer}.axmic.rec{background:#B3261E;color:#fff;animation:axpulse 1.1s infinite}@keyframes axpulse{0%{box-shadow:0 0 0 0 rgba(179,38,30,.45)}70%{box-shadow:0 0 0 10px rgba(179,38,30,0)}100%{box-shadow:0 0 0 0 rgba(179,38,30,0)}}
  `;document.head.appendChild(st)}
  let msgs=window._axMsgs||(window._axMsgs=[{role:'assistant',content:'Olá! Eu sou o **Axis**, a IA da Axis. Posso ajudar com o dia a dia do seu consultório, marketing dentro das regras do CFM, finanças e com as ferramentas deste aplicativo. O que você quer resolver hoje?'}]);
  const SUGS=['Como divulgo meu consultório sem ferir o CFM?','Me dá ideias de posts pra esta semana','Quanto devo cobrar na consulta?','Escreve uma mensagem de confirmação de consulta','🎨 Criar uma imagem'];
  main.innerHTML=`<div class="wrap"><div class="view-h noprint"><a class="back" href="#/">‹ Todas as ferramentas</a></div>
  <div class="axhead"><span class="axava"><span class="axface"><img src="/guias/img/robo-avatar-base.png" alt="Axis"><span class="axlook"><img class="axeyes" src="/guias/img/robo-avatar-eyes.png" alt=""></span></span></span><div><div class="axname">Axis</div><div class="axstatus"><i></i>IA da Axis · online agora</div></div></div>
  <div class="axmsgs" id="axchat" aria-live="polite"></div>
  <div class="axchips" id="axchips">${SUGS.map(s=>`<button type="button" class="axchip"${s.startsWith('🎨')?' data-img="1"':''}>${s}</button>`).join('')}</div>
  <form class="axbar" id="axf"><div class="axin"><textarea id="axm" rows="1" placeholder="Sua pergunta…" autocomplete="off"></textarea><button class="axmic" id="axatt" type="button" aria-label="Enviar imagem"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4.5" width="18" height="15" rx="2.5"/><circle cx="9" cy="10" r="1.6"/><path d="M4.5 18l5-5 3.5 3.5L17 12l3.5 3.5"/></svg></button><input type="file" id="axfile" accept="image/*" hidden><button class="axmic" id="axmic" type="button" aria-label="Gravar áudio"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="2.8" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.8 21h6.4"/></svg></button><button class="axsend" id="axsend" type="submit" aria-label="Enviar" disabled><svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20V5M5.5 11.5L12 5l6.5 6.5"/></svg></button></div><div class="axhint">O Axis pode cometer erros — confira o que for importante. A decisão final é sempre do médico.</div></form></div>`;
  const C=$('#axchat'),T=$('#axm'),B=$('#axsend'),CH=$('#axchips');
  const rowA=h=>`<div class="axrow"><span class="axava sm"><img src="/guias/img/robo-avatar.png" alt="Axis"></span><div class="axbody"><div class="axwho">Axis</div><div class="axtext">${h}</div></div></div>`;
  const draw=()=>{C.innerHTML=msgs.map(m=>m.role==='assistant'?rowA((m.img?`<img class="aximg" src="${m.img}" alt="Imagem gerada pelo Axis"><a class="axdl" href="${m.img}" download="imagem-axis.jpg">Baixar imagem</a>`:'')+md(m.content)):`<div class="axrow me"><div class="axbub">${m.img?`<img class="aximg" src="${m.img}" alt="Imagem enviada" style="margin-bottom:${m.content?'8px':'0'}">`:''}${esc(m.content)}</div></div>`).join('');CH.style.display=msgs.length<=1?'flex':'none'};
  const toEnd=()=>{const l=C.lastElementChild;if(l)l.scrollIntoView({block:'end'})};
  const grow=()=>{T.style.height='auto';T.style.height=Math.min(T.scrollHeight,120)+'px';B.disabled=!T.value.trim()};
  const send=async()=>{
    const w=document.createElement('div');w.innerHTML=rowA('<span class="axdots"><span></span><span></span><span></span></span>');const el=w.firstElementChild;C.append(el);el.scrollIntoView({block:'end'});
    try{const j=await ai('axis',{msgs});msgs.push({role:'assistant',content:j.text})}catch(e){msgs.push({role:'assistant',content:'('+e.message+')'})}
    draw();toEnd()};
  const genImg=async(prompt)=>{
    const w=document.createElement('div');w.innerHTML=rowA('<span class="axdots"><span></span><span></span><span></span></span> Criando sua imagem…');const el=w.firstElementChild;C.append(el);el.scrollIntoView({block:'end'});
    try{const j=await ai('img',{prompt:(prompt||'um consultório médico acolhedor')+', alta qualidade, sem texto na imagem'});el.remove();msgs.push({role:'assistant',content:'Aqui está a imagem que você pediu. Se quiser outra versão ou outro estilo, é só falar.',img:j.image})}
    catch(e){el.remove();msgs.push({role:'assistant',content:'Não consegui gerar a imagem agora. Tente de novo em instantes.'})}
    draw();toEnd()};
  const ask=v=>{v=(v||'').trim();if(!v)return;const m=v.match(/^(gere|gera|gerar|cria|crie|criar|desenha|desenhe|desenhar|monta|monte|faz|faça|fazer)\s+(uma\s+)?(imagem|foto|ilustração|ilustracao|desenho)\s*(de|do|da|sobre|com)?\s*/i);msgs.push({role:'user',content:v});T.value='';grow();draw();toEnd();if(m)genImg(v.slice(m[0].length).trim()||v);else send()};
  CH.querySelectorAll('.axchip').forEach(c=>c.onclick=()=>{if(c.dataset.img){T.value='Gere uma imagem de ';grow();T.focus()}else ask(c.textContent)});
  T.addEventListener('input',grow);
  T.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();ask(T.value)}});
  $('#axf').onsubmit=e=>{e.preventDefault();ask(T.value)};
  let rec=null,chunks=[],busy=false;const MIC=$('#axmic');
  MIC.onclick=async()=>{
    if(busy)return;
    if(rec&&rec.state==='recording'){rec.stop();return}
    if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder){toast('Este aparelho não grava áudio aqui. Use o ditado do teclado.');return}
    try{const st=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true}});chunks=[];
      const mt=['audio/webm;codecs=opus','audio/mp4','audio/webm'].find(m=>MediaRecorder.isTypeSupported?.(m))||'';
      rec=new MediaRecorder(st,mt?{mimeType:mt}:undefined);
      rec.ondataavailable=e=>e.data.size&&chunks.push(e.data);
      rec.onstop=async()=>{st.getTracks().forEach(x=>x.stop());MIC.classList.remove('rec');T.disabled=false;T.placeholder='Sua pergunta…';busy=true;
        const w=document.createElement('div');w.innerHTML=rowA('<span class="axdots"><span></span><span></span><span></span></span>');const el=w.firstElementChild;C.append(el);el.scrollIntoView({block:'end'});
        try{const txt=await transcribe(new Blob(chunks,{type:rec.mimeType||'audio/webm'}),()=>{});
          el.remove();
          if(!txt){msgs.push({role:'assistant',content:'Não consegui entender o áudio. Tenta gravar mais perto do microfone?'});draw();toEnd()}
          else ask(txt);
        }catch(e){el.remove();msgs.push({role:'assistant',content:'Não consegui transcrever agora. Tente de novo em instantes.'});draw();toEnd()}
        busy=false;chunks=[]};
      rec.start(1000);MIC.classList.add('rec');T.disabled=true;T.placeholder='Gravando… toque no microfone para enviar';
    }catch{toast('Sem acesso ao microfone. Libere a permissão no navegador.')}
  };
  const ATT=$('#axatt'),F=$('#axfile');
  ATT.onclick=()=>F.click();
  F.onchange=async()=>{const f=F.files&&F.files[0];F.value='';if(!f||busy)return;busy=true;
    try{
      const url=await new Promise((ok,no)=>{const r=new FileReader();r.onload=()=>ok(r.result);r.onerror=no;r.readAsDataURL(f)});
      const im=await new Promise((ok,no)=>{const i2=new Image();i2.onload=()=>ok(i2);i2.onerror=no;i2.src=url});
      const sc=Math.min(1,1024/Math.max(im.width,im.height));
      const cv=document.createElement('canvas');cv.width=Math.max(1,Math.round(im.width*sc));cv.height=Math.max(1,Math.round(im.height*sc));
      cv.getContext('2d').drawImage(im,0,0,cv.width,cv.height);
      const data=cv.toDataURL('image/jpeg',0.82);
      const legenda=T.value.trim();
      msgs.push({role:'user',content:legenda,img:data});T.value='';grow();draw();toEnd();
      const w=document.createElement('div');w.innerHTML=rowA('<span class="axdots"><span></span><span></span><span></span></span>');const el=w.firstElementChild;C.append(el);el.scrollIntoView({block:'end'});
      try{const j=await ai('visao',{image:data,pergunta:legenda||'Analise esta imagem e me ajude com ela, no contexto do meu consultório.'});el.remove();msgs.push({role:'assistant',content:j.text})}
      catch(e){el.remove();msgs.push({role:'assistant',content:'Não consegui analisar a imagem agora. Tente de novo em instantes.'})}
      draw();toEnd();
    }catch{toast('Não consegui ler essa imagem.')}
    busy=false};
  draw();grow();setTimeout(()=>T.focus(),60);
};
