#!/usr/bin/env python3
"""產生 px.html：8bit 像素的標竿頁（2026-12-08 重做）。

像素畫的講究（做的時候逐條對照）：
  1. 整頁只有一種像素格：邏輯畫布 480×270，放大 4 倍成 1920×1080，沒有半格、沒有混用大小。
  2. 限定色盤：下面 PAL 的 22 色，不用色盤以外的顏色，不用漸層。
  3. 物件有深色描邊與受光面：亮面在左上、暗面在右下。
  4. 大面積不留白：草地有草叢與花，水面有波紋，岩地有碎石。
  5. 文字也是像素字（俐方體 11 號，12 格高），大小是 12 格或 24 格。
  6. 介面照遊戲的規矩：上方狀態列、中間地圖、下方對話框與選項游標。
  7. 動態用逐格的方式走（steps），角色有兩格走路動作。

執行：python3 gen_px.py（需要 pillow、fonttools、brotli；字型來源在 vendor/cubic-11.woff2）
"""
import base64
import io
import math
import pathlib
import random

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

HERE = pathlib.Path(__file__).parent
FONT_SRC = HERE / "vendor" / "cubic-11.woff2"
W, H, Z = 480, 270, 4

PAL = {
    "K": "#14121F", "N": "#2B2A45", "n": "#454B74", "W": "#F4F1E6", "w": "#C9C4B4",
    "G": "#2F6B3A", "g": "#4C9A47", "L": "#8BCB5E", "Y": "#F6CF4A", "O": "#E08A2C",
    "R": "#D8433F", "r": "#8E2B33", "P": "#7B3F8C", "p": "#4A2A5E", "B": "#2A4FA3",
    "b": "#3F82D6", "c": "#8FD0F2", "D": "#6B4A2B", "d": "#A8763E", "s": "#D9B77A",
    "S": "#F0C8A0", "C": "#49C7C0", "M": "#6E6A7C", "m": "#9A96A8",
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
.GGgggggGGGGGGK.
..GGGGGGGGGGGK..
...KGGGGGGGKK...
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
GGgggggGGGGK
.GGgggGGGGK.
..KGGGGGKK..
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
    "hero0": """
.....KKKK.....
....KCCCCK....
...KCCCCCCK...
..KCCCCCCCCK..
..KCSSSSSSCK..
..KSSKSSKSSK..
..KSSKSSKSSK..
..KSSSSSSSSK..
...KSSRRSSK...
..KKCCCCCCKK..
.KCCCWCCWCCCK.
.KSCCCCCCCCSK.
.KSKCCCCCCKSK.
..KKNNNNNNKK..
...KNNKKNNK...
...KNNKKNNK...
..KDDDKKDDDK..
..KKKK..KKKK..
""",
    "hero1": """
.....KKKK.....
....KCCCCK....
...KCCCCCCK...
..KCCCCCCCCK..
..KCSSSSSSCK..
..KSSKSSKSSK..
..KSSKSSKSSK..
..KSSSSSSSSK..
...KSSRRSSK...
..KKCCCCCCKK..
.KCCCWCCWCCCK.
.KSCCCCCCCCSK.
.KKKCCCCCCKKK.
..KKNNNNNNKK..
..KNNKKKKNNK..
.KDDDK..KNNK..
.KKKK...KDDDK.
........KKKK..
""",
    "mark": """
KKKKKKK
KYYYYYK
.KYYYK.
..KYK..
...K...
""",
    "sign": """
.KKKKKKK.
KdddddddK
KdKKKKKdK
KdddddddK
.KKKKKKK.
...KDK...
...KDK...
...KDK...
..KKKKK..
""",
    "bush": """
..GGGG..
.GgLLgG.
GgLLggGG
GggggGGK
.GGGGGK.
..KKKK..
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
KYYYYYYYK
KYYYKYYOK
KYYYKYYOK
KYYOOOOOK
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
.KYYYK.
..KYK..
...K...
..KwK..
.KwYwK.
KWYYYWK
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
    "tent": """
.......KK.......
......KWwK......
.....KWWwwK.....
....KWWRRwwK....
...KWWRRRRwwK...
..KWWRRRRRRwwK..
.KWWRRRKKRRRwwK.
KWWRRRRKKRRRRwwK
KKKKKKKKKKKKKKKK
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


def sprite(name):
    rows = [r for r in SPR[name].strip("\n").split("\n")]
    return rows


class Canvas:
    def __init__(self, w, h, fill=None):
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0) if fill is None else RGB[fill] + (255,))
        self.px = self.im.load()
        self.w, self.h = w, h

    def dot(self, x, y, k):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = RGB[k] + (255,)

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

    def put(self, name, x, y, scale=1):
        for j, row in enumerate(sprite(name)):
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


