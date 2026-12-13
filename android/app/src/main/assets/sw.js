
const cacheName='ks-'+self.registration.scope+'-'+'6f3f1d9a8d217ce7c350f053b27231520780e8665872a0114140ae22d2d127db';
self.addEventListener('install',e=>e.waitUntil(caches.open(cacheName).then(c=>c.addAll(['./index.html','./offline.js','./manifest.webmanifest','./icon-192.png','./icon-512.png']))));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('ks-'+self.registration.scope+'-')&&k!==cacheName).map(k=>caches.delete(k))))));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method==='GET'&&[new URL('./',self.registration.scope).href,new URL('index.html',self.registration.scope).href,...['offline.js','manifest.webmanifest','icon-192.png','icon-512.png'].map(p=>new URL(p,self.registration.scope).href)].includes(u.href))e.respondWith(caches.open(cacheName).then(c=>c.match(u.pathname.endsWith('/')?'./index.html':e.request)).then(r=>r||fetch(e.request)))});
