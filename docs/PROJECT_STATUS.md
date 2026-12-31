# 《打機學中文》專案狀態快照

- 更新日期：2026-12-31 17:48（香港時間 `HKT`）
- 品牌與系列：主題名 **《打機學中文》**（日後同系列沿用「打機學xx」命名）；App 圖示與頂列 `.brand-icon` 統一為 **「中」** 字。
- 正式版：**`v2.5.0`**（Tag `stable-v2.5.0` → `70e5b16e`；上一穩定版 Tag `stable-v2.4.0` → `117af728`）
- 測試版：`v2.5.0-beta.7`（主頁頂列紫色版號掣支援 1 撳清快取強制重載）
- 網址：正式版 `https://4zh5ph4z8s-at.github.io/cantonese-learning-hub/`｜測試版 `https://4zh5ph4z8s-at.github.io/cantonese-learning-hub/beta/`

## 1. 技術架構與檔案樹
- 技術：純 **HTML5 + CSS3 + ES6 JS**（零框架、免建置），離線優先 PWA（iPhone 直度優先）。
- 主要檔案：
  - `index.html`：正式版主程式（內嵌樣式、8 個視圖 UI、48 字＋15 魔法餵食＋6 組魔法遙控＋20 貼紙與 24 字 4 層 SVG；版號與更新時間收納於家長設定底部）。
  - `sw.js`：Service Worker 快取與版號刷新（現為 **`v2.5.0`**）。
  - `manifest.json`：正式版 PWA 設定（`打機學中文`、`standalone`、相對路徑）。
  - `data/words.json`：完整結構化資料（`version: "2.5.0"`；48 字含 `shapeGroup`、24 `compoundParts`、18 `compoundWords`、15 `scenarioTasks`、6 組 `remotePairs` 含 `boostLines`、20 `stickers`；供腳本與維護用，執行期讀內嵌資料）。
  - `icons/`：正式版暖橙粉紅漸層「中」字 PNG 圖示（180／192／512）。
  - `audio/`：遠端 `main` 存有 **520 個 MP3**（`hiumaan/`、`hiugaai/` 各 **260 個**，0 失敗）；本機只存 `README.txt`。
  - `beta/`：獨立測試版（`index.html`、`manifest.json`、紫底「中」字 `BETA` PNG 圖示）；全用 `beta_` 隔離進度、共用 `../audio/`、不註冊 SW，頂列與設定均附 1 撳強制刷新掣。
  - `scripts/generate_audio.py`＋`.github/workflows/generate-audio.yml`：push 至 `data/words.json` 或腳本時自動跑 GitHub Actions 補錄 `zh-HK` MP3（`edge-tts` CLI，已存在自動 skip，具防重檔名與防 `呀？` 變音檢查）。
  - `AGENTS.md`＋`.agents/skills/`：專案常駐總規則及 3 份可重用 Skills（`add-cantonese-word`、`add-learning-game`、`release-beta-to-prod`）。
  - `docs/PROJECT_STATUS.md`：專案快照文件（與 Google Drive 同步）。

