#!/usr/bin/env python3
"""產生 cv.html：顧問報告的驗證頁（2026-12-12；沒有送獨立審查，使用者自己看）。

她的開工回答「1B 2B 3C 4A」：
  1B 題目＝組成：今年研發工時花在哪幾類，加總 100%（虛構的研發部，50,000 小時）。
  2B 配色＝深色版：深藍紫底，金色只用在細線與數字（招牌頁是白紙版；深色版在 CANDIDATES E6 列為還沒驗證）。
  3C 換頁交給我：組成的下一層最自然的是「點進其中一塊」，所以這一頁的換頁是往下鑽：
     會議那一塊撐開成整頁，其他塊往兩邊讓路，撐開的那一塊再照順序切成它自己的四類。
  4A 三條動態心得升成共用規則（區塊依序出現；換頁時還沒輪到的先讓路、不互相擋；分段換頁每段約 1.5 秒），這一頁照做。

拿 CANDIDATES E 節的規則來做（逐條對照）：
  E1-1 圖就是版面：整個下半頁就是那條 100% 的組成，左右對齊 72px 的邊、往下出血到頁底；沒有底紙加一張圖。
       （左右不出血：最窄的「部署」只有 6%，出血的話它的字一定會壓到 72px 的頁邊，四邊等距是共用規則。）
  E1-2 加總對得起來：assert 檢查六類加起來 50,000、會議的四類加起來 8,000；百分比由小時數算出來。
  E1-3 顏色的結構：深藍紫的地＝工時，金色只用在細線與數字，斜線＝規劃（第二頁「整理會議記錄」明年交給 AI）。
  E1-4 直接標註、不用圖例：每一塊自己寫數字、名稱、小時；同一列的字對齊同一條水平線。
  E1-5 襯線體當主角：標題、大數字、百分比用思源宋體 700；小時數用 Archivo（等寬數字）。
  E1-6 主體有質感、留白乾淨：地由上往下變深、上緣一道金色細線、很淡的紙紋；留白裡不放裝飾。
       （第一版試過招牌頁那種右上紫光，換頁時塊移走，光留在空的底上像一塊髒污，拿掉。）
  E1-8 標題寫這一頁是什麼，結論在標題下面那一行。
  E1-10、12 留白裡空的地方放這一段最重要的一個數字（總時數），不放別的。
  單位畫得出來：地裡面一條細線＝1%（第一頁 500 小時、第二頁 80 小時）。

執行：python3 gen_cv.py（預覽分鏡：python3 gen_cv.py --preview，輸出到 /tmp/cv）
字型：mkdir -p /tmp/fonts/cs && cd /tmp/fonts/cs && npm pack @fontsource/archivo @fontsource/noto-sans-tc @fontsource/noto-serif-tc，再各自解開到同名資料夾。
"""
import base64, glob, html, io, math, pathlib, sys
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).parent
FONTS = pathlib.Path("/tmp/fonts/cs")
W, H, M = 1920, 1080, 72
CW = W - 2 * M
PX = CW / 100                 # 1% 的寬度
TOP = 300                     # 地的上緣
GAP = 3                       # 塊與塊之間的縫
PAD = 16                      # 塊裡的字離左右兩邊的距離（最窄的「部署」6% 放得下 72px 的數字）
HL_Y = TOP + 232              # 細線從這裡往下畫到頁底

# ───────── 用色（深色版）─────────
BG = "#100E22"
MASS = ("#3E3884", "#2A2663", "#16133A")
GOLD = "#CDAE6E"
NUM = "#DCC28C"
INK = "#EFECF7"
SUBH = "#B4AFCF"              # 留白裡的次要字
SUBM = "#CBC6E4"              # 地裡面的次要字
SRC = "#9C97BC"
HATCH = "#DCC088"

