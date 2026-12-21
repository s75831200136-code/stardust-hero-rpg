#!/usr/bin/env python3
"""把 Muse 舊空間匯出的單檔 HTML 轉成 GitHub Pages PWA 站台（文字檔版）。

用法:
  python3 tools/build_site.py [匯出HTML路徑]

預設讀 ~/workspace/your_files/xiao-si-rpg-ke-wan-chu-xing/xiao-si-rpg-ke-wan-chu-xing.html
輸出到 repo 根目錄（本 script 的上兩層）:
  index.html / manifest.webmanifest / sw.js / aliases.json
  assets/img-<hash>.webp.b64   （圖片 base64 文字，GitHub Actions 部署時解碼成二進位）
  icons/*.png.b64              （App 圖示，同上）
原因: GitHub MCP snapshot push 只收 UTF-8 文字（上限 16MiB），二進位圖片
改以 base64 文字入庫，.github/workflows/pages.yml 在部署時解碼組裝 _site。
存檔 key 不動（localStorage key 原樣保留在 index.html 內）。
"""
import base64, hashlib, io, json, os, re, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_SRC = os.path.expanduser(
    "~/workspace/your_files/xiao-si-rpg-ke-wan-chu-xing/xiao-si-rpg-ke-wan-chu-xing.html")
ICON_SRC = os.path.expanduser("~/workspace/rpg-art/kling-p0/stardust-complete-02-main.jpg")
DATA_RE = re.compile(r'data:([^;,]+);base64,([A-Za-z0-9+/=]+)')

def sha12(b64: str) -> str:
    return hashlib.sha256(b64.encode()).hexdigest()[:12]

def recompress(raw: bytes) -> bytes:
    im = Image.open(io.BytesIO(raw))
    if max(im.size) > 1280:
        im.thumbnail((1280, 1280), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=80, method=4)
    out = buf.getvalue()
    return out if len(out) < len(raw) else raw