# ---------- 字型：只取用到的字，包進檔案 ----------
TEXTS = {
    "title": "新訂位系統上線：闖關進度",
    "hud": "預算60%完成23/34離上線12天",
    "map": "1需求2開發3測試70%4上線魔王：尖峰日3倍量",
    "dlg": "卡關：橋還差3塊板，測試機少2台▶借台，照期上線延5天",
}
FONT = TTFont(str(FONT_SRC))
ADV, CMAP = FONT["hmtx"], FONT.getBestCmap()


def text_w(s):
    """文字在 12 格字級下的寬度（格）。"""
    return round(sum(ADV[CMAP[ord(ch)]][0] for ch in s) * 12 / FONT["head"].unitsPerEm)


def font_data_uri():
    chars = "".join(sorted(set("".join(TEXTS.values()) + " 0123456789%/:")))
    opt = subset.Options()
    opt.flavor = "woff2"
    opt.layout_features = []
    opt.name_IDs = [0, 1, 2]
    f = TTFont(str(FONT_SRC))
    sub = subset.Subsetter(opt)
    sub.populate(text=chars)
    sub.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    return "data:font/woff2;base64," + base64.b64encode(buf.getvalue()).decode(), len(buf.getvalue())


# ---------- 地圖 ----------
MAP_Y0, MAP_Y1 = 64, 206
BRIDGE_Y, PLANK_W, PLANK_N, PLANK_X0 = 128, 6, 10, 231
N1, N2, N4, GATE = (84, 160), (160, 126), (352, 156), (424, 144)
HUT, BL, BR = (30, 182), (PLANK_X0, BRIDGE_Y + 7), (PLANK_X0 + PLANK_W * PLANK_N, BRIDGE_Y + 7)


def river_c(y):
    return 261 + round(9 * math.sin((y - 60) / 21))


def thick_line(cv, a, b, k, r=3):
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0))
    for t in range(n + 1):
        x = round(x0 + (x1 - x0) * t / n); y = round(y0 + (y1 - y0) * t / n)
        for j in range(-r, r + 1):
            for i in range(-r, r + 1):
                if i * i + j * j <= r * r + 1:
                    cv.dot(x + i, y + j, k)


def pad(cv, c, k="s"):
    x, y = c
    for j in range(-5, 6):
        for i in range(-8, 9):
            d = (i / 8) ** 2 + (j / 5) ** 2
            if d <= 1.0:
                cv.dot(x + i, y + j, "K" if d > 0.72 else k)


def mountain(cv, x, base, w, h):
    for j in range(h):
        half = round(w / 2 * (j + 1) / h)
        y = base - h + j
        for i in range(-half, half + 1):
            edge = abs(i) >= half - 0
            lit = i < -half * 0.15
            k = "K" if edge else ("m" if lit else "M")
            if j < h * 0.28 and not edge:
                k = "W" if lit else "w"
            cv.dot(x + i, y, k)


def castle(cv, x, y):
    """魔王城：兩座塔樓、城垛、拱門、紅旗。x,y 是左上角，寬 40 高 46。"""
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
    cv.rect(x, y, PLANK_W, 14, "K"); cv.rect(x + 1, y + 1, PLANK_W - 2, 12, "d")
    cv.rect(x + 1, y + 1, 1, 12, "s"); cv.rect(x + PLANK_W - 2, y + 1, 1, 12, "D")
    cv.dot(x + 2, y + 2, "K"); cv.dot(x + 2, y + 11, "K")


