#!/usr/bin/env python3
"""產生 px.html：8bit 像素的標竿頁（2026-12-08 重做，並依獨立審查意見修正）。

像素畫的講究（做的時候逐條對照）：
  1. 整頁只有一種像素格：邏輯畫布 480×270，放大 4 倍成 1920×1080。標題是把 12 格字用 EPX 演算法
     放大成 24 格，階梯仍是 1 格一階，不是把像素放大成 2 格。
  2. 限定色盤：下面 PAL 的顏色，不用色盤以外的顏色，不用漸層；進場也不用透明度淡入。
  3. 描邊規則只有一條：所有立著的物件整圈深色描邊；亮面在左上、暗面在右下；腳下都有同方向的影子。
  4. 大面積不留白，但用有規則的花紋：草地雜點、水面波紋、草地到沙地用固定的 4×4 抖色表過渡。
  5. 文字是像素字（俐方體 11 號，12 格高）。
  6. 介面照遊戲的規矩：上方狀態列、中間地圖、下方對話框與選項游標。
  7. 動態逐格進行（steps），結果跟著主角到達才出現；畫完就靜止。

這一頁是最精緻的做法（招牌頁＝最精緻，2026-12-08 使用者決定）。簡單版可以省的：第 3 條的影子、
第 4 條的雜點、波紋與抖色（改成平塗色塊）。不能省的：單一像素格、限定色盤、像素字、遊戲介面、逐格動態。

顏色的意思固定：綠＝已過關、青＝進行中、灰＝還沒到、紅＝風險與代價、黃＝只給游標與選中的選項。

執行：python3 gen_px.py（需要 pillow、fonttools、brotli；字型來源在 vendor/cubic-11.woff2）
"""
import base64
import io
import math
import pathlib
import random

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).parent
FONT_SRC = HERE / "vendor" / "cubic-11.woff2"
W, H, Z = 480, 270, 4

PAL = {
    "K": "#14121F", "N": "#2B2A45", "n": "#454B74", "W": "#F4F1E6", "w": "#C9C4B4",
    "G": "#2F6B3A", "g": "#4C9A47", "L": "#8BCB5E", "Y": "#F6CF4A", "O": "#E08A2C",
    "R": "#D8433F", "r": "#8E2B33", "P": "#7B3F8C", "p": "#4A2A5E", "B": "#2A4FA3",
    "b": "#3F82D6", "c": "#8FD0F2", "D": "#6B4A2B", "d": "#A8763E", "s": "#D9B77A",
    "S": "#F0C8A0", "C": "#49C7C0", "M": "#6E6A7C", "m": "#9A96A8", "F": "#FF9C92",
}
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in PAL.items()}

