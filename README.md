# 市場行事曆

給朋友用的網頁 App：中壢青果市場與豬肉攤公休、農曆、節氣、國定假日，可以用語音記事和查詢。
資料只存在每個人自己的手機（瀏覽器的 localStorage），不會上傳。

## 檔案
- `index.html`：整個 App（畫面、語音、查詢、備份都在這一個檔）
- `calendar-data.js`：2026/12～2027 的農曆、節氣、假日、市場與豬肉攤公休資料
- `manifest.webmanifest`、`icons/`：加到主畫面用的名稱和圖示
- `sw.js`：離線快取。**每次改檔案，把裡面的 `VERSION` 加 1**，手機才會換新版

## 怎麼更新
改好推到 `main` 分支，GitHub Pages 大約 1 分鐘後更新。朋友下次打開 App 就是新版。

## 之後要補
- 2028 年的資料（`calendar-data.js`）
- 自用版接 AI 助理（設定裡貼助理連結才會出現，朋友看不到）

## 開發工具（tools/）
- `t_mc.py`：自動測試（Playwright），在 iPhone／安卓／LINE 三種手機情境下測語音查詢、備份、加到主畫面
- `build.py`：第一次從叫貨 App 的 calendar.html 拆出來時用的腳本，之後直接改 `index.html` 就好
