#!/usr/bin/env python3
"""產生 hd.html：手繪（開會時的視覺筆記）的招牌頁（2026-12-08 照標竿做法製作）。

視覺筆記的講究（做的時候逐條對照）：
  1. 筆只有五支：粗麥克筆（框、箭頭、大括號）、細簽字筆（小圖）、灰色麥克筆（只給決定的框
     右邊與下面的影子）、一支紅筆（只給圈起來與星號）、一支黃色螢光筆（只劃關鍵字）。同一支筆粗細不變。
  2. 線是手畫的：每條線微微抖、微微彎；框是一筆繞一圈，收尾會超出起點一點，不會剛好接上；
     圈會多繞一小段。沒有尺規畫的直線，沒有正圓。
  3. 字是手寫的（芫荽體），每行有一點點歪，不是機器對齊。層級只靠字的大小：
     標題最大，段名次之，內文最小（不小於 30px）。
  4. 版面跟著會議走，由左到右：聽到的話 → 做的決定 → 要達到的目標。每一句話往右對到一個決定，
     三個決定用大括號收成一個目標。用箭頭串，不畫表格。
  5. 視覺筆記的詞彙各有固定用途：對話框＝別人說的話、方框＝決定、星號＝誰在什麼時候前做完、
     圈起來＝要達到的數字、螢光筆＝這個決定的關鍵字。小圖只用來幫忙辨認是哪一類的事。
  6. 每一群之間留空，標題四周不放東西。
  7. 動態照手畫的順序：字是由左到右寫出來的，線是沿著筆畫畫出來的；先把內容寫完，
     最後才回頭劃螢光筆、打星號、把目標圈起來。畫完就靜止。

字型：芫荽 Iansui（SIL Open Font License 1.1，來源 npm @fontsource/iansui），取用到的字做成子集
包在頁面裡。字型檔不放進 repo，執行前先下載：
  mkdir -p /tmp/fonts/iansui && cd /tmp/fonts/iansui && npm pack @fontsource/iansui && tar xzf fontsource-iansui-*.tgz

執行：python3 gen_hd.py（需要 fonttools、brotli）
"""
import base64
import glob
import html
import io
import math
import pathlib
import random

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).parent
FONT_FILES = pathlib.Path("/tmp/fonts/iansui/package/files")
R = random.Random(11)

INK, RED, YEL, GREY, PAPER = "#1F1D1A", "#D4452A", "#FFE04A", "#CFCABD", "#FAF7EF"


# ───────── 手畫的線 ─────────

def jit(a):
    return R.uniform(-a, a)


