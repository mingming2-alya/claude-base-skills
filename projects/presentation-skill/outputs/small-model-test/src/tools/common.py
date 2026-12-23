import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    getattr(_s, "reconfigure", lambda **_: None)(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
SCRIPTS, WORK, RESULTS = ROOT / "skill" / "scripts", ROOT / "work", ROOT / "results"
sys.path.insert(0, str(SCRIPTS))
ENV = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}


def run(cmd, cwd, timeout=300):
    try:
        r = subprocess.run([str(c) for c in cmd], cwd=str(cwd), env=ENV, capture_output=True, timeout=timeout, stdin=subprocess.DEVNULL)
        return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")
    except FileNotFoundError:
        return 127, f"找不到程式：{cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, f"跑超過 {timeout} 秒，停掉了"


def build(folder):
    """組裝＋檢查。回傳要改的事（空的就是全過）。"""
    d = WORK / folder
    (d / "deck.html").unlink(missing_ok=True)
    shutil.rmtree(d / "check", ignore_errors=True)
    code, out = run([sys.executable, SCRIPTS / "assemble.py", "storyboard.yaml"], d)
    bad = [re.sub(r"^\[ERROR\]\s*", "", x.strip()) for x in out.splitlines() if "[ERROR]" in x]
    if code or not (d / "deck.html").is_file():
        return bad or ["組裝失敗：" + " ".join(out.split())[-400:]]
    code, out = run([shutil.which("node") or "node", SCRIPTS / "check.mjs", "deck.html", "--jpg"], d)
    rep = d / "check" / "report.md"
    if not rep.is_file():
        return ["檢查程式沒有跑完：" + " ".join(out.split())[-400:]]
    if code:
        text = rep.read_text(encoding="utf-8")
        page, groups = "", {}
        for x in text.partition("## 問題（需修正）")[2].split("\n## ", 1)[0].splitlines():
            if re.match(r"- 第 \d+ 頁", x):
                page = x[2:].split("（")[0]
            elif re.match(r"\s*- ", x):
                x = re.sub(r"^\s*- ", "", x)
                groups.setdefault((page, re.split(r"[（：(:]", x)[0]), []).append(x)
        for (pg, kind), xs in groups.items():   # 同一種錯合成一條，不然會洗版
            head = f"{pg}：" if pg else ""
            bad += [head + x for x in xs] if len(xs) <= 2 else [f"{head}{kind}，共 {len(xs)} 處，例如：" + "；".join(xs[:3])]
        return bad or ["檢查沒過，內容在 " + rep.relative_to(ROOT).as_posix()]
    return []


def load(name, default):
    p = RESULTS / name
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save(name, data):
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / name).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")
