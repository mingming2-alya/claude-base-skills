#!/usr/bin/env python3
"""產生 hd.html：手繪（開會時的視覺筆記）的招牌頁（2026-12-08 照標竿做法製作，並依獨立審查意見重做）。

視覺筆記的講究（做的時候逐條對照）：
  1. 整頁有一個主圖像，內容都掛在它上面：這一頁是「九天排成一排的格子」，
     被拿掉的天用紅筆打叉，剩下幾格一眼數得出來。數字的比較用長度畫出來，不只寫數字。
  2. 筆有六支，各有固定用途，筆尖不會變粗：粗麥克筆（框、對話框、箭頭、大數字）、
     細簽字筆（小數字、勾選格）、灰色麥克筆（決定的框右邊與下面的影子）、紅筆（打叉與圈目標）、
     黃色螢光筆（劃決定的關鍵字）、標題專用的斜頭粗筆（只寫標題）。
     所有的數字都是用筆畫的路徑，不是字型；大的數字是同一支粗筆來回描兩次。
  3. 線是手畫的：微微抖、微微彎；框是一筆繞一圈，每個框的起筆角落與收尾都不一樣
     （超出一點、差一點沒接上、或重疊一小段）；圈會多繞一小段再甩出去。
     同一種東西每次畫都略有不同，不複製樣板。線疊在一起的地方顏色比較深。
  4. 字是手寫的（芫荽體），一個字一個字有一點點歪、高低與大小不一，整行微微往右上飄。
     內文不小於 31px。
  5. 版面跟著會議走，由上到下三段、每一組上下對齊：聽到的話（對話框，尖角往下指到那幾天）
     → 被拿掉的天（紅叉）→ 做的決定（方框）與誰在什麼時候前做完（勾選格）。不畫表格、不設欄名，
     三組的高低、寬窄各自不同。
  6. 詞彙各有固定用途：對話框＝別人說的話、方框加影子＝決定、勾選格＝待辦、
     紅色＝改掉的東西與改完的結果、螢光筆＝決定的關鍵字。
  7. 動態照手畫的順序：標題一開始就在；先畫九天；每一組都是先寫字、再畫框把字包起來；
     字一個一個寫，線沿著筆畫畫；全部寫完才回頭一筆一筆劃螢光筆，最後把目標圈起來。畫完就靜止。

這一頁是最精緻的做法（招牌頁＝最精緻，2026-12-08 使用者決定）。簡單版可以省的：灰色影子、
線的粗細起伏（濾鏡）、逐字的歪斜、大數字描兩次。不能省的：主圖像、手畫的線與手寫的字、
六支筆的分工、先寫字再畫框的順序。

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
R = random.Random(23)

INK, RED, YEL, GREY, PAPER = "#1F1D1A", "#D4452A", "#FFE04A", "#BDB7A8", "#FAF7EF"
PACE = 0.64          # 整段動態的快慢：所有時間乘上這個數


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


def line(p0, p1, amp=1.4, step=60, bow=None):
    """一條手畫的直線：整條微彎，中間微抖。"""
    L = max(1e-6, math.dist(p0, p1))
    n = max(2, round(L / step))
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    px, py = -uy, ux
    if bow is None:
        bow = jit(L * 0.014)
    out = []
    for i in range(n + 1):
        t = i / n
        off = bow * math.sin(math.pi * t) + (jit(amp) if 0 < i < n else 0)
        out.append((p0[0] + (p1[0] - p0[0]) * t + px * off, p0[1] + (p1[1] - p0[1]) * t + py * off))
    return out


def box(x, y, w, h, skew=4.0, rad=(3, 9), ends=("over", "gap", "lap")):
    """一筆繞一圈的框。每次的起筆角落、圓角大小、收尾方式都不一樣。"""
    cs = [(x + jit(skew), y + jit(skew)), (x + w + jit(skew), y + jit(skew)),
          (x + w + jit(skew), y + h + jit(skew)), (x + jit(skew), y + h + jit(skew))]
    k = R.randrange(4)
    cs = cs[k:] + cs[:k]
    pts = []
    for i in range(4):
        a, b = cs[i], cs[(i + 1) % 4]
        L = math.dist(a, b)
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        r0, r1 = R.uniform(*rad), R.uniform(*rad)
        pts += line((a[0] + ux * r0, a[1] + uy * r0), (b[0] - ux * r1, b[1] - uy * r1))
    a, b = cs[0], cs[1]
    L = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    end = R.choice(ends)
    if end == "over":        # 超出起點，交叉過去
        pts.append((a[0] - ux * R.uniform(4, 10) + jit(2), a[1] - uy * R.uniform(4, 10) + jit(2)))
    elif end == "lap":       # 重疊一小段
        pts.append((a[0] + ux * 4 + jit(1.5), a[1] + uy * 4 + R.uniform(2, 4)))
        pts.append((a[0] + ux * R.uniform(18, 30), a[1] + uy * 20 + R.uniform(2, 4)))
    # 其餘（gap）：最後一邊本來就停在轉角前幾個像素，差一點沒接上
    return pts


def bubble(x, y, w, h, tx):
    """對話框：圓角不均的框，小尖角在下緣、指向 tx 這一欄。從尖角的根部起筆，收筆也藏在那裡。"""
    r = [R.uniform(20, 34) for _ in range(4)]
    tw = R.uniform(24, 30)
    tip = (tx + jit(5), y + h + R.uniform(34, 44))
    a = (tx + tw / 2 + 6, y + h + jit(1.5))
    b = (tx - tw / 2 + 6, y + h + jit(1.5))
    pts = [b]
    pts += line((b[0] - 8, y + h + jit(2)), (x + r[3], y + h + jit(2)), step=50)
    pts += line((x + jit(2), y + h - r[3]), (x + jit(2), y + r[0]), step=40)
    pts += line((x + r[0], y + jit(2)), (x + w - r[1], y + jit(2)), step=70)
    pts += line((x + w + jit(2), y + r[1]), (x + w + jit(2), y + h - r[2]), step=40)
    pts += line((x + w - r[2], y + h + jit(2)), (a[0] + 8, y + h + jit(2)), step=50)
    pts += [a, tip, (b[0] + 2, b[1] + 3)]
    return pts


def loop(cx, cy, rx, ry, turns=1.1, start=-2.5, drift=0.07, flick=0.0):
    """手畫的圈：多繞一小段，越繞越外面；flick 是收筆甩出去的長度。"""
    n = 30
    m = int(n * turns)
    ph = R.uniform(0, 6.28)
    j = min(1.2, min(rx, ry) * 0.025)
    out = []
    for i in range(m + 1):
        a = start + 2 * math.pi * i / n
        k = 1 + 0.03 * math.sin(2 * a + ph) + drift * (i / m)
        out.append((cx + rx * k * math.cos(a) + jit(j), cy + ry * k * math.sin(a) + jit(j)))
    if flick:
        (x1, y1), (x0, y0) = out[-1], out[-2]
        L = math.dist((x0, y0), (x1, y1))
        out.append((x1 + (x1 - x0) / L * flick - 8, y1 + (y1 - y0) / L * flick + 6))
    return out


def curve(p0, p1, bend=0.0, n=7):
    """手畫的弧線（箭身）：bend 是中間往旁邊鼓出去的量（像素）。"""
    L = math.dist(p0, p1)
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    px, py = -uy, ux
    out = []
    for i in range(n + 1):
        t = i / n
        j = 1.1 if 0 < i < n else 0
        out.append((p0[0] + (p1[0] - p0[0]) * t + px * bend * math.sin(math.pi * t) + jit(j),
                    p0[1] + (p1[1] - p0[1]) * t + py * bend * math.sin(math.pi * t) + jit(j)))
    return out


def head(pts):
    """箭頭：筆離開紙，再補兩小撇；每次張角與長短都不一樣。"""
    (x1, y1), (x0, y0) = pts[-1], pts[-2]
    a = math.atan2(y1 - y0, x1 - x0)
    out = []
    for s in (1, -1):
        b = a + math.pi + s * R.uniform(0.32, 0.5)
        size = R.uniform(17, 26)
        out.append(line((x1 + size * math.cos(b), y1 + size * math.sin(b)), (x1 + jit(1), y1 + jit(1)), amp=0, step=99))
    return out


# 數字的筆畫（單位方格：寬約 0.6、高 1，y 往下）。每個數字是幾筆，每一筆是幾段。
DIGITS = {
    "0": [[[(0.32, 0.0), (0.06, 0.3), (0.08, 0.75), (0.32, 1.0), (0.56, 0.72), (0.54, 0.25), (0.3, 0.0), (0.2, 0.06)]]],
    "1": [[[(0.14, 0.24), (0.36, 0.0)], [(0.36, 0.0), (0.36, 1.0)]]],
    "2": [[[(0.06, 0.24), (0.22, 0.03), (0.46, 0.02), (0.58, 0.24), (0.42, 0.56), (0.04, 1.0)], [(0.04, 1.0), (0.64, 0.98)]]],
    "3": [[[(0.06, 0.1), (0.36, 0.0), (0.56, 0.2), (0.3, 0.46)], [(0.3, 0.46), (0.58, 0.7), (0.38, 0.99), (0.03, 0.88)]]],
    "4": [[[(0.44, 0.0), (0.02, 0.68)], [(0.02, 0.68), (0.66, 0.66)]], [[(0.46, 0.34), (0.46, 1.0)]]],
    "5": [[[(0.14, 0.02), (0.09, 0.42)], [(0.09, 0.42), (0.36, 0.36), (0.6, 0.6), (0.44, 0.94), (0.05, 0.92)]], [[(0.14, 0.02), (0.6, 0.0)]]],
    "6": [[[(0.52, 0.02), (0.2, 0.3), (0.07, 0.7), (0.3, 1.0), (0.56, 0.78), (0.38, 0.5), (0.1, 0.66)]]],
    "7": [[[(0.03, 0.02), (0.62, 0.0)], [(0.62, 0.0), (0.26, 1.0)]]],
    "8": [[[(0.5, 0.2), (0.3, 0.0), (0.1, 0.2), (0.5, 0.74), (0.3, 1.0), (0.08, 0.76), (0.5, 0.2)]]],
    "9": [[[(0.56, 0.26), (0.32, 0.0), (0.07, 0.24), (0.3, 0.52), (0.56, 0.26)], [(0.56, 0.26), (0.56, 0.76), (0.38, 1.0), (0.1, 0.9)]]],
    "/": [[[(0.5, -0.04), (0.08, 1.06)]]],
}
TIAN = [[[(0.16, 0.14), (0.84, 0.1)]], [[(0.04, 0.47), (0.96, 0.43)]],
        [[(0.5, 0.12), (0.48, 0.45), (0.3, 0.8), (0.05, 1.0)]], [[(0.5, 0.45), (0.7, 0.8), (0.98, 1.0)]]]


def glyph(strokes, x, y, h, wob=1.0):
    """把一個字的筆畫放到 (x, y)、高 h；回傳每一筆的點。"""
    out = []
    for st in strokes:
        pts = []
        for seg in st:
            q = [(x + px * h + jit(wob), y + py * h + jit(wob)) for px, py in seg]
            pts += line(q[0], q[1], amp=0.5, step=40) if len(q) == 2 else q
        out.append(pts)
    return out


# ───────── 頁面 ─────────

class Page:
    def __init__(self):
        self.under, self.strokes, self.texts, self.chars = [], [], [], set()

    def stroke(self, pts, pen, t, speed=1300, sharp=False, layer=None):
        """沿著筆畫畫出來。回傳畫完的時間。"""
        dur = max(0.1, plen(pts) / speed)
        d = ("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts)) if sharp else smooth(pts)
        (self.under if layer == "under" else self.strokes).append(
            f'<path class="hd-s hd-{pen}" pathLength="1" d="{d}" style="--d:{t * PACE:.2f}s;--u:{dur * PACE:.2f}s"/>')
        return t + dur

    def number(self, s, x, y, h, pen, t, twice=False, speed=700):
        """用筆畫數字（不是字型）。twice＝同一支筆來回描兩次。回傳 (畫完的時間, 右緣)。"""
        for ch in s:
            if ch == " ":
                x += h * 0.35
                continue
            passes = [(0, 0), (2.6, 1.8)] if twice else [(0, 0)]
            for dx, dy in passes:
                for pts in glyph(DIGITS[ch], x + dx, y + dy + jit(1.5), h, wob=h * 0.012):
                    t = self.stroke(pts, pen, t + 0.03, speed=speed)
            x += h * (0.62 if ch != "1" else 0.5) + h * 0.14
        return t, x

    def text(self, x, y, s, size, t, per=0.075, cls="", static=False):
        """一個字一個字寫出來，整行微微往右上飄。(x, y) 是這一行的左上角。回傳 (寫完的時間, 右緣)。"""
        self.chars.update(s)
        tilt = -R.uniform(0.7, 1.4)
        spans = []
        for ch in s:
            st = (f"transform:translateY({jit(2.0):.1f}px) rotate({jit(1.3):.1f}deg) scale({1 + jit(0.03):.3f});"
                  f"margin-right:{jit(1.0):.1f}px;--d:{(0 if static else t) * PACE:.2f}s")
            spans.append(f'<b style="{st}">{html.escape(ch)}</b>')
            t += 0 if static else per
        self.texts.append(f'<span class="hd-t {cls}" style="left:{x:.0f}px;top:{y:.0f}px;font-size:{size}px;transform:rotate({tilt:.2f}deg)">{"".join(spans)}</span>')
        return t, x + len(s) * size


def build():
    p = Page()
    FS, FT = 34, 31                    # 內文、待辦的字級

    # 標題與日期：一開始就在（會前先畫好）
    p.text(108, 62, "新人第一週怎麼過", 96, 0, cls="hd-ttl", static=True)
    _, x = p.text(1500, 96, "工作坊筆記", FT, 0, static=True)
    _, x = p.number("6", x + 22, 103, 27, "thin", 0)
    _, x = p.text(x + 2, 96, "月", FT, 0, static=True)
    _, x = p.number("3", x + 4, 103, 27, "thin", 0)
    p.text(x + 2, 96, "日", FT, 0, static=True)
    for i in range(len(p.strokes)):    # 日期的數字也是一開始就在
        p.strokes[i] = p.strokes[i].replace('class="hd-s', 'class="hd-s hd-still')

    # 主圖像：九天排成一排
    X0, SY, BW, BH, PITCH = 120, 516, 132, 108, 150
    bx = lambda d: X0 + (d - 1) * PITCH
    cx = lambda d: bx(d) + BW / 2
    t = 0.6
    for d in range(1, 10):
        t = p.stroke(box(bx(d), SY + jit(3), BW, BH, skew=3), "mark", t + 0.04, speed=2600)
        t, _ = p.number(str(d), bx(d) + BW / 2 - 14, SY + 32 + jit(3), 44, "thin", t, speed=900)

    # 現在：第 9 天才交出第一件工作
    t += 0.3
    t, x = p.text(1196, 372, "現在：第", FT, t)
    t, x = p.number("9", x + 6, 379, 29, "thin", t)
    t, _ = p.text(x + 4, 372, "天才", FT, t)
    t, _ = p.text(1196, 414, "交出第一件工作", FT, t + 0.05)
    a = curve((1392, 462), (cx(9) + 4, SY - 8), bend=7, n=4)
    t = p.stroke(a, "mark", t + 0.1, speed=500)
    for hp in head(a):
        t = p.stroke(hp, "mark", t + 0.03, speed=500)

    # 三組：聽到的話 → 被拿掉的天 → 決定與待辦
    groups = [
        dict(days=[1, 2], say="第三天才拿到電腦", sx=118, sy=368, tx=261, dx=176, dy=716,
             lines=["報到前一天", "電腦備好"], key=0, who="總務", date="6/10", todo="前備齊"),
        dict(days=[4], say="不知道該問誰", sx=540, sy=344, tx=630, dx=560, dy=734,
             lines=["每位新人", "配一位夥伴"], key=("夥伴", 1), who="人資", date="6/12", todo="前排好"),
        dict(days=[6], say="文件散在五個地方", sx=838, sy=380, tx=944, dx=888, dy=708,
             lines=["文件收成", "一頁入口"], key=1, who="資訊", date="6/19", todo="前上線"),
    ]
    marks = []                          # 最後才回頭劃的螢光筆
    for g in groups:
        t += 0.45
        # 聽到的話：先寫字，再畫對話框把字包起來
        t, x1 = p.text(g["sx"] + 26, g["sy"], g["say"], FS, t)
        t = p.stroke(bubble(g["sx"], g["sy"] - 18, len(g["say"]) * FS + 52, 80 + jit(4), g["tx"]), "mark", t + 0.1, speed=1500)
        # 這幾天被拿掉：紅筆打叉
        t += 0.2
        for d in g["days"]:
            for (ax, ay, bx2, by2) in ((14, 12, BW - 14, BH - 12), (BW - 16, 14, 12, BH - 10)):
                t = p.stroke(line((bx(d) + ax + jit(4), SY + ay + jit(4)), (bx(d) + bx2 + jit(4), SY + by2 + jit(4)), amp=1.2), "red", t + 0.04, speed=900)
        # 決定：先寫字，再畫框，再補影子
        mid = sum(cx(d) for d in g["days"]) / len(g["days"])
        a = curve((mid + jit(6), SY + BH + 12), (g["dx"] + 80 + jit(8), g["dy"] - 30), bend=jit(8) + 6, n=4)
        t = p.stroke(a, "mark", t + 0.2, speed=500)
        for hp in head(a):
            t = p.stroke(hp, "mark", t + 0.03, speed=500)
        w = max(len(s) for s in g["lines"]) * FS
        for i, s in enumerate(g["lines"]):
            t, _ = p.text(g["dx"], g["dy"] + i * 44, s, FS, t + 0.05)
        bxx, byy, bw, bh = g["dx"] - 24, g["dy"] - 14, w + 48, 118
        t = p.stroke(box(bxx, byy, bw, bh), "mark", t + 0.1, speed=1600)
        t = p.stroke(line((bxx + bw + 9, byy + R.uniform(12, 18)), (bxx + bw + 9, byy + bh + 6), amp=0.8), "shadow", t + 0.05, speed=1400, layer="under")
        t = p.stroke(line((bxx + R.uniform(12, 18), byy + bh + 9), (bxx + bw + 12, byy + bh + 9), amp=0.8), "shadow", t + 0.03, speed=1400, layer="under")
        # 待辦：勾選格在行首外側，誰、什麼時候前、做完什麼
        ty = g["dy"] + 136
        t = p.stroke(box(bxx, ty + 8, 23, 23, skew=1.2, rad=(0.5, 2), ends=("over", "gap")), "thin", t + 0.15, speed=600, sharp=True)
        t, x = p.text(bxx + 36, ty, g["who"], FT, t + 0.05)
        t, x = p.number(g["date"], x + 14, ty + 7, 27, "thin", t)
        t, _ = p.text(x + 6, ty, g["todo"], FT, t)
        # 螢光筆要劃的關鍵字
        if isinstance(g["key"], tuple):
            word, li = g["key"]
            k0 = g["lines"][li].index(word)
            hx0, hx1, hy = g["dx"] + k0 * FS, g["dx"] + (k0 + len(word)) * FS, g["dy"] + li * 44
        else:
            li = g["key"]
            hx0, hx1, hy = g["dx"], g["dx"] + len(g["lines"][li]) * FS, g["dy"] + li * 44
        marks.append(line((hx0 - R.uniform(6, 10), hy + 28 + jit(2)), (hx1 + R.uniform(6, 10), hy + 23 + jit(2)), amp=1.4, step=50))

    # 結果：九天拿掉四天，剩五天
    t += 0.5
    a = curve((bx(9) + BW + 16, SY + BH / 2 + 4), (1534, SY + BH / 2 + jit(4)), bend=-7, n=4)
    t = p.stroke(a, "mark", t, speed=450)
    for hp in head(a):
        t = p.stroke(hp, "mark", t + 0.03, speed=500)
    GY = SY - 14
    t, x = p.number("5", 1568, GY, 138, "mark", t + 0.15, twice=True, speed=600)
    for dx, dy in ((0, 0), (2.6, 1.8)):
        for pts in glyph(TIAN, x + 12 + dx, GY + 22 + dy, 108, wob=1.5):
            t = p.stroke(pts, "mark", t + 0.04, speed=700)
    t, _ = p.text(1540, 722, "目標：第一週內交出", FT, t + 0.3)
    t, x = p.number("7", 1540, 773, 27, "thin", t + 0.1)
    t, _ = p.text(x + 2, 766, "月報到的新人起算", FT, t)

    # 全部寫完才回頭：螢光筆一筆一筆劃，最後把目標圈起來
    t += 0.5
    for m in marks:
        t = p.stroke(m, "hl", t, speed=420, layer="under") + 0.25
    t = p.stroke(loop(1674, GY + 76, 144, 102, turns=1.12, start=-2.3, flick=26), "redbig", t + 0.3, speed=900)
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
/* 手繪（視覺筆記）：線與數字是程式算出來的手畫線，字是手寫字型。內容為虛構。由 gen_hd.py 產生。 */
%(faces)s
.hd{position:absolute;inset:0;background:%(paper)s;color:%(ink)s;font-family:"HdHand",cursive;overflow:hidden}
.hd svg{position:absolute;inset:0;width:1920px;height:1080px}
.hd-s{fill:none;stroke:%(ink)s;stroke-opacity:.9;stroke-linecap:round;stroke-linejoin:round;mix-blend-mode:multiply}
.hd-mark{stroke-width:5.2}
.hd-thin{stroke-width:3.1}
.hd-red{stroke:%(red)s;stroke-width:5.2}
.hd-redbig{stroke:%(red)s;stroke-width:6.4}
.hd-hl{stroke:%(yel)s;stroke-width:27;stroke-linecap:butt;stroke-opacity:.72}
.hd-shadow{stroke:%(grey)s;stroke-width:11;stroke-linecap:butt;stroke-opacity:.7}
.hd-t{position:absolute;white-space:nowrap;line-height:1.2;transform-origin:0 50%%;-webkit-text-stroke:.7px currentColor}
.hd-t b{display:inline-block;font-weight:400}
.hd-t.hd-ttl{-webkit-text-stroke:2.6px currentColor}
@keyframes hd-draw{from{stroke-dashoffset:1.05}to{stroke-dashoffset:0}}
@keyframes hd-write{from{clip-path:inset(-20%% 100%% -20%% -5%%)}to{clip-path:inset(-20%% -5%% -20%% -5%%)}}
.play .hd-s{stroke-dasharray:1 3;animation:hd-draw var(--u) linear var(--d) both}
.play .hd-s.hd-still{animation:none;stroke-dasharray:none}
.play .hd-t b{animation:hd-write .09s linear var(--d) both}
"""

FILTER = ('<defs><filter id="hd-rough" x="-2%" y="-2%" width="104%" height="104%">'
          '<feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves="2" seed="4" result="n"/>'
          '<feDisplacementMap in="SourceGraphic" in2="n" scale="2.4" xChannelSelector="R" yChannelSelector="G"/></filter></defs>')


def main():
    p, total = build()
    faces, nbytes = font_faces(p.chars)
    css = CSS % {"faces": faces, "paper": PAPER, "ink": INK, "red": RED, "yel": YEL, "grey": GREY}
    out = ["<style>" + css + "</style>", '<div class="hd">',
           '<svg viewBox="0 0 1920 1080" aria-hidden="true">', FILTER, '<g filter="url(#hd-rough)">', *p.under, "</g></svg>",
           *p.texts,
           '<svg viewBox="0 0 1920 1080" aria-hidden="true"><g filter="url(#hd-rough)">', *p.strokes, "</g></svg>", "</div>"]
    (HERE / "hd.html").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"hd.html：{len(p.strokes) + len(p.under)} 筆、{len(p.texts)} 行字，動態 {total * PACE:.1f} 秒，字型 {nbytes} bytes")


if __name__ == "__main__":
    main()