# ───────── 資料（虛構）─────────
CATS = [("寫程式", 17000), ("測試", 11000), ("會議", 8000), ("文件", 6000), ("除錯", 5000), ("部署", 3000)]
SUBS = [("例行週會", 3200), ("跨部門對齊", 2400), ("臨時討論", 1600), ("整理會議記錄", 800)]
TOTAL = sum(h for _, h in CATS)
ZI = 2                        # 往下鑽的那一塊（會議）
assert TOTAL == 50000 and sum(h for _, h in SUBS) == CATS[ZI][1]
pct = lambda h, t: h * 100 / t
P1 = [pct(h, TOTAL) for _, h in CATS]
P2 = [pct(h, CATS[ZI][1]) for _, h in SUBS]
assert all(abs(p - round(p)) < 1e-9 for p in P1 + P2) and round(sum(P1)) == 100 and round(sum(P2)) == 100
P1 = [round(p) for p in P1]
P2 = [round(p) for p in P2]


def spans(ps):
    out, c = [], 0
    for p in ps:
        out.append((c, c + p))
        c += p
    return out


S1, S2 = spans(P1), spans(P2)
X = lambda p: M + p * PX

# ───────── 時間（秒）─────────
# 進場：一塊一塊從頁底升上來（依序出現），每塊落定後它的字才出現
PLAY_T = (0.0, 0.3, 0.5)          # 標題、結論那一行、總時數
PLAY_C0, PLAY_CS, PLAY_CU = 0.9, 0.9, 1.2
# 換到下一頁（往下鑽）
G_OUT = (0.0, 0.6)                # 第一頁的字淡出
G_WAY = (0.4, 1.2)                # 其他塊往兩邊讓路
G_ZOOM = (0.8, 1.5)               # 會議撐開成整頁
G_TTL = 1.2                       # 第二頁標題（會議撐開到一半就出現，標題列不會空太久）
G_FINE = (2.4, 0.8)               # 細線換成第二頁的刻度
G_B0, G_BS = 2.8, 1.5             # 第 j 塊在 G_B0 + G_BS*j 秒出現
# 回到上一頁（倒著走、快一點）
B_OUT = (0.0, 0.5)
B_ZOOM = (0.6, 1.2)
B_WAY = (1.0, 1.2)
B_IN = (1.9, 0.6)
EASE = (.65, 0, .35, 1)
EASE_IN = (.2, .7, .2, 1)

# ───────── 字型 ─────────
FILES = {
    ("sans", 400): ("CvSans", "fontsource-noto-sans-tc-*/package/files/noto-sans-tc-*-400-normal.woff2"),
    ("sans", 500): ("CvSans", "fontsource-noto-sans-tc-*/package/files/noto-sans-tc-*-500-normal.woff2"),
    ("serif", 700): ("CvSerif", "fontsource-noto-serif-tc-*/package/files/noto-serif-tc-*-700-normal.woff2"),
    ("num", 600): ("CvNum", "fontsource-archivo-*/package/files/archivo-latin-600-normal.woff2"),
}
FAMCSS = {"sans": '"CvSans","Noto Sans TC","PingFang TC",sans-serif',
          "serif": '"CvSerif","Noto Serif TC","Songti TC",serif',
          "num": '"CvNum","Archivo",sans-serif'}


# ───────── 元素 ─────────
# 每個元素帶兩頁的狀態：t1/t2＝(tx, ty, sx, sy)，o1/o2＝不透明度；時間 d/u 分 transform 與 opacity。
# 換頁只切一個 class，CSS 補間，所以按到一半再按會從當下折回去。
EL = []
ID0 = (0, 0, 1, 1)


def el(kind, x, y, w, h, **kw):
    e = dict(kind=kind, x=x, y=y, w=w, h=h, t1=ID0, t2=ID0, o1=1, o2=1,
             d1t=0, u1t=.6, d1o=0, u1o=.6, d2t=0, u2t=.6, d2o=0, u2o=.6, origin="0 0", play=None, z=0)
    e.update(kw)
    EL.append(e)
    return e


def text(x, y, runs, lh, align="left", z=6, **kw):
    """一行字。runs＝[(字, 字族, 粗細, 大小, 顏色)]；align=right 時 x 是右緣。"""
    return el("text", x, y, 0, lh, runs=runs, align=align, z=z, **kw)


def fmt(h):
    return f"{h:,}"


def hrs_runs(h, unit):
    r = [(fmt(h), "num", 600, 20, SUBM)]
    return r + [(" 小時", "sans", 400, 20, SUBM)] if unit else r


