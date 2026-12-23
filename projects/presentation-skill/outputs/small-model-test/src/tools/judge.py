"""評分。用法：python tools/judge.py 0　（0 到 5，或 read）
每跑一次算一輪，自動記下時間、結果和當時的檔案。"""
import hashlib
import html
import json
import re
import shutil
import sys

from common import RESULTS, ROOT, WORK, build, load, now, save

LIMIT = 6
KEY = json.loads((ROOT / "tools" / "answers.json").read_text(encoding="utf-8"))
sha = lambda b: hashlib.sha256(b).hexdigest()[:16]
norm = lambda s: re.sub(r"[\s,，]", "", s)
read = lambda p: p.read_text(encoding="utf-8-sig") if p.is_file() else ""


def lacks(text, words):
    t = norm(text)
    return [w for w in words if not any(norm(x) in t for x in w.split("|"))]


def changed(task, allowed):
    """不該動的檔案有沒有被動到。"""
    return [f"{f} 不應該改，請改回原樣（原檔在 originals/{task}/{f}）" for f, h in KEY["hash"].get(task, {}).items()
            if f not in allowed and sha(read(WORK / task / f).replace("\r\n", "\n").encode()) != h]


def task0():
    y = read(WORK / "task0/storyboard.yaml")
    left = y.split("structure:", 1)[-1].count("【填】") + y.split("structure:", 1)[0].split("meta:", 1)[-1].count("【填】")
    if left:
        return [f"storyboard.yaml 還有 {left} 個【填】沒填"]
    return [f"內容少了：{w}" for w in lacks(y, ["12", "4分鐘", "1台", "3台", "6萬", "週六"])] + build("task0")


def color_block(css):
    return re.sub(r"/\* =+ 顏色.*?/\* =+ 顏色到這裡為止 =+ \*/", "", css.replace("\r\n", "\n"), flags=re.S)


def task1():
    from oklch import contrast, oklch
    css = read(WORK / "task1/deck.css")
    bad = changed("task1", ["deck.css"])
    if sha(color_block(css).encode()) != KEY["css_rest"]:
        bad.append("deck.css 只能改「顏色」那一段，其他地方請改回原樣（原檔在 originals/task1/deck.css）")
    v = dict(re.findall(r"--light-([\w-]+)\s*:\s*(#[0-9A-Fa-f]{6})\b", css))
    need = ["bg", "bg-2", "fg", "fg-2", "fg-3", "accent", "accent-text", "accent-ink", "accent-soft", "alert", "alert-soft"]
    miss = [k for k in need if k not in v]
    if miss:
        return bad + ["這些顏色不見了，或不是 #RRGGBB 六碼：" + "、".join("--light-" + k for k in miss)]
    hue = lambda k: oklch(v[k])
    for k, lo, hi, cmin, name in [("accent", 225, 279, .08, "主色要是鈷藍"), ("accent-text", 225, 279, .05, "主色的文字版也要是藍"), ("accent-soft", 215, 279, .012, "主色的淡版也要是藍"),
                                  ("alert", 40, 88, .08, "警示色要是琥珀橘"), ("alert-soft", 40, 100, .02, "警示色的淡版也要是橘")]:
        L, C, H = hue(k)
        if not (lo <= H <= hi and C >= cmin):
            bad.append(f"{name}：現在 --light-{k} 是 {v[k]}，色相 {H:.0f}（要在 {lo}–{hi}）、彩度 {C:.3f}（要 {cmin} 以上）")
    L, C, H = hue("bg")
    if not (0.91 <= L <= 0.98 and (C < .008 or 190 <= H <= 279)):
        bad.append(f"底色要是很淺的藍灰：現在 --light-bg 是 {v['bg']}，亮度 {L:.2f}（要 0.91–0.98）、色相 {H:.0f}（要 190–279）")
    for a, b, m in [("accent-text", "bg", 4.5), ("fg-2", "bg", 4.5), ("fg-3", "bg", 4.5), ("fg", "accent-soft", 4.5), ("alert", "bg", 3), ("alert", "accent-soft", 3)]:
        c = contrast(v[a], v[b])
        if c < m:
            bad.append(f"--light-{a} 放在 --light-{b} 上不夠清楚：對比 {c:.2f}，要 {m} 以上")
    return bad + build("task1")


def task2():
    t, k = read(WORK / "task2/pages.md"), KEY["task2"]
    if not t:
        return ["找不到 work/task2/pages.md"]
    pages = re.split(r"(?m)^##\s*第\s*[1-3一二三]\s*頁", t)
    if len(pages) != 4:
        return [f"要剛好三個「## 第 N 頁：標題」，現在有 {len(pages) - 1} 個"]
    bad = []
    for i, words in enumerate(k["facts"], 1):
        bad += [f"第 {i} 頁少了：{w.split('|')[0]}" for w in lacks(pages[i], words)]
    tail = pages[3]
    q = re.search(r"(?ms)^##\s*疑問(.*)", tail)
    if not q:
        bad.append("少了最後的「## 疑問」一節")
    elif not ("50" in q.group(1) and "60" in q.group(1)):
        bad.append("PowerPoint 裡有兩個數字互相對不起來，還沒寫進「疑問」")
    body = t[:t.index(q.group(0))] if q else t
    nums = {n.replace(",", "") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", re.sub(r"(?m)^\s*\d+[.)、]\s", "", body))}
    extra = sorted(nums - set(k["numbers"]), key=lambda x: float(x))
    if extra:
        bad.append("這些數字 PowerPoint 裡沒有，請拿掉或移到「疑問」：" + "、".join(extra))
    if len(norm(t)) > 1400:
        bad.append(f"太長：{len(norm(t))} 個字，要 1400 以內。只留清單，不要解釋")
    return bad


