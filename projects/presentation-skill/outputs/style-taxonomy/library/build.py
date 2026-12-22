#!/usr/bin/env python3
"""產生技能裡的風格圖鑑 outputs/deck-architect/assets/style-library.html。

圖鑑是單一檔案：每款風格放兩張定案頁（會動、可換頁），用 iframe 各自隔開，捲到才載入。
頁面片段直接讀 ../trials/*.html；字型在這裡縮到只剩頁面用到的字，畫面不變、檔案小很多。
il.html 是舊圖鑑的插畫場景（黏土），其餘畫風還沒有新的招牌頁，先留著。
執行：python3 build.py（需要 fonttools、brotli）
"""
import base64, html, io, json, pathlib, re
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).resolve().parent
TRIALS = HERE.parent / "trials"
OUT = HERE.parents[1] / "deck-architect/assets/style-library.html"
ASCII = {chr(c) for c in range(32, 127)}

# id, 風格名, 一句話, 適合, 場合, 狀態, [(片段, 頁名, 底色, 有沒有下一頁)]
CARDS = [
    ("workday", "日常工作款", "便當格本身就是圖：格子的大小與填色就是數字。", "週報、部門 KPI、例會決策、多專案總覽、一頁要放很多塊的內容", "briefing pitch", "",
     [("wk", "專案進度總覽", "淺色", 1), ("kp", "部門 KPI 月報", "深色", 1)]),
    ("counsel", "顧問報告", "一頁一個論證，整頁就是那張圖。", "策略提案、資源申請、年度成果與規劃、技術評審", "briefing pitch", "",
     [("cs", "年度成果與規劃", "淺色", 1), ("cv", "研發工時組成", "深色", 1)]),
    ("apple", "Apple 發表", "暗場一個發光的主角，正在做它的事。", "產品與技術發表、成果揭曉、大會開場、動員演講", "pitch keynote", "",
     [("ap", "工具上線發表", "深色", 1), ("av", "成果揭曉", "深色", 1)]),
    ("illustration", "插畫場景：手繪", "有人拿著筆，在黑板或白板上邊畫邊講。", "新人引導、分工說明、流程、教學", "pitch keynote", "",
     [("hb", "黑板：新人上手地圖", "深色", 1), ("wb", "白板：人和 Agent 分工", "淺色", 1)]),
    ("illustration", "插畫場景：8bit 像素", "內容變成一個遊戲畫面。", "活動、推廣、員工訓練、報到關卡", "pitch keynote", "",
     [("p8", "APP 上架介紹", "深色", 1), ("gb", "報到五關", "淺色", 1)]),
    ("illustration", "插畫場景：其他畫風", "黏土、水彩、剪紙等十三種，這裡以黏土為例。", "故事、團隊回顧、內部宣導、慶典", "pitch keynote", "示範是舊版",
     [("il", "黏土：清晨到打烊", "淺色", 0)]),
    ("ascii", "ASCII 字元畫", "每個字是一顆墨點，也是一顆粒子。", "實體產品說明、技術流程、系統怎麼運作", "pitch keynote", "規劃中：每份要另外寫程式",
     [("as", "筆電第二代改了什麼", "深色", 1), ("ak", "一次部署的六站", "淺色", 1)]),
]


def shrink_fonts(t):
    """把內嵌字型縮到頁面用得到的字。"""
    bare = re.sub(r"base64,[A-Za-z0-9+/=]+", "", t)
    chars = set(html.unescape(bare)) | ASCII
    chars |= {chr(int(x, 16)) for x in re.findall(r"\\u([0-9a-fA-F]{4})", bare)}

    def one(m):
        raw = base64.b64decode(m[1])
        f = TTFont(io.BytesIO(raw))
        o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["*"]; o.notdef_outline = True
        s = subset.Subsetter(o); s.populate(unicodes=[ord(c) for c in chars]); s.subset(f)
        f.flavor = "woff2"
        b = io.BytesIO(); f.save(b); b = b.getvalue()
        return "data:font/woff2;base64," + base64.b64encode(b if len(b) < len(raw) else raw).decode()
    return re.sub(r"data:font/woff2;base64,([A-Za-z0-9+/=]+)", one, t)


DOC = """<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><style>*{box-sizing:border-box}html,body{margin:0;overflow:hidden;background:#000;font-family:"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;font-size:16px;line-height:1.65}.scale{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:hidden}#nx{position:absolute;left:-99px}@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}</style></head><body><div class="scale">BODY</div>NEXT<script>addEventListener('message',function(e){if(e.data==='play'){var s=document.querySelector('.scale');s.classList.remove('play');void s.offsetWidth;s.classList.add('play');document.dispatchEvent(new Event('demo-play'))}if(e.data==='next'){var b=document.querySelector('[id$="-next"]');b&&b.click()}});</script></body></html>"""


def demo(k, nxt):
    p = HERE / "il.html" if k == "il" else TRIALS / f"{k}.html"
    b = shrink_fonts(p.read_text(encoding="utf-8"))
    # 按鈕要放在片段前面，片段的程式才找得到它
    btn = f'<button type="button" id="{k}-next" tabindex="-1" aria-hidden="true" style="position:absolute;left:-999px"></button>' if nxt else ""
    return DOC.replace("NEXT", "").replace('<div class="scale">BODY', btn + '<div class="scale">' + b.replace("\\", "\\"), 1)


def main():
    demos, cards = {}, []
    for i, (sid, name, one, fit, stage, note, pages) in enumerate(CARDS):
        for k, _, _, n in pages:
            demos[k] = demo(k, n)
        tabs = "".join(f'<button type="button" data-k="{k}" data-n="{n}" aria-pressed="{str(j == 0).lower()}">{t}<small>{m}</small></button>' for j, (k, t, m, n) in enumerate(pages))
        cards.append(f'''<article data-fit="{stage}"><h2>{name}</h2><p class="one">{one}</p>
<div class="stage"><iframe title="{name}示範" sandbox="allow-scripts" scrolling="no"></iframe></div>
<div class="tabs">{tabs}</div>
<div class="ctl"><button type="button" data-a="play">播放</button><button type="button" data-a="next">換到下一頁</button><button type="button" data-a="full">放大</button></div>
<p class="fit"><b>適合</b>{fit}</p><p class="id"><code>{sid}</code>{f"<span>{note}</span>" if note else ""}<span class="rec">這個場合常用</span></p></article>''')
    data = json.dumps(demos, ensure_ascii=False).replace("<", "\\u003c")
    page = (HERE / "shell.html").read_text(encoding="utf-8").replace("<!--CARDS-->", "\n".join(cards)).replace("/*DEMOS*/{}", data)
    OUT.write_text(page, encoding="utf-8")
    print({k: len(v) // 1024 for k, v in demos.items()}, "KB；全頁", OUT.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
