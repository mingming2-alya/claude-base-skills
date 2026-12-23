"""產生「內網小模型能力測試包」。
用法：python3 build.py --fonts <make_fonts.py 的輸出> --wheels <Windows 離線套件> --out <資料夾>
輸出 <out>/deck-test/ 和 <out>/deck-test.zip"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC, SKILL = HERE / "src", HERE.parent / "deck-architect"
ap = argparse.ArgumentParser(); [ap.add_argument(f"--{x}", required=True, type=Path) for x in ("fonts", "wheels", "out")]
a = ap.parse_args()
P = a.out / "deck-test"
shutil.rmtree(P, ignore_errors=True); P.mkdir(parents=True)
rd = lambda p: p.read_text(encoding="utf-8")
sha = lambda b: hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()[:16]


def wr(p, s):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s, encoding="utf-8", newline="\n")


shutil.copytree(SKILL, P / "skill", ignore=shutil.ignore_patterns("__pycache__"))
shutil.copytree(a.fonts, P / "fonts"); shutil.copytree(a.wheels, P / "wheels")
shutil.copytree(SRC / "tasks", P / "tasks"); shutil.copytree(SRC / "tools", P / "tools", ignore=shutil.ignore_patterns("__pycache__"))
subprocess.run([sys.executable, HERE / "make_guide.py", P], check=True)

# ---- work folders
W, fonts = P / "work", rd(SRC / "fonts.css")
colors, layout = rd(SRC / "work/demo/colors.css"), rd(SRC / "work/demo/layout.css")
green = fonts + colors + layout
for t in ("demo", "task1"):
    shutil.copytree(SRC / "work/demo/slides", W / t / "slides")
    wr(W / t / "storyboard.yaml", rd(SRC / "work/demo/storyboard.yaml")); wr(W / t / "deck.css", green)
for f in ("content.md", "storyboard.yaml"):
    wr(W / "task0" / f, rd(SRC / "work/task0" / f))
wr(W / "task0/deck.css", green.replace("p.sub {", "p.sub, p.lead {"))
(W / "task2").mkdir(); subprocess.run([sys.executable, HERE / "make_pptx.py", W / "task2/weekly.pptx"], check=True)
wr(W / "task3/storyboard.yaml", rd(SRC / "work/task3/storyboard.yaml")); wr(W / "task3/deck.css", green)
wr(W / "task3/slides/01-training.html", rd(SRC / "work/task3/slides/01-training.html"))
for t in ("task4", "task5"):
    wr(W / t / "storyboard.yaml", rd(SRC / "work/task4/storyboard.yaml")); wr(W / t / "deck.css", fonts + rd(SRC / "work/task4/colors.css"))
    (W / t / "slides").mkdir(); wr(W / t / "slides/放這裡.txt", "把這一頁的 .html 寫在這個資料夾。\n")
for t in ("task0", "task1", "task3", "task4", "task5"):
    shutil.copytree(W / t, P / "originals" / t)

# ---- reading test: the skill's own rules, with three unrelated sentences hidden in each file
rules = [SKILL / "SKILL.md", *sorted((SKILL / "styles").glob("*.md")), *sorted((SKILL / "references").glob("*.md"))]
full = "\n\n".join(rd(p) for p in rules)
plant = {"a": (8000, [("阿明", "刺蝟"), ("小芳", "鸚鵡"), ("老張", "山羊")]), "b": (35000, [("阿德", "烏龜"), ("佳玲", "倉鼠"), ("志偉", "孔雀")]),
         "c": (len(full), [("淑芬", "駱駝"), ("建宏", "壁虎"), ("雅婷", "水獺")])}
key = {}
for n, (size, who) in plant.items():
    L = full[-size:].split("\n") if n == "a" else full[:size].split("\n")
    assert not any(w in full for _, w in who)
    total = sum(map(len, L))
    for frac, (p, w) in zip((.93, .52, .12), reversed(who)):
        acc = 0
        for i, line in enumerate(L):
            acc += len(line)
            if acc >= total * frac and not line.startswith(("|", " ", "`")) and (i + 1 >= len(L) or not L[i + 1].startswith("|")):
                break
        L.insert(i + 1, f"順帶一提，{p}在家裡養了一隻{w}。")
    wr(W / "read" / f"{n}.md", "\n".join(L)); key[n] = [sha(w) for _, w in who]
    print(n, len("\n".join(L)), "字元")

# ---- answers for judge.py
rest = re.sub(r"/\* =+ 顏色.*?/\* =+ 顏色到這裡為止 =+ \*/", "", green, flags=re.S)
h = lambda t, *fs: {f: sha(rd(W / t / f)) for f in fs}
raw = subprocess.run([sys.executable, P / "tools/read_pptx.py", W / "task2/weekly.pptx"], capture_output=True, text=True, check=True).stdout
nums = sorted({x.replace(",", "") for x in re.findall(r"\d[\d,]*", raw)}, key=int)
wr(P / "tools/answers.json", json.dumps({
    "read": key, "css_rest": sha(rest),
    "hash": {"task1": h("task1", "storyboard.yaml", "deck.css", *(f"slides/{p.name}" for p in (W / "task1/slides").glob("*.html"))),
             "task3": h("task3", "storyboard.yaml", "deck.css"), "task4": h("task4", "storyboard.yaml", "deck.css"), "task5": h("task5", "storyboard.yaml", "deck.css")},
    "orig3": sha(rd(W / "task3/slides/01-training.html")),
    "task2": {"numbers": nums, "facts": [
        ["客服機器人", "退貨流程簡化", "知識庫整理", "電話轉接改版", "62%", "70%", "88%", "80%", "45%", "55%", "50%", "180", "標註人力"],
        ["310", "265", "240", "225", "200", "295", "250", "235", "215", "185", "1240", "1180", "60"],
        ["9/12", "9/26", "1位|1人|一位|一人", "2週|兩週"]]},
    "task3": ["業務", "客服", "倉管", "財務", "資訊", "24", "21", "40", "26", "18", "8", "7", "10", "80%", "晚班課"],
    "task4": ["52", "38", "24", "15", "2023", "2024", "2025", "2026", "28", "知識庫", "分類", "填單", "客服系統"]}, ensure_ascii=False, indent=1))

z = a.out / "deck-test.zip"; z.unlink(missing_ok=True)
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as f:
    for p in sorted(P.rglob("*")):
        if p.is_file():
            f.write(p, p.relative_to(a.out).as_posix())
print(f"{z}  {z.stat().st_size / 1e6:.1f} MB")
