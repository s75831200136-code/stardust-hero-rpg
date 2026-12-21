# 星塵勇者 RPG（GitHub Pages PWA 版）

小二・小四學習 RPG 的 GitHub Pages 部署版。Safari 開啟後「分享 → 加入主畫面」，
主畫面顯示「星塵勇者」圖示與名稱，開啟後全螢幕、無網址列。

## 結構

- `index.html` — 遊戲本體（圖片改引用 `assets/`，存檔 key 與 Muse 舊空間相同）
- `manifest.webmanifest` / `sw.js` — PWA 設定與離線快取（快取名含版本號，改版自動換新）
- `assets/*.webp.b64`、`icons/*.png.b64` — 圖片以 base64 文字入庫
  （GitHub MCP snapshot push 只收 UTF-8 文字），部署時由 Actions 解碼成二進位
- `aliases.json` — 動態引用別名（地圖背景、變身圖）對照表，部署時複製
- `.github/workflows/pages.yml` — push 到 main 自動組裝並部署 GitHub Pages

## 更新同步（不是即時自動）

Muse 舊空間改版完成後，由 Muse 執行同步：

1. 匯出舊空間新版單檔 HTML 到
   `~/workspace/your_files/xiao-si-rpg-ke-wan-chu-xing/xiao-si-rpg-ke-wan-chu-xing.html`
2. 在本機 repo 目錄執行 `tools/sync.sh`（重新產生站台並 push 到 GitHub）
3. GitHub Actions 自動部署；手機 App 重開（或下拉重新整理）會抓到新版，
   service worker 快取名含版本號，不會卡舊版。

## 存檔注意

存檔存在瀏覽器 localStorage，**不同網域不互通**：Muse 舊空間的進度不會自動
出現在 GitHub Pages 版，需在舊版家長頁「匯出備份檔」，再到新版家長頁
「匯入備份檔」搬移。iOS 主畫面 App 與 Safari 的存檔也分開，同樣用匯出/匯入。

部署觸發：2026-12-21 10:43 Asia/Taipei（Pages Source 已選 GitHub Actions）