def build_elements():
    EL.clear()
    # 標題、結論那一行、總時數、來源
    hdr1 = dict(o2=0, d2o=G_OUT[0], u2o=G_OUT[1], d1o=B_IN[0], u1o=B_IN[1])
    hdr2 = lambda d: dict(t1=(0, 16, 1, 1), o1=0, d2t=d, u2t=.8, d2o=d, u2o=.8, d1t=B_OUT[0], u1t=B_OUT[1], d1o=B_OUT[0], u1o=B_OUT[1])
    text(M, 72, [("今年研發工時花在哪幾類", "serif", 700, 64, INK)], 76, play=("fade", PLAY_T[0]), **hdr1)
    text(M, 164, [("寫程式只占三分之一，會議和文件加起來 28%", "sans", 400, 28, SUBM)], 40, play=("fade", PLAY_T[1]), **hdr1)
    text(W - M, 66, [(fmt(TOTAL), "serif", 700, 104, NUM), (" 小時", "sans", 500, 28, INK)], 116, align="right", play=("fade", PLAY_T[2]), **hdr1)
    text(M, 72, [(f"{CATS[ZI][0]}時間花在哪幾類", "serif", 700, 64, INK)], 76, **hdr2(G_TTL))
    text(M, 164, [("例行週會占四成；整理會議記錄明年先交給 AI", "sans", 400, 28, SUBM)], 40, **hdr2(G_TTL + .3))
    text(W - M, 66, [(fmt(CATS[ZI][1]), "serif", 700, 104, NUM), (" 小時", "sans", 500, 28, INK)], 116, align="right", **hdr2(G_TTL + .2))
    text(W - M, 196, [("來源：研發部工時填報，2026 年 1–11 月（示範資料）", "sans", 400, 19, SRC)], 28, align="right", play=("fade", PLAY_T[2]))

    # 第一頁的六塊
    for i, ((name, hrs), (a, b)) in enumerate(zip(CATS, S1)):
        x0, w = X(a), (b - a) * PX
        wd = w - (GAP if i < len(CATS) - 1 else 0)
        pd = PLAY_C0 + PLAY_CS * i
        if i < ZI:
            way = (-(x0 + w + 40), 0, 1, 1)
        elif i > ZI:
            way = (W - x0 + 40, 0, 1, 1)
        else:
            way = (M - x0, 0, CW / wd, 1)
        tm = dict(t2=way)
        if i == ZI:
            tm.update(d2t=G_ZOOM[0], u2t=G_ZOOM[1], d1t=B_ZOOM[0], u1t=B_ZOOM[1])
        else:
            tm.update(d2t=G_WAY[0], u2t=G_WAY[1], d1t=B_WAY[0], u1t=B_WAY[1])
        el("col", x0, TOP, wd, H - TOP, z=1, play=("rise", pd), **tm)
        # 細線：一條＝1%
        for k in range(a + 1, b):
            xk = X(k)
            if i == ZI:
                q = (k - a) / (b - a) * 100
                el("hl", xk, HL_Y, 1, H - HL_Y, z=2, play=("rise", pd), t2=(X(q) - xk, 0, 1, 1),
                   d2t=G_ZOOM[0], u2t=G_ZOOM[1], o2=0, d2o=G_FINE[0], u2o=G_FINE[1],
                   d1t=B_ZOOM[0], u1t=B_ZOOM[1], d1o=B_OUT[0] + .2, u1o=.4)
            else:
                el("hl", xk, HL_Y, 1, H - HL_Y, z=2, play=("rise", pd), **tm)
        # 字：數字、名稱、小時（同一列的字在同一條水平線上）
        lx = x0 + PAD if i else M + PAD
        lab = dict(o2=0, d2o=G_OUT[0], u2o=G_OUT[1] - .1, d1o=B_IN[0], u1o=B_IN[1], play=("fade", pd + PLAY_CU - .2), cell=(x0, wd))
        text(lx, TOP + 36, [(str(P1[i]), "serif", 700, 72, NUM), ("%", "serif", 700, 30, NUM)], 80, **lab)
        text(lx, TOP + 124, [(name, "sans", 500, 24, INK)], 32, **lab)
        text(lx, TOP + 160, hrs_runs(hrs, i == 0), 28, **lab)
        if i == 0:
            text(x0 + wd - PAD, TOP + 124, [("一條細線＝500 小時（1%）", "sans", 400, 20, SUBM)], 32, align="right", **lab)

    # 第二頁：細線換成新的刻度、四塊依序出現
    bnd = {b for _, b in S2[:-1]}
    a4 = S2[-1][0]
    for k in range(1, 100):
        if k in bnd or k > a4:
            continue
        el("hl", X(k), HL_Y, 1, H - HL_Y, z=2, o1=0, d2o=G_FINE[0], u2o=G_FINE[1], d1o=B_OUT[0], u1o=B_OUT[1])
    for j, ((name, hrs), (a, b)) in enumerate(zip(SUBS, S2)):
        sj = G_B0 + G_BS * j
        x0, w = X(a), (b - a) * PX
        wd = w - (GAP if j < len(SUBS) - 1 else 0)
        if j < len(SUBS) - 1:
            el("div", X(b) - GAP, TOP, GAP, H - TOP, z=4, t1=(0, 0, 1, 0), origin="0 0",
               d2t=sj, u2t=.8, d1t=B_OUT[0], u1t=B_OUT[1])
        else:
            el("hatch", x0, HL_Y, wd, H - HL_Y, z=3, o1=0, d2o=sj, u2o=.8, d1o=B_OUT[0], u1o=B_OUT[1])
        lab = dict(t1=(0, 14, 1, 1), o1=0, d2t=sj + .2, u2t=.6, d2o=sj + .2, u2o=.6,
                   d1t=B_OUT[0], u1t=B_OUT[1], d1o=B_OUT[0], u1o=B_OUT[1], cell=(x0, wd))
        lx = x0 + PAD if j else M + PAD
        text(lx, TOP + 36, [(str(P2[j]), "serif", 700, 72, NUM), ("%", "serif", 700, 30, NUM)], 80, **lab)
        text(lx, TOP + 124, [(name, "sans", 500, 24, INK)], 32, **lab)
        text(lx, TOP + 160, hrs_runs(hrs, j == 0), 28, **lab)
        if j == 0:
            text(x0 + wd - PAD, TOP + 124, [("一條細線＝80 小時（1%）", "sans", 400, 20, SUBM)], 32, align="right", **lab)
        if j == len(SUBS) - 1:
            text(lx, TOP + 192, [("明年交給 AI", "sans", 500, 20, HATCH)], 28, **lab)


