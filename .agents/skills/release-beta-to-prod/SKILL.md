---
name: release-beta-to-prod
description: >-
  Use this skill when promoting tested changes from /beta/ to production
  index.html, bumping sw.js CACHE_VERSION, protecting remote audio MP3s,
  tagging a stable release, and updating docs/PROJECT_STATUS.md for Google Drive sync.
---

# Beta 升呢正式版與狀態快照同步流程（`release-beta-to-prod`）

當家長確認 `/beta/` 測試通過準備發佈正式版（或需要還原舊穩定版）時，必須嚴格按以下步驟執行：

## 1. 差異比對與剝離所有 Beta 設定
將 `beta/index.html` 同步至正式版 `index.html` 時，必須逐項檢查並確認正式版**完全不含任何 Beta 測試設定**：
1. **`localStorage` Keys**：移除 `IS_BETA` 及所有 `beta_` 前綴，確保向後相容並完整保留正式版既有星星、認字、答題與貼紙紀錄。
2. **圖示、標題與版本顯示**：
   - 恢復正式版標題（`打機學中文`）、橙粉「中」`.brand-icon`、正式版 `./manifest.json` 與 `./icons/`（「中」字圖示）路徑；移除 `.beta-pill` 與測試版歡迎橫幅。
   - 更新 `APP_BUILD_INFO` 為正式版（`channel: "prod"`、正式版版號與最新香港時間 `YYYY-MM-DD HH:MM HKT`）；正式版介面**不於主畫面顯示版號**，改為收納於**家長設定視窗底部**（連同最新更新日期時間）。
3. **語音路徑**：`resolveMp3Url` 必須為 `./audio/${mp3Voice}/${clean}.mp3`（不可殘留 `../audio/`）。
4. **Service Worker 註冊**：確認正式版完整保留 `navigator.serviceWorker.register("./sw.js", { updateViaCache: "none" })`、`visibilitychange` 更新檢查與 `controllerchange` 自動重新整理邏輯。

## 2. 雙軌資料一致性核對
1. 核對 `data/words.json` 與正式版 `index.html`（及 `beta/index.html`）的 `words`（含 `shapeGroup`）、`compoundParts`、`compoundWords`、`scenarioTasks`、`remotePairs` 與 `stickers` 完全一致。
2. 執行 `node --check` 檢查 `index.html`、`beta/index.html`、`sw.js` 語法，並以無頭瀏覽器驗證正式版於家長實機尺寸——**iPhone 15 Pro／14 Pro（`393×852`）**、**iPad Air（`820×1180`）**、**iPad Pro M1（`834×1194`／`1024×1366`）**——載入既有正式進度、零捲動、零報錯、`./audio/` 路徑正確，且家長設定內正確顯示正式版號與最新更新日期時間。

## 3. Service Worker 版號遞增與穩定版 Tag
1. **強制遞增 `sw.js` 的 `CACHE_VERSION`**（無論係發佈新版抑或還原舊版，版號一律只升不降，確保 iPhone 主畫面 PWA 自動清除舊快取並刷新）。
2. 如屬重要里程碑發佈，於推送完成（含新增 MP3 commit）後為該 commit 建立 annotated Git tag（例如 `stable-vX.Y.Z`），方便日後隨時一鍵回滾。

## 4. 安全推送、遠端 `audio/` 核對與 CI 檢查
1. 如經 GitHub Git Data API 推送，**必須讀取遠端 `main` HEAD 的 `base_tree`** 建立新 tree，嚴禁覆蓋遠端 `audio/` 目錄。
2. 推送後確認遠端 `audio/hiumaan/` 與 `audio/hiugaai/` 檔案數量無減少。
3. 若本次更新改動了 `data/words.json` 或 `scripts/generate_audio.py`：
   - 等待自動觸發的 `generate-audio.yml` 執行完成（切勿重覆手動 dispatch）；
   - 讀取遠端 `audio/status.json` 確認兩把聲線 `failed: 0`；
   - 提醒家長喺 iPhone 親耳試聽新增廣東話 MP3 讀音是否自然。
4. 輪詢 GitHub Pages builds API 直至最新 commit 顯示 `status: "built"`。

## 5. 更新專案快照並輸出 Google Drive 同步版
1. 更新 `docs/PROJECT_STATUS.md`，同步最新更新日期、正式版版本號、最新 Git commit 與穩定版 Tag、最新字數／詞數／貼紙／MP3 總數、功能清單與已知待留意事項，並推送至 GitHub `main`（同樣保留 `base_tree`）。
2. 若已連接 Google Docs CLI 且專案已有對應狀態文件，直接原地更新該 Google Doc（或輸出乾淨純文字版本供家長貼上同步至 Google Drive）。
3. 最後提醒家長於 iPhone 掃走正式版 PWA 再重開一次，即會自動刷新至最新正式版。
