---
description: 《打機學中文》（打機學xx 系列）專案常駐總規則：涵蓋零框架 PWA 架構、iPhone 直度排版、香港廣東話語音防變音、幼兒友善手感、象形字 SVG 保護與 Beta 安全發佈鐵律。
---

# 《打機學中文》專案常駐總規則

> **品牌與系列命名**：本 App 主題名為 **《打機學中文》**（日後同系列沿用「打機學xx」命名），App 圖示與頂列 `.brand-icon` 統一採用 **「中」** 字。動態狀態（版本號、字數／詞數／貼紙／MP3 總數與 Git Tag）統一記錄於 `docs/PROJECT_STATUS.md`。

---

## 1. 技術架構與零建置原則
- 維持純 **HTML5 + CSS3 + ES6 JavaScript** 單頁離線優先 PWA，嚴禁引入框架（React / Vue / Vite 等）或建置步驟。
- 所有改動必須維持可直接由靜態伺服器／GitHub Pages 打開運行。

## 2. iPhone 直度優先與排版鐵律
- 以 **iPhone 直度觸控**為設計基準，所有視圖必須喺以下家長實機尺寸維持 **`100dvh` 單頁零垂直捲動**與零水平溢出（固定沿用直至家長換機）：
  - **主力手機（直度優先）**：iPhone 15 Pro、iPhone 14 Pro（`393×852`，Dynamic Island Safe Area）
  - **次要平板（直度）**：iPad Air（同年 10.9" 機型，`820×1180`）、iPad Pro M1（11" `834×1194` ／ 12.9" `1024×1366`）
- 必須保留 `viewport-fit=cover`、`env(safe-area-inset-*)` 安全邊距及 `touch-action: manipulation`（滑桿維持 `touch-action: none`）；全域停用文字反白（`user-select: none`）、長按選單（`-webkit-touch-callout: none`）與點擊高光。
- `.top-bar` 必須全程單行唔換行；窄屏子頁必要時隱藏輔助文字或 Beta 標籤以確保標題完整顯示；右上角家長設定保持純圖示 `⚙️`（觸控面積 ≥38×38px），頂列 `⭐` 支援喺貼紙簿再撳一下關閉並返回上一頁。
- 首頁大廳 `#view-hub` 維持「上方問候進度卡 ＋ 下方 **6 格 `2×3` 對稱 CSS Grid**」結構（上排學字輸入放暖黃／蜜糖色；中下排互動遊戲放天藍／珊瑚／紫梅／粉紅等柔和色系；只放特大圖示＋短標題＋進度徽章，唔放副標題防斷行）。

## 3. 視覺與字體系統
- 沿用既有 CSS 變數，切勿隨意替換主視覺色盤：
  - 底色與文字：`--bg #FAF6F0`、`--bg-warm #F3ECE2`、`--card #FFFFFF`、`--line #E6DCD0`、`--ink #3A302A`、`--ink-soft #7A6B60`
  - 強調色：`--amber #F59E0B`、`--coral #E07A5F`、`--sky #5B9BD5`、`--plum #8E7AB5`、`--honey #E9B44C`、`--wood #5C3A21`（配對應 `-light` 淺色）
- 字體規範：UI 文字優先使用 `PingFang HK`；漢字展示一律使用楷體（`Kaiti TC` / `STKaiti` / `BiauKai`）。

## 4. 語言與英文安全網
- 所有介面文案、提示、程式碼註解及語音必須為**香港繁體中文**與**純正香港廣東話（`zh-HK` / `yue`）**；嚴禁任何簡體字、普通話或台灣國語用詞／聲線。
- `EN` 提示氣泡一律採用**英式英文**（例如 `Aeroplane`、`Daddy`、`Mummy`、`Rocking horse`），預設隱藏，由使用者手動點擊才顯示並朗讀，切換視圖或進入下一題時自動收起。

## 5. 幼兒友善操作與防誤觸
- 全 App 維持**無廣告、無倒數計時、無扣分、無紅色大交叉**；答錯或配錯只作溫柔輕搖＋鼓勵語音提示。
- 互動優先採用「點一下／點兩下」代替強制拖拉，防止幼兒於手機操作時甩手。
- 家長設定入口維持**長撳 1.5 秒**（附進度條與短按微提示）防幼兒誤開。
- 頂列總星／新貼紙解鎖通知只可使用柔和光暈脈衝（`box-shadow`），**嚴禁震動或縮放位移**導致難以點擊。