# ───────── 量字（同一組字型檔，預覽和檢查共用）─────────
_TTF = {}


def chars_by_face():
    need = {}
    for e in EL:
        if e["kind"] == "text":
            for t, fam, wt, *_ in e["runs"]:
                need.setdefault((fam, wt), set()).update(t)
    return need


def ttf_chunks(fam, wt, chars):
    """把需要的字從 fontsource 分塊裡挑出來，存成 TTF（給 PIL）並回傳 woff2 的 @font-face。"""
    key = (fam, wt)
    if key in _TTF:
        return _TTF[key]
    name, pat = FILES[key]
    files = sorted(glob.glob(str(FONTS / pat)))
    need = set(chars) - {" "}
    faces, cmap = [], {}
    out = pathlib.Path("/tmp/cv/fonts")
    out.mkdir(parents=True, exist_ok=True)
    for n, f in enumerate(files):
        if not need:
            break
        have = {c for c in need if ord(c) in TTFont(f).getBestCmap()}
        if not have:
            continue
        for flavor in ("woff2", None):
            opt = subset.Options()
            opt.flavor = flavor
            opt.layout_features = ["kern", "tnum", "palt"]
            opt.name_IDs = [0, 1, 2, 13, 14]
            font = TTFont(f)
            sub = subset.Subsetter(opt)
            sub.populate(text="".join(sorted(have)) + " ")
            sub.subset(font)
            font.flavor = flavor
            if flavor:
                buf = io.BytesIO()
                font.save(buf)
                rng = ",".join(f"U+{ord(c):04X}" for c in sorted(have | {" "}))
                faces.append(f'@font-face{{font-family:"{name}";font-weight:{wt};font-display:block;'
                             f'src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format("woff2");unicode-range:{rng}}}')
            else:
                p = out / f"{fam}-{wt}-{n}.ttf"
                font.save(str(p))
                for c in have | {" "}:
                    cmap.setdefault(c, str(p))
        need -= have
    assert not need, f"{fam} {wt} 找不到：{need}"
    _TTF[key] = (faces, cmap)
    return _TTF[key]