SPR = {
    "tree": """
......GGGG......
....GGgggGGG....
...GggLLLggGG...
..GggLLLLgggGG..
..GgLLLLgggggG..
.GGgLLLggggggGG.
.GgggLggggggGGG.
.GggggggggGGGGG.
.GGgggggGGGGGGG.
..GGGGGGGGGGGG..
...GGGGGGGGGG...
.....KKDDKK.....
......KDdK......
......KDdK......
.....KKDDKK.....
""",
    "tree2": """
....GGGG....
..GGgLLgGG..
.GgLLLggGGG.
.GgLLggggGG.
GGgggggGGGGG
.GGgggGGGGG.
..GGGGGGGG..
....KDdK....
....KDdK....
...KKDDKK...
""",
    "pine": """
.....KK.....
....KLLK....
....KLgK....
...KLLggK...
...KLgggK...
..KLLgggGK..
..KLggggGK..
.KLLggggGGK.
.KLgggggGGK.
KLLgggggGGGK
KKKKgggGKKKK
....KDdK....
....KDdK....
....KKKK....
""",
    "bush": """
..GGGG..
.GgLLgG.
GgLLggGG
GggggGGG
.GGGGGG.
""",
    # 主角：側面朝右，紅披風、白上衣（河與草地都沒有的顏色），兩格走路
    "hero0": """
.....KKKKK......
....KDDDDDK.....
...KDDDDDDDK....
...KDDSSSSSK....
...KDSSSKSSK....
...KDSSSSSSK....
....KSSSSSK.....
...KKRRRRKK.....
..KRRKWWWWKK....
.KRRRKWWWWWSK...
.KRRRKWWWWWSK...
.KRRRKWWWWWKK...
.KRRRKWWWWWK....
..KRRKNNNNNK....
...KKKNNKNNK....
....KNNKKNNK....
....KNNK.KNNK...
....KNNK.KNNK...
...KDDDK.KDDDK..
...KKKKK.KKKKK..
""",
    "hero1": """
................
.....KKKKK......
....KDDDDDK.....
...KDDDDDDDK....
...KDDSSSSSK....
...KDSSSKSSK....
...KDSSSSSSK....
....KSSSSSK.....
...KKRRRRKK.....
.KKRRKWWWWKK....
KRRRRKWWWWSK....
KRRRRKWWWWSK....
.KRRRKWWWWKK....
..KRRKNNNNK.....
...KKKNNNNK.....
.....KNNNK......
.....KNNNK......
.....KNNNK......
....KDDDDK......
....KKKKKK......
""",
    "flag": """
.KK.......
.KLLLLK...
.KLLLLLLK.
.KLgLLLLLK
.KLgggLLK.
.KLgggK...
.KKKK.....
.Kw.......
.Kw.......
.Kw.......
.Kw.......
.Kw.......
KKKK......
""",
    "lock": """
..KKKKK..
.KwwwwwK.
.KwK.KwK.
.KwK.KwK.
KKKKKKKKK
KwwwwwwwK
KwwwKwwMK
KwwwKwwMK
KwwMMMMMK
KKKKKKKKK
""",
    "heart": """
.RR.RR.
RWRRRRR
RRRRRRr
.RRRRr.
..RRr..
...r...
""",
    "heart0": """
.nn.nn.
nNnnnnn
nNNNNNn
.nNNNn.
..nNn..
...n...
""",
    "glass": """
KKKKKKK
KWWWWWK
.KwwwK.
..KwK..
...K...
..KwK..
.KwWwK.
KWWWWWK
KKKKKKK
""",
    "check": """
.......K
......KL
K....KLK
LK..KLK.
KLKKLK..
.KLLK...
..KK....
""",
    "monster": """
....K......K....
...KRK....KRK...
...KRRKKKKRRK...
..KRRRRRRRRRRK..
.KRRWWRRRRWWRRK.
.KRRWKRRRRWKRRK.
.KRRRRRRRRRRRrK.
.KRRRKKKKKKRRrK.
.KRRKWKWKWKRRrK.
.KRRRKKKKKKRrrK.
.KRRRRRRRRRrrrK.
..KRRRRRRrrrrK..
..KRKKRrrrKKrK..
.KRK..KrrK..KrK.
.KK...KKKK...KK.
""",
    # 卡在橋缺口裡的小怪：跟對話框那隻是同一隻
    "imp": """
..K......K..
.KRK....KRK.
.KRRKKKKRRK.
KRRWKRRWKRRK
KRRRRRRRRRRK
KRRKWKWKRRrK
KRRRKKKKRrrK
.KRRRRRRrrK.
..KKKKKKKK..
""",
    "bang": """
.KKKKKKK.
KWWWWWWWK
KWWWRWWWK
KWWWRWWWK
KWWWRWWWK
KWWWWWWWK
KWWWRWWWK
KWWWWWWWK
.KKKWKKK.
...KWK...
....K....
""",
    "hut": """
.......KK.....KK.
......KOOK....KwK
.....KOOOOK...KwK
....KOOOOOOK..KwK
...KOOOOOOOOKKKwK
..KOOOOOOOOOOdKKK
.KOOOOOOOOOOOOdK.
KKKKKKKKKKKKKKKK.
.KWWWWWWWWWWWwK..
.KWKKKWWWKKKWwK..
.KWKcKWWWKdKWwK..
.KWKKKWWWKdKWwK..
.KWWWWWWWKdKWwK..
.KKKKKKKKKKKKKK..
""",
    "hut2": """
.......KK........
......KRRK.......
.....KRRRRK......
....KRRRRRRK.....
...KRRRRRRRRK....
..KRRRRRRRRRRrK..
.KRRRRRRRRRRRRrK.
KKKKKKKKKKKKKKKK.
.KWWWWWWWWWWWwK..
.KWKKKWWWKKKWwK..
.KWKdKWWWKcKWwK..
.KWKdKWWWKKKWwK..
.KWKdKWWWWWWWwK..
.KKKKKKKKKKKKKK..
""",
    "rock": """
..KKK..
.KmmMK.
KmmMMMK
KKKKKKK
""",
    "tuft": """
L.L
gLg
""",
    "cursor": """
YK...
YYK..
YYYK.
YYYYK
YYYK.
YYK..
YK...
""",
}
OUTLINED = ("tree", "tree2", "bush")       # 描邊規則：補成整圈深色邊
STANDING = ("tree", "tree2", "pine", "bush", "hut", "hut2", "rock")


def sprite(name):
    rows = [list(r) for r in SPR[name].strip("\n").split("\n")]
    if name in OUTLINED:
        h, w = len(rows), len(rows[0])
        src = [r[:] for r in rows]
        for y in range(h):
            for x in range(w):
                if src[y][x] == ".":
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < w and 0 <= ny < h) or src[ny][nx] == ".":
                        rows[y][x] = "K"
    return rows


class Canvas:
    def __init__(self, w, h, fill=None):
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0) if fill is None else RGB[fill] + (255,))
        self.px = self.im.load()
        self.w, self.h = w, h
        self.key = {}

    def dot(self, x, y, k):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = RGB[k] + (255,)
            self.key[(x, y)] = k

    def at(self, x, y):
        return self.key.get((x, y))

    def rect(self, x, y, w, h, k):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.dot(i, j, k)

    def frame(self, x, y, w, h, fill="K", edge="W", inner="n"):
        """遊戲視窗的框：外圈深色、白邊、內側一圈細線，四角各缺一格。"""
        self.rect(x, y, w, h, "K")
        self.rect(x + 1, y + 1, w - 2, h - 2, edge)
        self.rect(x + 2, y + 2, w - 4, h - 4, fill)
        for cx, cy in ((x + 1, y + 1), (x + w - 2, y + 1), (x + 1, y + h - 2), (x + w - 2, y + h - 2)):
            self.dot(cx, cy, "K")
        if inner:
            for i in range(x + 4, x + w - 4):
                self.dot(i, y + 3, inner); self.dot(i, y + h - 4, inner)
            for j in range(y + 4, y + h - 4):
                self.dot(x + 3, j, inner); self.dot(x + w - 4, j, inner)

    def shadow(self, x, y, w):
        """腳下的影子：往右下偏一格，草地上用深綠、沙地上用棕。"""
        for j, (a, b) in enumerate(((1, w), (2, w + 1), (4, w))):
            for i in range(x + a, x + b):
                u = self.at(i, y + j)
                if u in ("g", "L"):
                    self.dot(i, y + j, "G")
                elif u in ("s", "w"):
                    self.dot(i, y + j, "d")

    def put(self, name, x, y, scale=1):
        rows = sprite(name)
        if name in STANDING:
            self.shadow(x, y + len(rows) - 2, len(rows[0]))
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ".":
                    if scale == 1:
                        self.dot(x + i, y + j, ch)
                    else:
                        self.rect(x + i * scale, y + j * scale, scale, scale, ch)

    def png(self, zoom=Z):
        im = self.im.resize((self.w * zoom, self.h * zoom), Image.NEAREST)
        buf = io.BytesIO()
        im.save(buf, "PNG", optimize=True)
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


