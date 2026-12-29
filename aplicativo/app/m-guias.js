/* Guias Axis para baixar — PDFs práticos para médicos (arquivos em /guias/) */
const GUIAS_DL=[
 ['01','Como gravar um vídeo que passa autoridade','Conteúdo e vídeo','4 páginas','/guias/guia-01-gravar-video.pdf','/guias/img/g1.jpg?v=2','Celular, luz, enquadramento e o roteiro de 4 partes para gravar sem equipe.'],
 ['02','Como viralizar uma publicação','Conteúdo e vídeo','4 páginas','/guias/guia-02-viralizar-publicacao.pdf','/guias/img/g2.jpg','Gancho, retenção e a chamada que transforma alcance em paciente.'],
 ['03','Stories que viram consulta','Conteúdo e vídeo','4 páginas','/guias/guia-03-stories-que-viram-consulta.pdf','/guias/img/g3.jpg?v=2','A sequência de 5 Stories que transforma seguidor em agendamento.'],
 ['04','Instagram de médico do zero','Instagram e presença','4 páginas','/guias/guia-04-instagram-do-zero.pdf','/guias/img/g4.jpg?v=2','Bio que converte, destaques certos e a rotina de 1 hora por semana.'],
 ['05','30 dias de ideias de posts','Instagram e presença','5 páginas','/guias/guia-05-calendario-30-dias.pdf','/guias/img/g5.jpg','Um mês de conteúdo planejado: troque os exemplos pela sua especialidade.'],
 ['06','Avaliações no Google que trazem pacientes','Clínica e regras','4 páginas','/guias/guia-06-avaliacoes-google.pdf','/guias/img/g6.jpg','Perfil completo, pedido do jeito certo e resposta para cada avaliação.'],
 ['07','WhatsApp da clínica sem faltas','Clínica e regras','4 páginas','/guias/guia-07-whatsapp-sem-faltas.pdf','/guias/img/g7.jpg','As mensagens prontas de confirmação e lembrete que reduzem o no-show.'],
 ['08','Redes sociais sem risco: o guia do CFM','Clínica e regras','4 páginas','/guias/guia-08-cfm-redes-sociais.pdf','/guias/img/g8.jpg','O resumo claro da Resolução CFM 2.336/2023: o que pode e o que não pode.']
];
window.mGuias=p=>{
  main.innerHTML=head('Guias Axis','Guias práticos e diretos ao ponto, feitos para o médico baixar, ler em minutos e aplicar no consultório. Novos guias entram aqui com o tempo.')+
  `<div class="wrap" style="padding-bottom:48px">${GUIAS_DL.map(g=>`
   <div class="card" style="display:flex;gap:16px;align-items:center;margin-bottom:14px;padding:16px 18px">
     <img src="${g[5]}" alt="" loading="lazy" style="width:104px;height:76px;object-fit:cover;border-radius:12px;flex:none">
     <div style="flex:1;min-width:0">
       <div class="eyebrow" style="color:var(--sage-d)">${g[2]} · ${g[3]}</div>
       <h3 style="margin:4px 0 5px;font-size:18.5px;line-height:1.25">${g[1]}</h3>
       <p style="margin:0;color:var(--mute);font-size:14px;line-height:1.45">${g[6]}</p>
     </div>
     <a class="btn" href="${g[4]}" download style="flex:none;text-decoration:none"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v11M7 10l5 5 5-5M4 20h16"/></svg>Baixar</a>
   </div>`).join('')}
   <p class="hint" style="text-align:center">Guias gratuitos da Axis para médicos. Pode compartilhar com colegas.</p>
  </div>`;
};
