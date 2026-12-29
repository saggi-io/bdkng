// Immer zuerst das Netz, die gespeicherte Kopie nur ohne Internet
var C='gemma-emma-15',KERN=['./','stil.css?v=11','sprache.js?v=14','app.js?v=10','daten.json','berichte.json','wortmarke.svg','favicon.svg','schrift/kanit-400-normal.woff2','schrift/kanit-600-normal.woff2','schrift/kanit-900-italic.woff2'];
self.addEventListener('install',function(e){e.waitUntil(caches.open(C).then(function(c){return c.addAll(KERN)}).then(function(){return self.skipWaiting()}))});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(k){return Promise.all(k.filter(function(n){return n.indexOf('gemma-emma-')===0&&n!==C}).map(function(n){return caches.delete(n)}))}).then(function(){return self.clients.claim()}))});
self.addEventListener('fetch',function(e){
 var u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin||/\/(statistik|z)$/.test(u.pathname))return;
 var m=u.pathname.match(/(daten|berichte)\.json$/),schl=m?m[0]:e.request;
 e.respondWith(fetch(e.request).then(function(a){if(a.ok){var k=a.clone();e.waitUntil(caches.open(C).then(function(c){return c.put(schl,k)}))}return a}).catch(function(){return caches.match(schl,{ignoreSearch:e.request.mode==='navigate'}).then(function(a){return a||(e.request.mode==='navigate'?caches.match('./'):Response.error())})}))});
