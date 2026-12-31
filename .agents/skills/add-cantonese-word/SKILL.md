---
name: add-cantonese-word
description: >-
  Use this skill when adding new Traditional Chinese characters, pictographs,
  compound word parts, compound words, or reward stickers to 粵語認字樂園,
  ensuring deduplication, British English, edge-tts Cantonese tone safety,
  dual-track sync, and safe GitHub Actions MP3 generation.
---

# 新增粵語字詞／部件／貼紙標準流程（`add-cantonese-word`）

進行任何字庫、詞庫、部件或貼紙擴充時，必須嚴格按以下步驟執行：

## 1. 事前掃描與防撞檢查
1. 同時檢視 `data/words.json` 及目標 HTML（測試期為 `beta/index.html`）內嵌資料陣列。
2. 確認新增項目：
   - **無重複漢字／詞語**；
   - **無重複 `id`**；
   - **唔會覆蓋任何既有 MP3 檔名**（遵守既有前綴命名慣例）。
3. 若為既有字詞（例如 `LIFE_WORDS` 已有嘅詞語）加入詞語遊戲，應對齊重用既有 `id` 與 Web Audio `sfx`，並用獨立 `cmp_{id}.mp3` 避免覆蓋原有 `{id}.mp3`。

## 2. 內容與防伏欄位檢核
1. **象形字**：必須補齊 `shapeGroup`（如 `four-dots`、`horns`、`vertical-box`、`open-box`、`center-split` 或 `distinct`），且切勿改爛既有象形字 4 層 SVG。
2. **語言規範**：
   - 全程使用**香港繁體中文**與**日常香港廣東話口語**，零簡體字、零普通話／國語。
   - 英文欄位統一採用**英式英文**（如 `Aeroplane`、`Daddy`、`Mummy`、`Rocking horse`）。
   - **防變音檢查**：所有會交畀 `edge-tts` 朗讀嘅廣東話短句，句尾若含「呀」字一律改用句號 `。` 或感嘆號 `！`，**嚴禁使用問號 `？`**。
3. **詞語題撞詞防呆**：
   - 新增詞語組詞題時，必須檢查干擾字池與碰撞表（例如固定首字後，干擾選項絕不可出現另一個能跟首字組成合理日常粵語詞語嘅字）。
   - 新增部件後，確認目標池仍有足夠數量嘅安全非碰撞干擾字，並用腳本抽樣驗證零碰撞。

## 3. 雙軌同步寫入
1. 更新 `data/words.json` 對應區塊（`words`、`compoundParts`、`compoundWords` 或 `stickers`）。
2. 同步更新測試版 `beta/index.html`（若直接修訂正式版則於發佈流程同步至 `index.html`）嘅內嵌資料；確保兩邊 `id`、文字、分類與貼紙階數完全一致。
3. 若有新增貼紙，確認貼紙進度條以最後一張貼紙星數動態計算，唔好寫死上限。

## 4. 檢查與更新語音生成腳本
1. 檢視 `scripts/generate_audio.py` 的 `build_jobs()`，確認新項目已自動納入或已依既有前綴規則補入：
   - 基礎字短句：`{id}.mp3`
   - 聽聲搵字題目：`q_{id}.mp3`
   - 單字部件：`part_{id}.mp3`
   - 詞語合體句：`cmp_{id}.mp3`
   - 情境餵食任務：`scn_{id}.mp3`、`scn_win_{id}.mp3`、`scn_wrong_{id}.mp3`
   - 魔法遙控掣：`rmt_act_{id}.mp3`、`rmt_q_{id}.mp3`、`rmt_win_{id}.mp3`
   - 貼紙祝賀：`stk_{id}.mp3`
   - 系統提示：`sys_*.mp3`
2. 在本機 dry-run `build_jobs()` 確認無重複輸出路徑、無問號結尾「呀」字；既有大於 512 bytes 嘅 MP3 會自動 skip，唔會重覆覆蓋。

## 5. CI 推送與試聽安全網
1. 經 GitHub API 推送時必須保留遠端 `base_tree`，確保遠端 `audio/` 既有 MP3 完好無缺。
2. **CI 防重覆規則**：只要推送包含 `data/words.json` 或 `scripts/generate_audio.py`，`.github/workflows/generate-audio.yml` 會**自動因 push 觸發**補錄新增 MP3，**切勿同時再手動觸發 `workflow_dispatch`**，以免兩個 job 競爭 `git push` 導致其中一個失敗。
3. 等待 workflow 完成後，檢查遠端 `audio/status.json` 確認兩把聲線 `failed: 0`。
4. 新 MP3 生成完成及經家長喺 iPhone 實機試聽確認讀音自然之前，**必須保留 Web Speech `zh-HK` / `Sinji` fallback**，不可移除。