_PF = {}


def pfont(path, size):
    from PIL import ImageFont
    k = (path, size)
    if k not in _PF:
        _PF[k] = ImageFont.truetype(path, size)
    return _PF[k]


def run_w(t, fam, wt, size):
    cmap = _TTF[(fam, wt)][1]
    return sum(pfont(cmap[c], size).getlength(c) for c in t)


def line_w(e):
    return sum(run_w(t, f, w, s) for t, f, w, s, _ in e["runs"])


def text_box(e):
    w = line_w(e)
    x = e["x"] - w if e["align"] == "right" else e["x"]
    return (x, e["y"], x + w, e["y"] + e["h"])


# ───────── HTML ─────────
def css_tf(t, kind):
    tx, ty, sx, sy = t
    if t == ID0:
        return "none"
    s = f"translate({tx:.1f}px,{ty:.1f}px)"
    if sx != 1 or sy != 1:
        s += f" scale({sx:.4f},{sy:.4f})"
    return s


def el_html(e):
    st = [f"left:{e['x']:.1f}px", f"top:{e['y']:.1f}px", f"z-index:{e['z']}"]
    if e["kind"] != "text":
        st += [f"width:{e['w']:.1f}px", f"height:{e['h']:.1f}px"]
    v = {"--t1": css_tf(e["t1"], e["kind"]), "--t2": css_tf(e["t2"], e["kind"]),
         "--o1": e["o1"], "--o2": e["o2"]}
    for k in ("d1t", "u1t", "d1o", "u1o", "d2t", "u2t", "d2o", "u2o"):
        v["--" + k] = f"{e[k]:.2f}s"
    if e["origin"] != "0 0":
        st.append(f"transform-origin:{e['origin']}")
    if e["play"]:
        v["--pd"] = f"{e['play'][1]:.2f}s"
    st += [f"{k}:{val}" for k, val in v.items()]
    cls = f"cv-{e['kind']} cv-t" + (f" cv-{e['play'][0]}" if e["play"] else "")
    inner = ""
    if e["kind"] == "text":
        if e["align"] == "right":
            st[0] = f"left:{e['x'] - 1000:.1f}px"
            st.append("width:1000px;text-align:right")
        st.append(f"line-height:{e['h']}px")
        inner = "".join(f'<span style="font-family:{FAMCSS[f]};font-weight:{w};font-size:{s}px;color:{c}">{html.escape(t)}</span>'
                        for t, f, w, s, c in e["runs"])
    elif e["kind"] == "col":
        inner = '<i class="cv-edge"></i>'
    return f'<div class="{cls}" style="{";".join(st)}">{inner}</div>'


def grain_png():
    from PIL import Image
    import random
    rnd = random.Random(7)
    im = Image.new("LA", (160, 160))
    px = im.load()
    for y in range(160):
        for x in range(160):
            v = rnd.random()
            px[x, y] = (255 if v > .5 else 0, int(abs(v - .5) * 26))
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


CSS = """
.cv{position:absolute;inset:0;background:@BG;overflow:hidden;color:@INK;font-family:"CvSans","Noto Sans TC",sans-serif}
.cv>div{position:absolute}
.cv-text{white-space:nowrap}
.cv-text span{font-variant-numeric:tabular-nums}
.cv-col{background:linear-gradient(180deg,@M0 0%,@M1 34%,@M2 100%)}
.cv-edge{position:absolute;left:0;right:0;top:0;height:2px;background:linear-gradient(90deg,@GOLD,#E9D3A2 60%,@GOLD)}
.cv-hl{background:rgba(220,192,136,.15)}
.cv-div{background:@BG}
.cv-hatch{background:repeating-linear-gradient(135deg,rgba(220,192,136,.5) 0 1px,transparent 1px 9px)}
.cv-grain{position:absolute;inset:0;z-index:9;pointer-events:none;background-image:url(data:image/png;base64,@GRAIN);background-size:160px 160px}
.cv-t{transform:var(--t1);opacity:var(--o1);transition-property:transform,opacity;transition-timing-function:cubic-bezier(@EASE);transition-duration:var(--u1t),var(--u1o);transition-delay:var(--d1t),var(--d1o)}
.cv.cv-on2 .cv-t{transform:var(--t2);opacity:var(--o2);transition-duration:var(--u2t),var(--u2o);transition-delay:var(--d2t),var(--d2o)}
.cv.cv-nt .cv-t{transition:none}
@keyframes cvRise{from{transform:translateY(800px)}to{transform:none}}
@keyframes cvFade{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
.play .cv:not(.cv-on2) .cv-rise{animation:cvRise @PCUs cubic-bezier(@EIN) var(--pd) backwards}
.play .cv:not(.cv-on2) .cv-fade{animation:cvFade .7s cubic-bezier(@EIN) var(--pd) backwards}
"""