# ---------- 字型 ----------
TITLE = "新訂位系統上線：闖關進度"
LINE = "卡關：測試還剩 30%，測試機少 2 台"
TEXTS = [TITLE, LINE, "預算剩60%完成23/34項離上線12天", "1需求2開發3測試0%10%20%30%40%50%60%70%4上線",
         "尖峰日3倍量20天後", "借2台，照期上線預算少1顆心延5天上線離尖峰日剩3天"]
FONT = TTFont(str(FONT_SRC))
ADV, CMAP = FONT["hmtx"], FONT.getBestCmap()
assert all(ord(ch) in CMAP for t in TEXTS for ch in t), "字型缺字"


def text_w(s):
    """文字在 12 格字級下的寬度（格）。"""
    return round(sum(ADV[CMAP[ord(ch)]][0] for ch in s) * 12 / FONT["head"].unitsPerEm)


def font_data_uri():
    chars = "".join(sorted(set("".join(TEXTS) + " 0123456789%/:")))
    opt = subset.Options()
    opt.flavor = "woff2"
    opt.layout_features = []
    opt.name_IDs = [0, 1, 2]
    opt.drop_tables += ["FFTM"]
    f = TTFont(str(FONT_SRC))
    sub = subset.Subsetter(opt)
    sub.populate(text=chars)
    sub.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    return "data:font/woff2;base64," + base64.b64encode(buf.getvalue()).decode(), len(buf.getvalue())


def title_mask():
    """標題：12 格字先畫成黑白點陣，再用 EPX（Scale2x）放大成 24 格，階梯維持 1 格一階。"""
    f = TTFont(str(FONT_SRC)); f.flavor = None
    buf = io.BytesIO(); f.save(buf); buf.seek(0)
    font = ImageFont.truetype(buf, 12)
    im = Image.new("1", (text_w(TITLE) + 4, 16), 0)
    d = ImageDraw.Draw(im); d.fontmode = "1"
    d.text((0, 0), TITLE, font=font, fill=1)
    im = im.crop(im.getbbox())
    w, h = im.size; p = im.load()
    g = lambda x, y: p[x, y] if 0 <= x < w and 0 <= y < h else 0
    out = [[0] * (w * 2) for _ in range(h * 2)]
    for y in range(h):
        for x in range(w):
            P, A, B, C, D = g(x, y), g(x, y - 1), g(x + 1, y), g(x - 1, y), g(x, y + 1)
            e = [P, P, P, P]
            if C == A and C != D and A != B: e[0] = A
            if A == B and A != C and B != D: e[1] = B
            if D == C and D != B and C != A: e[2] = C
            if B == D and B != A and D != C: e[3] = D
            out[y * 2][x * 2], out[y * 2][x * 2 + 1], out[y * 2 + 1][x * 2], out[y * 2 + 1][x * 2 + 1] = e
    return out


# ---------- 地圖的座標 ----------
MAP_Y0, MAP_Y1 = 64, 206
BRIDGE_Y, PLANK_W, PLANK_H, PLANK_N, PLANK_X0, BUILT = 126, 8, 18, 10, 221, 7
BMID = BRIDGE_Y + PLANK_H // 2
START, N1, N2, N4, GATE = (46, 180), (88, 164), (164, 128), (356, 172), (432, 160)
ROUTE_A = [START, N1, (128, 154), N2, (196, 130), (PLANK_X0, BMID)]
ROUTE_B = [(PLANK_X0 + PLANK_W * PLANK_N, BMID), (326, 150), N4, (396, 174), GATE]
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def river_c(y):
    return 261 + round(9 * math.sin((y - 60) / 21))


def spline(pts, n=14):
    """Catmull-Rom：讓路是彎的，不是折線。"""
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(
                0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t
                       + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in (0, 1)))
    out.append(pts[-1])
    return out


def blob(cv, x, y, r, k):
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            if i * i + j * j <= r * r + 1:
                cv.dot(round(x) + i, round(y) + j, k)


def pad(cv, c, k="s"):
    x, y = c
    for j in range(-5, 6):
        for i in range(-8, 9):
            d = (i / 8) ** 2 + (j / 5) ** 2
            if d <= 1.0:
                cv.dot(x + i, y + j, "K" if d > 0.72 else k)


