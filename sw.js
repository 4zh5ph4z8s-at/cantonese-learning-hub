// 每次更新網頁、data/words.json 或新增 audio/*.mp3 後，只需改下面呢行版號（例如 v2.1.0 -> v2.1.1），
// iPhone / iPad 主畫面 PWA 下次開啟時就會自動清除舊快取並刷新到最新版。
const CACHE_VERSION = 'v2.1.1';
const CACHE_NAME = `yue-hub-${CACHE_VERSION}`;

const CORE_ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './data/words.json',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/apple-touch-icon.png'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache =>
        Promise.all(
          CORE_ASSETS.map(url =>
            fetch(new Request(url, { cache: 'reload' }))
              .then(resp => {
                if (resp && resp.ok) {
                  return cache.put(url, resp);
                }
              })
              .catch(() => {})
          )
        )
      )
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys =>
        Promise.all(
          keys
            .filter(k => k !== CACHE_NAME)
            .map(k => caches.delete(k))
        )
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener('message', event => {
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
});

function isNetworkFirstRequest(request, url) {
  if (request.mode === 'navigate') return true;
  const p = url.pathname;
  return (
    p.endsWith('/') ||
    p.endsWith('/index.html') ||
    p.endsWith('/manifest.json') ||
    p.endsWith('/words.json')
  );
}

self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return;
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;

  // HTML / manifest / words.json：有網優先攞新版，冇網先用離線快取
  if (isNetworkFirstRequest(event.request, url)) {
    event.respondWith(
      fetch(new Request(event.request, { cache: 'no-cache' }))
        .then(resp => {
          if (resp && resp.ok) {
            const clone = resp.clone();
            caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
          }
          return resp;
        })
        .catch(() =>
          caches.match(event.request).then(cached => cached || caches.match('./index.html'))
        )
    );
    return;
  }

  // 圖示與日後嘅 audio/*.mp3：快取優先，確保離線即播無延遲
  event.respondWith(
    caches.match(event.request).then(cached => {
      const fetchPromise = fetch(event.request)
        .then(resp => {
          if (resp && resp.ok) {
            const clone = resp.clone();
            caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
          }
          return resp;
        })
        .catch(() => cached);
      return cached || fetchPromise;
    })
  );
});