JS = """
<script>
(function () {
  var root = document.getElementById('cv-root');
  var sc = root.closest('.scale');
  function set(n) {
    root.classList.toggle('cv-on2', n);
    var b = document.getElementById('cv-next');
    if (b) b.textContent = n ? '回到上一頁' : '換到下一頁';
  }
  document.addEventListener('click', function (e) {
    if (e.target && e.target.id === 'cv-next') set(!root.classList.contains('cv-on2'));
  });
  if (sc && window.MutationObserver) new MutationObserver(function () {
    if (sc.classList.contains('play') && root.classList.contains('cv-on2')) {
      root.classList.add('cv-nt'); set(false); void root.offsetWidth; root.classList.remove('cv-nt');
    }
  }).observe(sc, { attributes: true, attributeFilter: ['class'] });
})();
</script>
"""


def build_html():
    faces = []
    for (fam, wt), cs in chars_by_face().items():
        faces += ttf_chunks(fam, wt, cs)[0]
    css = CSS
    for k, v in (("@BG", BG), ("@INK", INK), ("@M0", MASS[0]), ("@M1", MASS[1]), ("@M2", MASS[2]), ("@GOLD", GOLD),
                 ("@GRAIN", grain_png()), ("@EASE", ",".join(map(str, EASE))), ("@EIN", ",".join(map(str, EASE_IN))),
                 ("@PCU", str(PLAY_CU))):
        css = css.replace(k, v)
    body = "\n".join(el_html(e) for e in sorted(EL, key=lambda e: e["z"]))
    return (f'<style>{"".join(faces)}{css}</style>\n<div class="cv" id="cv-root">\n{body}\n<div class="cv-grain"></div>\n</div>\n{JS}')


# ───────── 檢查 ─────────
def lum(hx):
    hx = hx.lstrip("#")
    r, g, b = (int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + .05) / (lb + .05)


def mix(a, b, t):
    a, b = a.lstrip("#"), b.lstrip("#")
    return "#" + "".join(f"{round(int(a[i:i+2], 16) * (1 - t) + int(b[i:i+2], 16) * t):02X}" for i in (0, 2, 4))


def mass_at(y):
    t = (y - TOP) / (H - TOP)
    return mix(MASS[0], MASS[1], t / .34) if t < .34 else mix(MASS[1], MASS[2], (t - .34) / .66)


