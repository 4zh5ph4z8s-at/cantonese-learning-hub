# 《粵語認字樂園》專案狀態快照

- 更新日期：2026-12-30（香港時間）
- 正式版：**`v2.4.0`**（Tag `stable-v2.4.0` → `117af728`；上一穩定版 Tag `stable-v2.3.5` → `eae4ad49`）
- 網址：正式版 `https://4zh5ph4z8s-at.github.io/cantonese-learning-hub/`｜測試版 `https://4zh5ph4z8s-at.github.io/cantonese-learning-hub/beta/`

## 1. 技術架構與檔案樹
- 技術：純 **HTML5 + CSS3 + ES6 JS**（零框架、免建置），離線優先 PWA（iPhone 直度優先）。
- 主要檔案：
  - `index.html`：正式版主程式（內嵌樣式、7 個視圖 UI、48 字＋18 詞語＋24 部件＋20 貼紙資料與 24 字 4 層 SVG）。
  - `sw.js`：Service Worker 快取與版號刷新（現為 **`v2.4.0`**）。
  - `manifest.json`：正式版 PWA 設定（`standalone`、相對路徑）。
  - `data/words.json`：完整結構化資料（48 字含 `shapeGroup`、24 `compoundParts`、18 `compoundWords`、20 `stickers`；供腳本與維護用，執行期讀內嵌資料）。
  - `icons/`：正式版橙粉漸層「字」PNG 圖示（180／192／512）。
  - `audio/`：遠端 `main` 存有 **332 個 MP3**（`hiumaan/`、`hiugaai/` 各 **166 個**，0 失敗）；本機只存 `README.txt`。
  - `beta/`：獨立測試版（`index.html`、`manifest.json`、紫底 `BETA` PNG 圖示）；全用 `beta_` 隔離進度、共用 `../audio/`、不註冊 SW 方便 Safari 即時刷新。
  - `scripts/generate_audio.py`＋`.github/workflows/generate-audio.yml`：push 至 `data/words.json` 或腳本時自動跑 GitHub Actions 補錄新增 `zh-HK` MP3（`edge-tts` CLI，已存在檔案自動 skip）。
  - `docs/PROJECT_STATUS.md`：專案快照文件（與 Google Drive 同步）。

## 2. 現有功能與已 Fine-tune 細節（共 5 大玩法＋貼紙簿）
- **歡迎解鎖層**：首屏撳掣解鎖 iOS AudioContext 與單一 `speechAudio`，提醒關靜音鍵。
- **象形字變變變（`#view-picto`）**：24 字 **4 階滑桿**（純圖畫 0% → 簡化 33% → 初步筆畫 67% → 繁體字 100%）。不可改爛細節：可愛童書風 SVG、`目` 90° 企直、`蟲` 為毛毛蟲（`Caterpillar`）、`車` 為橫向俯視 **4 輪**並於第 2 步留於兩條橫線尖端；拉滿 ≥95% 頒星。
- **點讀認字卡（`#view-flash`）**：48 字去重、6 分類、隨機抽卡、「📖 字庫」抽屜；象形字卡可直跳「象形字變變變」。
- **聽聲搵字（`#view-quiz`）**：題目去問號（`邊個係「X」呀。`）保留自然 `呀` 音；支援範圍／2或3選1／隱藏 Emoji；背景預載 MP3，答啱播完讚美＋讀音停 **0.55 秒** 自動出下題（12 秒保底）。
- **搵朋友配對（`#view-match`，v2.4.0 新增）**：3 關——`① 圖畫搵字`（2對／3對可切換）、`② 古文字`（只抽 24 象形字，保留 `skel`＋橙色虛線框，2對／3對）、`③ 翻牌記憶`（2×3 蓋牌）。支援範圍切換、`shapeGroup` `🌱 新手／👀 眼力` 抽題、`🔊 熱身／🤫 靜音` 模式；點兩下配對（同欄切換唔判錯）、配啱播 4 階合體動畫＋灑星讚美、配錯溫柔輕搖無紅交叉；完成 1 局 `+1 ⭐`。
- **詞語小火車（`#view-train`，v2.4.0 新增）**：3 條路線 18 組 2 字詞（A 象形 7、B 大小 6、C 生活 5，支援 `全部 18` 與 `2 字／3 字` 月台選項）；目的地圖示提示＋點擊左卡聽第 1 字＋**嚴格撞詞防呆**（如 `火＋＿` 絕不同時出 `山` 與 `車`）；點選即咔嚓合體、噴星煙霧、播專屬擬聲＋合體廣東話句（11 秒保底自動前進）；每新完成 1 詞 `+1 ⭐`。
- **我的貼紙簿（`#view-sticker`，v2.4.0 擴充）**：由頂列 `⭐ 總星` 進入（新解鎖有柔和光暈脈衝，不震動位移）；擴充至 **20 張貼紙（每 5 星解鎖 1 張，滿 100 星）**，點擊已解鎖貼紙噴星並播專屬祝賀 MP3。
- **家長設定（`#voice-modal`）**：頂列 `⚙️ 曉曼／曉佳` 改為**長撳 1.5 秒**（附粉紫進度條）防 3 歲誤撳；內建曉曼（預設）／曉佳切換、語速（預設 `0.82x`）、重設進度。
- **EN 掣與 iOS `◀ 返回`**：全部遊戲英文氣泡（英式英文）預設隱藏、轉頁自動收起；頂列 `navHistory` 堆疊支援跨頁及睇完貼紙簿一鍵返回原局勢。

## 3. 首頁大廳與手機排版
- **首頁 `#view-hub`（「上 2 下 3」）**：上方問候進度卡＋6 欄 CSS Grid：
  - 上排 2 大格（輸入・暖黃／蜜糖色）：`象形字變變變`、`點讀認字卡`；
  - 下排 3 格（遊戲・天藍／珊瑚／紫梅色，短標題無副標題）：`聽聲搵字`、`搵朋友`、`詞語火車`。
