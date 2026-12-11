#!/usr/bin/env python3
"""產生 gb.html：8bit 像素的驗證頁（2026-12-11；不派獨立審查，使用者自己看）。

為什麼做這一張：8bit 招牌頁（gen_p8.py）只驗過「產品＋分數＋深色」。這一張拿 CANDIDATES I 節的規則去驗
還沒做過的三件事：內容不是產品（是流程）、沒有數字、淺色。
她用表單定的（2026-12-11，「1A 2A 3B 4A 5D」）：題目「新人報到要過的五關，畫成關卡地圖」；配色「老掌機的四階綠」→ 她看了說太綠，改選「1B 2A」：薄荷配紅褐、只改顏色；
不放數字（沒有分數、經驗值）；每一關三層（名稱、要做的事、找誰・要多久）；換頁由我決定。
內容虛構：「山雀科技」軟體研發部的新人第一週。

講究（做的時候逐條對照；括號是 CANDIDATES I1 的條目）：
  1. 整頁只有一種像素格（I1-1）：邏輯畫布 480×270，放大 4 倍；標題用 EPX 從 12 格放大成 24 格。
  2. 整頁只有四個顏色（I1-2；L8：不要單一色相）：0 深藏青＝字與描邊、1 紅褐＝樹、磚與暗面、2 淡薄荷＝草地、3 米白＝路與視窗底。
     沒有漸層、沒有透明度。字一律用 0 寫在 3 上（6.0:1）。
  3. 提醒色（共用規則：只代表一個意思）：四色沒有第五個顏色可以當提醒，改用「反白」（0 底 3 字），只代表「選中的關卡」。
     靜止畫面沒有反白；換頁時游標選中 1-4，它的名稱列反白，下一頁標題的 1-4 也反白。
  4. 字畫成圖（I1-3），而且都站在視窗上（I1-4），不直接壓在草地或路上；程式檢查每一行字都在某個視窗裡。
  5. 不是產品，所以不用裝置當主角（I2）：內容是一條路線，用關卡地圖（世界地圖）的規矩：路、關卡點、起點的門、終點的城堡，
     一個小人沿路走。路從左上的大門出發，往右走 1-1、1-2、1-3，往下接 1-4，再往左走 1-5，到城堡。
  6. 每一關同一個寫法、分三層（I1-6）：關卡名稱（1-1 領裝備）→ 要做的事 → 找誰・要多久（前面一個小人圖示）。
     上排的視窗在路的上面、下排在路的下面，路走在中間，所以每個視窗都貼著它的關卡點。
  7. 沒有數字就不硬加分數（I2）：只有關卡編號與天數，沒有分數、經驗值、進度百分比。
  8. 動態逐格（I1-7）：小人一次走 2 格；走到一關，那一關的點換成「過關」、視窗一格一格打開、名稱一個字一個字打出來，
     再出要做的事與找誰；走到城堡，導師的對話框才開。播完就靜止，只用 backwards（共用規則）。
  9. 四邊留白一樣寬（共用規則）：四邊都 10 格，程式量所有前景元素的框來檢查。
  10. 要不要鏡頭看字的密度（共用規則）：五個視窗各三行，排在三欄兩排、中間是路，靜止畫面不擠，所以不用鏡頭推近。
  11. 換頁＝進關卡（我決定；8bit 第一張用過「選單點進去」）：小人沿路走回 1-4，名稱列反白＝選中 →
      九條橫帶從左右交錯關上（老掌機進戰鬥的過場）→ 換成關卡裡面 → 橫帶往另一邊拉開。
      下一頁「1-4 打小怪」是側面的關卡：四塊招牌像階梯一樣往右上，小人一階一階跳上去，最上面是那隻 bug。
      再按一次照原路退回。只動 transform 與 visibility（順）。

簡單版可以省的：草叢、樹、小人走路（直接全部出現）、橫帶過場（直接切換）。
不能省的：單一像素格、四色、像素字畫成圖、字站在視窗上、地圖的路線、每關三層、逐格動態。

執行：python3 gen_gb.py（需要 pillow；字型 vendor/cubic-11.woff2 只在產生時用來畫字，網頁裡不嵌字型）
      python3 gen_gb.py --preview → 另外輸出 PIL 合成的畫面到 /tmp/gb（這個環境沒有瀏覽器）
"""
import base64
import io
import pathlib
import random
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).parent
FONT_SRC = HERE / "vendor" / "cubic-11.woff2"
W, H, Z = 480, 270, 4
MARGIN = 10

PAL = {"0": "#1E2B4A", "1": "#B5543A", "2": "#CFE3D4", "3": "#FAFAF2"}
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in PAL.items()}

SPR = {
    "hero": """
....0000....
...011110...
..01111110..
..03333330..
..03033030..
..03333330..
...033330...
....0000....
...011110...
..01133110..
.0111331110.
.0101111010.
..00111100..
...011110...
...00..00...
..000..000..
""",
    "who": """
..000..
.03330.
.03330.
..000..
.01110.
0111110
0111110
.00000.
""",
    "tree": """
...0000...
..011110..
.01121110.
0112111110
0111111110
0111111210
.01111110.
..000000..
....00....
....00....
...0000...
""",
    "tuft": """
1.1
.1.
""",
    "npc": """
....00000000....
...0111111110...
..011111111110..
..013333333310..
..033333333330..
..030033330030..
..033333333330..
..033300003330..
..003333333300..
...0033333300...
....00000000....
...0111111110...
..011133331110..
.01111333311110.
.01111111111110.
.00000000000000.
""",
    "bug": """
...0......0...
....0....0....
...00000000...
..0111111110..
.011311113110.
.011011110110.
.011111111110.
00111111111100
0.0111111110.0
..0.0.00.0.0..
""",
    "squash": """
..............
..............
..............
..............
..............
..............
...00000000...
.001111111100.
01131111113110
00000000000000
""",
    "cursor": """
0.....
00....
030...
0330..
030...
00....
0.....
""",
}