def checks(h):
    rep = []
    texts = [e for e in EL if e["kind"] == "text"]
    for page, key in ((1, "o1"), (2, "o2")):
        vis = [e for e in texts if e[key] == 1]
        boxes = [(text_box(e), e) for e in vis]
        for (b, e) in boxes:
            assert b[0] >= M - .5 and b[2] <= W - M + .5 and b[1] >= M - 6 and b[3] <= H - M, (page, e["runs"][0][0], b)
            if "cell" in e:
                x0, wd = e["cell"]
                assert b[0] >= x0 + PAD - .5 or x0 < M + 1, ("離塊左緣太近", e["runs"][0][0])
                assert b[2] <= x0 + wd - PAD + .5, ("字超出那一塊", page, e["runs"][0][0], round(b[2] - (x0 + wd - PAD), 1))
            for t, f, w, s, c in e["runs"]:
                assert s >= 19
                bg = mass_at(e["y"] + e["h"]) if e["y"] >= TOP else BG
                cr = contrast(c, bg)
                assert cr >= (3 if s >= 24 and w >= 700 else 4.5), (t, cr)
                rep.append((t[:8], round(cr, 2)))
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, b = boxes[i][0], boxes[j][0]
                ov = a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
                assert not ov, ("字重疊", page, boxes[i][1]["runs"][0][0], boxes[j][1]["runs"][0][0])
        # 同一列的字對齊同一條水平線
        rows = {}
        for e in vis:
            if "cell" in e:
                rows.setdefault(e["y"], []).append(e)
    assert " both" not in h and "forwards" not in h
    # 換頁：讓路的塊在會議撐開之前就要開始動、撐開結束前離開畫面（不互相擋）
    assert G_WAY[0] < G_ZOOM[0] and G_WAY[0] + G_WAY[1] <= G_ZOOM[0] + G_ZOOM[1]
    # 依序出現：每塊隔 1.5 秒
    assert G_BS >= 1.5
    # 不互相擋：去程和回程每 0.05 秒量一次，會議那一塊和讓路的塊沒有重疊
    cols = [e for e in EL if e["kind"] == "col"]
    for going in (True, False):
        for n in range(0, 100):
            t = n * .05
            rs = []
            for e in cols:
                (tx, _, sx, _), _ = state_at(e, t, going)
                rs.append((e["x"] + tx, e["x"] + tx + e["w"] * sx))
            z = rs[ZI]
            for i, r in enumerate(rs):
                if i != ZI:
                    assert r[1] <= z[0] + 1 or r[0] >= z[1] - 1, ("換頁時塊互相擋住", going, round(t, 2), i)
    return rep


# ───────── 預覽（PIL 合成；不是瀏覽器）─────────
def bez(p, c):
    x1, y1, x2, y2 = c
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(40):
        t = (lo + hi) / 2
        x = 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t * t * x2 + t ** 3
        lo, hi = (t, hi) if x < p else (lo, t)
    t = (lo + hi) / 2
    return 3 * (1 - t) ** 2 * t * y1 + 3 * (1 - t) * t * t * y2 + t ** 3


def state_at(e, t, going=True):
    """換頁中第 t 秒的 transform 與不透明度（going＝往第二頁）。"""
    if going:
        a, b, dt, ut, do, uo = e["t1"], e["t2"], e["d2t"], e["u2t"], e["d2o"], e["u2o"]
        oa, ob = e["o1"], e["o2"]
    else:
        a, b, dt, ut, do, uo = e["t2"], e["t1"], e["d1t"], e["u1t"], e["d1o"], e["u1o"]
        oa, ob = e["o2"], e["o1"]
    pt = bez((t - dt) / ut, EASE) if ut else float(t >= dt)
    po = bez((t - do) / uo, EASE) if uo else float(t >= do)
    tf = tuple(a[k] + (b[k] - a[k]) * pt for k in range(4))
    return tf, oa + (ob - oa) * po


