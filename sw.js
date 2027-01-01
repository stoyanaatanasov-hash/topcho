// Топчо: работи без интернет. Сменяй CACHE при нова версия.
const CACHE='topcho-8.11';
const FILES=['./','index.html','path10.html','friends.html','words.js','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png','img/nunito.woff2','img/nunito-lat.woff2','img/k.webp','img/f.webp','img/h.webp','img/a.webp','img/cards.webp','img/t-btn.webp','img/t-soft.webp','img/w/hub_0.webp'];
// Снимките на световете се пазят, щом се видят веднъж; играта ги тегли и сама, кротко, след началото.
const keep=(q,r)=>{if(r.ok&&/\/img\//.test(q.url)){const c=r.clone();caches.open(CACHE).then(k=>k.put(q,c));}return r;};
// Cloudflare пренасочва .html адресите; пренасочен отговор не може да се ползва за страница/iframe, затова го преопаковаме.
const clean=r=>r.redirected?r.blob().then(b=>new Response(b,{status:200,headers:r.headers})):r;
// грешка от сървъра спира обновяването (старата версия остава и опитва пак), вместо да се запомни
const grab=f=>fetch(f,{cache:'no-cache'}).then(r=>{if(!r.ok)throw new Error(f+' '+r.status);return clean(r);});
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>Promise.all(FILES.map(f=>grab(f).then(r=>c.put(f,r))))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request).then(clean).then(r=>keep(e.request,r)).catch(()=>caches.match('index.html'))))});