def sprite(name):
    return [list(r) for r in SPR[name].strip("\n").split("\n")]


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

    def frame(self, x, y, w, h):
        """老掌機的文字視窗：外圈 0、一圈 3、一圈 0、底 3；四角缺一格。"""
        self.rect(x, y, w, h, "0")
        self.rect(x + 1, y + 1, w - 2, h - 2, "3")
        self.rect(x + 2, y + 2, w - 4, h - 4, "0")
        self.rect(x + 3, y + 3, w - 6, h - 6, "3")
        for cx, cy in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)):
            self.px[cx, cy] = (0, 0, 0, 0)

    def put(self, name, x, y):
        for j, row in enumerate(sprite(name)):
            for i, ch in enumerate(row):
                if ch in PAL:
                    self.dot(x + i, y + j, ch)

    def mask(self, m, x, y, k):
        for j, row in enumerate(m):
            for i, v in enumerate(row):
                if v:
                    self.dot(x + i, y + j, k)

    def png(self):
        buf = io.BytesIO()
        self.im.save(buf, "PNG", optimize=True)
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def drawn(name):
    """門、城堡、關卡點用畫的（比字串好改尺寸）。"""
    if name == "door":            # 起點：公司大門（18×18）
        cv = Canvas(18, 18)
        for j in range(6):            # 屋頂
            cv.rect(8 - j - 1, j, 2 * j + 4, 1, "0")
            cv.rect(8 - j, j, 2 * j + 2, 1, "1") if j else None
        cv.rect(0, 6, 18, 1, "0")
        cv.rect(1, 7, 16, 10, "0"); cv.rect(2, 7, 14, 9, "3")
        cv.rect(3, 9, 3, 3, "0"); cv.rect(4, 10, 1, 1, "2")
        cv.rect(12, 9, 3, 3, "0"); cv.rect(13, 10, 1, 1, "2")
        cv.rect(7, 10, 4, 7, "0"); cv.rect(8, 11, 2, 6, "1")
        cv.rect(1, 17, 16, 1, "0")
        return cv
    if name == "castle":          # 終點：城堡（26×24），塔頂插旗
        cv = Canvas(26, 24)
        cv.rect(12, 0, 1, 7, "0"); cv.rect(13, 0, 5, 1, "0"); cv.rect(13, 1, 4, 2, "3"); cv.rect(13, 3, 5, 1, "0")
        cv.rect(17, 1, 1, 2, "0")
        cv.rect(8, 7, 9, 6, "0"); cv.rect(9, 8, 7, 5, "1")
        for i in (8, 12, 16): cv.rect(i, 6, 1, 1, "0")
        cv.rect(0, 12, 26, 12, "0"); cv.rect(1, 13, 24, 10, "3")
        for i in range(0, 26, 4): cv.rect(i, 10, 2, 2, "0")
        cv.rect(4, 15, 3, 3, "0"); cv.rect(19, 15, 3, 3, "0")
        cv.rect(10, 16, 6, 8, "0"); cv.rect(11, 17, 4, 7, "1")
        return cv
    if name in ("node", "clear"):  # 關卡點（16×10）：沒去過＝淺底；過關＝紅褐底、中間一顆亮點
        cv = Canvas(16, 10)
        rows = ["....00000000....", "..001111111100..", ".01111111111110.", "0111111111111110",
                "0111111111111110", "0111111111111110", "0111111111111110", ".01111111111110.",
                "..001111111100..", "....00000000...."]
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch == "0": cv.dot(i, j, "0")
                elif ch == "1": cv.dot(i, j, "3" if name == "node" else "1")
        if name == "clear":
            cv.rect(6, 3, 4, 4, "3"); cv.rect(7, 4, 2, 2, "2")
        else:
            cv.rect(3, 6, 10, 1, "2")
        return cv
    raise KeyError(name)


def spr_canvas(name):
    if name in ("door", "castle", "node", "clear"):
        return drawn(name)
    rows = sprite(name)
    cv = Canvas(len(rows[0]), len(rows))
    cv.put(name, 0, 0)
    return cv


# ---------- 字 ----------
FONT = ImageFont.truetype(str(FONT_SRC), 12)


def text_w(s):
    return round(FONT.getlength(s))


def text_mask(s):
    im = Image.new("1", (text_w(s) + 4, 16), 0)
    d = ImageDraw.Draw(im); d.fontmode = "1"
    d.text((0, 0), s, font=FONT, fill=1)
    bb = im.getbbox()
    im = im.crop((0, bb[1], bb[2], bb[3]))
    w, h = im.size; p = im.load()
    return [[p[x, y] for x in range(w)] for y in range(h)]


def text_img(s, color):
    cv = Canvas(text_w(s) + 2, 15)
    d = ImageDraw.Draw(cv.im); d.fontmode = "1"
    d.text((0, 0), s, font=FONT, fill=RGB[color] + (255,))
    return cv


def epx(s):
    """12 格字畫成黑白點陣，再用 EPX（Scale2x）放大成 24 格。"""
    m = text_mask(s)
    h, w = len(m), len(m[0])
    g = lambda x, y: m[y][x] if 0 <= x < w and 0 <= y < h else 0
    out = [[0] * (w * 2) for _ in range(h * 2)]
    for y in range(h):
        for x in range(w):
            P, A, B_, C, D = g(x, y), g(x, y - 1), g(x + 1, y), g(x - 1, y), g(x, y + 1)
            e = [P, P, P, P]
            if C == A and C != D and A != B_: e[0] = A
            if A == B_ and A != C and B_ != D: e[1] = B_
            if D == C and D != B_ and C != A: e[2] = C
            if B_ == D and B_ != A and D != C: e[3] = D
            out[y * 2][x * 2], out[y * 2][x * 2 + 1], out[y * 2 + 1][x * 2], out[y * 2 + 1][x * 2 + 1] = e
    return out


