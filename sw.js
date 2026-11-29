/* Talento Vocal: la web funciona como app y abre aunque falle la conexion */
const CACHE = "tv-v1";
const CORE = ["./", "index.html", "legal.html", "favicon.svg", "logo.png", "manifest.json", "data/generated_songs.json"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).catch(() => {})); self.skipWaiting(); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const r = e.request, u = new URL(r.url);
  if(r.method !== "GET" || u.origin !== location.origin) return;
  const key = u.origin + u.pathname;
  e.respondWith(fetch(r).then(res => { if(res.ok){ const cp = res.clone(); caches.open(CACHE).then(c => c.put(key, cp)); } return res; })
    .catch(() => caches.match(key).then(m => m || caches.match("./"))));
});