## 2. 現有功能與已 Fine-tune 細節（共 6 大玩法＋貼紙簿）
- **歡迎解鎖層**：首屏撳掣解鎖 iOS AudioContext 與單一 `speechAudio`，提醒關靜音鍵；正式版不顯示版號；歡迎語播「歡迎嚟到打機學中文！今日想玩邊個遊戲呀。」並具 `activeView === "hub"` 防搶音保護。
- **象形字變變變（`#view-picto`）**：24 字 **4 階滑桿**（純圖畫 0% → 簡化 33% → 初步筆畫 67% → 繁體字 100%）。核心造型鎖定：可愛童書風 SVG、`目` 90° 企直、`蟲` 為毛毛蟲（`Caterpillar`）、`車` 為橫向俯視 **4 輪**並於第 2 步留於兩條橫線尖端；拉滿 ≥95% 頒星。
- **點讀認字卡（`#view-flash`）**：48 字去重、6 分類、隨機抽卡、「📖 字庫」抽屜；象形字卡可直跳「象形字變變變」。
- **聽聲搵字（`#view-quiz`）**：進入第一回合及切換圖示提示均自動讀題；題目去問號（`邊個係「X」呀。`）防變音；支援範圍／2或3選1／隱藏 Emoji；背景預載 MP3，答啱播完讚美＋讀音停 **0.55 秒** 自動出下題（12 秒保底）。
- **搵朋友配對（`#view-match`，v2.5.0 升級 4 關）**：單行 4 關膠囊——`① 圖畫`、`② 古文字`（24 象形字 `skel`＋橙虛線框）、`③ 翻牌`（2×3）、**`④ 英中`**（純英式英文左欄自適應字級配純漢字右欄；`💡 圖畫提示` 零跳高展開、配啱／新局自動收起、連錯 2 次微閃提醒；熱身左卡讀 `en-GB`、右卡絕不穿橋讀答案，配啱自動隱藏重複 `EN` 掣）。完成 1 局 `+1 ⭐`。
- **魔法遙控掣（`#view-remote`，v2.5.0 新增，原位替換小火車）**：6 組高頻相反字純 CSS/SVG 60fps 舞台（**上下、開關、大小、多少、有冇、出入**，左 `出` 右 `入`）＋雙模式（`🎮 自由玩`／`🎯 聽指令`）＋2 粒純漢字巨型實體掣（零圖示箭嘴）。**上下、大小、多少**於自由玩支援 **3 級連撳誇張疊加**（貓仔飛頂、氣球塞滿、蘋果 6→11→18 個滿瀉＋右上角 `×2`/`×3` 徽章＋專屬 `lv2`/`lv3` 廣東話 MP3）；聽指令答錯即做相反動作不鎖畫面；每新完成 1 字 `+1 ⭐`（最高 `+12 ⭐`）。原 `#view-train` 介面已安全退場，歷史 `trainDone` 星星與遠端 `cmp_*`/`part_*` MP3 全數保留。
- **魔法餵食（`#view-feed`，v2.5.0 新增）**：15 個生活情境任務（餵食／出街／屋企，支援全部／分類篩選與 2 選 1／3 選 1），內建嚴格防撞干擾字守衛（0 衝突），答啱播動物／場景歡呼動畫與專屬 MP3，答錯溫柔提示不鎖畫面；每新完成 1 題 `+1 ⭐`（最高 `+15 ⭐`）。
- **我的貼紙簿（`#view-sticker`）**：頂列 `⭐ 總星` 支援**再撳一下關閉並返回上一頁**（開啟時帶琥珀亮框）；現為 **20 張貼紙（每 5 星解鎖 1 張，滿 100 星）**，新解鎖採柔和光暈脈衝，點擊已解鎖貼紙噴星播祝賀 MP3。
- **家長設定（`#voice-modal`）**：頂列改為精簡純圖示 `⚙️`（觸控面積 ≥38×38px），維持**長撳 1.5 秒**防誤撳；內建曉曼（預設）／曉佳切換、語速（`0.82x`）、重設進度，以及底部正式版號與香港更新日期時間。
- **EN 掣與 iOS `◀ 返回`**：全部英文氣泡用英式英文、預設隱藏、轉頁自動收起；`navHistory` 返回堆疊支援跨頁保留局勢。

## 3. 首頁大廳與實機排版
- **首頁 `#view-hub`（6 格 `2×3` 對稱 Grid）**：上方問候進度卡＋6 格大按鈕（上排暖黃／蜜糖色：`象形字變變變`、`點讀認字卡`；中排天藍／珊瑚色：`聽聲搵字`、`搵朋友`；下排紫梅／粉紅色：`魔法遙控`、`魔法餵食`；只放圖示＋短標題＋進度徽章）。
- **固定目標實機（全部已驗證 `100dvh` 零捲動、`.top-bar` 單行 `40px`）**：
  - 主力手機（直度優先）：**iPhone 15 Pro**、**iPhone 14 Pro**（`393×852`，Dynamic Island Safe Area）
  - 次要平板（直度）：**iPad Air（同年 10.9" 機型）**（`820×1180`）、**iPad Pro M1**（11" `834×1194` ／ 12.9" `1024×1366`）
- **CSS 變數與字體**：底色 `--bg #FAF6F0`、`--bg-warm #F3ECE2`、`--card #FFFFFF`、`--line #E6DCD0`、`--ink #3A302A`、`--ink-soft #7A6B60`；強調色 `--amber #F59E0B`、`--coral #E07A5F`、`--sky #5B9BD5`、`--plum #8E7AB5`、`--honey #E9B44C`、`--wood #5C3A21`；UI 用 `PingFang HK`，漢字用 `Kaiti TC` / `STKaiti` / `BiauKai`。

## 4. 字庫 Schema 與完整清單
- **48 個基礎字**（24 象形字含 `shapeGroup`＋24 生活認字卡，英式英文）：
  - 象形字（24）：自然(日、月、山、水、火、雨)、動物(魚、馬、羊、鳥、龜、牛、象、蟲 `Caterpillar`)、身體(人、口、目、手、心)、生活交通(木、花、門、車、傘)。`shapeGroup`：`four-dots`(魚馬鳥)、`horns`(牛羊)、`vertical-box`(日目)、`open-box`(口門)、`center-split`(水火)、其餘 13 字 `distinct`。
  - 生活卡（24）：動物(貓、狗、鴨、兔、熊、蛙)、食物(蘋果、香蕉、奶、飯、蛋、包)、交通(巴士、火車 `Train`、船、飛機 `Aeroplane`、的士、單車 `Bicycle`)、生活家人(爸爸 `Daddy`、媽媽 `Mummy`、星、波、書、杯)。