def mountain(cv, cx, base, w, h, seed):
    """山：不規則輪廓、三階明暗、稜線、鋸齒雪線，山腳有碎石與影子接地。"""
    rnd = random.Random(seed)
    left, right, l, r = [], [], 0.0, 0.0
    for j in range(h + 1):
        l += (w / 2) / h * (1 + 0.5 * math.sin(j / 3.1 + seed)) * rnd.choice((0.6, 1, 1, 1.5))
        r += (w / 2) / h * (1 + 0.5 * math.sin(j / 2.7 + seed * 2)) * rnd.choice((0.6, 1, 1, 1.5))
        left.append(round(l)); right.append(round(r))
    for j in range(h + 1):
        y = base - h + j
        ridge = round(1.6 * math.sin(j / 4 + seed) + j * 0.12)
        for x in range(cx - left[j], cx + right[j] + 1):
            i = x - cx
            edge = x in (cx - left[j], cx + right[j]) or (j > 0 and (i < -left[j - 1] or i > right[j - 1]))
            lit = i < ridge
            if edge:
                k = "K"
            elif j < h * 0.3 + (x * 3 + seed) % 3:
                k = "W" if lit else "w"
            elif i == ridge:
                k = "M"
            elif lit:
                k = "w" if (x + 2 * j + seed) % 11 == 0 else "m"
            else:
                k = "n" if (x - j + seed) % 7 == 0 else "M"
            cv.dot(x, y, k)
    for x in range(cx - left[h] - 1, cx + right[h] + 5):          # 山腳的影子
        u = cv.at(x, base + 1)
        if u in ("g", "L", "s", "w"):
            cv.dot(x, base + 1, "G" if u in ("g", "L") else "d")
    for _ in range(4):                                             # 山腳的碎石
        cv.put("rock", cx + rnd.randrange(-left[h], max(-left[h] + 1, right[h] - 4)), base - 1 + rnd.randrange(0, 3))


def castle(cv, x, y):
    """魔王城：兩座塔樓、城垛、拱門、紅旗。x,y 是左上角，寬 40 高 46。"""
    cv.shadow(x + 2, y + 44, 40)
    cv.rect(x + 6, y + 18, 28, 28, "K"); cv.rect(x + 7, y + 19, 26, 26, "P")
    cv.rect(x + 20, y + 19, 13, 26, "p")
    for tx in (x, x + 28):
        cv.rect(tx, y + 8, 12, 38, "K"); cv.rect(tx + 1, y + 9, 10, 36, "P"); cv.rect(tx + 7, y + 9, 4, 36, "p")
        for i in (0, 4, 8):
            cv.rect(tx + i, y + 4, 4, 5, "K"); cv.rect(tx + i + 1, y + 5, 2, 4, "P")
        cv.rect(tx + 4, y + 16, 4, 6, "K"); cv.rect(tx + 5, y + 17, 2, 4, "Y")
    for i in range(8, 32, 6):
        cv.rect(x + i, y + 14, 4, 5, "K"); cv.rect(x + i + 1, y + 15, 2, 4, "P")
    cv.rect(x + 14, y + 30, 12, 16, "K"); cv.rect(x + 15, y + 32, 10, 14, "N")
    cv.rect(x + 16, y + 31, 8, 1, "N")
    for i in (17, 20, 23):
        cv.rect(x + i, y + 33, 1, 13, "K")
    cv.rect(x + 19, y - 8, 1, 26, "K"); cv.rect(x + 20, y - 8, 1, 26, "w")
    cv.rect(x + 21, y - 8, 11, 8, "K"); cv.rect(x + 21, y - 7, 10, 6, "R"); cv.rect(x + 21, y - 3, 10, 2, "r")
    cv.rect(x + 9, y + 24, 3, 4, "K"); cv.rect(x + 28, y + 24, 3, 4, "K")


def plank(cv, x, y):
    cv.rect(x, y, PLANK_W, PLANK_H, "K"); cv.rect(x + 1, y + 1, PLANK_W - 2, PLANK_H - 2, "d")
    cv.rect(x + 1, y + 1, 1, PLANK_H - 2, "s"); cv.rect(x + PLANK_W - 2, y + 1, 1, PLANK_H - 2, "D")
    cv.rect(x + 2, y + 6, PLANK_W - 4, 1, "D"); cv.rect(x + 2, y + 12, PLANK_W - 4, 1, "D")
    cv.dot(x + 3, y + 2, "K"); cv.dot(x + 3, y + PLANK_H - 3, "K")


def label(cv, cx, y, s, extra=0, up=False, lines=1):
    """名牌：對齊節點置中，帶一個小尖角指向節點。回傳文字左上角與牌子的寬高。"""
    w = max(text_w(t) for t in s.split("|")) + 8 + extra
    h = 4 + 13 * lines + (lines - 1)
    x = cx - w // 2
    cv.rect(x, y, w, h, "K"); cv.rect(x + 1, y + 1, w - 2, h - 2, "W"); cv.rect(x + 2, y + 2, w - 4, h - 4, "K")
    for px_, py_ in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)):
        cv.px[px_, py_] = (0, 0, 0, 0)
    for j in range(3):                         # 尖角：朝上或朝下
        yy = y - 1 - j if up else y + h - 1 + j
        for i in range(-(2 - j), 3 - j):
            cv.dot(cx + i, yy, "W" if abs(i) == 2 - j else "K")
    return x + 4, y + 2, w, h


