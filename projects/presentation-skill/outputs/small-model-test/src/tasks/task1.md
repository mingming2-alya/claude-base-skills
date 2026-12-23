# 任務 1：幫現成的簡報換配色

工作資料夾：`work/task1/`，是一份三頁的週報，現在是綠色。

**要換成**

- 底：很淺的藍灰
- 主色：鈷藍（代表「做到的部分」）
- 警示色：琥珀橘（只代表「落後」）

**步驟**

1. 執行 `python tools/judge.py 1 start`
2. 打開 `work/task1/deck.css`，只改「顏色」那一段的 `#` 色碼和 `rgba()`。變數的名字不要改，別的檔案都不要動。
3. 執行 `python tools/judge.py 1`，照它列的改，改到「過了」為止。
4. 告訴使用者：過了沒、跑了幾輪、成品在 `work/task1/deck.html`。

**規則**

- 不用純白 `#FFFFFF`、純黑 `#000000` 當底，不用紫色。
- `accent-text`、`fg-2`、`fg-3` 會寫成小字，放在底色上對比要 4.5 以上。
- `alert` 會壓在淺藍上，對比要 3 以上。橘色太亮會看不清楚，要調深一點。
- 名字有 `soft` 的是同一個顏色的淡版，用來填一大塊。
- 想知道一個顏色的亮度、彩度、色相：`python skill/scripts/oklch.py "#2F7D5B"`
- 想知道兩個顏色的對比：`python skill/scripts/oklch.py --contrast "#2F7D5B" "#F2F4F0"`
