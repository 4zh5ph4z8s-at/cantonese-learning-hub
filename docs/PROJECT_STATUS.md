# 《粵語認字樂園》專案狀態快照

- 更新日期：2026-12-30（香港時間）
- 正式版：`v2.3.5`（Tag `stable-v2.3.5` → `eae4ad49`）
- Git 遠端 `main` 最新 Commit：`082b51ea`（含 `/beta/` 紫色圖示）
- 網址：正式版 `.../cantonese-learning-hub/`｜測試版 `.../cantonese-learning-hub/beta/`

## 1. 技術架構與檔案樹
- 技術：純 **HTML5 + CSS3 + ES6 JS**（零框架、免建置），離線優先 PWA（iPhone 直度優先）。
- 主要檔案：
  - `index.html`：正式版主程式（內嵌樣式、4 視圖 UI、48 字資料與 24 字 4 層 SVG）。
  - `sw.js`：Service Worker 快取與版號刷新（`v2.3.5`）。
  - `manifest.json`：正式版 PWA 設定（`standalone`、相對路徑）。
  - `data/words.json`：48 字、分類與 12 貼紙的結構化清單（暫作備份／腳本來源，執行期未動態 `fetch`）。
  - `icons/`：橙粉漸層「字」PNG 圖示（180／192／512）。
  - `audio/`：遠端 `main` 存有 228 個 MP3（`hiumaan/`、`hiugaai/` 各 114 個）；本機只有 `README.txt`。
  - `beta/`：獨立測試版（`index.html`、`manifest.json`、紫底 `BETA` 圖示）；用 `beta_` 獨立進度、共用 `../audio/`、不註冊 SW 方便 Safari 即時刷新。
  - `scripts/generate_audio.py`＋`.github/workflows/generate-audio.yml`：免費 GitHub Actions 批次產生 `zh-HK` MP3（`edge-tts` CLI）。
  - `.nojekyll`：停用 Pages Jekyll 處理。

## 2. 現有功能與已 Fine-tune 細節
- **歡迎解鎖層**：首屏撳掣解鎖 iOS AudioContext 與 `speechAudio`，提醒關靜音鍵。
- **象形字變變變（`#view-picto`）**：24 字 **4 階滑桿**（純圖畫 0% → 簡化 33% → 初步筆畫 67% → 繁體字 100%）。不可改爛細節：可愛童書風 SVG、`目` 90° 企直、`蟲` 為毛毛蟲（`Caterpillar`）、`車` 為橫向俯視 **4 輪**並於第 2 步留於兩條橫線尖端；拉滿 ≥95% 頒星。
- **點讀認字卡（`#view-flash`）**：48 字去重、6 分類、隨機抽卡、「📖 字庫」抽屜；象形字卡可直接跳入「象形字變變變」。
- **聽聲搵字（`#view-quiz`）**：題目去問號（`邊個係「X」呀。`）保留自然 `呀` 音（唔變 `吖`）；支援範圍／2或3選1／隱藏 Emoji。答啱先播讚美再播讀音，播完停 **0.55 秒** 出下題（12 秒保底）；出題時背景預載目標字與下句讚美 MP3。
- **我的貼紙簿（`#view-sticker`）**：12 張貼紙（每 5 星解鎖 1 張，滿 60 星），點擊已解鎖貼紙噴星朗讀。
- **家長設定（`#voice-modal`）**：一鍵切換曉曼（預設）／曉佳女聲 MP3、語速（預設 `0.82x`）、重設進度。
- **EN 掣**：預設隱藏（全用英式英文），撳掣先顯示朗讀，轉頁自動收起。
- **iOS `◀ 返回`**：頂列 `navHistory` 堆疊支援 `認字卡→象形字→返回`、`任何遊戲→貼紙簿→返回` 及連跳；保留原卡／滑桿／未答題目。

## 3. 首頁大廳與手機排版
- **頂列 `.top-bar`**：單行（左：`◀ 返回`（按需）＋`🏠 主頁`＋「字」logo＋標題；右：`⭐ 總星`＋`⚙️ 曉曼／曉佳`）；`≤600px` 且有返回掣時隱藏「主頁」字、logo 與 Beta pill，375/390px 不換行。
- **首頁 `#view-hub`**：上方問候進度卡＋下方 **2×2 等格 `.hub-grid`**（`max-height: 460px`）。未來改「上 2 下 3」須留意 `100dvh` 高度空間。
- **CSS 變數與字體**：底色 `--bg #FAF6F0`、`--bg-warm #F3ECE2`、`--card #FFFFFF`、`--line #E6DCD0`、`--ink #3A302A`、`--ink-soft #7A6B60`；強調色 `--amber #F59E0B`、`--coral #E07A5F`、`--sky #5B9BD5`、`--plum #8E7AB5`、`--honey #E9B44C`、`--wood #5C3A21`；UI 用 `PingFang HK`，漢字用 `Kaiti TC` / `STKaiti` / `BiauKai`。
- **Safe Area 與防誤觸**：`viewport-fit=cover`、`env(safe-area-inset-*)`、`100dvh`；停用反白、長按菜單與點擊高光。