def smooth(pts):
    """把一串點接成圓順的曲線（Catmull-Rom 轉貝茲）。"""
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def plen(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def line(p0, p1, amp=1.5, step=70, bow=None):
    """一條手畫的直線：整條微彎，中間微抖。"""
    L = math.dist(p0, p1)
    n = max(2, round(L / step))
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    px, py = -uy, ux
    if bow is None:
        bow = jit(L * 0.012)
    out = []
    for i in range(n + 1):
        t = i / n
        off = bow * math.sin(math.pi * t) + (jit(amp) if 0 < i < n else 0)
        out.append((p0[0] + (p1[0] - p0[0]) * t + px * off, p0[1] + (p1[1] - p0[1]) * t + py * off))
    return out


def box(x, y, w, h, r=10):
    """一筆繞一圈的框：左上角起筆，順時針，收尾超出起點一點。"""
    tl, tr, br, bl = (x + jit(2), y + jit(2)), (x + w + jit(2), y + jit(2)), (x + w + jit(2), y + h + jit(2)), (x + jit(2), y + h + jit(2))
    pts = []
    for a, b in ((tl, tr), (tr, br), (br, bl), (bl, tl)):
        L = math.dist(a, b)
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        seg = line((a[0] + ux * r, a[1] + uy * r), (b[0] - ux * r, b[1] - uy * r))
        pts += seg
    pts.append((tl[0] + jit(2) + 3, tl[1] - R.uniform(8, 14)))      # 收尾往上超出
    return pts


def bubble(x, y, w, h, r=26):
    """對話框：一筆繞一圈，尖角在左邊中間，指向說話的人。"""
    ty = y + h * 0.55
    pts = []
    pts += line((x + r, y + jit(2)), (x + w - r, y + jit(2)))
    pts += line((x + w + jit(2), y + r), (x + w + jit(2), y + h - r))
    pts += line((x + w - r, y + h + jit(2)), (x + r, y + h + jit(2)))
    pts += line((x + jit(2), y + h - r), (x + jit(1), ty + 16), step=40)
    pts += [(x - 30 + jit(2), ty + 8 + jit(2)), (x + jit(1), ty - 14)]
    pts += line((x + jit(1), ty - 22), (x + jit(2), y + r), step=40)
    pts.append((x + r + 6, y - 2 + jit(2)))
    pts.append((x + r + 20, y + 3))
    return pts


def loop(cx, cy, rx, ry, turns=1.08, start=-2.5, drift=0.07):
    """手畫的圈：多繞一小段，越繞越外面一點，所以接不上。"""
    n = 30
    m = int(n * turns)
    ph = R.uniform(0, 6.28)
    j = min(1.2, min(rx, ry) * 0.025)          # 小圈抖得少，不然會變成一顆疙瘩
    out = []
    for i in range(m + 1):
        a = start + 2 * math.pi * i / n
        k = 1 + 0.03 * math.sin(2 * a + ph) + drift * (i / m)
        out.append((cx + rx * k * math.cos(a) + jit(j), cy + ry * k * math.sin(a) + jit(j)))
    return out


def curve(p0, p1, bend=0.0, n=8):
    """手畫的弧線（箭身）：bend 是中間往旁邊鼓出去的量（像素）。"""
    L = math.dist(p0, p1)
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    px, py = -uy, ux
    return [(p0[0] + (p1[0] - p0[0]) * t + px * bend * math.sin(math.pi * t) + (jit(1.2) if 0 < i < n else 0),
             p0[1] + (p1[1] - p0[1]) * t + py * bend * math.sin(math.pi * t) + (jit(1.2) if 0 < i < n else 0))
            for i in range(n + 1) for t in [i / n]]


def head(pts, size=24, spread=0.5):
    """箭頭：筆離開紙，再補兩小撇。"""
    (x1, y1), (x0, y0) = pts[-1], pts[-2]
    a = math.atan2(y1 - y0, x1 - x0)
    out = []
    for s in (spread, -spread):
        b = a + math.pi + s + jit(0.06)
        out.append(line((x1 + size * math.cos(b), y1 + size * math.sin(b)), (x1, y1), amp=0, step=99))
    return out


def brace(x, y0, y1, depth=22):
    """大括號：把上下幾件事收成一件。"""
    ym = (y0 + y1) / 2
    return [(x + jit(1), y0), (x + depth * 0.8, y0 + 18), (x + depth + jit(1.5), y0 + 60), (x + depth + jit(1.5), ym - 46),
            (x + depth * 1.25, ym - 18), (x + depth * 2.1, ym + jit(1)), (x + depth * 1.25, ym + 18),
            (x + depth + jit(1.5), ym + 46), (x + depth + jit(1.5), y1 - 60), (x + depth * 0.8, y1 - 18), (x + jit(1), y1)]


def star(cx, cy, r=17):
    """手畫的星號：五個尖角，一筆畫完。"""
    pts = []
    a0 = -math.pi / 2 + jit(0.12)
    for i in range(11):
        rr = r if i % 2 == 0 else r * 0.44
        a = a0 + i * math.pi / 5
        pts.append((cx + rr * math.cos(a) + jit(1.0), cy + rr * math.sin(a) + jit(1.0)))
    return pts


def poly(pts):
    return "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"


# ───────── 頁面 ─────────

PACE = 0.72          # 整段動態的快慢：所有時間乘上這個數


class Page:
    def __init__(self):
        self.under, self.strokes, self.texts, self.chars = [], [], [], set()

    def stroke(self, pts, pen, t, speed=900, sharp=False, layer=None):
        speed *= 1.5
        """沿著筆畫畫出來。回傳畫完的時間。"""
        L = plen(pts)
        dur = max(0.12, L / speed)
        d = ("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts)) if sharp else smooth(pts)
        (self.under if layer == "under" else self.strokes).append(
            f'<path class="hd-s hd-{pen}" pathLength="1" d="{d}" style="--d:{t * PACE:.2f}s;--u:{dur * PACE:.2f}s"/>')
        return t + dur

    def fill(self, pts, color, t):
        self.strokes.append(f'<path class="hd-f" fill="{color}" d="{poly(pts)}" style="--d:{t * PACE:.2f}s"/>')

    def text(self, x, y, s, size, t, rot=None, color=None, per=0.05, cls=""):
        """由左到右寫出來。(x, y) 是這一行的左上角。回傳寫完的時間。"""
        self.chars.update(s)
        rot = jit(0.9) if rot is None else rot
        dur = max(0.25, len(s) * per)
        st = f"left:{x:.0f}px;top:{y:.0f}px;font-size:{size}px;transform:rotate({rot:.2f}deg);--d:{t * PACE:.2f}s;--u:{dur * PACE:.2f}s"
        if color:
            st += f";color:{color}"
        self.texts.append(f'<span class="hd-t {cls}" style="{st}">{html.escape(s)}</span>')
        return t + dur


def build():
    p = Page()
    later = []                        # 最後才回頭做的事（螢光筆、星號、圈）

    # 標題
    t = p.text(108, 62, "新人第一週怎麼過", 96, 0.3, rot=-0.6, per=0.07, cls="hd-ttl")
    t = p.text(916, 118, "工作坊筆記 6/3", 34, t + 0.15, rot=-0.4)

    # 三欄的段名
    X1, X2, X3 = 196, 790, 1500
    HY = 228
    rows = [322, 550, 778]            # 三列的頂
    BH = 104                          # 框高

    quotes = ["「第三天才拿到電腦」", "「不知道該問誰」", "「文件散在五個地方」"]
    decisions = [("報到前一天，電腦與帳號備好", "電腦與帳號", "總務　6/10 前"),
                 ("每位新人配一位夥伴", "夥伴", "各組組長　6/12 前"),
                 ("文件收成一頁入口", "一頁入口", "人資　6/20 前")]
    QS, DS = 36, 36

    # 聽到的
    t = p.text(X1, HY, "聽到的", 48, t + 0.4, cls="hd-h")
    q_right = []
    for i, q in enumerate(quotes):
        y = rows[i]
        w = (len(q) - 2) * QS + 2 * QS * 0.62 + 56
        t += 0.25
        # 說話的人：一張小臉
        fx, fy = X1 - 66, y + BH * 0.55 + 6
        t = p.stroke(loop(fx, fy, 23, 22, turns=1.05), "thin", t, speed=700)
        p.stroke(line((fx - 9, fy - 6), (fx - 8, fy - 1), amp=0, step=99), "thin", t)
        t = p.stroke(line((fx + 7, fy - 6), (fx + 8, fy - 1), amp=0, step=99), "thin", t + 0.08) + 0.05
        t = p.stroke(curve((fx - 8, fy + 11), (fx + 8, fy + 10), bend=-4, n=4), "thin", t, speed=300)
        t = p.stroke(bubble(X1, y, w, BH), "mark", t + 0.1, speed=1300)
        t = p.text(X1 + 22, y + (BH - QS) / 2 - 6, q, QS, t + 0.05)
        q_right.append(X1 + w)

    # 決定
    t = p.text(X2, HY, "決定", 48, t + 0.5, cls="hd-h")
    d_right = []
    for i, (txt, key, who) in enumerate(decisions):
        y = rows[i]
        w = 96 + len(txt) * DS + 40
        cy = y + BH / 2
        t += 0.25
        a = curve((q_right[i] + 18, cy + jit(6)), (X2 - 20, cy + jit(6)), bend=jit(14) + (10 if i == 0 else -8))
        t = p.stroke(a, "mark", t, speed=900)
        for hp in head(a):
            t = p.stroke(hp, "mark", t + 0.03, speed=500)
        t = p.stroke(box(X2, y, w, BH), "mark", t + 0.1, speed=1500)
        sh = line((X2 + w + 8, y + 12), (X2 + w + 8, y + BH + 3), amp=0.6) + line((X2 + w + 4, y + BH + 8), (X2 + 12, y + BH + 8), amp=0.8)
        t = p.stroke(sh, "shadow", t + 0.05, speed=1500, layer="under", sharp=True)
        # 小圖：幫忙辨認是哪一類的事
        ix, iy = X2 + 48, cy
        if i == 0:      # 筆電
            t = p.stroke(box(ix - 22, iy - 22, 44, 30, r=4)[:-1], "thin", t, speed=700)
            t = p.stroke(line((ix - 32, iy + 18), (ix + 32, iy + 17), amp=0.8), "thin", t + 0.04, speed=600)
        elif i == 1:    # 兩個人
            for dx in (-15, 15):
                t = p.stroke(loop(ix + dx, iy - 16, 8, 8, turns=1.04, drift=0.03), "thin", t + 0.03, speed=500)
                t = p.stroke(curve((ix + dx - 13, iy + 24), (ix + dx + 13, iy + 24), bend=-22, n=6), "thin", t + 0.03, speed=500)
        else:           # 一頁文件
            t = p.stroke(box(ix - 17, iy - 24, 34, 46, r=3)[:-1], "thin", t, speed=700)
            for k in range(3):
                t = p.stroke(line((ix - 9, iy - 11 + k * 11), (ix + 9 - (5 if k == 2 else 0), iy - 11 + k * 11 + jit(1)), amp=0, step=99), "thin", t + 0.03, speed=400)
        tx = X2 + 96
        t = p.text(tx, y + (BH - DS) / 2 - 6, txt, DS, t + 0.05, rot=jit(0.5))
        # 誰、什麼時候
        t = p.text(X2 + 62, y + BH + 16, who, 31, t + 0.1, rot=jit(0.5))
        # 留到最後：螢光筆劃關鍵字、打星號
        k0 = txt.index(key)
        hx0, hx1 = tx + k0 * DS - 4, tx + (k0 + len(key)) * DS + 4
        later.append(("hl", line((hx0, cy + 2), (hx1, cy + jit(2)), amp=1.0, step=120)))
        later.append(("star", star(X2 + 34, y + BH + 34)))
        d_right.append(X2 + w)

    # 大括號：三個決定收成一個目標
    bx = max(d_right) + 26
    t = p.stroke(brace(bx, rows[0] - 4, rows[2] + BH + 52), "mark", t + 0.5, speed=700)

    # 目標
    t = p.text(X3, HY, "目標", 48, t + 0.3, cls="hd-h")
    t = p.text(X3, 326, "新人交出第一件工作", 31, t + 0.2)
    t = p.text(X3, 400, "現在", 31, t + 0.25)
    t = p.text(X3 + 84, 372, "9 天", 96, t + 0.05, rot=-1.2, cls="hd-n")
    a = curve((X3 + 150, 506), (X3 + 150, 606), bend=-12)
    t = p.stroke(a, "mark", t + 0.2, speed=500)
    for hp in head(a):
        t = p.stroke(hp, "mark", t + 0.03, speed=500)
    t = p.text(X3 + 44, 672, "5 天", 124, t + 0.15, rot=-1.5, cls="hd-n")
    goal = loop(X3 + 150, 736, 168, 104, turns=1.1, start=-2.2)

    # 最後回頭：螢光筆 → 星號 → 把目標圈起來
    t += 0.7
    for kind, pts in later:
        if kind == "hl":
            t = p.stroke(pts, "hl", t, speed=700, layer="under") + 0.12
    t += 0.2
    for kind, pts in later:
        if kind == "star":
            t = p.stroke(pts + [pts[1]], "red", t, speed=600, sharp=True)
            p.fill(pts, RED, t)
            t += 0.12
    t = p.stroke(goal, "redbig", t + 0.3, speed=1100)
    return p, t


def font_faces(chars):
    """芫荽體取子集：先從繁中那一包找，找不到的字（全形標點）再到其他切片找。"""
    need = set(chars) - {" "}
    faces = []
    files = [FONT_FILES / "iansui-chinese-traditional-400-normal.woff2"] + sorted(
        pathlib.Path(f) for f in glob.glob(str(FONT_FILES / "iansui-*-400-normal.woff2")))
    total = 0
    for f in files:
        if not need:
            break
        cm = TTFont(str(f)).getBestCmap()
        have = {c for c in need if ord(c) in cm}
        if not have:
            continue
        opt = subset.Options()
        opt.flavor = "woff2"
        opt.layout_features = []
        opt.name_IDs = [0, 1, 2, 13, 14]
        font = TTFont(str(f))
        sub = subset.Subsetter(opt)
        sub.populate(text="".join(sorted(have)) + " ")
        sub.subset(font)
        buf = io.BytesIO()
        font.flavor = "woff2"
        font.save(buf)
        total += len(buf.getvalue())
        rng = ",".join(f"U+{ord(c):04X}" for c in sorted(have | {" "}))
        faces.append(f'@font-face{{font-family:"HdHand";src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format("woff2");unicode-range:{rng}}}')
        need -= have
    assert not need, f"字型裡找不到：{need}"
    return "\n".join(faces), total


CSS = """
/* 手繪（視覺筆記）：線是程式算出來的手畫線，字是手寫字型。內容為虛構。由 gen_hd.py 產生。 */
%(faces)s
.hd{position:absolute;inset:0;background:%(paper)s;color:%(ink)s;font-family:"HdHand",cursive;overflow:hidden}
.hd svg{position:absolute;inset:0;width:1920px;height:1080px}
.hd-s{fill:none;stroke:%(ink)s;stroke-linecap:round;stroke-linejoin:round}
.hd-mark{stroke-width:5.5}
.hd-thin{stroke-width:3.2}
.hd-red{stroke:%(red)s;stroke-width:3.2}
.hd-redbig{stroke:%(red)s;stroke-width:7}
.hd-hl{stroke:%(yel)s;stroke-width:34;stroke-linecap:butt;opacity:.75}
.hd-shadow{stroke:%(grey)s;stroke-width:9;stroke-linecap:butt}
.hd-t{position:absolute;white-space:nowrap;line-height:1.2;transform-origin:0 50%%;-webkit-text-stroke:.7px currentColor}
.hd-t.hd-ttl{-webkit-text-stroke:2.6px currentColor}
.hd-t.hd-h{-webkit-text-stroke:1.5px currentColor}
.hd-t.hd-n{-webkit-text-stroke:2.4px currentColor;line-height:1}
@keyframes hd-draw{from{stroke-dashoffset:1.05}to{stroke-dashoffset:0}}
@keyframes hd-write{from{clip-path:inset(-20%% 100%% -20%% -2%%)}to{clip-path:inset(-20%% -3%% -20%% -2%%)}}
@keyframes hd-pop{from{visibility:hidden}to{visibility:visible}}
.play .hd-s{stroke-dasharray:1 3;animation:hd-draw var(--u) linear var(--d) both}
.play .hd-t{animation:hd-write var(--u) linear var(--d) both}
.play .hd-f{animation:hd-pop .01s var(--d) both}
"""


def main():
    p, total = build()
    faces, nbytes = font_faces(p.chars)
    css = CSS % {"faces": faces, "paper": PAPER, "ink": INK, "red": RED, "yel": YEL, "grey": GREY}
    out = ["<style>" + css + "</style>", '<div class="hd">',
           '<svg viewBox="0 0 1920 1080" aria-hidden="true">', *p.under, "</svg>",
           *p.texts,
           '<svg viewBox="0 0 1920 1080" aria-hidden="true">', *p.strokes, "</svg>", "</div>"]
    (HERE / "hd.html").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"hd.html：{len(p.strokes) + len(p.under)} 筆、{len(p.texts)} 行字，動態 {total * PACE:.1f} 秒，字型 {nbytes} bytes")


if __name__ == "__main__":
    main()