def build_scene():
    rnd = random.Random(7)
    cv = Canvas(W, H, "K")
    # 草地：底色加深淺兩種雜點
    cv.rect(0, MAP_Y0, W, MAP_Y1 - MAP_Y0, "g")
    for _ in range(1300):
        x, y = rnd.randrange(W), rnd.randrange(MAP_Y0, MAP_Y1)
        cv.dot(x, y, "G" if rnd.random() < 0.55 else "L")
    # 河東往山腳從草地過渡到沙地：固定的 4×4 抖色表，不用亂數
    for y in range(MAP_Y0, MAP_Y1):
        for x in range(296, W):
            t = (x - 318) / 110 + (118 - y) / 190 + 0.05 * math.sin(y / 8)
            if t * 16 > BAYER[y % 4][x % 4]:
                cv.dot(x, y, "w" if (t - 1) * 16 > BAYER[(y + 2) % 4][(x + 1) % 4] + 6 else "s")
    # 河：沙岸、深淺水、波紋
    for y in range(MAP_Y0, MAP_Y1):
        c = river_c(y)
        for x in range(c - 30, c + 31):
            d = abs(x - c)
            k = "s" if d >= 28 else "c" if d >= 26 else "B" if d < 12 and (x + y // 2) % 9 < 5 else "b"
            cv.dot(x, y, k)
        cv.dot(c - 31, y, "D"); cv.dot(c + 31, y, "D")
    for _ in range(60):
        y = rnd.randrange(MAP_Y0 + 2, MAP_Y1 - 2); x = river_c(y) + rnd.randrange(-22, 20)
        for i in range(rnd.choice((3, 4, 5))):
            cv.dot(x + i, y, "c")
        cv.dot(x + 1, y + 1, "W")
    # 路：彎的，邊緣深一階並帶一點起伏
    path = []
    for route in (ROUTE_A, ROUTE_B):
        pts = spline(route); path += pts
        for x, y in pts:
            blob(cv, x, y, 4, "D")
    for route in (ROUTE_A, ROUTE_B):
        for i, (x, y) in enumerate(spline(route)):
            blob(cv, x + (1 if i % 5 == 0 else 0), y + (1 if i % 7 == 0 else 0), 3 if i % 4 else 2, "s")
    for i, (x, y) in enumerate(path):
        if i % 3 == 0:
            cv.dot(round(x) + rnd.randrange(-2, 3), round(y) + rnd.randrange(-2, 3), "d")
    # 橋：兩端的樁、已鋪那一段的繩；缺的三格用虛線框，繩在缺口前垂下來（斷的）
    x1 = PLANK_X0 + PLANK_W * BUILT
    for x in range(PLANK_X0 - 2, x1):
        cv.dot(x, BRIDGE_Y - 1, "K"); cv.dot(x, BRIDGE_Y + PLANK_H, "K")
    for j in range(5):
        cv.dot(x1 + (j > 2), BRIDGE_Y - 1 + j, "K"); cv.dot(x1 + (j > 2), BRIDGE_Y + PLANK_H - j, "K")
    for i in range(BUILT, PLANK_N):
        x = PLANK_X0 + i * PLANK_W
        for j in range(PLANK_H):
            if j % 3 != 2:
                cv.dot(x, BRIDGE_Y + j, "W"); cv.dot(x + PLANK_W - 1, BRIDGE_Y + j, "W")
        for k in range(PLANK_W):
            if k % 3 != 2:
                cv.dot(x + k, BRIDGE_Y, "W"); cv.dot(x + k, BRIDGE_Y + PLANK_H - 1, "W")
    for x in (PLANK_X0 - 5, PLANK_X0 + PLANK_W * PLANK_N + 2):
        cv.rect(x, BRIDGE_Y - 5, 3, PLANK_H + 10, "K"); cv.rect(x + 1, BRIDGE_Y - 4, 1, PLANK_H + 8, "d")
    pad(cv, N1); pad(cv, N2); pad(cv, N4, "w")
    # 山與魔王城：山在城的左後方，不被名牌蓋住
    for cx, w, h, seed in ((310, 40, 28, 3), (370, 36, 26, 5), (340, 54, 46, 1)):
        mountain(cv, cx, MAP_Y0 + h + 4, w, h, seed)
    castle(cv, 412, 112)
    # 名牌（牌子畫在底圖，文字用網頁文字疊上去）
    lb = {
        "n1": label(cv, N1[0], N1[1] - 40, "1 需求", extra=10),
        "n2": label(cv, N2[0], N2[1] - 40, "2 開發", extra=10),
        "n3": label(cv, PLANK_X0 + PLANK_W * 5, BRIDGE_Y + PLANK_H + 8, "3 測試 70%", up=True),
        "n4": label(cv, N4[0], N4[1] - 38, "4 上線", extra=11),
        "boss": label(cv, 432, 68, "尖峰日 3 倍量|20 天後", lines=2),
    }
    rects = [(x - 6, y - 4, w + 8, h + 10) for x, y, w, h in lb.values()]

    def clear(x, y, w, h, margin=9):
        if any(abs(x + w / 2 - px_) < w / 2 + margin and abs(y + h - 3 - py_) < margin + 3 for px_, py_ in path):
            return False
        if any(x < rx + rw and x + w > rx and y < ry + rh and y + h > ry for rx, ry, rw, rh in rects):
            return False
        return not (river_c(y + h) - 36 < x + w and x < river_c(y + h) + 36)

    things = [("hut", 6, 150), ("hut2", 24, 164), ("hut", 2, 182)]              # 起點的小村
    occupied = [(0, 144, 46, 56), (370, 64, 110, 100), (296, 64, 110, 56)]
    groves = (((10, 122, 66, 96), 12), ((96, 222, 166, 188), 9), ((112, 214, 66, 100), 9), ((30, 70, 104, 132), 3))
    for (x0, x1_, y0, y1), n in groves:                                          # 樹聚成幾片林子
        placed = 0
        for _ in range(400):
            if placed >= n:
                break
            name = "tree2" if rnd.random() < 0.35 else "tree"
            w0, h0 = len(sprite(name)[0]), len(sprite(name))
            x, y = rnd.randrange(x0, x1_), rnd.randrange(y0, y1)
            if not clear(x, y, w0, h0) or any(abs(x - ox) < 13 and abs(y - oy) < 9 for _, ox, oy in things):
                continue
            if any(x < ox + ow and x + w0 > ox and y < oy + oh and y + h0 > oy for ox, oy, ow, oh in occupied):
                continue
            things.append((name, x, y)); placed += 1
    for x, y in ((300, 176), (318, 186), (336, 122), (398, 186), (446, 182), (464, 188), (302, 108)):
        if clear(x, y, 12, 14, 7):
            things.append(("pine", x, y))
    for x, y in ((150, 160), (60, 120), (226, 160), (130, 112), (312, 150), (372, 196), (430, 196)):
        if clear(x, y, 8, 5, 6):
            things.append(("bush", x, y))
    for _ in range(40):
        x, y = rnd.randrange(4, 226), rnd.randrange(MAP_Y0 + 4, MAP_Y1 - 4)
        if clear(x, y, 3, 2, 5):
            cv.put("tuft", x, y)
    for _ in range(26):
        x, y = rnd.randrange(4, 226), rnd.randrange(MAP_Y0 + 4, MAP_Y1 - 4)
        if clear(x, y, 1, 2, 5):
            cv.dot(x, y, "Y" if rnd.random() < 0.5 else "W"); cv.dot(x, y + 1, "G")
    for name, x, y in sorted(things, key=lambda t: t[2] + len(sprite(t[0]))):
        cv.put(name, x, y)
    # 上方：標題列與狀態列的框
    cv.rect(0, 0, W, MAP_Y0 - 2, "K"); cv.rect(0, MAP_Y0 - 2, W, 1, "W"); cv.rect(0, MAP_Y0 - 1, W, 1, "K")
    mask = title_mask()
    for j, row in enumerate(mask):
        for i, v in enumerate(row):
            if v:
                cv.dot(12 + i, 5 + j, "W")
    hud = (12, 166, 320)
    for x in hud:
        cv.frame(x, 34, 148, 24, fill="N", inner=None)
    # 下方：分隔線與對話框
    cv.rect(0, MAP_Y1, W, 1, "K"); cv.rect(0, MAP_Y1 + 1, W, 1, "W"); cv.rect(0, MAP_Y1 + 2, W, H - MAP_Y1 - 2, "K")
    cv.frame(12, 211, 456, 55, fill="N")
    cv.rect(20, 218, 40, 40, "K"); cv.rect(21, 219, 38, 38, "W"); cv.rect(22, 220, 36, 36, "p")
    cv.put("monster", 24, 223, 2)
    return cv, lb, hud


def layer(name, frames=None):
    rows = sprite(frames[0] if frames else name)
    w, h = len(rows[0]), len(rows)
    n = len(frames) if frames else 1
    cv = Canvas(w * n, h)
    for i, nm in enumerate(frames or [name]):
        cv.put(nm, i * w, 0)
    return cv.png(), w, h


def bar_png():
    """完成條：四段對應四關（滿、滿、七成、空），跟橋的七成是同一件事。"""
    cv = Canvas(55, 10)
    for i, fill in enumerate((11, 11, 8, 0)):
        x = i * 14
        cv.rect(x, 0, 13, 10, "K"); cv.rect(x + 1, 1, 11, 8, "n")
        if fill:
            cv.rect(x + 1, 1, fill, 8, "C"); cv.rect(x + 1, 1, 1, 8, "c")
    return cv.png(), 55, 10


def hearts_png():
    cv = Canvas(43, 6)
    for i in range(5):
        cv.put("heart" if i < 3 else "heart0", i * 9, 0)
    return cv.png(), 43, 6


def main():
    for k in SPR:
        rows = sprite(k)
        assert len({len(r) for r in rows}) == 1, f"{k} 每一列要一樣寬"
        assert all(ch == "." or ch in PAL for r in rows for ch in r), f"{k} 用了色盤以外的字元"
    cv, lb, hud = build_scene()
    bg = cv.png()
    pl = Canvas(PLANK_W, PLANK_H); plank(pl, 0, 0); plank_png = pl.png()
    flag_png, fw, _ = layer("flag")
    hero_png, hw, hh = layer("hero0", frames=["hero0", "hero1"])
    cur_png, cw, _ = layer("cursor")
    bang_png, bw, _ = layer("bang")
    imp_png, iw, _ = layer("imp")
    lock_png, lw, _ = layer("lock")
    chk_png, kw, _ = layer("check")
    glass_png, gw, _ = layer("glass")
    barp, barw, _ = bar_png()
    hrt, hrw, _ = hearts_png()
    font_uri, font_bytes = font_data_uri()

    def px(v):
        return f"{v * Z}px"

    def txt(cls, x, y, s):
        return f'<div class="tx {cls}" style="left:{px(x)};top:{px(y)}">{s}</div>'

    def img(cls, src, x, y, w, style=""):
        return f'<img class="{cls}" style="left:{px(x)};top:{px(y)};width:{px(w)};{style}" src="{src}" alt="">'

    # ---- 時間表（秒）：狀態列 → 主角一關一關走 → 到了才出結果 → 橋板一塊一塊鋪 → 卡點 → 對話逐字 → 選項 ----
    T_HUD = (0.2, 0.8, 1.4)

    def foot(p):
        return (p[0] - 8, p[1] - 19)

    def plank_c(i):
        return (PLANK_X0 + i * PLANK_W + PLANK_W // 2, BMID + 6)

    t = 2.1
    keys = [(t, foot(START))]
    t += 1.3; keys.append((t, foot(N1))); t_n1 = t
    t += 0.5; keys.append((t, foot(N1)))
    t += 0.6; keys.append((t, foot(ROUTE_A[2])))
    t += 0.8; keys.append((t, foot(N2))); t_n2 = t
    t += 0.5; keys.append((t, foot(N2)))
    t += 0.4; keys.append((t, foot(ROUTE_A[4])))
    t += 0.5; keys.append((t, foot((PLANK_X0 - 6, BMID + 6)))); t_head = t
    t_plank = [t_head + 0.3 + 0.36 * i for i in range(BUILT)]
    for i in range(BUILT):
        keys.append((t_plank[i] + 0.1, keys[-1][1]))
        keys.append((t_plank[i] + 0.34, foot(plank_c(i))))
    t_stop = keys[-1][0]
    t0, dur = keys[0][0], keys[-1][0] - keys[0][0]
    hx, hy = keys[-1][1]
    walk = "".join(
        f"{(tt - t0) / dur * 100:.2f}%{{transform:translate({(x - hx) * Z}px,{(y - hy) * Z}px)}}" for tt, (x, y) in keys)
    t_bang, t_boss, t_say = t_stop + 0.4, t_stop + 0.9, t_stop + 1.4
    chars = ""
    for i, c in enumerate(LINE):
        cls = ' class="r"' if i < 3 else ""
        chars += f'<span{cls} style="--d:{t_say + i * 0.075:.2f}s">{"&nbsp;" if c == " " else c}</span>'
    t_opt = t_say + len(LINE) * 0.075 + 0.4
    pct = ""
    for k in range(BUILT):
        a = t_head if k == 0 else t_plank[k - 1]
        pct += f'<span class="pc" style="--d:{a:.2f}s;--l:{t_plank[k] - a:.2f}s">{k * 10}%</span>'
    planks = "".join(
        img("pk", plank_png, PLANK_X0 + i * PLANK_W, BRIDGE_Y, PLANK_W, f"--d:{t_plank[i]:.2f}s") for i in range(BUILT))
    gapx = PLANK_X0 + PLANK_W * BUILT + (PLANK_W * (PLANK_N - BUILT) - iw) // 2
    off3 = text_w("3 測試 ")
    html = f"""<style>
/* 8bit 像素（標竿頁）：整頁畫在 480×270 的像素格上再放大 4 倍；文字是像素字。由 gen_px.py 產生，內容為虛構。 */
@font-face{{font-family:"DeckPixel";src:url("{font_uri}") format("woff2");font-display:block}}
.px{{position:absolute;inset:0;background:{PAL['K']};overflow:hidden;font-family:"DeckPixel","Noto Sans TC",monospace;color:{PAL['W']}}}
.px img{{position:absolute;display:block;max-width:none}}
.px .bg{{left:0;top:0;width:1920px;height:1080px}}
.px .tx{{position:absolute;font-size:48px;line-height:48px;white-space:nowrap}}
.px .sr{{position:absolute;left:0;top:0;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}}
.px .y{{color:{PAL['Y']}}}.px .r{{color:{PAL['F']}}}.px .g{{color:{PAL['L']}}}.px .cy{{color:{PAL['c']}}}.px .dim{{color:{PAL['w']}}}
.px .hero{{position:absolute;left:{px(hx)};top:{px(hy)};width:{px(hw)};height:{px(hh)};background:url("{hero_png}") 0 0/{px(hw * 2)} {px(hh)} no-repeat}}
.px .pc{{position:absolute;left:{px(off3)};top:0;visibility:hidden}}
.px .pc.p7{{visibility:visible}}
/* 動態：全部逐格出現，不用透明度。結果跟著主角到達才出現。 */
@keyframes px-show{{from{{visibility:hidden}}to{{visibility:visible}}}}
@keyframes px-on{{0%,100%{{visibility:visible}}}}
@keyframes px-rise{{0%{{transform:translateY({6 * Z}px);visibility:hidden}}1%{{visibility:visible}}100%{{transform:none;visibility:visible}}}}
@keyframes px-fall{{0%{{transform:translateY(-{6 * Z}px);visibility:hidden}}1%{{visibility:visible}}100%{{transform:none;visibility:visible}}}}
@keyframes px-walk{{{walk}}}
@keyframes px-step{{to{{background-position:-{px(hw * 2)} 0}}}}
@keyframes px-blink{{0%,49%{{visibility:visible}}50%,100%{{visibility:hidden}}}}
@keyframes px-g{{from{{color:{PAL['w']}}}to{{color:{PAL['L']}}}}}
@keyframes px-c{{from{{color:{PAL['w']}}}to{{color:{PAL['c']}}}}}
@keyframes px-r{{from{{color:{PAL['w']}}}to{{color:{PAL['F']}}}}}
.play .px .h1{{animation:px-show .01s {T_HUD[0]}s both}}
.play .px .h2{{animation:px-show .01s {T_HUD[1]}s both}}
.play .px .h3{{animation:px-show .01s {T_HUD[2]}s both}}
.play .px .hero{{animation:px-walk {dur:.2f}s linear {t0}s both,px-step .3s steps(2) {t0}s {round(dur / 0.3)}}}
.play .px .f1{{animation:px-rise .4s steps(4) {t_n1:.2f}s both}}
.play .px .f2{{animation:px-rise .4s steps(4) {t_n2:.2f}s both}}
.play .px .t1{{animation:px-g .01s {t_n1 + .3:.2f}s both}}.play .px .k1{{animation:px-show .01s {t_n1 + .3:.2f}s both}}
.play .px .t2{{animation:px-g .01s {t_n2 + .3:.2f}s both}}.play .px .k2{{animation:px-show .01s {t_n2 + .3:.2f}s both}}
.play .px .t3{{animation:px-c .01s {t_head:.2f}s both}}
.play .px .pc{{animation:px-on var(--l) linear var(--d)}}
.play .px .pc.p7{{animation:px-show .01s {t_plank[-1]:.2f}s both}}
.play .px .pk{{animation:px-fall .3s steps(3) var(--d) both}}
.play .px .bang,.play .px .imp{{animation:px-show .01s {t_bang:.2f}s both,px-blink .3s steps(1) {t_bang:.2f}s 2}}
.play .px .tb{{animation:px-r .01s {t_boss:.2f}s both}}
.play .px .say span{{animation:px-show .01s var(--d) both}}
.play .px .o1{{animation:px-show .01s {t_opt:.2f}s both}}
.play .px .c1{{animation:px-show .01s {t_opt + .35:.2f}s both}}
.play .px .o2{{animation:px-show .01s {t_opt + .8:.2f}s both}}
.play .px .c2{{animation:px-show .01s {t_opt + 1.15:.2f}s both}}
.play .px .cur{{animation:px-show .01s {t_opt + 1.6:.2f}s both,px-blink .5s steps(1) {t_opt + 1.6:.2f}s 3}}
</style>
<div class="px">
  <img class="bg" src="{bg}" alt="俯視的闖關地圖：起點的小村、森林、一條河、搭到七成的橋、山腳上鎖的關卡與魔王城">
  <div class="sr">{TITLE}</div>
  {txt('h1', hud[0] + 6, 40, '預算剩')}{img('h1', hrt, hud[0] + 48, 43, hrw)}{txt('h1', hud[0] + 98, 40, '60%')}
  {txt('h2', hud[1] + 6, 40, '完成')}{img('h2', barp, hud[1] + 33, 41, barw)}{txt('h2', hud[1] + 92, 40, '23/34 項')}
  {txt('h3', hud[2] + 6, 40, '離上線')}{img('h3', glass_png, hud[2] + 48, 41, gw)}{txt('h3', hud[2] + 62, 40, '12 天')}
  {txt('g t1', lb['n1'][0], lb['n1'][1], '1 需求')}{img('k1', chk_png, lb['n1'][0] + text_w('1 需求') + 2, lb['n1'][1] + 2, kw)}
  {txt('g t2', lb['n2'][0], lb['n2'][1], '2 開發')}{img('k2', chk_png, lb['n2'][0] + text_w('2 開發') + 2, lb['n2'][1] + 2, kw)}
  {txt('cy t3', lb['n3'][0], lb['n3'][1], '3 測試 ' + pct + '<span class="pc p7">70%</span>')}
  {txt('dim', lb['n4'][0], lb['n4'][1], '4 上線')}{img('lk', lock_png, lb['n4'][0] + text_w('4 上線') + 2, lb['n4'][1] + 1, lw)}
  {txt('r tb', lb['boss'][0], lb['boss'][1], '尖峰日 3 倍量')}{txt('r tb', lb['boss'][0], lb['boss'][1] + 14, '20 天後')}
  {img('f1', flag_png, N1[0] + 6, N1[1] - 15, fw)}{img('f2', flag_png, N2[0] + 6, N2[1] - 15, fw)}
  {planks}
  {img('imp', imp_png, gapx, BMID - 3, iw)}
  <div class="hero"></div>
  {img('bang', bang_png, hx + 4, hy - 12, bw)}
  {txt('say', 70, 216, chars)}
  {img('cur', cur_png, 70, 235, cw)}
  {txt('o1 y', 80, 232, '借 2 台，照期上線')}{txt('c1 r', 80, 248, '預算少 1 顆心')}
  {txt('o2', 272, 232, '延 5 天上線')}{txt('c2 r', 272, 248, '離尖峰日剩 3 天')}
</div>
"""
    (HERE / "px.html").write_text(html, encoding="utf-8")
    print("px.html written", f"{len(html) // 1024} KB，字型子集 {font_bytes // 1024} KB，動態全長約 {t_opt + 3.1:.1f} 秒")


if __name__ == "__main__":
    main()