def label(cv, x, y, s, icon=None):
    """地圖上的名牌。回傳 (文字左上角 x, y)。"""
    w = text_w(s) + 8 + (10 if icon else 0)
    cv.rect(x, y, w, 16, "K"); cv.rect(x + 1, y + 1, w - 2, 14, "W"); cv.rect(x + 2, y + 2, w - 4, 12, "K")
    for cx, cy in ((x, y), (x + w - 1, y), (x, y + 15), (x + w - 1, y + 15)):
        cv.px[cx, cy] = (0, 0, 0, 0)
    if icon:
        cv.put(icon, x + w - 12, y + (4 if icon == "check" else 3))
    return x + 4, y + 2, w


def build_scene():
    rnd = random.Random(7)
    cv = Canvas(W, H, "K")
    # 草地：底色加深淺兩種雜點
    cv.rect(0, MAP_Y0, W, MAP_Y1 - MAP_Y0, "g")
    for _ in range(1500):
        x, y = rnd.randrange(W), rnd.randrange(MAP_Y0, MAP_Y1)
        cv.dot(x, y, "G" if rnd.random() < 0.55 else "L")
    # 河東往山腳漸漸變成岩地（用交錯點過渡，不用漸層）
    for y in range(MAP_Y0, MAP_Y1):
        for x in range(300, W):
            t = (x - 300) / 150 + (MAP_Y0 + 70 - y) / 160
            if t > 0.35 and ((x + y) % 2 == 0 or t > 0.75) and rnd.random() < min(1, t * 0.95):
                cv.dot(x, y, "s" if rnd.random() < 0.7 else "w")
    for _ in range(46):
        x, y = rnd.randrange(4, 226), rnd.randrange(MAP_Y0 + 4, MAP_Y1 - 4)
        cv.put("tuft", x, y)
    for _ in range(30):
        x, y = rnd.randrange(4, 226), rnd.randrange(MAP_Y0 + 4, MAP_Y1 - 4)
        cv.dot(x, y, "Y" if rnd.random() < 0.5 else "W"); cv.dot(x, y + 1, "G")
    # 河：沙岸、深淺水、波紋
    for y in range(MAP_Y0, MAP_Y1):
        c = river_c(y)
        for x in range(c - 30, c + 31):
            d = abs(x - c)
            if d >= 28:
                k = "s"
            elif d >= 26:
                k = "c"
            elif d < 12 and (x + y // 2) % 9 < 5:
                k = "B"
            else:
                k = "b"
            cv.dot(x, y, k)
        cv.dot(c - 31, y, "D"); cv.dot(c + 31, y, "D")
    for _ in range(60):
        y = rnd.randrange(MAP_Y0 + 2, MAP_Y1 - 2); x = river_c(y) + rnd.randrange(-22, 20)
        for i in range(rnd.choice((3, 4, 5))):
            cv.dot(x + i, y, "c")
        cv.dot(x + 1, y + 1, "W")
    # 路：沙色，邊緣深一階
    route = [HUT, N1, N2, BL]
    route2 = [BR, N4, GATE]
    for seg in (route, route2):
        for a, b in zip(seg, seg[1:]):
            thick_line(cv, a, b, "D", 4)
    for seg in (route, route2):
        for a, b in zip(seg, seg[1:]):
            thick_line(cv, a, b, "s", 3)
    for _ in range(90):
        seg = rnd.choice((route, route2)); i = rnd.randrange(len(seg) - 1)
        t = rnd.random(); x = round(seg[i][0] + (seg[i + 1][0] - seg[i][0]) * t) + rnd.randrange(-2, 3)
        y = round(seg[i][1] + (seg[i + 1][1] - seg[i][1]) * t) + rnd.randrange(-2, 3)
        cv.dot(x, y, "d")
    # 橋：兩條繩、十格板位（板子另外畫成圖層，才能一塊一塊鋪上去）
    for x in range(PLANK_X0 - 2, PLANK_X0 + PLANK_W * PLANK_N + 2):
        cv.dot(x, BRIDGE_Y, "K"); cv.dot(x, BRIDGE_Y + 1, "D")
        cv.dot(x, BRIDGE_Y + 12, "D"); cv.dot(x, BRIDGE_Y + 13, "K")
    for x in (PLANK_X0 - 4, PLANK_X0 + PLANK_W * PLANK_N + 1):
        cv.rect(x, BRIDGE_Y - 3, 3, 20, "K"); cv.rect(x + 1, BRIDGE_Y - 2, 1, 18, "d")
    # 關卡的圓墊
    pad(cv, N1); pad(cv, N2); pad(cv, N4, "w")
    cv.put("lock", N4[0] - 4, N4[1] - 14)
    # 山、魔王城
    for x, w, h in sorted(((318, 44, 30), (360, 58, 42), (470, 64, 46), (410, 52, 30)), key=lambda m: m[2]):
        mountain(cv, x, MAP_Y0 + h + 2, w, h)
    castle(cv, 404, 96)
    # 依 y 排序放樹與屋，近的蓋住遠的
    things = [("tent", 52, 138), ("hut", 148, 96)]
    for x, y in ((8, 70), (30, 66), (56, 74), (86, 66), (112, 72), (10, 100), (34, 108), (108, 104), (128, 70),
                 (196, 70), (214, 92), (6, 136), (120, 138), (204, 150), (14, 188), (60, 188), (96, 184),
                 (136, 180), (176, 186), (208, 182), (182, 156)):
        things.append(("tree2" if (x * 7 + y) % 3 == 0 else "tree", x, y))
    for x, y in ((300, 96), (314, 172), (338, 184), (380, 180), (444, 176), (462, 150), (300, 150)):
        things.append(("pine", x, y))
    for x, y in ((322, 122), (372, 112), (392, 164), (452, 196), (330, 198), (410, 190)):
        things.append(("rock", x, y))
    for x, y in ((228, 176), (150, 152), (70, 100), (190, 110), (40, 150), (310, 132), (296, 196)):
        things.append(("bush", x, y))
    things.append(("sign", HUT[0] - 22, HUT[1] - 16))
    for name, x, y in sorted(things, key=lambda t: t[2] + len(sprite(t[0]))):
        if name in ("tree", "tree2", "pine"):        # 腳下的影子
            w0 = len(sprite(name)[0]); h0 = len(sprite(name))
            for i in range(2, w0 - 1):
                cv.dot(x + i, y + h0 - 1, "G"); cv.dot(x + i + 1, y + h0, "G")
        cv.put(name, x, y)
    # 名牌（文字用網頁文字疊上去，這裡畫牌子與圖示）
    labels = {}
    labels["n1"] = label(cv, 44, 118, "1 需求", "check")
    labels["n2"] = label(cv, 140, 76, "2 開發", "check")
    labels["n3"] = label(cv, 222, 92, "3 測試 70%")
    labels["n4"] = label(cv, 326, 168, "4 上線")
    labels["boss"] = label(cv, 344, 66, "魔王：尖峰日 3 倍量")
    # 上方：標題列與狀態列
    cv.rect(0, 0, W, MAP_Y0 - 2, "K"); cv.rect(0, MAP_Y0 - 2, W, 1, "W"); cv.rect(0, MAP_Y0 - 1, W, 1, "K")
    hud = []
    for i, x in enumerate((12, 166, 320)):
        cv.frame(x, 34, 148, 24, fill="N", inner=None)
        hud.append(x)
    for i in range(5):
        cv.put("heart" if i < 3 else "heart0", hud[0] + 38 + i * 9, 43)
    for i in range(10):
        cv.rect(hud[1] + 38 + i * 6, 41, 5, 10, "K"); cv.rect(hud[1] + 39 + i * 6, 42, 3, 8, "C" if i < 7 else "n")
        if i < 7:
            cv.rect(hud[1] + 39 + i * 6, 42, 1, 8, "c")
    cv.put("glass", hud[2] + 48, 41)
    # 下方：分隔線與對話框
    cv.rect(0, MAP_Y1, W, 1, "K"); cv.rect(0, MAP_Y1 + 1, W, 1, "W"); cv.rect(0, MAP_Y1 + 2, W, H - MAP_Y1 - 2, "K")
    cv.frame(12, 212, 456, 52, fill="N")
    cv.rect(20, 218, 40, 40, "K"); cv.rect(21, 219, 38, 38, "W"); cv.rect(22, 220, 36, 36, "p")
    cv.put("monster", 24, 223, 2)
    return cv, labels, hud


def layer(name, scale=1, frames=None):
    rows = sprite(frames[0] if frames else name)
    w, h = len(rows[0]), len(rows)
    n = len(frames) if frames else 1
    cv = Canvas(w * n * scale, h * scale)
    for i, nm in enumerate(frames or [name]):
        cv.put(nm, i * w * scale, 0, scale)
    return cv.png(), w * scale, h * scale


def main():
    for k, rows in ((k, sprite(k)) for k in SPR):
        assert len({len(r) for r in rows}) == 1, f"{k} 每一列要一樣寬"
        assert all(ch == "." or ch in PAL for r in rows for ch in r), f"{k} 用了色盤以外的字元"
    cv, labels, hud = build_scene()
    bg = cv.png()
    pl = Canvas(PLANK_W, 14); plank(pl, 0, 0); plank_png = pl.png()
    flag_png, fw, fh = layer("flag")
    hero_png, hw, hh = layer("hero0", frames=["hero0", "hero1"])
    cur_png, cw, ch_ = layer("cursor")
    mark_png, mw, mh = layer("mark")
    font_uri, font_bytes = font_data_uri()

    def px(v):
        return f"{v * Z}px"

    def txt(cls, x, y, s, extra=""):
        return f'<div class="tx {cls}" style="left:{px(x)};top:{px(y)}{extra}">{s}</div>'

    hero_x, hero_y = PLANK_X0 + 6 * PLANK_W - 4, BRIDGE_Y - 8      # 站在第 7 塊板上
    start = (HUT[0] - 7, HUT[1] - 16)
    stops = [start, (N1[0] - 7, N1[1] - 16), (N2[0] - 7, N2[1] - 16), (PLANK_X0 - 6, BRIDGE_Y - 8), (hero_x, hero_y)]
    kf = []
    for pct, (x, y) in zip((0, 22, 52, 76, 100), stops):
        kf.append(f"{pct}%{{transform:translate({(x - hero_x) * Z}px,{(y - hero_y) * Z}px)}}")
    hold = [f"{p}%{{transform:translate({(x - hero_x) * Z}px,{(y - hero_y) * Z}px)}}" for p, (x, y) in ((30, stops[1]), (60, stops[2]))]
    planks = "".join(
        f'<img class="pk" style="left:{px(PLANK_X0 + i * PLANK_W)};top:{px(BRIDGE_Y)};--d:{4.3 + i * .22:.2f}s" src="{plank_png}" alt="">'
        for i in range(7))
    l = labels
    html = f"""<style>
/* 8bit 像素（標竿頁）：整頁畫在 480×270 的像素格上再放大 4 倍；文字是像素字。由 gen_px.py 產生，內容為虛構。 */
@font-face{{font-family:"DeckPixel";src:url("{font_uri}") format("woff2");font-display:block}}
.px{{position:absolute;inset:0;background:{PAL['K']};overflow:hidden;font-family:"DeckPixel","Noto Sans TC",monospace;color:{PAL['W']}}}
.px img{{position:absolute;display:block;max-width:none}}
.px .bg{{left:0;top:0;width:1920px;height:1080px}}
.px .tx{{position:absolute;font-size:48px;line-height:48px;white-space:nowrap;-webkit-font-smoothing:none}}
.px .ttl{{font-size:96px;line-height:96px}}
.px .y{{color:{PAL['Y']}}}.px .r{{color:#FF9C92}}.px .g{{color:{PAL['L']}}}.px .dim{{color:{PAL['w']}}}
.px .hero{{position:absolute;left:{px(hero_x)};top:{px(hero_y)};width:{px(hw // 2)};height:{px(hh)};background:url("{hero_png}") 0 0/{px(hw)} {px(hh)} no-repeat}}
.px .say{{clip-path:inset(0 0 0 0)}}
/* 動態：狀態列先亮，主角從村子一關一關走到橋上，橋板一塊一塊鋪好，最後對話框逐字出現 */
@keyframes px-in{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes px-drop{{0%{{opacity:0;transform:translateY(-{6 * Z}px)}}60%{{opacity:1;transform:translateY({1 * Z}px)}}100%{{opacity:1;transform:none}}}}
@keyframes px-walk{{{''.join(kf[:2])}{hold[0]}{kf[2]}{hold[1]}{''.join(kf[3:])}}}
@keyframes px-step{{to{{background-position:-{px(hw)} 0}}}}
@keyframes px-type{{from{{clip-path:inset(0 100% 0 0)}}to{{clip-path:inset(0 0 0 0)}}}}
@keyframes px-blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
.play .px .h1,.play .px .h2,.play .px .h3{{animation:px-in .3s steps(2) both}}
.play .px .h2{{animation-delay:.35s}}.play .px .h3{{animation-delay:.7s}}
.play .px .hero{{animation:px-walk 5.2s linear 1.4s both,px-step .32s steps(2) 1.4s 16}}
.play .px .f1{{animation:px-drop .5s steps(4) 2.7s both}}
.play .px .f2{{animation:px-drop .5s steps(4) 4.6s both}}
.play .px .pk{{animation:px-drop .32s steps(3) var(--d) both}}
@keyframes px-bob{{50%{{transform:translateY(-{2 * Z}px)}}}}
.play .px .mk{{animation:px-in .2s 6.7s both,px-bob .5s steps(2) 6.9s 4}}
.play .px .say{{animation:px-type 1.5s steps(18) 7.2s both}}
.play .px .opt{{animation:px-in .3s steps(2) 9s both}}
.play .px .cur{{animation:px-in .1s 9s both,px-blink .5s steps(1) 9.3s 3}}
</style>
<div class="px">
  <img class="bg" src="{bg}" alt="俯視的闖關地圖：村子、森林、一條河、搭到一半的橋、山腳的關卡與魔王城">
  {txt('ttl', 12, 5, TEXTS['title'])}
  {txt('h1', hud[0] + 6, 40, '預算')}{txt('h1', hud[0] + 88, 40, '60%')}
  {txt('h2', hud[1] + 6, 40, '完成')}{txt('h2', hud[1] + 104, 40, '23/34')}
  {txt('h3', hud[2] + 6, 40, '離上線')}{txt('h3 y', hud[2] + 62, 40, '12 天')}
  {txt('g', l['n1'][0], l['n1'][1], '1 需求')}
  {txt('g', l['n2'][0], l['n2'][1], '2 開發')}
  {txt('y l3', l['n3'][0], l['n3'][1], '3 測試 70%')}
  {txt('dim', l['n4'][0], l['n4'][1], '4 上線')}
  {txt('r', l['boss'][0], l['boss'][1], '魔王：尖峰日 3 倍量')}
  <img class="f1" style="left:{px(N1[0] + 5)};top:{px(N1[1] - 15)};width:{px(fw)}" src="{flag_png}" alt="">
  <img class="f2" style="left:{px(N2[0] + 5)};top:{px(N2[1] - 15)};width:{px(fw)}" src="{flag_png}" alt="">
  {planks}
  <div class="hero"></div>
  <img class="mk" style="left:{px(hero_x + 3)};top:{px(hero_y - 8)};width:{px(mw)}" src="{mark_png}" alt="">
  {txt('say', 70, 219, '<span class="r">卡關：</span>橋還差 3 塊板，測試機少 2 台')}
  <img class="cur opt" style="left:{px(70)};top:{px(243)};width:{px(cw)}" src="{cur_png}" alt="">
  {txt('opt y', 80, 240, '借 2 台，照期上線')}
  {txt('opt dim', 220, 240, '延 5 天上線')}
</div>
"""
    (HERE / "px.html").write_text(html, encoding="utf-8")
    print("px.html written", f"{len(html) // 1024} KB，字型子集 {font_bytes // 1024} KB")


if __name__ == "__main__":
    main()
