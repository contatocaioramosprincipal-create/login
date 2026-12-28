/* AXIS - service worker da raiz DESATIVADO (2026-12-28).
   A identidade instalavel do dominio e uma so: "Axis - Aplicativo do Medico" (/aplicativo/, SW proprio).
   Este worker limpa os caches antigos do AXIS Lab e se desregistra. */
self.addEventListener('install', function (e) { self.skipWaiting(); });
self.addEventListener('activate', function (e) {
  e.waitUntil(
    caches.keys()
      .then(function (ks) { return Promise.all(ks.map(function (k) { return caches.delete(k); })); })
      .then(function () { return self.clients.claim(); })
      .then(function () { return self.registration.unregister(); })
  );
});
