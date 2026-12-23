# v5.6 示範與回歸測試：同一台鏡頭換頁、角色小動作、字型與圖內嵌

三頁，題目「陽台種番茄」是中性的示範，圖由 `make_assets.py` 畫。改底盤、`assemble.py`、`check.mjs` 之後，跟 `v48-regression` 一起跑。

- 第 1 → 2 頁鏡頭往下，第 2 → 3 頁往右上（`data-transition="camera"`）
- 番茄苗輕輕晃（`data-idle`）
- `deck.css` 只寫 `@fonts` 與 `url(assets/…)`，字型和圖由 `assemble.py` 包進去

```bash
python3 make_assets.py
python3 ../../deck-architect/scripts/assemble.py storyboard.yaml
python3 ../../deck-architect/scripts/assemble.py storyboard.yaml --only 1,2 --out /tmp/deck-samples.html
node ../../deck-architect/scripts/check.mjs deck.html --jpg --motion --pdf
```

預期：0 錯誤；兩段鏡頭換頁起點畫面差 0.0%；一個「視覺佔比 50%」的警告（只有兩頁內容，第 3 頁的圖在底圖裡，數不到）。