## 6. 保護既有象形字 SVG
- **嚴禁重畫或破壞** `PICTOGRAPHS` 既有 4 層 SVG 結構（`illus` → `simple` → `skel` → `buildCharSVG(w)`）。
- 特別鎖定已微調嘅核心造型與行為，不得退化：
  - `目`：由橫向眼睛 90° 企直變字；
  - `蟲`：保留毛毛蟲造型與英式英文 `Caterpillar`；
  - `車`：橫向俯視 **4 個車輪**，且第 2 步簡化圖保留 4 輪於兩條橫線尖端；
  - 象形字滑桿拉滿 `≥95%` 頒發星星並重讀句子。
- 重用 `skel` 圖層於其他遊戲時，必須保留原 `<svg>` 嘅 `fill="none"` 與筆畫屬性，切勿剝除導致實心黑塊。

## 7. 三層粵語語音與 `edge-tts` 防變音
- 語音播放嚴格遵循三層優先順序：
  1. Microsoft Neural `zh-HK` 預錄 MP3（`hiumaan` 曉曼預設／`hiugaai` 曉佳）；
  2. Web Speech API（嚴格封鎖普通話／國語，`Sinji` 增強版優先）；
  3. `tl=yue` 粵語串流備援。
- iPhone 音訊防坑規範：
  - 全域重用單一已解鎖嘅 `speechAudio` 元素（避開 iOS 連續新建 `Audio` 被靜音）；
  - 預設語速透過 Web Audio `decodeAudioData` 自動偵測並剪走 `edge-tts` 頭尾靜音，多段接駁間距維持約 `0.12s`；自訂語速回退至保調（`preservesPitch`）元素播放；
  - 題目載入時背景預載下一階段會用到嘅 MP3；所有依賴語音結束自動前進嘅流程必須附帶保底 timeout，確保無聲或網絡異常時唔會卡死。
- **`edge-tts` 句尾防變音鐵律**：所有送入 `edge-tts` 合成嘅廣東話句子，句尾如含「呀」字必須以句號 `。` 或感嘆號 `！` 結尾，**嚴禁使用問號 `？`**，以免「呀」被變讀成高音「吖」。

## 8. 安全開發、版本標示、雙軌同步與遠端 `audio/` 保護
- **Beta 先行**：所有新功能、新字或排版改動一律先於 `/beta/`（`beta/index.html`）實作與測試；Beta 必須使用 `beta_` `localStorage` 前綴隔離進度、共用 `../audio/`、且不註冊 Service Worker。未經確認切勿直接修改正式版 `index.html` 或 `sw.js`。
- **版本標示與更新時間規範（`APP_BUILD_INFO`，香港時間 `HKT`）**：
  - **Beta 測試版**：每次推送都遞增完整明確嘅測試版號（例如 `vX.Y.Z-beta.N`）並更新香港日期時間（`YYYY-MM-DD HH:MM HKT`）；於歡迎頁橫幅、首頁頂列 `.beta-pill` 及家長設定視窗底部均清楚顯示，方便家長即時核對 Safari／主畫面是否已載入最新測試版。
  - **正式版**：主畫面與歡迎頁**不顯示版號**以保持幼兒介面簡潔；版號與最新更新日期時間統一收納於**家長設定視窗底部**（例如 `版本：vX.Y.Z（正式版）｜更新：YYYY-MM-DD HH:MM HKT`）。
- **雙軌資料同步**：`data/words.json` 與目標 HTML（測試期為 `beta/index.html`，發佈時為 `index.html`）內嵌資料為雙軌並行，改動字庫、部件、詞語或貼紙時必須保持兩邊同步一致。
- **遠端 `audio/` 保護**：完整 MP3 語音檔只存於遠端 GitHub `main`（本機 `audio/` 目錄只有 `README.txt`）。透過 GitHub Git Data API 推送時，**必須以遠端 `HEAD` 的 `base_tree` 為基礎建立新 tree**，嚴禁覆蓋或誤刪遠端 `audio/`。