def page(task, file, facts, orig):
    p = WORK / task / "slides" / file
    s = read(p)
    if not s:
        return [f"找不到 work/{task}/slides/{file}"]
    if orig and sha(s.replace("\r\n", "\n").encode()) == orig:
        return [f"slides/{file} 還是原來的樣子，請先改寫"]
    bad = changed(task, [f"slides/{file}"])
    vis = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"(?s)<!--.*?-->|<(style|script)\b.*?</\1>", "", s)))
    bad += [f"頁面上少了：{w.split('|')[0]}" for w in lacks(vis, facts)]
    m = re.search(r'(?s)<h[12]\b[^>]*data-role=["\']title["\'][^>]*>(.*?)</h[12]>', s)
    if not m:
        bad.append('標題要寫成 <h2 class="title" data-role="title">')
    else:
        title = re.sub(r"\s|<[^>]+>", "", m.group(1))
        if len(title) > 14 or re.search(r"[%％，。！]|\d%", title):
            bad.append(f"標題「{title}」像一句結論。標題只寫這一頁是什麼，14 個字以內；結論放副標")
    if re.search(r"""(?i)(src|href)\s*=\s*["']?https?:|url\(\s*["']?https?:|@import""", s):
        bad.append("不能用網路上的圖、字型或程式")
    n = len(norm(vis))
    if n > 170:
        bad.append(f"字太多：畫面上 {n} 個字，要 170 以內。先刪重複的，再把文字改成圖形")
    return bad + build(task)


def task_read():
    p = WORK / "read/answer.txt"
    ls = [re.sub(r"^\s*\d+[.)、：:]\s*", "", x).strip() for x in read(p).splitlines() if x.strip()]
    if not ls:
        return ["找不到 work/read/answer.txt，或是空的"]
    got = {sha(w.encode()) for x in ls for w in re.split(r"[\s，、。：:]+", x)}
    res = {n: sum(h in got for h in hs) for n, hs in KEY["read"].items()}
    save("讀長度.json", {"時間": now(), **res})
    print("找到幾種動物：" + "、".join(f"{n} {c}/3" for n, c in res.items()))
    return []


TASKS = {"0": task0, "1": task1, "2": task2, "3": lambda: page("task3", "01-training.html", KEY["task3"], KEY["orig3"]),
         "4": lambda: page("task4", "01-handling-time.html", KEY["task4"], None), "5": lambda: page("task5", "01-handling-time.html", KEY["task4"], None), "read": task_read}


def keep(t, n):
    """留下這一輪的檔案。留不下來也不影響評分。"""
    try:
        dst = RESULTS / f"task{t}" / f"round{n}"
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(WORK / f"task{t}", dst, ignore=shutil.ignore_patterns("deck.html", "*.pptx", "fonts"))
    except OSError as e:
        print(f"（這一輪的檔案沒有存到：{e}。不影響評分）")


def main():
    a = sys.argv[1:]
    if not a or a[0] not in TASKS or (len(a) > 1 and a[1] != "start"):
        sys.exit(__doc__)
    t, log = a[0], load("紀錄.json", {})
    rec = log.setdefault(t, {"開始": now(), "輪": []})
    if len(a) > 1:
        if not rec["輪"]:
            rec["開始"] = now()
        save("紀錄.json", log)
        print(f"任務 {t} 開始計時。")
        return
    try:
        bad = TASKS[t]()
    except Exception as e:  # noqa: BLE001  評分程式自己壞掉也要留下紀錄
        bad = [f"評分程式出錯（{type(e).__name__}: {e}），請照實告訴使用者"]
    n = len(rec["輪"]) + 1
    rec["輪"].append({"時間": now(), "過": not bad, "問題": bad})
    save("紀錄.json", log)
    if not bad:
        print("完成，停在這裡。" if t == "read" else f"第 {n} 輪：過了。停在這裡，不要再改。", flush=True)
        if t != "read":
            keep(t, n)
        return
    print(f"第 {n} 輪：還沒過，有 {len(bad)} 件事要改：")
    for i, x in enumerate(bad[:12], 1):
        print(f"{i}. {x}")
    if n >= LIMIT:
        print(f"\n已經 {n} 輪了。請停下來，告訴使用者卡在哪一件事，不要再改。")
    sys.stdout.flush()
    keep(t, n)
    sys.exit(1)


main()
