"""確認這台電腦跑得動測試包。用法：python tools/setup_check.py"""
import shutil
import sys

from common import ENV, ROOT, build, now, run, save

ok, info = True, {"時間": now(), "系統": sys.platform, "Python": sys.version.split()[0]}


def line(good, what, fix=""):
    global ok
    ok &= good
    print(("[好]   " if good else "[缺]   ") + what + ("" if good else f"\n       → {fix}"))


line(sys.version_info >= (3, 10), f"Python {info['Python']}", "請裝 Python 3.10 到 3.14")
miss = []
for mod, pip in (("yaml", "pyyaml"), ("fontTools", "fonttools"), ("brotli", "brotli")):
    try:
        __import__(mod)
    except ImportError:
        miss.append(pip)
line(not miss, "Python 套件" + (f"（缺 {'、'.join(miss)}）" if miss else ""),
     "在測試包資料夾執行：python -m pip install --no-index --find-links wheels pyyaml fonttools brotli")
node = shutil.which("node")
ver = run([node, "-v"], ROOT)[1].strip() if node else ""
info["Node"] = ver
line(ver.startswith("v") and int(ver[1:].split(".")[0]) >= 22, f"Node.js {ver or '沒有裝'}", "請裝 Node.js 22 以上")
line(all((ROOT / "fonts" / f).is_file() for f in ("NotoSansTC.woff2", "NotoSerifTC-Bold.woff2", "Inter.woff2")), "字型檔", "fonts 資料夾不完整，請重新解壓縮")
if ok:
    print("\n正在試做一份現成的三頁簡報，大約半分鐘到一分鐘……")
    bad = build("demo")
    line(not bad, "組裝和檢查", "；".join(bad)[:800] + "\n       → 說找不到瀏覽器時：電腦要有 Chrome 或 Edge")
info["結果"] = "通過" if ok else "沒過"
save("環境.json", info)
print("\n環境好了，可以開始任務 0。成品在 work/demo/deck.html。" if ok else "\n先把標 [缺] 的補好，再跑一次。")
sys.exit(0 if ok else 1)
