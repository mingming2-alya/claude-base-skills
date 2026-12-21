"""日常工作款驗證頁的真瀏覽器檢查：字不超出格子、字不互相重疊、四邊留白、字級，並截兩頁、手機寬度、播放與換頁分鏡。
用法：python3 kpcheck.py [截圖資料夾，預設 /tmp/kp]（需要 playwright 與 /usr/bin/google-chrome）"""
import io, pathlib, sys
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).parent
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/kp"); OUT.mkdir(parents=True, exist_ok=True)
MEASURE = """()=>{const R=document.getElementById('kp-root'),r0=R.getBoundingClientRect(),k=1920/r0.width,out=[];
const w=document.createTreeWalker(R,NodeFilter.SHOW_TEXT);let n;
while(n=w.nextNode()){if(!n.textContent.trim()||n.parentElement.closest('style,script'))continue;let e=n.parentElement,o=1;for(let p=e;p&&p!==R.parentElement;p=p.parentElement)o*=+getComputedStyle(p).opacity;
if(o<.05)continue;const g=document.createRange();g.selectNodeContents(n);const b=g.getBoundingClientRect();const fs=parseFloat(getComputedStyle(e).fontSize);
let c=e.closest('.kp-c,.kp-b,.kp-b0t');c=c&&c.getBoundingClientRect();const f=v=>+((v)*k).toFixed(1);
const cy=(b.top+b.bottom)/2,h=fs*.42/k;
out.push({t:n.textContent,fs,l:f(b.left-r0.left),r:f(b.right-r0.left),T:f(cy-h-r0.top),B:f(cy+h-r0.top),c:c&&[f(c.left-r0.left),f(c.top-r0.top),f(c.right-r0.left),f(c.bottom-r0.top)]})}return out}"""
def report(tag, items):
    bad = []
    for a in items:
        if a["c"] and (a["l"] < a["c"][0] + 14 or a["r"] > a["c"][2] - 14 or a["T"] < a["c"][1] + 10 or a["B"] > a["c"][3] - 10): bad.append(("太靠格子邊", a))
    for i, a in enumerate(items):
        for b in items[i + 1:]:
            if a["t"] == b["t"] and abs(a["l"] - b["l"]) < 1: continue      # 刻度的 5：白的一份在底下，橘色蓋過去換成深色的一份
            if min(a["r"], b["r"]) - max(a["l"], b["l"]) > 1 and min(a["B"], b["B"]) - max(a["T"], b["T"]) > 1: bad.append(("重疊", a["t"], b["t"]))
    print(tag, "字最小", min(a["fs"] for a in items), "｜外圈 左%s 右%s 上%s 下%s" % (min(a["l"] for a in items), 1920 - max(a["r"] for a in items), min(a["T"] for a in items), 1080 - max(a["B"] for a in items)), "｜問題", bad or "無")
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    def page(w, h, dpr):
        pg = br.new_page(viewport={"width": w, "height": h}, device_scale_factor=dpr)
        pg.on("pageerror", lambda e: print("頁面錯誤", e))
        pg.goto("file://" + str((HERE / "index.html").resolve()), wait_until="commit"); pg.wait_for_timeout(2500)
        return pg, pg.query_selector("#t-kp .shell")
    pg, el = page(1312, 1000, 1920 / 1280)
    el.scroll_into_view_if_needed(); pg.wait_for_timeout(500)
    shot = lambda: Image.open(io.BytesIO(el.screenshot())).convert("RGB")
    home = shot()
    el.screenshot(path=str(OUT / "p1.png")); report("第一頁", pg.evaluate(MEASURE))
    pg.click("#kp-next"); pg.wait_for_timeout(7000)
    el.screenshot(path=str(OUT / "p2.png")); report("第二頁", pg.evaluate(MEASURE))
    def seq(name, sel, times):
        """用凍結時間取格：把所有動畫停在指定的時間，不受截圖快慢影響。"""
        pg.click(sel); pg.wait_for_timeout(30)
        for i, t in enumerate(times):
            pg.evaluate("""t=>document.getElementById('kp-root').getAnimations({subtree:true}).forEach(a=>{a.pause();a.currentTime=t*1000})""", t)
            el.screenshot(path=str(OUT / f"{name}-{i}.jpg"), type="jpeg", quality=80)
        pg.evaluate("()=>document.getElementById('kp-root').getAnimations({subtree:true}).forEach(a=>a.finish())"); pg.wait_for_timeout(200)
    seq("back", "#kp-next", [.15, .4, .7, 1.0, 1.25, 1.5])
    seq("turn", "#kp-next", [.15, .4, .6, .8, 1.0, 1.5, 2.1, 2.7, 3.4, 4.0, 4.8, 5.6])
    seq("back2", "#kp-next", [2])
    seq("play", "#play-kp", [.3, .9, 1.5, 2.1, 3.0, 4.2, 5.2, 6.2, 7.6, 9.2])
    # 中途折返、播到一半換頁、在第二頁按播放：最後都要回到同一個畫面
    pg.evaluate("()=>document.querySelector('#t-kp .scale').classList.remove('play')"); pg.wait_for_timeout(300)
    same = lambda a, b: max(m for _, m in ImageChops.difference(a, b).getextrema()) <= 12
    pg.click("#kp-next"); pg.wait_for_timeout(800); pg.click("#kp-next"); pg.wait_for_timeout(3000); print("換到一半折返", same(home, shot()))
    pg.click("#kp-next"); pg.wait_for_timeout(6500); second = shot()
    pg.click("#play-kp"); pg.wait_for_timeout(11000); print("在第二頁按播放，播完", same(home, shot()))
    pg.click("#play-kp"); pg.wait_for_timeout(2500); pg.click("#kp-next"); pg.wait_for_timeout(6500); print("播到一半換頁", same(second, shot()))
    ph, el2 = page(390, 844, 3)
    el2.scroll_into_view_if_needed(); ph.wait_for_timeout(300); ph.screenshot(path=str(OUT / "phone1.png"))
    ph.click("#kp-next"); ph.wait_for_timeout(7000); ph.screenshot(path=str(OUT / "phone2.png"))
    br.close()
