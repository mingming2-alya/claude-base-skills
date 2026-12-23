"""把要帶回來的東西包成一個檔。用法：python tools/collect.py"""
import zipfile

from common import RESULTS, ROOT, WORK, load

NAMES = {"read": "讀長度", "0": "任務 0", "1": "任務 1", "2": "任務 2", "3": "任務 3", "4": "任務 4", "5": "加測"}
log, out = load("紀錄.json", {}), ROOT / "帶回來.zip"
print("任務　　結果　　輪數　開始 → 最後")
for k, name in NAMES.items():
    r = log.get(k)
    rounds = r["輪"] if r else []
    state = "沒做" if not rounds else "做完" if k == "read" else "過了" if rounds[-1]["過"] else "沒過"
    print(f"{name}　{state}　{len(rounds)}　" + (f"{r['開始']} → {rounds[-1]['時間']}" if rounds else ""))
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    files = [p for p in RESULTS.rglob("*") if p.is_file()] + list(ROOT.glob("*.xlsx"))
    files += [p for t in WORK.glob("task*") for p in [t / "deck.html"] if p.is_file()] + [p for p in [WORK / "read/answer.txt"] if p.is_file()]
    for p in files:
        if not p.name.startswith("~$"):
            z.write(p, p.relative_to(ROOT).as_posix())
print(f"\n已包好：{out.name}（{out.stat().st_size / 1e6:.1f} MB，{len(files)} 個檔案）。裡面只有測試用的虛構內容，和你在回報表寫的字。")