## 4. 字庫 Schema 與完整 48 字表
- 路徑：`data/words.json`（結構化清單）；執行期目前讀 `index.html` 內嵌 `PICTOGRAPHS`、`LIFE_WORDS`、`STICKERS`。
- 單字範例：`{"id":"sun","char":"日","isPictograph":true,"pictographCat":"nature","flashCat":"nature","en":"Sun","emoji":"☀️","phrase":"日，太陽伯伯個「日」。","note":"…","sfx":"sun","audioSrc":"audio/sun.mp3","highlight":{"type":"dot","x":120,"y":122,"w":66,"h":18},"notes":["1","2","3","4"]}`
- **象形字（24）**：
  - 自然(6)：日、月、山、水、火、雨
  - 動物(8)：魚、馬、羊、鳥、龜、牛、象、蟲(`caterpillar`)
  - 身體(5)：人、口、目、手、心
  - 生活／交通(5)：木、花、門、車、傘
- **生活認字卡（24，由獨立生字卡合埋）**：
  - 動物(6)：貓、狗、鴨、兔、熊、蛙
  - 食物(6)：蘋果、香蕉、奶、飯、蛋、包
  - 交通(6)：巴士、火車(`train`)、船、飛機(`Aeroplane`)、的士、單車
  - 生活家人(6)：爸爸(`Daddy`)、媽媽(`Mummy`)、星、波、書、杯
- **SVG 圖層**：`illus`／`simple`／`skel` 字串內嵌於 `index.html` 的 `PICTOGRAPHS`，第 4 層繁體字由 `buildCharSVG(w)` 繪製。

## 5. 廣東話語音與音效
- **混合模式**：預設播微軟神經網絡 `zh-HK` MP3（曉曼／曉佳），失敗 fallback 至 Web Speech API（封鎖普通話／國語，`Sinji` 優先），再失敗才試 `tl=yue` 串流。
- **路徑與檔名**：`./audio/{voice}/{clip}.mp3`（Beta 用 `../audio/`），每把聲 **114 條**：48 `{id}.mp3`、48 `q_{id}.mp3`、12 `stk_stk1..12.mp3`、6 系統音（`sys_welcome`、`sys_correct_1..3`、`sys_retry`、`sys_test`）。
- **iPhone 防坑**：單一已解鎖 `speechAudio` 元素重用；預設語速用 Web Audio `decodeAudioData` 自動剪走 `edge-tts` 頭尾靜音（~0.24s／~0.97s），接駁間距縮至 **0.12s**；問句改句號避開 `呀→吖` 變音。
- **Web Audio 音效**：`ensureAudioCtx()`＋`tone()`／`noiseBurst()` 合成 48 種擬聲及 `playMagicWhoosh()`、`playVictoryChime()`、`playSoftTryAgain()`。

## 6. 進度與獎勵（`localStorage`）
- **Key 清單**（Beta 全加 `beta_` 前綴）：`pictograph_hk_stars_v1`（Array）、`yue_hub_flashcards_v1`（Array）、`yue_hub_quiz_correct_v1`（整數字串）、`yue_hub_stickers_v1`（Array）、`pictograph_hk_rate_v1`（`"0.82"`）、`yue_hub_mp3_mode_v2`（`"true"`/`"false"`）、`yue_hub_mp3_voice_v1`（`"hiumaan"`/`"hiugaai"`）、`yue_hub_voice_uri_v1`。
- **範例 JSON**：`{"pictograph_hk_stars_v1":["sun","fish"],"yue_hub_flashcards_v1":["cat","dog"],"yue_hub_quiz_correct_v1":"5","yue_hub_stickers_v1":["stk1"]}`
- **計星與解鎖**：`getTotalStars() = pictoStars.size + Math.floor(flashSeen.size/2) + quizCorrectCount`；新遊戲得分後呼叫 `saveAllProgress()` → 自動觸發 `checkStickerUnlocks()`（每 5 星解鎖 `stk1`–`stk12`）。建議新遊戲加獨立 Key 並併入 `getTotalStars()`。

## 7. 部署與已知待處理事項
- **PWA 快取**：`sw.js` 對 HTML/`manifest.json`/`words.json` 採 Network-First，圖示與 MP3 採 Cache-First；`index.html` 以 `{updateViaCache:"none"}` 註冊並於 `visibilitychange` 檢查更新。每次發佈或還原舊版必須遞增 `CACHE_VERSION`。
- **平台**：GitHub Pages（`main` 分支直出）。
- **待留意**：① `data/words.json` 與 `index.html` 內嵌資料為雙軌，擴充新遊戲／詞庫時須保持同步；② 228 個 MP3 只存遠端 GitHub `main`，用 API 推送須保留 `base_tree`；③ 首頁改「上 2 下 3」時須實測 375px 直度高度與捲動。