def make_icon(size: int, maskable: bool = False) -> bytes:
    im = Image.open(ICON_SRC).convert("RGB")
    w, h = im.size
    side = min(w, h)
    # 取上半部正方形（臉與光環），maskable 再內縮留安全邊
    box = ((w - side) // 2, 0, (w - side) // 2 + side, side)
    im = im.crop(box)
    if maskable:
        inner = int(size * 0.8)
        canvas = Image.new("RGB", (size, size), (7, 11, 29))
        canvas.paste(im.resize((inner, inner), Image.LANCZOS),
                     ((size - inner) // 2, (size - inner) // 2))
        im = canvas
    else:
        im = im.resize((size, size), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
    return buf.getvalue()

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SRC
    s = open(src, encoding="utf-8").read()
    ver_m = re.search(r'BUILD_VERSION\s*=\s*"(v\d+)"', s)
    version = ver_m.group(1) if ver_m else "v0"

    # 收集唯一 data URI
    uniq = {}
    for m in DATA_RE.finditer(s):
        uniq.setdefault(sha12(m.group(2)), (m.group(1), m.group(2)))

    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "icons"), exist_ok=True)
    # 清掉舊資產，避免殘留
    for d in ("assets", "icons"):
        for f in os.listdir(os.path.join(ROOT, d)):
            os.remove(os.path.join(ROOT, d, f))

    path_of = {}   # hash -> 站台相對路徑
    for h, (mime, b64) in sorted(uniq.items()):
        if mime.startswith("image/"):
            raw = base64.b64decode(b64)
            im = Image.open(io.BytesIO(raw))
            if im.size in ((180, 180), (192, 192)) and mime == "image/png":
                continue  # 圖示另外產生真 PNG
            out = recompress(raw)
            name = f"img-{h}.webp"
            with open(os.path.join(ROOT, "assets", name + ".b64"), "w") as f:
                f.write(base64.b64encode(out).decode())
            path_of[h] = f"assets/{name}"
    # manifest / sw 的 data URI 特別處理
    manifest_h = sw_h = None
    m = re.search(r'rel="manifest" href="data:[^;]+;base64,([A-Za-z0-9+/=]+)"', s)
    if m: manifest_h = sha12(m.group(1))
    m = re.search(r'serviceWorker\.register\("data:application/javascript;base64,([A-Za-z0-9+/=]+)"', s)
    if not m:  # v1178 起 APP_UPDATE.swUrl:"assets/sw.js?v=NNNN"（匯出後為 data URI）
        m = re.search(r'swUrl:"data:application/javascript;base64,([A-Za-z0-9+/=]+)"', s)
    if m: sw_h = sha12(m.group(1))

    def repl(m):
        h = sha12(m.group(2))
        if h == manifest_h: return "manifest.webmanifest"
        if h == sw_h: return f"sw.js?v={version}"
        if h in path_of: return path_of[h]
        mime = m.group(1)
        if mime == "image/png": return "apple-touch-icon.png"
        return m.group(0)
    html = DATA_RE.sub(repl, s)
    # 192 icon link 改指 icon-192.png
    html = html.replace('rel="icon" type="image/png" sizes="192x192" href="apple-touch-icon.png"',
                        'rel="icon" type="image/png" sizes="192x192" href="icon-192.png"')
    html = html.replace("<title>小四 RPG 可玩雛形</title>", "<title>星塵勇者 RPG</title>")
    # 人物外觀固定規則（2026-12-21 YI 截圖修正）：地圖/城鎮/戰鬥正常狀態
    # 一律 Kling 正常狀態主圖立牌；舊星痕覺醒翼裝不得因 awakened 存檔出現。
    # 只有 4 種變身形態啟動時，戰鬥圖才由 FORM_IMG 切換。
    normal_m = re.search(r'id="b-hero-img" src="(assets/img-[0-9a-f]+\.webp)"', html)
    assert normal_m, "找不到 Kling 正常狀態主圖"
    normal_src = normal_m.group(1)
    old_m = re.search(r'id="t-hero-after" src="(assets/img-[0-9a-f]+\.webp)"', html)
    if old_m and old_m.group(1) != normal_src:
        html = html.replace(old_m.group(1), normal_src)
    html = html.replace('alt="星痕覺醒：白髮、紫金星紋盔甲、青紫水晶羽翼，揮劍斬出青色光弧"',
                        'alt="正常狀態勇者：深藍頭髮帶銀色挑染、藍色圍巾與皮甲，星光環繞"')
    replacements = [
        ('var img=P.awakened?IMG.heroAwk:IMG.hero;', 'var img=IMG.hero; /* 地圖固定 Kling 正常狀態立牌 */'),
        ('var heroH=P.awakened?146:(GRADE==="g2"?122:140);',
         'var heroH=GRADE==="g2"?122:140;'),
        ('var h=heroH,w=P.awakened?h*img.naturalWidth/img.naturalHeight:h*0.75;',
         'var h=heroH,w=h*0.75;'),
        ('''    if(P.awakened){
      ctx.drawImage(img,-w/2,-h,w,h);
    }else{
      drawMapHeroPortrait(img,0,0,w,h);
    }''', '    drawMapHeroPortrait(img,0,0,w,h);'),
        ('drawHeroFallback(ctx,P.x,P.y-bob,5.6,P.dir<0,P.awakened,P.moving,P.walkT);',
         'drawHeroFallback(ctx,P.x,P.y-bob,5.6,P.dir<0,false,P.moving,P.walkT);'),
        ('ctx.fillText(GRADE_NAME[GRADE]+(P.awakened?"・星痕覺醒":""),P.x,P.y+34-heroH-bob);',
         'ctx.fillText(GRADE_NAME[GRADE],P.x,P.y+34-heroH-bob);'),
        ('var formAwk=P.awakened||battleAwk;',
         'var formAwk=false; /* 正常狀態固定 Kling 主圖；變身型態由 FORM_IMG 覆蓋 */'),
        ('if(P.awakened)parts.push("星痕覺醒中");', ''),
        ('<span class="form">星痕覺醒中</span>', '<span class="form">正常狀態</span>'),
    ]
    for old, new in replacements:
        html = html.replace(old, new)
    # 勝利/敗北/必殺特寫：非變身型態時固定正常圖
    html = re.sub(r'defeatHero\.src=activeForm\?img\.src:\(formAwk\?"assets/img-[0-9a-f]+\.webp":"assets/img-[0-9a-f]+\.webp"\);',
                  f'defeatHero.src=activeForm?img.src:"{normal_src}";', html)
    html = re.sub(r'\(P\.awakened\?"assets/img-[0-9a-f]+\.webp":"assets/img-[0-9a-f]+\.webp"\)',
                  f'"{normal_src}"', html)
    html = re.sub(r':\(P\.awakened\?"assets/img-[0-9a-f]+\.webp"\s*\n\s*:\(B&&B\.awakenActive\)\?"assets/img-[0-9a-f]+\.webp":"assets/img-[0-9a-f]+\.webp"\)',
                  f':"{normal_src}"', html)
    assert 'P.awakened?IMG.heroAwk' not in html
    assert 'GRADE_NAME[GRADE]+(P.awakened' not in html
    assert 'var img=IMG.hero;' in html
    assert '星痕覺醒中' not in html
    # preload 去重
    seen = set()
    def dedupe_preload(m):
        if m.group(0) in seen: return ""
        seen.add(m.group(0)); return m.group(0)
    html = re.sub(r'<link rel="preload" as="image" href="[^"]+" />', dedupe_preload, html)
    assert not re.search(r"data:(image|application)/[^;,]+;base64,[A-Za-z0-9+/=]{100,}", html), "仍有未處理 data URI"
    assert "xiao-si-rpg-save-grade2-v1" in html and "xiao-si-rpg-save-grade4-v1" in html
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    # 動態引用別名: assets/<別名> -> assets/img-<hash>.webp（部署時複製）
    t = DATA_RE.sub(lambda m: f"DATA[{sha12(m.group(2))}]", s)
    aliases = {}
    form_m = re.search(r'FORM_IMG\s*=\s*\{([^}]+)\}', t)
    if form_m:
        for fid, h in re.findall(r'(\w+):\s*"DATA\[([0-9a-f]+)\]"', form_m.group(1)):
            aliases[f"kling-form-{fid}.webp"] = f"img-{h}.webp"
    map_names = [("map-bg.webp", "battle-bg.webp"), ("map-forest.webp", "battle-forest.webp"),
                 ("map-valley.webp", "battle-valley.webp"), ("map-ruins.webp", "battle-ruins.webp")]
    img_m = re.search(r'\["map","DATA\[([0-9a-f]+)\]"\]', t)
    if img_m: aliases["map-bg.webp"] = f"img-{img_m.group(1)}.webp"
    for i, m in enumerate(re.finditer(
            r'\{idx:\d,name:"[^"]+".{0,400}?bg:(?:null|"DATA\[([0-9a-f]+)\]"),battleBg:"DATA\[([0-9a-f]+)\]"', t, re.S)):
        bg_h, battle_h = m.groups()
        if bg_h and i < len(map_names): aliases[map_names[i][0]] = f"img-{bg_h}.webp"
        if i < len(map_names): aliases[map_names[i][1]] = f"img-{battle_h}.webp"
    with open(os.path.join(ROOT, "aliases.json"), "w", encoding="utf-8") as f:
        json.dump(aliases, f, ensure_ascii=False, indent=1, sort_keys=True)

    # manifest（根目錄部署版）
    manifest = {
        "name": "星塵勇者 RPG（小二・小四學習冒險）", "short_name": "星塵勇者",
        "description": "小二・小四學習 RPG：探索地圖、答題戰鬥、變身與收集寶物。安裝到主畫面後全螢幕開啟，沒有網址列。",
        "lang": "zh-Hant", "id": "./index.html", "start_url": f"./index.html?v={version}", "scope": "./",
        "display": "fullscreen", "display_override": ["fullscreen", "standalone", "minimal-ui"],
        "orientation": "landscape", "background_color": "#070b1d", "theme_color": "#070b1d",
        "categories": ["games", "education"],
        "icons": [
            {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            {"src": "apple-touch-icon.png", "sizes": "180x180", "type": "image/png", "purpose": "any"},
        ],
    }
    with open(os.path.join(ROOT, "manifest.webmanifest"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)

    # 圖示真 PNG（base64 文字入庫，部署解碼）
    for name, size, mask in [("apple-touch-icon.png", 180, False), ("icon-192.png", 192, False),
                             ("icon-512.png", 512, False), ("icon-maskable-512.png", 512, True)]:
        with open(os.path.join(ROOT, "icons", name + ".b64"), "w") as f:
            f.write(base64.b64encode(make_icon(size, mask)).decode())

    # service worker: 版本+內容 hash 快取名，改版自動換快取
    content_hash = hashlib.sha256(html.encode()).hexdigest()[:8]
    core = ["./", "index.html", "manifest.webmanifest", "apple-touch-icon.png",
            "icon-192.png", "icon-512.png", "icon-maskable-512.png"] + \
           sorted(path_of.values()) + sorted(f"assets/{a}" for a in aliases)
    sw = f'''/* 星塵勇者 RPG 離線快取 {version}（GitHub Pages 根目錄部署） */
var VERSION = "{version}";
var CACHE = "xingchen-rpg-{version}-{content_hash}";
var CORE = {json.dumps(core)};
self.addEventListener("install", function (e) {{
  e.waitUntil(caches.open(CACHE).then(function (c) {{
    return Promise.allSettled(CORE.map(function (u) {{ return fetch(new Request(u, {{cache:"reload"}})).then(function(res){{ if(res && res.ok) return c.put(u,res); }}); }}));
  }}).then(function () {{ return self.skipWaiting(); }}));
}});
self.addEventListener("activate", function (e) {{
  e.waitUntil(caches.keys().then(function (keys) {{
    return Promise.all(keys.filter(function (k) {{ return k !== CACHE; }})
      .map(function (k) {{ return caches.delete(k); }}));
  }}).then(function () {{ return self.clients.claim(); }}).then(function () {{
    return self.clients.matchAll({{type:"window",includeUncontrolled:true}});
  }}).then(function(clients){{
    clients.forEach(function(client){{
      try{{ var u=new URL(client.url); if(u.searchParams.get("v")!==VERSION){{u.searchParams.set("v",VERSION);client.navigate(u.toString());}} }}catch(err){{}}
    }});
  }}));
}});
self.addEventListener("message", function (e) {{ if (e.data && e.data.type === "SKIP_WAITING") self.skipWaiting(); }});
self.addEventListener("fetch", function (e) {{
  if (e.request.method !== "GET") return;
  var url = new URL(e.request.url);
  if (url.origin !== self.location.origin) return;
  if (e.request.mode === "navigate" || /\/(?:index\.html)?$/.test(url.pathname)) {{
    e.respondWith(fetch(url.href, {{cache:"no-store"}}).then(function(res){{
      var copy=res.clone(); caches.open(CACHE).then(function(c){{c.put("index.html",copy);}}); return res;
    }}).catch(function () {{
      return caches.match("index.html", {{ ignoreSearch: true }});
    }}));
    return;
  }}
  e.respondWith(caches.match(e.request, {{ ignoreSearch: true }}).then(function (hit) {{
    var net = fetch(e.request).then(function (res) {{
      if (res && res.ok) {{
        var copy = res.clone();
        caches.open(CACHE).then(function (c) {{ c.put(e.request, copy); }});
      }}
      return res;
    }}).catch(function () {{ return hit; }});
    return hit || net;
  }}));
}});
'''
    with open(os.path.join(ROOT, "sw.js"), "w", encoding="utf-8") as f:
        f.write(sw)

    total = 0
    for dirpath, _, files in os.walk(ROOT):
        if ".git" in dirpath: continue
        for fn in files:
            total += os.path.getsize(os.path.join(dirpath, fn))
    print(f"version={version} cache=xingchen-rpg-{version}-{content_hash}")
    print(f"unique data URIs={len(uniq)} images={len(path_of)} aliases={len(aliases)}")
    print(f"index.html={len(html.encode())/1e6:.2f}MB repo text total={total/1e6:.2f}MB (limit 16MiB)")

if __name__ == "__main__":
    main()
