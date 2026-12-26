// 曼谷捷運怎麼搭：離線支援。改了這個檔案才需要換 V；只改 index.html 不用動。
const V='3',PRE='bkk-mrt-',PAGE=PRE+'page-v'+V,FONT=PRE+'font-v1',IMG=PRE+'img-v1',KEEP=[PAGE,FONT,IMG];
const HOME=new URL('./',self.registration.scope).href,WAIT=2500,MAX_IMG=80,MAX_OPAQUE=15,MAX_FONT=80;
const EXTRA=['manifest.webmanifest','manifest.en.webmanifest','manifest.th.webmanifest','icon-192.png','apple-touch-icon.png'];
const good=r=>r&&r.ok&&/text\/html/.test(r.headers.get('content-type')||'');
const getPage=async()=>{const r=await fetch(HOME,{cache:'no-cache',credentials:'same-origin'});if(good(r))await(await caches.open(PAGE)).put(HOME,r.clone());return r};

self.addEventListener('install',e=>e.waitUntil((async()=>{
 const r=await getPage();if(!good(r))throw new Error('page not cached');
 const c=await caches.open(PAGE);await Promise.allSettled(EXTRA.map(u=>c.add(new URL(u,HOME).href)));
 await self.skipWaiting()})()));

// 同網域的其他專案共用 Cache Storage，所以只刪自己前綴的舊快取
self.addEventListener('activate',e=>e.waitUntil((async()=>{
 for(const k of await caches.keys())if(k.startsWith(PRE)&&!KEEP.includes(k))await caches.delete(k);
 await self.clients.claim()})()));

const trim=async(name,max)=>{const c=await caches.open(name),k=await c.keys();for(let i=0;i<k.length-max;i++)await c.delete(k[i])};
const save=async(name,req,res,max)=>{try{await(await caches.open(name)).put(req,res);await trim(name,max)}catch(_){}}; // 空間不足就不存

// 頁面：先連網，2.5 秒沒回應就用上次的版本，連線完成後仍會更新快取
function page(e){const net=getPage();e.waitUntil(net.catch(()=>{}));
 return(async()=>{const old=await(await caches.open(PAGE)).match(HOME);if(!old)return net;
  const slow=new Promise(r=>setTimeout(r,WAIT,null)),r=await Promise.race([net.catch(()=>null),slow]);return good(r)?r:old})()}

async function hit(e,name,max,load){const c=await caches.open(name),old=await c.match(e.request.url);if(old)return old;
 const r=await load();if(r.ok||r.type==='opaque')e.waitUntil(save(name,e.request.url,r.clone(),r.type==='opaque'?MAX_OPAQUE:max));return r}

// 照片與字型表先用 CORS 抓（占用空間照實計算）；對方不允許時改用 no-cors，並只留少量
const cors=u=>fetch(u,{mode:'cors',credentials:'omit'}).catch(()=>fetch(u,{mode:'no-cors',credentials:'omit'}));

self.addEventListener('fetch',e=>{const q=e.request;if(q.method!=='GET')return;const u=new URL(q.url);
 if(u.origin===location.origin){
  if(q.mode==='navigate'){if(u.origin+u.pathname===HOME||u.href.split(/[?#]/)[0]===HOME+'index.html')e.respondWith(page(e));return}
  if(EXTRA.some(x=>u.href===HOME+x))e.respondWith(caches.open(PAGE).then(c=>c.match(q.url)).then(r=>r||fetch(q)));return}
 if(u.hostname==='fonts.googleapis.com')e.respondWith(hit(e,FONT,MAX_FONT,()=>cors(q.url)));
 else if(u.hostname==='fonts.gstatic.com')e.respondWith(hit(e,FONT,MAX_FONT,()=>fetch(q)));
 else if(q.destination==='image'&&/^(thumb|upload|commons)\.wikimedia\.org$/.test(u.hostname))e.respondWith(hit(e,IMG,MAX_IMG,()=>cors(q.url)))});
