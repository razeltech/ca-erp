// Practice Hub offline support. Online: always the latest code from the website.
// Offline, or if the network takes over 4 seconds: the last copy saved here.
const CACHE = 'practice-hub-v4.8';
const FILES = ['./app.html', './terms.html', './manifest.webmanifest', './assets/icons/favicon.svg', './assets/icons/icon-192.png', './assets/icons/icon-512.png', './assets/icons/icon-maskable-512.png', './assets/icons/apple-touch-icon.png'];

self.addEventListener('install', (e) => {
  const fresh = FILES.map((f) => new Request(f, { cache: 'reload' }));
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(fresh)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  const url = new URL(req.url);
  // Only this site's own files. AI requests (Ollama, Anthropic) and anything else pass straight through.
  if (req.method !== 'GET' || url.origin !== self.location.origin) return;
  if (url.searchParams.has('update')) return; // the app's update check must reach the website, never a saved copy
  if (req.mode === 'navigate' || url.pathname.endsWith('.html')) {
    const key = url.origin + url.pathname; // one saved copy per page, whatever the ?query
    // 'no-store' skips the browser's own cache, which could be a stale copy.
    const net = fetch(req, { cache: 'no-store' }).then(async (res) => {
      if (res.ok && !res.redirected) { const copy = res.clone(); await (await caches.open(CACHE)).put(key, copy); }
      return res;
    });
    e.waitUntil(net.catch(() => {}));
    const saved = () => caches.match(key).then((r) => r || caches.match('./app.html'));
    const slow = new Promise((ok) => setTimeout(ok, 4000)).then(saved).then((r) => r || net);
    e.respondWith(Promise.race([net, slow]).catch(() => saved().then((r) => r || Response.error())));
    return;
  }
  e.respondWith(caches.match(req).then((r) => r || fetch(req)));
});