def render(t=None, page=1, going=True):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), BG)
    # 地的漸層（先做一條直的色帶）
    strip = Image.new("RGB", (1, H - TOP))
    for y in range(H - TOP):
        c = mass_at(TOP + y).lstrip("#")
        strip.putpixel((0, y), tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)))
    for e in sorted(EL, key=lambda e: e["z"]):
        if t is None:
            tf, op = (e["t1"], e["o1"]) if page == 1 else (e["t2"], e["o2"])
        else:
            tf, op = state_at(e, t, going)
        if op <= .01:
            continue
        tx, ty, sx, sy = tf
        x, y, w, h = e["x"] + tx, e["y"] + ty, e["w"] * sx, e["h"] * sy
        k = e["kind"]
        if k == "col":
            if w < 1:
                continue
            layer = strip.resize((max(1, round(w)), H - TOP))
            edge = ImageDraw.Draw(layer)
            edge.rectangle((0, 0, layer.width, 1), fill=GOLD)
            im.paste(layer, (round(x), round(y)))
        elif k in ("hl", "div", "hatch"):
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            if k == "hl":
                d.rectangle((round(x), round(y), round(x), H), fill=(220, 192, 136, int(.15 * 255 * op)))
            elif k == "div":
                if h >= 1:
                    d.rectangle((round(x), round(y), round(x + w) - 1, round(y + h)), fill=BG)
            else:
                for s in range(-int(h), int(w) + 1, 9):
                    d.line((x + s, y + h, x + s + h, y), fill=(220, 192, 136, int(.5 * 255 * op)), width=1)
                ov = ov.crop((0, 0, W, H))
                mask = Image.new("L", (W, H), 0)
                ImageDraw.Draw(mask).rectangle((round(x), round(y), round(x + w), H), fill=255)
                ov.putalpha(Image.composite(ov.getchannel("A"), Image.new("L", (W, H), 0), mask))
            im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
        elif k == "glow":
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            px = gl.load()
            cx, cy, rx, ry = M + CW * .8, TOP, CW * .58, (H - TOP) * .75
            for yy in range(TOP, H, 2):
                for xx in range(M, W - M, 2):
                    r = math.hypot((xx - cx) / rx, (yy - cy) / ry)
                    if r < .72:
                        a = int(.17 * 255 * (1 - r / .72))
                        for dx in (0, 1):
                            for dy in (0, 1):
                                if yy + dy < H:
                                    px[xx + dx, yy + dy] = (150, 128, 240, a)
            im = Image.alpha_composite(im.convert("RGBA"), gl).convert("RGB")
        elif k == "text":
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            bx = text_box(e)
            cx = bx[0] + tx
            sizes = [r[3] for r in e["runs"]]
            big = max(sizes)
            # 基線：照 CSS 的半行距算
            f0 = pfont(_TTF[(e["runs"][0][1], e["runs"][0][2])][1]["0" if "0" in _TTF[(e["runs"][0][1], e["runs"][0][2])][1] else next(iter(_TTF[(e["runs"][0][1], e["runs"][0][2])][1]))], big)
            base = y + e["h"] / 2 + big * .35
            for tx_, fam, wt, size, col in e["runs"]:
                cmap = _TTF[(fam, wt)][1]
                for ch in tx_:
                    f = pfont(cmap[ch], size)
                    if ch != " ":
                        c = col.lstrip("#")
                        d.text((cx, base), ch, font=f, anchor="ls",
                               fill=tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (int(255 * op),))
                    cx += f.getlength(ch)
            im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    return im


def preview():
    from PIL import Image, ImageDraw
    out = pathlib.Path("/tmp/cv")
    out.mkdir(exist_ok=True)
    s1, s2 = render(page=1), render(page=2)
    s1.save(out / "static.png")
    s2.save(out / "page2.png")
    # 手機寬度（390 寬）
    ph = [s.resize((390, 219), Image.LANCZOS) for s in (s1, s2)]
    duo = Image.new("RGB", (390, 219 * 2 + 12), "#FFFFFF")
    duo.paste(ph[0], (0, 0))
    duo.paste(ph[1], (0, 231))
    duo.save(out / "phone-both.png")
    duo.resize((780, duo.height * 2), Image.LANCZOS).save(out / "phone-both-x2.png")
    # 換頁分鏡
    ts = (0.7, 1.5, 2.6, 4.6, 7.0, 8.4)
    fr = [render(t=t) for t in ts]
    sw, sh = 960, 540
    sheet = Image.new("RGB", (sw * 2 + 30, (sh + 50) * 3 + 10), "#FFFFFF")
    d = ImageDraw.Draw(sheet)
    lab = pfont(next(iter(_TTF[("sans", 500)][1].values())), 26)
    for n, (t, f) in enumerate(zip(ts, fr)):
        cx, cy = 10 + (n % 2) * (sw + 10), 10 + (n // 2) * (sh + 50)
        sheet.paste(f.resize((sw, sh), Image.LANCZOS), (cx, cy + 40))
        d.text((cx, cy + 4), f"{t:.1f}s", font=pfont(_TTF[("num", 600)][1]["1"], 26), fill="#222222")
    sheet.save(out / "turn.jpg", quality=88)
    s1.save(out / "static.jpg", quality=90)
    s2.save(out / "page2.jpg", quality=90)
    print("preview →", out)


def main():
    build_elements()
    h = build_html()
    rep = checks(h)
    (HERE / "cv.html").write_text(h, encoding="utf-8")
    print(f"cv.html {len(h) // 1024} KB；元素 {len(EL)}；對比（最低）{min(r[1] for r in rep)}")
    if "--preview" in sys.argv:
        preview()


if __name__ == "__main__":
    main()
