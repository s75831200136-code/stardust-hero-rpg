/* 星塵勇者 RPG 離線快取 v1213（GitHub Pages 根目錄部署） */
var VERSION = "v1213";
var CACHE = "xingchen-rpg-v1213-walk12";
var CORE = ["./", "index.html", "manifest.webmanifest", "apple-touch-icon.png", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "assets/img-00f4d7ecfc22.webp", "assets/img-016b20b00dd6.webp", "assets/img-120242bb81c5.webp", "assets/img-1da7f9919131.webp", "assets/img-1de68ae4fee3.webp", "assets/img-1f7ebcae28a5.webp", "assets/img-25ec9f32687c.webp", "assets/img-2615896d0c22.webp", "assets/img-29a24f0c70b2.webp", "assets/img-310daa63c8d9.webp", "assets/img-3797d096d4d8.webp", "assets/img-469da09cb2fe.webp", "assets/img-48664191c445.webp", "assets/img-4abaea21e657.webp", "assets/img-54a0e246a3f9.webp", "assets/img-64a4bbecda06.webp", "assets/img-68238b4eaf77.webp", "assets/img-686b10172b0a.webp", "assets/img-6c380808f81c.webp", "assets/img-6e1e58f2967b.webp", "assets/img-761a1f532c94.webp", "assets/img-7fc83c7ebc57.webp", "assets/img-815a4086c539.webp", "assets/img-83f3107f3a3e.webp", "assets/img-859957c7ea0e.webp", "assets/img-86eb88d46bf2.webp", "assets/img-8bbf94a16386.webp", "assets/img-969c75747d7f.webp", "assets/img-bf3afb890da5.webp", "assets/img-c49eefad0901.webp", "assets/img-c5018e98f2ce.webp", "assets/img-c5a4c9f37432.webp", "assets/img-cbdc14f940e1.webp", "assets/img-d4011774f2b7.webp", "assets/img-d4992f588324.webp", "assets/img-e00b0cbb065f.webp", "assets/img-eddea5e84b6e.webp", "assets/img-f2bf53993f19.webp", "assets/img-fb6692411fda.webp", "assets/img-fd555197a8f2.webp", "assets/img-ffbcbcbbb8b2.webp", "assets/boss-02-ancient-tree.webp", "assets/boss-03-storm-eagle.webp", "assets/boss-04-relic-starlord.webp", "assets/boss-05-abyss-flame.webp", "assets/boss-06-ice-dragon.webp", "assets/boss-07-thunder-god.webp", "assets/boss-08-star-sea.webp", "assets/boss-09-sea-emperor.webp", "assets/boss-10-mecha-king.webp", "assets/boss-11-nightmare.webp", "assets/boss-12-creation.webp", "assets/mirror-hero.webp", "assets/battle-bg.webp", "assets/battle-bg-starfall.webp", "assets/battle-forest.webp", "assets/battle-ruins.webp", "assets/battle-valley.webp", "assets/kling-form-gear.webp", "assets/kling-form-poemsword.webp", "assets/kling-form-stardust.webp", "assets/kling-form-starword.webp", "assets/map-bg.webp", "assets/map-forest.webp", "assets/map-ruins.webp", "assets/map-valley.webp", "assets/walk-00.webp", "assets/walk-01.webp", "assets/walk-02.webp", "assets/walk-03.webp", "assets/walk-04.webp", "assets/walk-05.webp", "assets/walk-06.webp", "assets/walk-07.webp", "assets/walk-08.webp", "assets/walk-09.webp", "assets/walk-10.webp", "assets/walk-11.webp", "assets/idle-00.webp", "assets/idle-01.webp", "assets/idle-02.webp", "assets/idle-03.webp", "assets/idle-04.webp", "assets/idle-05.webp", "assets/idle-06.webp", "assets/idle-07.webp", "assets/idle-08.webp", "assets/idle-09.webp", "assets/idle-10.webp", "assets/idle-11.webp", "assets/idle-12.webp", "assets/idle-13.webp", "assets/idle-14.webp", "assets/idle-15.webp", "assets/idle-16.webp", "assets/idle-17.webp", "assets/lion-idle-00.webp", "assets/lion-idle-01.webp", "assets/lion-idle-02.webp", "assets/lion-idle-03.webp", "assets/lion-idle-04.webp", "assets/lion-idle-05.webp", "assets/lion-idle-06.webp", "assets/lion-idle-07.webp", "assets/lion-idle-08.webp", "assets/lion-idle-09.webp", "assets/lion-idle-10.webp", "assets/lion-idle-11.webp", "assets/lion-idle-12.webp", "assets/lion-idle-13.webp", "assets/lion-idle-14.webp", "assets/lion-idle-15.webp", "assets/lion-idle-16.webp", "assets/lion-idle-17.webp", "assets/run-00.webp", "assets/run-01.webp", "assets/run-02.webp", "assets/run-03.webp", "assets/run-04.webp", "assets/run-05.webp", "assets/run-06.webp", "assets/run-07.webp", "assets/run-08.webp", "assets/run-09.webp", "assets/lion-emperor.webp", "assets/bgm-battle.mp3", "assets/lion-roar.mp3", "assets/shout-stardust.mp3", "assets/shout-starword.mp3", "assets/shout-gear.mp3", "assets/shout-poemsword.mp3", "assets/shout-creation.mp3"];
self.addEventListener("install", function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) {
    return Promise.allSettled(CORE.map(function (u) { return fetch(new Request(u, {cache:"reload"})).then(function(res){ if(res && res.ok) return c.put(u,res); }); }));
  }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener("activate", function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k !== CACHE; })
      .map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }).then(function () {
    return self.clients.matchAll({type:"window",includeUncontrolled:true});
  }).then(function(clients){
    clients.forEach(function(client){
      try{ var u=new URL(client.url); if(u.searchParams.get("v")!==VERSION){u.searchParams.set("v",VERSION);client.navigate(u.toString());} }catch(err){}
    });
  }));
});
self.addEventListener("message", function (e) { if (e.data && e.data.type === "SKIP_WAITING") self.skipWaiting(); });
self.addEventListener("fetch", function (e) {
  if (e.request.method !== "GET") return;
  if (/\.(mp4|mp3)($|\?)/.test(e.request.url)) return;
  var url = new URL(e.request.url);
  if (url.origin !== self.location.origin) return;
  if (e.request.mode === "navigate" || /\/(?:index\.html)?$/.test(url.pathname)) {
    e.respondWith(fetch(url.href, {cache:"no-store"}).then(function(res){
      var copy=res.clone(); caches.open(CACHE).then(function(c){c.put("index.html",copy);}); return res;
    }).catch(function () {
      return caches.match("index.html", { ignoreSearch: true });
    }));
    return;
  }
  e.respondWith(caches.match(e.request, { ignoreSearch: true }).then(function (hit) {
    var net = fetch(e.request).then(function (res) {
      if (res && res.ok) {
        var copy = res.clone();
        caches.open(CACHE).then(function (c) { c.put(e.request, copy); });
      }
      return res;
    }).catch(function () { return hit; });
    return hit || net;
  }));
});
