/* AXIS — contagem de acessos do site para o CRM (tela "Views no site").
   Sem cookies novos e sem guardar IP: envia só o caminho da página e, quando a
   pessoa já está logada no aplicativo (axisAppUser), apenas o nome e o e-mail
   dela. Estado e cidade de quem acessou vêm da borda da Cloudflare na própria
   requisição ao CRM. */
(()=>{try{
  if(navigator.webdriver||/bot|crawl|spider|preview|lighthouse/i.test(navigator.userAgent))return;
  var d={path:location.pathname};
  try{var u=JSON.parse(localStorage.getItem('axisAppUser')||'null');
    if(u){if(u.nome)d.vn=String(u.nome).slice(0,120);if(u.email)d.ve=String(u.email).slice(0,160)}}catch(e){}
  var body=JSON.stringify(d),url='https://crm.axismed.app.br/api/track';
  if(navigator.sendBeacon){navigator.sendBeacon(url,new Blob([body],{type:'text/plain'}))}
  else{fetch(url,{method:'POST',body:body,headers:{'Content-Type':'text/plain'},keepalive:true,mode:'cors'}).catch(function(){})}
}catch(e){}})();