# ---------- 內容（虛構） ----------
TITLE = "新人報到：第一週要過的五關"
LABEL = "內容虛構"
STAGES = [  # 編號、名稱、要做的事、找誰・要多久
    ("1-1", "領裝備", "領筆電和門禁卡", "IT 小陳・半天"),
    ("1-2", "開帳號", "開 Git、Jira、VPN", "IT 小陳・半天"),
    ("1-3", "讀地圖", "讀文件，畫出系統圖", "自己・1 天"),
    ("1-4", "打小怪", "修一個入門 bug", "導師 阿凱・2 天"),
    ("1-5", "過關", "第一個 PR 被合併", "組長 周哥・半天"),
]
SAY = ("導師 阿凱", "卡關了先問我，", "別自己卡一整天。")
SEL = 3                                   # 換頁時選中的關卡（1-4）
TITLE2 = "打小怪：修第一個 bug 的四步"
STEPS2 = [  # 名稱、要做的事、找誰・要多久（加起來 2 天，跟 1-4 一致）
    ("認領", "在 Jira 指給自己", "自己・10 分鐘"),
    ("跑起來", "照文件在本機跑", "自己・半天"),
    ("修掉它", "改好，補測試", "自己・1 天"),
    ("送 PR", "指定阿凱先看", "阿凱・半天"),
]

