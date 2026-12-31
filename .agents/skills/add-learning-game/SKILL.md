---
name: add-learning-game
description: >-
  Use this skill when designing or adding a new mini-game view to 粵語認字樂園
  in /beta/index.html, enforcing iPhone portrait zero-scroll layout, navHistory
  integration, toddler-friendly UX, Cantonese audio safety, and unified star/sticker rewards.
---

# 新增互動學習小遊戲標準流程（`add-learning-game`）

新增任何遊戲視圖（`#view-<name>`）時，必須嚴格按以下步驟執行：

## 1. Beta 隔離開發與資料同步
1. 一律先喺 **`beta/index.html`** 開發同測試，切勿直接修改正式版 `index.html` 或 `sw.js`。
2. 遊戲進度使用獨立且帶 **`beta_`** 前綴嘅 `localStorage` Key（例如 `beta_yue_hub_<game>_v1`），與正式版進度完全隔離，並將重設邏輯一併加入 `#reset-progress-btn`。
3. 如新遊戲需要新增資料結構或欄位，必須同步寫入 `data/words.json` 與 `beta/index.html`。

## 2. iPhone 直度優先與 `100dvh` 零捲動排版
1. 確保新視圖在以下家長實機尺寸皆做到 **`100dvh` 單頁零垂直捲動、零水平溢出**：
   - iPhone 15 Pro ／ iPhone 14 Pro（`393×852`）
   - iPad Air（`820×1180`）
   - iPad Pro M1（11" `834×1194` ／ 12.9" `1024×1366`）
2. 維持 `.top-bar` 單行不換行；窄屏選項膠囊列如可能較寬，必須設 `justify-content: flex-start` 避免左側被截斷。
3. 沿用既有 CSS 變數色盤與 `PingFang HK`／楷體字體，並保護 Safe Area 與 `touch-action: manipulation`。

## 3. 導覽堆疊與視圖生命週期
1. 在 `VIEW_META` 註冊新視圖（`icon`、`title`、`short`、`showHome: true`），確保標題精簡喺窄屏唔會截字。
2. 完整接入 `switchView()` 與 `navHistory` 返回堆疊：
   - 支援遊戲中點擊頂列 `⭐` 睇貼紙簿後，按 `◀ 返回` 保留原本未完成嘅局勢（如該局已完成／鎖定則自動開新一局）；
   - 離開視圖時即時呼叫 `stopAllSpeech()` 並清除所有遊戲定時器（timers）。

## 4. 幼兒零壓力互動與語音防坑
1. **互動手感**：
   - 優先用「點一下／點兩下」操作，唔強制拖拉；同類項目重選視為柔和切換而唔判錯。
   - 無廣告、無倒數、無扣分、無紅色大交叉；答錯只作輕搖與鼓勵語音提示。
   - 右下角 `EN` 氣泡預設隱藏並使用英式英文，轉頁或換題自動收起。
2. **語音與防卡死**：
   - 題目載入時呼叫 `preloadMp3Clip()` 預載會用到嘅 MP3；
   - 凡涉及語音播完後自動進下一題，必須使用 `speakCantonese(..., onComplete)` 並加保底 timeout，確保離線或無聲環境絕不卡死。
   - 若重用象形字 `skel` SVG，必須保留原 `<svg>` 屬性（`fill="none"` 與筆畫樣式）。

## 5. 接駁統一獎賞系統
1. 將新遊戲計星規則併入 `getTotalStars()`。
2. 得分時統一呼叫 `saveAllProgress()` → 自動觸發 `checkStickerUnlocks()` 與 `updateHubAndHeaderBadges()`（貼紙進度條以最後一張貼紙星數動態計算）。
3. 同時評估新增遊戲後總星獲取速度，主動提醒家長係咪需要擴充貼紙階數。

## 6. 驗證與家長實測交貨清單
1. 每次推送 `/beta/` 前更新 `beta/index.html` 內嘅 `APP_BUILD_INFO`（遞增完整 Beta 版號如 `vX.Y.Z-beta.N` 及最新香港時間 `YYYY-MM-DD HH:MM HKT`），方便家長實測時即時確認已刷新到最新版。
2. 使用 `node --check` 驗證內嵌 JS 語法，並以無頭瀏覽器在 **iPhone 15 Pro／14 Pro（`393×852`）**、**iPad Air（`820×1180`）** 及 **iPad Pro M1（`834×1194`／`1024×1366`）** 檢查零捲動、零報錯、進度隔離與 `navHistory` 返回流程。
3. 推送至 `/beta/`（保留遠端 `base_tree`）並確認 GitHub Pages `status: built`。
4. 交貨回覆時附上一份簡明**家長實機手動驗收清單**（版面直度手感、各難度／模式切換、答啱／答錯反應與語音、跳去貼紙簿再按 `◀ 返回`），待家長實測通過先執行正式發佈。
