# 內網小模型能力測試包

看一個模型自己做簡報做得到哪一級，再決定要幫它多少。**不提供版型**：任務 3、4 只給內容和規則，版面由模型自己想。內容全部虛構。

```bash
bash fetch_deps.sh /tmp/deps          # 抓字型和 Windows 離線套件（不放進 repo）
python3 build.py --fonts /tmp/deps/fonts --wheels /tmp/deps/wheels --out /tmp/out   # 產生 deck-test.zip，約 14 MB
bash selftest.sh /tmp/out/deck-test   # 斷網跑一遍：沒做的會被擋、放上參考答案會過。會改動那個資料夾，跑完重新產生
```

- `src/tasks/`：給模型看的指令，一個任務一份。`src/tools/`：環境檢查、評分、讀 PowerPoint、打包結果。
- `src/work/`：示範內容。`ref/`：參考答案，**不要放進測試包**。
- 需要 `openpyxl`、`python-pptx`、`fonttools`、`brotli`；`fetch_deps.sh` 要能連 GitHub 和 PyPI。