# ---------- 版面（邏輯格） ----------
TW_ = 2 * text_w(TITLE) + 2 * 3 + 2 * 7
TITLE_R = (MARGIN, MARGIN, TW_, 34)
LABEL_R = (W - MARGIN - (text_w(LABEL) + 2 * 3 + 2 * 8), MARGIN, text_w(LABEL) + 2 * 3 + 2 * 8, 24)
CW, CH = 142, 72
COL_X = (MARGIN, (W - CW) // 2, W - MARGIN - CW)
CENTERS = tuple(x + CW // 2 for x in COL_X)
CARD_A_Y = 52
PATH_A = CARD_A_Y + CH + 14            # 上排的路（中線）
PATH_B = PATH_A + 30                   # 下排的路
CARD_B_Y = H - MARGIN - CH
DOOR_X = MARGIN
NODE_XY = [(CENTERS[0], PATH_A), (CENTERS[1], PATH_A), (CENTERS[2], PATH_A),
           (CENTERS[2], PATH_B), (CENTERS[1], PATH_B)]
FIN_XY = (CENTERS[0], PATH_B)
HERO_END = (CENTERS[0] + 22, PATH_B)        # 小人最後站在城堡右邊
START_XY = (DOOR_X + 9, PATH_A)
CARD_RECT = [(COL_X[0], CARD_A_Y), (COL_X[1], CARD_A_Y), (COL_X[2], CARD_A_Y),
             (COL_X[2], CARD_B_Y), (COL_X[1], CARD_B_Y)]
DLG_RECT = (COL_X[0], CARD_B_Y, CW, CH)

# 第二頁：四塊招牌像階梯往右上
SW = 112
S_X = [MARGIN + k * (SW + 4) for k in range(4)]
S_Y = [H - MARGIN - CH - k * 36 for k in range(4)]


def card(name_line, what, who, w=CW, selected=False):
    """一關的視窗：名稱列 → 虛線 → 要做的事 → 小人圖示＋找誰・要多久。selected＝名稱列反白。"""
    cv = Canvas(w, CH)
    cv.frame(0, 0, w, CH)
    if selected:
        cv.rect(3, 3, w - 6, 21, "0")
    for x in range(8, w - 8, 2):
        cv.dot(x, 25, "1")
    return cv


TEXT_POS = dict(name=(8, 8), what=(8, 30), who=(18, 50))


def title_canvas(text, tag=None):
    m = epx(text)
    tm = epx(tag) if tag else None
    tagw = (len(tm[0]) + 12) if tm else 0
    w = TITLE_R[2] if tag is None else len(m[0]) + tagw + 2 * 3 + 2 * 7 + (8 if tag else 0)
    cv = Canvas(w, TITLE_R[3])
    cv.frame(0, 0, w, TITLE_R[3])
    x = 3 + 7
    y = (TITLE_R[3] - len(m)) // 2
    if tm:
        cv.rect(x - 2, 5, tagw, TITLE_R[3] - 10, "0")
        cv.mask(tm, x + 4, (TITLE_R[3] - len(tm)) // 2, "3")
        x += tagw + 8
    cv.mask(m, x, y, "0")
    return cv


def path_strip(cv, x0, y0, x1, y1):
    """路：6 格寬的最淺色，兩邊一格紅褐。"""
    if y0 == y1:
        a, b = sorted((x0, x1))
        cv.rect(a - 5, y0 - 5, b - a + 10, 10, "1")
        cv.rect(a - 4, y0 - 4, b - a + 8, 8, "3")
        for i in range(a, b, 6):
            cv.rect(i, y0, 2, 1, "2")
    else:
        a, b = sorted((y0, y1))
        cv.rect(x0 - 5, a - 5, 10, b - a + 10, "1")
        cv.rect(x0 - 4, a - 4, 8, b - a + 8, "3")
        for j in range(a, b, 6):
            cv.rect(x0, j, 1, 2, "2")


def stub(k):
    """視窗到關卡點的短柱（跟視窗一起出現）：上排從視窗底往下、下排從關卡點往下到視窗頂。回傳 (canvas, x, y)。"""
    x, y = NODE_XY[k]
    cy = CARD_RECT[k][1]
    y0, y1 = (cy + CH, y - 5) if cy < y else (y + 5, cy)
    cv = Canvas(2, y1 - y0, "0")
    return cv, x - 1, y0


def build_bg():
    cv = Canvas(W, H, "2")
    rnd = random.Random(11)
    for _ in range(90):
        x, y = rnd.randrange(2, W - 4), rnd.randrange(2, H - 3)
        cv.put("tuft", x, y)
    path_strip(cv, START_XY[0], PATH_A, NODE_XY[2][0], PATH_A)
    path_strip(cv, NODE_XY[2][0], PATH_A, NODE_XY[3][0], PATH_B)
    path_strip(cv, NODE_XY[3][0], PATH_B, FIN_XY[0], PATH_B)
    # 轉角重畫一次（垂直那段蓋掉了上下排的邊）
    cv.rect(NODE_XY[2][0] - 4, PATH_A - 4, 8, PATH_B - PATH_A + 8, "3")
    nd = drawn("node")
    for x, y in NODE_XY:
        cv.im.alpha_composite(nd.im, (x - 8, y - 5))
    # 樹：放在視窗之間的空隙與路旁
    for (x, y) in ((COL_X[0] + CW + 3, CARD_A_Y + 20), (COL_X[1] + CW + 3, CARD_A_Y + 20),
                   (COL_X[0] + CW + 3, CARD_B_Y + 30), (COL_X[1] + CW + 3, CARD_B_Y + 30),
                   (COL_X[0] + CW + 3, CARD_A_Y + 48), (COL_X[1] + CW + 3, CARD_A_Y + 48),
                   (COL_X[2] + 34, PATH_A + 7), (COL_X[2] + 92, PATH_A + 7), (COL_X[2] + 118, PATH_A + 7),
                   (COL_X[0] + 30, PATH_A + 7)):
        cv.put("tree", x, y)
    return cv


def build_bg2():
    """第二頁：關卡裡面。天空最淺、雲淡薄荷、磚塊紅褐。"""
    cv = Canvas(W, H, "3")
    rnd = random.Random(5)
    for (x, y) in ((40, 70), (150, 56), (250, 84), (60, 130), (200, 116)):
        cv.rect(x, y + 2, 22, 4, "2"); cv.rect(x + 4, y, 12, 2, "2"); cv.rect(x + 14, y - 2, 6, 2, "2")
    def bricks(x, y, w, h):
        cv.rect(x, y, w, h, "1")
        for j in range(y, y + h, 6):
            cv.rect(x, j, w, 1, "0")
            off = 0 if ((j - y) // 6) % 2 == 0 else 6
            for i in range(x + off, x + w, 12):
                cv.rect(i, j, 1, 6, "0")
    for k in range(4):
        bricks(S_X[k] + 8, S_Y[k] + 4, SW - 16, H - (S_Y[k] + 4))
    bricks(0, H - 6, W, 6)
    return cv


# ---------- 時間（秒） ----------
STEP_PX = 2
SPEED = 200          # 一秒走幾格
PAUSE = 1.35
T_TITLE = 0.15
T_WALK = 0.9


def route():
    """小人的路線：[(時間, x, y)]；兩點之間不是走就是停。"""
    pts = [START_XY] + NODE_XY[:3] + [NODE_XY[3], NODE_XY[4], HERO_END]
    seq, t = [(T_WALK, *START_XY)], T_WALK
    arrive = []
    for k in range(1, len(pts)):
        (x0, y0), (x1, y1) = pts[k - 1], pts[k]
        t += (abs(x1 - x0) + abs(y1 - y0)) / SPEED
        seq.append((t, x1, y1))
        if k <= 5:
            arrive.append(t)
            t += PAUSE
            seq.append((t, x1, y1))
    return seq, arrive, t


def main(preview=False):
    for k in SPR:
        rows = sprite(k)
        assert len({len(r) for r in rows}) == 1, f"{k} 每一列要一樣寬"
        assert all(ch in ". " or ch in PAL for r in rows for ch in r), f"{k} 用了色盤以外的字元"
    bg, bg2 = build_bg(), build_bg2()
    E = []   # (層, 種類, x, y, 資料, class, 出現時間, style)

    def img(layer, cv, x, y, cls, t=0.0, style=""):
        E.append((layer, "img", x, y, cv, cls, t, style))

    def txt(layer, s, x, y, cls, t=0.0, typed=False, cps=0.05, style="", color="0"):
        E.append((layer, "txt", x, y, (s, color, typed, cps), cls, t, style))

    seq, arrive, t_fin = route()
    # 標題、右上角
    img("p1", title_canvas(TITLE), *TITLE_R[:2], "win wrap-y", T_TITLE)
    lb = Canvas(LABEL_R[2], LABEL_R[3]); lb.frame(0, 0, LABEL_R[2], LABEL_R[3])
    img("p1", lb, *LABEL_R[:2], "lbl", T_TITLE + .35)
    txt("p1", LABEL, LABEL_R[0] + 3 + 8, LABEL_R[1] + 6, "lbl", T_TITLE + .35)
    # 起點的門、終點的城堡
    img("p1", spr_canvas("door"), DOOR_X, PATH_A - 15, "door")
    img("p1", spr_canvas("castle"), FIN_XY[0] - 13, PATH_B - 20, "castle")
    # 五關
    for k, (sid, name, what, who) in enumerate(STAGES):
        x, y = CARD_RECT[k]
        t = arrive[k]
        img("p1", spr_canvas("clear"), NODE_XY[k][0] - 8, NODE_XY[k][1] - 5, f"clr c{k}", t)
        sc, sx, sy = stub(k)
        img("p1", sc, sx, sy, f"stb c{k}", t + .05)
        img("p1", card(None, None, None), x, y, f"cd c{k} wrap-y", t + .05)
        img("p1", spr_canvas("who"), x + 8, y + 50, f"wh c{k}", t + 1.05)
        txt("p1", f"{sid} {name}", x + TEXT_POS["name"][0], y + TEXT_POS["name"][1], f"nm{k}", t + .35, typed=True)
        txt("p1", what, x + TEXT_POS["what"][0], y + TEXT_POS["what"][1], f"wt c{k}", t + .8)
        txt("p1", who, x + TEXT_POS["who"][0], y + TEXT_POS["who"][1], f"wh c{k}", t + 1.05)
    # 選中 1-4：名稱列反白（換頁用；靜止與播放都不出現）
    x, y = CARD_RECT[SEL]
    sel = Canvas(CW - 6, 21, "0")
    sel.mask(text_mask(f"{STAGES[SEL][0]} {STAGES[SEL][1]}"), 5, TEXT_POS["name"][1] - 3 + 2, "3")
    img("p1", sel, x + 3, y + 3, "sel", 99)
    # 導師的對話框
    dl = Canvas(*DLG_RECT[2:]); dl.frame(0, 0, *DLG_RECT[2:])
    dl.put("npc", 7, 8)
    T_DLG = t_fin + .15
    img("p1", dl, *DLG_RECT[:2], "dl wrap-y", T_DLG)
    txt("p1", SAY[0], DLG_RECT[0] + 28, DLG_RECT[1] + 10, "dl", T_DLG + .3)
    txt("p1", SAY[1], DLG_RECT[0] + 10, DLG_RECT[1] + 32, "s1", T_DLG + .45, typed=True, cps=.06)
    txt("p1", SAY[2], DLG_RECT[0] + 10, DLG_RECT[1] + 50, "s2", T_DLG + .45 + len(SAY[1]) * .06 + .1, typed=True, cps=.06)
    T_END = T_DLG + .45 + (len(SAY[1]) + len(SAY[2])) * .06 + .2
    # 小人（最後停在城堡前）
    hero = spr_canvas("hero")
    img("p1", hero, HERO_END[0] - 6, HERO_END[1] - 14, "hero")

    # ---- 下一頁：1-4 關卡裡面 ----
    t2 = title_canvas(TITLE2, tag=STAGES[SEL][0])
    img("p2", t2, MARGIN, MARGIN, "q", 0, "--d:2.05s")
    for k, (name, what, who) in enumerate(STEPS2):
        d = 2.35 + 0.55 * k
        x, y = S_X[k], S_Y[k]
        img("p2", card(None, None, None, w=SW), x, y, "q", d, f"--d:{d:.2f}s")
        img("p2", spr_canvas("who"), x + 8, y + 50, "q", d, f"--d:{d:.2f}s")
        for key, s in (("name", name), ("what", what), ("who", who)):
            txt("p2", s, x + TEXT_POS[key][0], y + TEXT_POS[key][1], "q", d, style=f"--d:{d:.2f}s")
        # 小人跳上這一階：前三階的小人之後會消失（--e），最後一階的留著
        e = f"--e:{d + 0.55:.2f}s" if k < 3 else ""
        img("p2", hero, x + 14, y - 16, "hc" + (" hx" if k < 3 else ""), d + .2, f"--d:{d + .2:.2f}s;{e}")
    tb = 2.35 + 0.55 * 4
    img("p2", spr_canvas("bug"), S_X[3] + SW - 34, S_Y[3] - 10, "hc hx", 2.05, f"--d:2.05s;--e:{tb:.2f}s")
    img("p2", spr_canvas("squash"), S_X[3] + SW - 34, S_Y[3] - 10, "q", tb, f"--d:{tb:.2f}s")
    T2_END = tb

    if preview:
        return dict(bg=bg, bg2=bg2, E=E, seq=seq, arrive=arrive, T_END=T_END, T2_END=T2_END)
    write_html(bg, bg2, E, seq, T_END)


# ---------- 換頁 ----------
NB = 9                        # 橫帶條數（1080/9＝120px）
T_HOP = 0.0                   # 小人走回 1-4
HOP = (NODE_XY[SEL][0] - HERO_END[0], 0)
T_SEL = 0.8
T_BAND = 0.9                  # 橫帶關上
T_P2 = T_BAND + .3 + (NB - 1) * .04 + .03
T_OPEN = T_P2 + .1


def px(v):
    return f"{round(v * Z)}px"


def write_html(bg, bg2, E, seq, T_END):
    out = {"p1": [], "p2": []}
    n = 0
    css_rows = []
    for layer, kind, x, y, data, cls, t, style in E:
        n += 1
        st = style
        if kind == "img":
            cv = data
            if "wrap-y" in cls:
                inner = f'<img src="{cv.png()}" alt="" style="width:{px(cv.w)};height:{px(cv.h)}">'
                el = (f'<div class="wr {cls}" style="left:{px(x)};top:{px(y)};width:{px(cv.w)};height:{px(cv.h)};'
                      f'--hh:{px(cv.h)};--t:{t:.2f}s"><div class="wi">{inner}</div></div>')
            elif cls == "hero":
                el = (f'<div class="hero" style="left:{px(x)};top:{px(y)};width:{px(cv.w)};height:{px(cv.h)}">'
                      f'<img src="{cv.png()}" alt="" style="left:0;top:0;width:{px(cv.w)};height:{px(cv.h)}"></div>')
            elif "hc" in cls.split():
                el = (f'<div class="{cls}" style="left:{px(x)};top:{px(y)};width:{px(cv.w)};height:{px(cv.h)};{st}">'
                      f'<img src="{cv.png()}" alt="" style="left:0;top:0;width:{px(cv.w)};height:{px(cv.h)}"></div>')
            else:
                el = (f'<img class="{cls}" src="{cv.png()}" alt="" style="left:{px(x)};top:{px(y)};'
                      f'width:{px(cv.w)};height:{px(cv.h)};--t:{t:.2f}s;{st}">')
        else:
            s, color, typed, cps = data
            whole = text_img(s, color)
            if not typed:
                el = (f'<img class="tx1 {cls}" src="{whole.png()}" alt="" style="left:{px(x)};top:{px(y)};'
                      f'width:{px(whole.w)};height:{px(whole.h)};--t:{t:.2f}s;{st}">')
            else:          # 打字：整行先畫好，再按每個字的寬度切片，各自的出場時間
                body = ""
                for i, ch in enumerate(s):
                    x0 = round(FONT.getlength(s[:i]))
                    x1 = whole.w if i == len(s) - 1 else round(FONT.getlength(s[:i + 1]))
                    if ch == " " or x1 <= x0:
                        continue
                    cv = Canvas(x1 - x0, whole.h); cv.im = whole.im.crop((x0, 0, x1, whole.h))
                    body += (f'<img src="{cv.png()}" alt="" style="left:{px(x0)};top:0;'
                             f'width:{px(cv.w)};height:{px(cv.h)};--t:{t + i * cps:.2f}s">')
                el = f'<div class="tx ty {cls}" style="left:{px(x)};top:{px(y)}">{body}</div>'
        out[layer].append(el)

    # 小人走路：一個 keyframes，每段用 steps(走幾次 2 格)
    T0, T1 = seq[0][0], seq[-1][0]
    D = T1 - T0
    fx, fy = HERO_END
    kf = []
    for i, (t, x, y) in enumerate(seq):
        pct = (t - T0) / D * 100
        tf = "linear"
        if i + 1 < len(seq):
            nx, ny = seq[i + 1][1], seq[i + 1][2]
            dist = abs(nx - x) + abs(ny - y)
            tf = f"steps({max(1, dist // STEP_PX)},end)" if dist else "step-end"
        kf.append(f"{pct:.3f}%{{transform:translate({px(x - fx)},{px(y - fy)});animation-timing-function:{tf}}}")
    walk = "@keyframes gbwalk{" + "".join(kf) + "}"

    bands = "".join(
        f'<div class="bd" style="top:{1080 * i // NB}px;height:{1080 * (i + 1) // NB - 1080 * i // NB}px;--s:{1 if i % 2 == 0 else -1};'
        f'--c:{T_BAND + i * .04:.2f}s;--o:{T_OPEN + i * .04:.2f}s;--rc:{i * .04:.2f}s;--ro:{.7 + i * .04:.2f}s"><div class="bi"></div></div>'
        for i in range(NB))

    sr1 = f"{TITLE}。" + "。".join(f"{a} {b}：{c}，{d}" for a, b, c, d in STAGES) + f"。{SAY[0]}：{SAY[1]}{SAY[2]}"
    sr2 = f"{STAGES[SEL][0]} {TITLE2}。" + "。".join(f"{a}：{b}，{c}" for a, b, c in STEPS2)
    html = f"""<style>
/* 8bit 像素驗證頁：新人報到要過的五關（關卡地圖，四色：深藏青、紅褐、淡薄荷、米白）。整頁畫在 480×270 的像素格上放大 4 倍。內容為虛構。由 gen_gb.py 產生。 */
.gb{{position:absolute;inset:0;overflow:hidden;background:{PAL['2']}}}
.gb img{{position:absolute;display:block;max-width:none;image-rendering:pixelated}}
.gb .wr img{{position:static}}
.gb .pg1,.gb .pg2{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
.gb .bg{{left:0;top:0;width:1920px;height:1080px}}
.gb .tx{{position:absolute}}
.gb .wr{{position:absolute;overflow:hidden}}
.gb .wi{{position:absolute;left:0;top:0}}
.gb .hero,.gb .hc{{position:absolute}}
.gb .sr{{position:absolute;left:0;top:0;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}}
.gb .sel{{visibility:hidden}}
/* 播放：全部逐格出現，不用透明度；動畫只填前段（backwards），播完就是元素本來的樣子（共用規則）。 */
@keyframes gbshow{{from{{visibility:hidden}}to{{visibility:visible}}}}
@keyframes gbrevy{{0%{{transform:translateY(calc(var(--hh) * -1));visibility:hidden}}1%{{visibility:visible}}100%{{transform:none;visibility:visible}}}}
@keyframes gbrevyi{{0%{{transform:translateY(var(--hh))}}100%{{transform:none}}}}
{walk}
.play .gb .pg1 .wr{{animation:gbrevy .3s steps(4) var(--t) backwards}}
.play .gb .pg1 .wr>.wi{{animation:gbrevyi .3s steps(4) var(--t) backwards}}
.play .gb .pg1 .tx1,.play .gb .pg1 .clr,.play .gb .pg1 .lbl,.play .gb .pg1 .stb,.play .gb .pg1 .wh{{animation:gbshow .01s var(--t) backwards}}
.play .gb .pg1 .ty>img{{animation:gbshow .01s var(--t) backwards}}
.play .gb .hero{{animation:gbwalk {D:.3f}s linear {T0:.2f}s backwards}}
/* 換頁＝進關卡：小人走回 1-4 → 名稱列反白（選中）→ 九條橫帶左右交錯關上 → 換成關卡裡面 → 橫帶往另一邊拉開。
   再按一次照原路退回：橫帶從另一邊關上 → 回到地圖 → 拉開 → 取消反白 → 小人走回城堡。 */
.gb .hero{{transition:transform .7s steps({abs(HOP[0]) // STEP_PX},end) 1.35s}}
.gb.gb-next .hero{{transform:translate({px(HOP[0])},0);transition:transform .7s steps({abs(HOP[0]) // STEP_PX},end) {T_HOP:.2f}s}}
.gb .sel{{transition:visibility 0s linear 1.3s}}
.gb.gb-next .sel{{visibility:visible;transition-delay:{T_SEL:.2f}s}}
.gb .bd{{position:absolute;left:0;width:1920px;overflow:hidden;pointer-events:none;transform:translateX(calc(var(--s) * -100%));transition:transform .3s steps(4,end) var(--ro)}}
.gb .bi{{width:100%;height:100%;background:{PAL['0']};transition:transform .3s steps(4,end) var(--rc)}}
.gb.gb-next .bd{{transform:none;transition-delay:var(--c)}}
.gb.gb-next .bi{{transform:translateX(calc(var(--s) * 100%));transition-delay:var(--o)}}
.gb .pg2{{visibility:hidden;transition:visibility 0s linear .66s}}
.gb.gb-next .pg2{{visibility:visible;transition-delay:{T_P2:.2f}s}}
.gb .pg2 .q,.gb .pg2 .hc{{visibility:hidden;transition:visibility 0s}}
.gb.gb-next .pg2 .q,.gb.gb-next .pg2 .hc{{visibility:visible;transition:visibility 0s linear var(--d)}}
.gb .pg2 .hx>img{{transition:visibility 0s}}
.gb.gb-next .pg2 .hx>img{{visibility:hidden;transition:visibility 0s linear var(--e)}}
.gb.gb-snap,.gb.gb-snap *{{transition:none!important}}
</style>
<div class="gb" id="gb">
  <div class="pg1">
  <div class="sr">{sr1}</div>
  <img class="bg" src="{bg.png()}" alt="淡薄荷底的像素世界地圖：左上的大門出發，路經過五個關卡點，往下再往左走到城堡">
  {"".join(out["p1"])}
  </div>
  <div class="pg2">
  <div class="sr">{sr2}</div>
  <img class="bg" src="{bg2.png()}" alt="關卡裡面：四塊招牌像階梯一樣往右上，最上面是一隻 bug">
  {"".join(out["p2"])}
  </div>
  {bands}
</div>
<script>
(function(){{
  var root = document.getElementById('gb'); if (!root) return;
  function page(p2){{
    /* 播放到一半就換頁：先停掉播放（整頁直接畫好），再換頁 */
    if (p2) {{ var sc = root.closest('.scale'); if (sc) sc.classList.remove('play'); }}
    root.classList.toggle('gb-next', p2);
    var b = document.getElementById('gb-next'); if (b) b.textContent = p2 ? '回到這一頁' : '換到下一頁';
  }}
  document.addEventListener('click', function(e){{
    if (!e.target) return;
    if (e.target.id === 'gb-next') page(!root.classList.contains('gb-next'));
    if (e.target.id === 'play-gb') {{ root.classList.add('gb-snap'); page(false); void root.offsetWidth; root.classList.remove('gb-snap'); }}
  }});
}})();
</script>
"""
    assert " both" not in html and "forwards" not in html
    (HERE / "gb.html").write_text(html, encoding="utf-8")
    print(f"gb.html {len(html) // 1024} KB，元素 {n}，播放約 {T_END:.1f} 秒")


# ---------- 預覽（PIL 合成；這個環境沒有瀏覽器） ----------
def hero_pos(seq, t):
    if t <= seq[0][0]:
        return seq[0][1:]
    for (t0, x0, y0), (t1, x1, y1) in zip(seq, seq[1:]):
        if t0 <= t <= t1:
            if t1 == t0:
                return x1, y1
            dist = abs(x1 - x0) + abs(y1 - y0)
            n = max(1, dist // STEP_PX)
            f = int((t - t0) / (t1 - t0) * n) / n
            return round(x0 + (x1 - x0) * f), round(y0 + (y1 - y0) * f)
    return seq[-1][1:]


def compose(data, layer, t=999, extra=(), hero_at=None, logical=False, p2t=None):
    base = (data["bg"] if layer == "p1" else data["bg2"]).im.copy()
    d = ImageDraw.Draw(base); d.fontmode = "1"
    for lay, kind, x, y, obj, cls, ts, style in data["E"]:
        names = cls.split()
        if lay != layer:
            continue
        if layer == "p1":
            if "sel" in names and "sel" not in extra:
                continue
            if "hero" in names:
                hx, hy = hero_at or hero_pos(data["seq"], t)
                base.alpha_composite(obj.im, (hx - 6, hy - 14))
                continue
            if ts > t:
                continue
        else:
            tt = 99 if p2t is None else p2t
            if ts > tt:
                continue
            if "hx" in names:
                e = [p for p in style.split(";") if p.startswith("--e:")]
                if e and float(e[0][4:-1]) <= tt:
                    continue
        if kind == "img":
            base.alpha_composite(obj.im, (x, y))
        else:
            s, color, typed, cps = obj
            if typed and layer == "p1" and t < 999:
                s = "".join(ch for i, ch in enumerate(s) if ts + i * cps <= t)
            d.text((x, y), s, font=FONT, fill=RGB[color] + (255,))
    return base if logical else base.resize((W * Z, H * Z), Image.NEAREST)


def ink_bbox(data, layer):
    xs0, ys0, xs1, ys1 = [], [], [], []
    for lay, kind, x, y, obj, cls, ts, style in data["E"]:
        if lay != layer or "hero" in cls.split() or "sel" in cls.split():
            continue
        if kind == "img":
            w, h = obj.w, obj.h
            bb = obj.im.getbbox()
            xs0.append(x + bb[0]); ys0.append(y + bb[1]); xs1.append(x + bb[2]); ys1.append(y + bb[3])
        else:
            s = obj[0]
            m = text_mask(s)
            xs0.append(x); ys0.append(y); xs1.append(x + len(m[0])); ys1.append(y + 14)
    return min(xs0), min(ys0), max(xs1), max(ys1)


def margins(data, layer):
    x0, y0, x1, y1 = ink_bbox(data, layer)
    return x0, y0, W - x1, H - y1


def text_boxes(data, layer):
    out = []
    for lay, kind, x, y, obj, cls, ts, style in data["E"]:
        if lay == layer and kind == "txt":
            im = text_img(obj[0], "0").im
            bb = im.getbbox()
            out.append((obj[0], x + bb[0], y + bb[1], x + bb[2], y + bb[3]))
    return out


def windows(data, layer):
    out = []
    for lay, kind, x, y, obj, cls, ts, style in data["E"]:
        if lay == layer and kind == "img" and obj.w >= 60 and obj.h >= 20:
            out.append((x + 3, y + 3, x + obj.w - 3, y + obj.h - 3))
    return out


def checks(data):
    for layer in ("p1", "p2"):
        tb = text_boxes(data, layer)
        for i in range(len(tb)):
            for j in range(i + 1, len(tb)):
                a, b = tb[i], tb[j]
                assert a[3] <= b[1] or b[3] <= a[1] or a[4] <= b[2] or b[4] <= a[2], f"字疊字：{a[0]}／{b[0]}"
        ws = windows(data, layer)
        for s, x0, y0, x1, y1 in tb:
            assert any(wx0 <= x0 and wy0 <= y0 and x1 <= wx1 and y1 <= wy1 for wx0, wy0, wx1, wy1 in ws), f"字不在視窗裡：{s}"
        m = margins(data, layer)
        print(layer, "四邊留白（左上右下）", m)
        assert all(abs(v - MARGIN) <= 1 for v in m), m
    lum = lambda c: sum(w * (((v / 255 + .055) / 1.055) ** 2.4 if v / 255 > .04045 else v / 255 / 12.92)
                        for w, v in zip((.2126, .7152, .0722), RGB[c]))
    cr = (lum("3") + .05) / (lum("0") + .05)
    print(f"字 0 對視窗底 3：{cr:.2f}:1")
    assert cr >= 4.5


def preview():
    out = pathlib.Path("/tmp/gb"); out.mkdir(exist_ok=True)
    data = main(preview=True)
    checks(data)
    p1 = compose(data, "p1"); p1.convert("RGB").save(out / "static.png")
    p2 = compose(data, "p2"); p2.convert("RGB").save(out / "page2.png")
    ar = data["arrive"]
    times = [0.5, ar[0] + .2, ar[1] + 1.0, ar[2] + .6, ar[3] + 1.2, ar[4] + 1.4, data["T_END"] - .8, data["T_END"]]
    frames = [(f"play-{t:05.2f}", compose(data, "p1", t)) for t in times]
    for name, im in frames:
        im.convert("RGB").save(out / f"{name}.png")
    sheet = Image.new("RGB", (480 * 3, 270 * 3), (40, 40, 40))
    for i, (name, im) in enumerate(frames):
        sheet.paste(im.convert("RGB").resize((480, 270), Image.NEAREST), ((i % 3) * 480, (i // 3) * 270))
    sheet.save(out / "play-sheet.jpg", quality=90)
    # 換頁
    sel = compose(data, "p1", extra=("sel",), hero_at=NODE_XY[SEL])
    tf = [("turn-0-hop", compose(data, "p1", hero_at=(HERO_END[0] + HOP[0] // 2, HERO_END[1]))), ("turn-1-select", sel)]
    for frac, nm in ((.45, "turn-2-close"), (1.0, "turn-3-closed")):
        im = sel.copy(); dd = ImageDraw.Draw(im)
        for i in range(NB):
            y0, y1 = 1080 * i // NB, 1080 * (i + 1) // NB
            ww = round(1920 * min(1, frac * (1 + (NB - 1 - i) * .08)))
            if i % 2 == 0:
                dd.rectangle((0, y0, ww - 1, y1 - 1), fill=RGB["0"])
            else:
                dd.rectangle((1920 - ww, y0, 1919, y1 - 1), fill=RGB["0"])
        tf.append((nm, im))
    p2_empty = compose(data, "p2", p2t=0)
    im = p2_empty.copy(); dd = ImageDraw.Draw(im)
    for i in range(NB):
        y0, y1 = 1080 * i // NB, 1080 * (i + 1) // NB
        if i % 2 == 0:
            dd.rectangle((960, y0, 1919, y1 - 1), fill=RGB["0"])
        else:
            dd.rectangle((0, y0, 959, y1 - 1), fill=RGB["0"])
    tf.append(("turn-4-open", im))
    for tt in (2.4, 3.5):
        tf.append((f"turn-5-p2-{tt}", compose(data, "p2", p2t=tt)))
    tf.append(("turn-6-page2", p2))
    for name, im in tf:
        im.convert("RGB").save(out / f"{name}.png")
    sheet = Image.new("RGB", (480 * 3, 270 * 3), (40, 40, 40))
    for i, (name, im) in enumerate(tf[:9]):
        sheet.paste(im.convert("RGB").resize((480, 270), Image.NEAREST), ((i % 3) * 480, (i // 3) * 270))
    sheet.save(out / "turn-sheet.jpg", quality=90)
    print("preview →", out)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        preview()
    else:
        d = main(preview=True)
        checks(d)
        main()