- **零捲動驗證**：實測 iPhone SE（375×667）、iPhone 15（390×844）及 iPad（820×1180）全部 6 個遊戲視圖與首頁皆 `100dvh` 單頁零捲動、`.top-bar` 單行不換行。
- **CSS 變數與字體**：底色 `--bg #FAF6F0`、`--bg-warm #F3ECE2`、`--card #FFFFFF`、`--line #E6DCD0`、`--ink #3A302A`、`--ink-soft #7A6B60`；強調色 `--amber #F59E0B`、`--coral #E07A5F`、`--sky #5B9BD5`、`--plum #8E7AB5`、`--honey #E9B44C`、`--wood #5C3A21`；UI 用 `PingFang HK`，漢字用 `Kaiti TC` / `STKaiti` / `BiauKai`；全域 `touch-action: manipulation`＋Safe Area 內距。

## 4. 字庫 Schema 與完整清單
- **48 個基礎字**（24 象形字含 `shapeGroup`＋24 生活認字卡，英式英文）：
  - 象形字（24）：自然(日、月、山、水、火、雨)、動物(魚、馬、羊、鳥、龜、牛、象、蟲 `caterpillar`)、身體(人、口、目、手、心)、生活交通(木、花、門、車、傘)。`shapeGroup`：`four-dots`(魚馬鳥)、`horns`(牛羊)、`vertical-box`(日目)、`open-box`(口門)、`center-split`(水火)、其餘 13 字 `distinct`。
  - 生活卡（24）：動物(貓、狗、鴨、兔、熊、蛙)、食物(蘋果、香蕉、奶、飯、蛋、包)、交通(巴士、火車 `train`、船、飛機 `Aeroplane`、的士、單車)、生活家人(爸爸 `Daddy`、媽媽 `Mummy`、星、波、書、杯)。
- **18 組詞語小火車（`compoundWords`）＋24 個單字部件（`compoundParts`，含 7 個新字：大、小、烏、綿、開、拍、飲）**：
  - A 象形(7)：火車(`train`)、火山(`volcano`)、木馬(`rocking_horse`)、馬車(`carriage`)、門口(`doorway`)、山羊(`goat`)、雨傘(`rain_umbrella`)
  - B 大小(6)：大象(`big_elephant`)、大雨(`heavy_rain`)、大門(`front_door`)、小鳥(`little_bird`)、小魚(`little_fish`)、小心(`be_careful`)
  - C 生活(5)：烏龜(`sea_turtle`)、綿羊(`fluffy_sheep`)、開門(`open_door`)、拍手(`clap_hands`)、飲水(`drink_water`)
- **20 張貼紙（`stk1`–`stk20`，每 5 星解鎖至 100 星）**：`stk1`–`stk12`（5–60⭐ 原有 12 張）＋新增 `stk13` 粉紅蝴蝶(65) ～ `stk20` 超級認字大獎盃(100)。

## 5. 廣東話語音與音效（共 332 條 MP3）
- **三層混合模式**：Microsoft Neural `zh-HK` MP3（曉曼預設／曉佳）→ Web Speech API（嚴格封鎖普通話／國語，`Sinji` 優先）→ `tl=yue` 串流。
- **檔名規則（`./audio/{voice}/`，每把聲 166 條）**：48 `{id}.mp3`、48 `q_{id}.mp3`、20 `stk_stk1..20.mp3`、24 `part_{id}.mp3`、18 `cmp_{id}.mp3`、8 系統音（`sys_welcome`、`sys_correct_1..3`、`sys_retry`、`sys_test`、`sys_match_win`、`sys_train_retry`）。句尾遇「呀」全用 `。` 防變音。
- **iPhone 防坑**：單一已解鎖 `speechAudio` 重用；預設語速用 Web Audio `decodeAudioData` 自動剪走 `edge-tts` 頭尾靜音（接駁間距 `0.12s`）；背景預載 MP3；Web Audio 合成 48 種擬聲及勝利／提示音效。

## 6. 進度與獎勵（`localStorage`）
- **Key 清單（Beta 全加 `beta_` 前綴）**：`pictograph_hk_stars_v1`（Array）、`yue_hub_flashcards_v1`（Array）、`yue_hub_quiz_correct_v1`（整數字串）、`yue_hub_match_wins_v1`（整數字串）、`yue_hub_train_done_v1`（Array）、`yue_hub_stickers_v1`（Array）、`pictograph_hk_rate_v1`（`"0.82"`）、`yue_hub_mp3_mode_v2`、`yue_hub_mp3_voice_v1`、`yue_hub_voice_uri_v1`。
- **計星公式**：`getTotalStars() = pictoStars.size + Math.floor(flashSeen.size/2) + quizCorrectCount + matchWins + trainDone.size`；呼叫 `saveAllProgress()` 自動觸發 `checkStickerUnlocks()`（進度條動態以最後一張貼紙星數 100 計算）。

## 7. 部署與已知待留意事項
- **PWA 與版本管理**：`sw.js` 對 HTML/`manifest.json`/`words.json` 採 Network-First，圖示與 MP3 採 Cache-First；正式版發佈或回滾均須遞增 `CACHE_VERSION`（現為 `v2.4.0`）。
- **待留意**：① `data/words.json` 與 `index.html`／`beta/index.html` 仍採同步雙軌，日後可考慮抽離共用 JS/JSON 模組；② 332 個 MP3 只存遠端 GitHub `main`，以 API 推送須保留 `base_tree`；③ `generate-audio.yml` 喺 push `data/words.json` 時會自動觸發，無需同時手動重覆 dispatch。