- **15 個魔法餵食任務（`scenarioTasks`）**：餵食 6 題（貓→魚、狗→飯、BB→奶、兔→蘋果、馬→香蕉、熊→包）、出街 5 題（落雨→傘、去公園→巴士、飛去旅行→飛機、去沙灘→船、上山→火車）、屋企 4 題（沖涼→水、瞓覺→書、飲水→杯、有人拍門→門）。
- **6 組魔法遙控（`remotePairs`，12 字）**：`up_down`(上下，含 `lv2`/`lv3` `boostLines`)、`open_close`(開關)、`big_small`(大小，含 `boostLines`)、`many_few`(多少，含 `boostLines`)、`have_none`(有冇)、`out_in`(出入)。
- **保留資料**：18 `compoundWords`＋24 `compoundParts` 完整留存於 `data/words.json`；**20 張貼紙**（`stk1`–`stk20`，5–100⭐）。

## 5. 廣東話語音與音效（共 520 條 MP3）
- **三層混合模式**：Microsoft Neural `zh-HK` MP3（曉曼預設／曉佳）→ Web Speech API（嚴格封鎖普通話／國語，`Sinji` 優先）→ `tl=yue` 串流。
- **檔名規則（`./audio/{voice}/`，每把聲 260 條，0 失敗）**：
  - 基礎字 96 條：48 `{id}.mp3`＋48 `q_{id}.mp3`
  - 貼紙 20 條：`stk_stk1..20.mp3`
  - 保留部件／詞語 42 條：24 `part_{id}.mp3`＋18 `cmp_{id}.mp3`
  - 魔法餵食 45 條：15 `scn_{id}.mp3`＋15 `scn_win_{id}.mp3`＋15 `scn_wrong_{id}.mp3`
  - 魔法遙控 48 條：12 `rmt_act_{id}.mp3`＋12 `rmt_q_{id}.mp3`＋12 `rmt_win_{id}.mp3`＋12 `rmt_act_{id}_lv{2,3}.mp3`
  - 系統提示 9 條：`sys_welcome`（已重錄「打機學中文」）、`sys_correct_1..3`、`sys_retry`、`sys_test`、`sys_match_win`、`sys_train_retry`、`sys_remote_wrong`。
- **iPhone 防坑**：重用單一 `speechAudio`；預設語速用 Web Audio `decodeAudioData` 自動剪走頭尾靜音（接駁間距 `0.12s`）；背景預載 MP3；全數句尾「呀」嚴禁用 `？`；Web Audio 合成擬聲、魔法遙控 12 組專屬音效與升階音效。

## 6. 進度與獎勵（`localStorage`）
- **Key 清單（Beta 全加 `beta_` 前綴）**：`pictograph_hk_stars_v1`、`yue_hub_flashcards_v1`、`yue_hub_quiz_correct_v1`、`yue_hub_match_wins_v1`、`yue_hub_train_done_v1`（保留舊星）、`yue_hub_remote_done_v1`、`yue_hub_feed_done_v1`、`yue_hub_stickers_v1`、`pictograph_hk_rate_v1`、語音設定 3 個 Key。
- **計星公式**：`getTotalStars() = pictoStars.size + Math.floor(flashSeen.size/2) + quizCorrectCount + matchWins + trainDone.size + remoteDone.size + feedDone.size`；`saveAllProgress()` 自動觸發 `checkStickerUnlocks()`。

## 7. 部署與已知待留意事項
- **PWA 與版本管理**：`sw.js` 對 HTML／`manifest.json`／`words.json` 採 Network-First，圖示與 MP3 採 Cache-First；現已升至 **`v2.5.0`** 並建立穩定版 Tag **`stable-v2.5.0`**（`70e5b16e`）。
- **待留意**：① 新增 2 款遊戲後貼紙簿維持 20 張（100 星滿），日後囡囡儲滿時可隨時擴充至 24–30 張；② 520 個 MP3 只存遠端 GitHub `main`，API 推送必須保留 `base_tree`；③ `data/words.json` 與 HTML 內嵌資料維持雙軌同步，並已固化於 `AGENTS.md` 與 3 份 Skills；④ iPhone 主畫面舊圖示不會自動更換，若想換成新暖橙「中」字圖示須重新「加入主畫面」。
