self.oninstall=e=>e.waitUntil(caches.open('kb1').then(c=>c.addAll(['/','/icon.svg','/manifest.webmanifest'])))
self.onfetch=e=>{
 if(e.request.mode==='navigate')e.respondWith(fetch(e.request).catch(()=>caches.match('/')))
}
