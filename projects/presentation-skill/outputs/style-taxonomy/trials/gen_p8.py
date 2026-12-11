#!/usr/bin/env python3
"""產生 p8.html：8bit 像素的招牌頁（2026-12-11，第一批的第五張；不派獨立審查，使用者自己看）。

題目：員工訓練 APP 上架的產品推廣。她用表單定的（2026-12-11，「1B 2A 3 自填 4A 5B→A」）：
  配色「地下關卡深藏青＋RPG 深藍視窗」；主視覺「一台像素手機當主角，開機跳 PRESS START，APP 的功能變遊戲選單」；
  APP 主打「組織部門的人力活化系統」（她自己填）；試點成效數字「放，像遊戲分數」；
  換頁「選單點進去：手機上的選單選中一項，畫面放大成下一頁」。
內容虛構：「山雀科技 組織發展部」的人力活化 APP，3 個部門 412 人試點 8 週。

第二版（2026-12-11，她看第一版說「第一頁版面有bug」「整體顏色不太好看，尤其第二頁亮藍底」，追問後回「字體重疊、有字體不在藍框內」「B」）：
  ・字全部改成點陣圖：第一版用網頁字型排字，瀏覽器裡的位置、寬度跟 PIL 預覽不一樣（這個字型上 10 下 4 共 14 格，
    行高只給 12 格；&nbsp; 比一般空白寬），字會疊到別的字、跑出框。改成圖以後瀏覽器看到的就是預覽圖，也不必嵌 530 KB 的字型。
  ・配色改「藏青石牆配羊皮紙」：成績視窗、對話框、任務看板改羊皮紙、深墨字、深紅分數、木頭色框；手機選單按鈕改深藏青。
    整頁不再有亮藍。
  ・分數標籤靠右貼著數字（第一版「完課」和「1,240」中間空一大塊）。

第四版（2026-12-11，她看第三版說「第一頁元素太靠近底部邊邊，整個畫面上下留白比例不一致」）：
  ・第一頁四邊都留 10 格（MARGIN）：標題牌從第 10 格起；手機（含影子）與對話框收在第 259 格；視窗與對話框右緣到第 469 格。
    原本上面留 6 格、下面只剩 1–2 格。手機改矮 8 格、按鈕間距 48→44、成績視窗改矮 6 格，字和分數的位置跟著按鈕中線走。

跟 12-08 的 8bit 標竿頁（gen_px.py，新系統上線的闖關地圖、草地與河）拉開：這張是地下關卡的牆、一台手機、RPG 選單。

講究（做的時候逐條對照；第 1–7 條沿用標竿頁的像素畫規矩）：
  1. 整頁只有一種像素格：邏輯畫布 480×270，放大 4 倍。大字（標題、分數）用 EPX 把 12 格字放大成 24 格，
     階梯仍是 1 格一階。圖一律存成邏輯尺寸、用 image-rendering:pixelated 放大，換頁推近時像素還是方的。
  2. 限定色盤（PAL），不用漸層、不用透明度淡入。
  3. 立著的東西整圈深色描邊；手機亮面在左上、暗面在右下，腳下有影子。
  4. 文字是像素字（俐方體 11 號，12 格高），而且畫成圖，不交給瀏覽器排；字都站在視窗或牌子上，不直接壓在磚牆上。
  5. 介面照遊戲的規矩：手機裡是開機畫面 → PRESS START → 選單；右邊是 RPG 的狀態視窗（帶標題頁籤）；底下是對話框。
  6. 動態逐格（steps）：開機、按下開始、選單一項一項出、游標一格一格往下，每到一項，右邊那一列才寫出來、分數像街機一樣跳上去。
     畫完就靜止（火把也只閃到播完為止）。
  7. 顏色的意思固定：石牆與手機是深藏青；羊皮紙上深墨＝主要的字、褐＝補充、深紅＝分數；金黃＝游標、虛線與頁籤；
     選中的按鈕＝較亮的藏青＋金框。
  8. 每件事只寫一次（共用規則「密先靠版面」）：功能名稱只在手機的按鈕上；右邊那一列只寫「它做什麼」與「分數」，
     用同一條高度和一條虛線接到按鈕；試點的範圍（3 個部門、412 人、8 週）只寫在頁籤上，分數不再重複人數。
  9. 每一項同一個寫法、分三層：按鈕上的名稱 → 它做什麼（深墨，12 格）→ 分數（標籤褐、數字深紅 24 格、單位 12 格）。
  10. 換頁＝她選的「選單點進去」：游標跳到「接任務」、按鈕變亮 → 整頁往那顆按鈕推近 3 倍 → 按鈕的框撐開成整頁，
      變成下一頁「任務看板」。再按一次照原路退回。只動 transform 與 visibility（順）。
  11. 下一頁「任務看板」同一套寫法：每個任務一列（名稱 → 哪個部門、多久、要什麼技能 → 缺幾人，一個人畫一個小人），
      ★＝跟你的技能對得上；對話框說怎麼報名。

簡單版可以省的：第 3 條的影子、磚牆的深淺、火把、分數跳動（直接顯示）。
不能省的：單一像素格、限定色盤、像素字、手機＋選單＋狀態視窗的遊戲介面、逐格動態、每件事只寫一次。

執行：python3 gen_p8.py（需要 pillow；字型 vendor/cubic-11.woff2 只在產生時用來畫字，網頁裡不嵌字型）
      python3 gen_p8.py --preview → 另外輸出 PIL 合成的畫面到 /tmp/p8（這個環境沒有瀏覽器）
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

PAL = {
    "K": "#0A0C1C", "N": "#141A36", "n": "#1F2A55", "m": "#2E3D74", "B": "#1B2F9E", "b": "#3A62D8",
    "W": "#F4F1E6", "w": "#B8B6CC", "Y": "#F6CF4A", "O": "#E8892A", "R": "#D8433F", "F": "#FF9C92",
    "L": "#8BCB5E", "c": "#8FD0F2", "P": "#C8C6D6", "p": "#8C8AA6", "q": "#5B5A78", "D": "#6B4A2B",
    "d": "#A8763E", "S": "#F0C8A0", "h": "#3A2A22",
    # 第二版（她選「藏青石牆配羊皮紙」）：視窗、對話框、任務看板改羊皮紙；字用深墨，分數用深紅
    "G": "#E8DCB5", "g": "#BFA878", "I": "#2B2130", "i": "#5E4C3A", "M": "#9C2A22",
}
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in PAL.items()}

SPR = {
    "flame0": """
...Y....
..YYY...
..YOY...
.YOOOY..
.YORRO..
.ORRRO..
..ORO...
...O....
""",
    "flame1": """
....Y...
...YY...
..YYOY..
..YOOY..
.YORROY.
.ORRRRO.
..ORRO..
...OO...
""",
    "torch": """
.KKKKKK.
.KddddK.
.KdDDdK.
..KddK..
..KdDK..
..KddK..
..KdDK..
..KddK..
.KKddKK.
KDDDDDDK
.KKKKKK.
""",
    "clip": """
..KKKKKKKK..
..KdKYYKdK..
..KWWWWWWK..
..KWLWwwwK..
..KWWWWWWK..
..KWLWwwwK..
..KWWWWWWK..
..KWLWwwwK..
..KWWWWWWK..
..KKKKKKKK..
""",
    "book": """
.KKKKKKKKKK.
.KOORRRRRRK.
.KOORWWWRRK.
.KOORRRRRRK.
.KOORWWWRRK.
.KOORRRRRRK.
.KOORRRRRRK.
.KWWWWWWWWK.
.KKKKKKKKKK.
""",
    "quest": """
...KKKKKK...
..KYYYYYYK..
.KYYYKKYYYK.
.KYYYKKYYYK.
.KYYYKKYYYK.
.KYYYKKYYYK.
.KYYYYYYYYK.
.KYYYKKYYYK.
..KYYYYYYK..
...KKKKKK...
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
    "scroll": """
.KKKKKKKK.
KdWWWWWWdK
.KWwwwwWK.
.KWWWWWWK.
.KWwwwwWK.
.KWWWWWWK.
.KWwwwWWK.
KdWWWWWWdK
.KKKKKKKK.
""",
    "person": """
..KKK..
.KSSSK.
.KSSSK.
..KKK..
.KcccK.
KcccccK
KcKcKcK
.KcKcK.
.KqKqK.
.KK.KK.
""",
    "star": """
....K....
...KYK...
KKKKYKKKK
KYYYYYYYK
.KYYYYYK.
..KYYYK..
.KYYKYYK.
.KYK.KYK.
.KK...KK.
""",
    "down": """
IIIIIII
.IIIII.
..III..
...I...
""",
    "npc": """
....KKKKKKKK....
...KhhhhhhhhK...
..KhhhhhhhhhhK..
..KhhSSSSSShhK..
..KhSSSSSSSShK..
..KSKKSSSSKKSK..
..KSWKSSSSWKSK..
..KSSSSSSSSSSK..
..KSSSSFFSSSSK..
...KSSSSSSSSK...
....KKSSSSKK....
...KmmKKKKmmK...
..KmmmmWWmmmmK..
.KmmmmmWWmmmmmK.
.KmmmmmmmmmmmmK.
.KKKKKKKKKKKKKK.
""",
    "batt": """
KKKKKKKK.
KLLLLLwKK
KLLLLLwKK
KKKKKKKK.
""",
    "sig": """
.....W
...W.W
.W.W.W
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

    def frame(self, x, y, w, h, fill="B", edge="W", inner=None):
        """RPG 視窗的框：外圈深色、白邊、四角各缺一格；inner 給一圈內細線。"""
        self.rect(x, y, w, h, "K")
        self.rect(x + 1, y + 1, w - 2, h - 2, edge)
        self.rect(x + 2, y + 2, w - 4, h - 4, "K")
        self.rect(x + 3, y + 3, w - 6, h - 6, fill)
        for cx, cy in ((x + 1, y + 1), (x + w - 2, y + 1), (x + 1, y + h - 2), (x + w - 2, y + h - 2)):
            self.dot(cx, cy, "K")
        if inner:
            for i in range(x + 5, x + w - 5):
                self.dot(i, y + 4, inner); self.dot(i, y + h - 5, inner)

    def put(self, name, x, y):
        for j, row in enumerate(sprite(name)):
            for i, ch in enumerate(row):
                if ch != ".":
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
    """一行字畫成點陣圖（跟 PIL 預覽同一支筆）。第二版起所有字都是圖，不靠瀏覽器排字。"""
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
TITLE = "人力活化 APP：上架介紹"
TAB = "試點成績｜3 個部門、412 人、8 週"
ITEMS = [  # 按鈕上的名稱、圖示、它做什麼、分數標籤、分數的幾格、單位
    ("技能盤點", "clip", "看自己會什麼、還缺什麼", "盤點完成", [0, 10, 20, 30, 40, 50, 60, 70, 80, 86], "%"),
    ("補技能", "book", "每天 5 分鐘小關卡，補上缺的技能", "完課", [0, 140, 280, 420, 560, 700, 840, 980, 1120, 1240], "堂"),
    ("接任務", "quest", "部門把缺人的專案貼出來，你來接", "接到任務", [0, 4, 8, 12, 16, 20, 24, 28, 32, 36], "人"),
]
SAY = "1/5 上架：App 商店搜尋「人力活化」"
TITLE2 = "任務看板：這週開放的跨部門任務"
QUESTS = [  # 名稱、對得上你的技能、哪裡｜多久｜要什麼、缺幾人
    ("測試報表自動化", True, "品保部｜4 週，每週 6 小時｜要 Python 基礎", 2),
    ("新人教材錄影", False, "人資部｜2 週，每週 4 小時｜要 簡報、口條", 1),
    ("供應商資料比對", True, "採購部｜3 週，每週 5 小時｜要 Excel 樞紐分析", 3),
    ("展覽攤位支援", False, "行銷部｜3 天，全天｜要 英文溝通", 4),
]
SAY2 = "★＝跟你的技能對得上。選一個按 A 報名，主管同意就開始。"

# ---------- 座標（邏輯格） ----------
# 第四版（她說「第一頁元素太靠近底部邊邊，整個畫面上下留白比例不一致」）：四邊都留 MARGIN 格。
# 上：標題牌從第 10 格起；下：手機的影子和對話框最後一格在第 259 格（270－10－1）；左：標題牌從第 10 格；右：視窗與對話框到第 469 格。
MARGIN = 10
PH = (36, 54, 132, 204)          # 手機外框（54–257，影子到 259）
SC = (46, 70, 112, 164)          # 螢幕
BTN_X, BTN_W, BTN_H = 52, 100, 30
CENTERS = (114, 158, 202)        # 按鈕與右邊每一列的中線
WIN = (190, 88, 280, 144)        # 試點成績視窗（88–231）
TABR = (200, 68, text_w(TAB) + 16, 21)
DLG = (190, 236, 280, 24)        # 對話框（236–259）
ROW_X = WIN[0] + 12


def fmt(v):
    return f"{v:,}"


def build_bg():
    rnd = random.Random(11)
    cv = Canvas(W, H, "N")
    # 地下關卡的磚牆：一列 8 格高、一塊 16 格寬，隔列錯開半塊；磚面深淺兩種，左上一格亮邊
    for row in range(0, 31):
        y0 = row * 8
        off = 8 if row % 2 else 0
        for col in range(-1, 31):
            x0 = col * 16 + off
            face = "n" if rnd.random() < 0.8 else "m"
            cv.rect(x0 + 1, y0 + 1, 15, 7, face)
            cv.rect(x0 + 1, y0 + 1, 15, 1, "m" if face == "n" else "w")
            if rnd.random() < 0.25:
                cv.dot(x0 + rnd.randrange(3, 13), y0 + rnd.randrange(3, 7), "N")
    # 地板：深色石板，一格 24 寬，上緣一條亮線
    cv.rect(0, 242, W, H - 242, "K")
    cv.rect(0, 242, W, 1, "m")
    for x in range(0, W, 24):
        cv.rect(x, 243, 1, H - 243, "N")
    for x in range(12, W, 24):
        cv.rect(x, 256, 1, H - 256, "N")
    cv.rect(0, 255, W, 1, "N")
    # 標題牌：深色石牌，標題用 EPX 放大成 24 格
    tm = epx(TITLE)
    tw = len(tm[0])
    cv.rect(MARGIN, MARGIN, tw + 24, 38, "K"); cv.rect(MARGIN + 1, MARGIN + 1, tw + 22, 36, "m")
    cv.rect(MARGIN + 2, MARGIN + 2, tw + 20, 34, "K")
    cv.mask(tm, MARGIN + 12, MARGIN + 7, "W")
    # 火把兩支（火焰另外一層，播放時閃）
    for x in TORCH_X:
        cv.put("torch", x, TORCH_Y + 8)
    # 手機：圓角外框、亮面左上、暗面右下，腳下影子
    x, y, w, h = PH
    for i in range(x + 6, x + w - 2):                       # 影子
        cv.dot(i, y + h, "K"); cv.dot(i + 1, y + h + 1, "K")
    cv.rect(x, y + 3, w, h - 6, "K"); cv.rect(x + 3, y, w - 6, h, "K")
    cv.rect(x + 1, y + 1, w - 2, h - 2, "K")
    cv.rect(x + 2, y + 2, w - 4, h - 4, "P")
    cv.rect(x + w - 6, y + 4, 3, h - 8, "p"); cv.rect(x + 4, y + h - 6, w - 8, 3, "p")
    cv.rect(x + w - 3, y + 4, 1, h - 8, "q"); cv.rect(x + 4, y + h - 3, w - 8, 1, "q")
    cv.rect(x + 3, y + 4, 1, h - 12, "W"); cv.rect(x + 4, y + 3, w - 12, 1, "W")
    for cx, cy in ((x + 2, y + 2), (x + w - 3, y + 2), (x + 2, y + h - 3), (x + w - 3, y + h - 3)):
        cv.dot(cx, cy, "K")
    sx, sy, sw, sh = SC
    cv.rect(sx - 2, sy - 2, sw + 4, sh + 4, "q"); cv.rect(sx - 1, sy - 1, sw + 2, sh + 2, "K")
    cv.rect(sx, sy, sw, sh, "K")
    cv.rect(x + w // 2 - 12, y + 7, 24, 2, "q")                 # 聽筒
    hx, hy = x + w // 2, y + h - 13                              # 主按鍵
    for j in range(-5, 6):
        for i in range(-5, 6):
            r2 = i * i + j * j
            if r2 <= 25:
                cv.dot(hx + i, hy + j, "q" if r2 > 16 else "p")
    return cv


TORCH_X = (330, 452)
TORCH_Y = 22                     # 火焰的頂；火把在它下面 8 格


def button(name, icon, on=False):
    cv = Canvas(BTN_W, BTN_H)
    cv.frame(0, 0, BTN_W, BTN_H, fill="m" if on else "n", edge="Y" if on else "G")
    ic = sprite(icon)
    cv.put(icon, 6 + (12 - len(ic[0])) // 2, (BTN_H - len(ic)) // 2)
    return cv


def screen_top():
    cv = Canvas(SC[2], 30)
    cv.put("sig", 4, 3)
    cv.put("batt", SC[2] - 13, 2)
    cv.rect(4, 8, SC[2] - 8, 1, "n")
    return cv


def big_window():
    cv = Canvas(WIN[2], WIN[3])
    cv.frame(0, 0, WIN[2], WIN[3], fill="G", edge="d")
    for c in CENTERS[1:]:
        y = c - 24 - WIN[1]
        for i in range(8, WIN[2] - 8, 3):
            cv.dot(i, y, "g")
    for c in CENTERS:                                          # 每一列左邊框上的小箭頭，接手機那條虛線
        y = c - WIN[1]
        for j in range(-3, 4):
            for i in range(0, 4 - abs(j)):
                cv.dot(1 + i, y + j, "D")
    return cv


def tab():
    cv = Canvas(TABR[2], TABR[3])
    cv.frame(0, 0, TABR[2], TABR[3], fill="K", edge="Y")
    return cv


def link():
    """手機到視窗的虛線（每段 2 格、空 1 格）。"""
    x0, x1 = PH[0] + PH[2] + 2, WIN[0] - 1
    cv = Canvas(x1 - x0, 1)
    for i in range(0, x1 - x0, 3):
        cv.dot(i, 0, "Y"); cv.dot(i + 1, 0, "Y")
    return cv, x0


def roll(values):
    """分數跳動：每一格一個數字，直向疊成一條，播放時一格一格往上移。"""
    ms = [epx(fmt(v)) for v in values]
    w = max(len(m[0]) for m in ms)
    hh = max(len(m) for m in ms) + 2
    cv = Canvas(w, hh * len(ms))
    for k, m in enumerate(ms):
        cv.mask(m, 0, k * hh + (hh - len(m)), "M")
    return cv, w, hh


def dialog(rect, face=True):
    cv = Canvas(rect[2], rect[3])
    cv.frame(0, 0, rect[2], rect[3], fill="G", edge="d")
    return cv


def page2_bg():
    cv = Canvas(W, H, "K")
    cv.frame(2, 2, W - 4, H - 4, fill="G", edge="d", inner="g")
    for x, y in ((8, 8), (W - 11, 8), (8, H - 11), (W - 11, H - 11)):   # 布告欄四角的釘子
        cv.rect(x, y, 3, 3, "q"); cv.dot(x, y, "P")
    tm = epx(TITLE2)
    cv.mask(tm, 20, 14, "I")
    for k in range(1, len(QUESTS)):
        y = Q_Y0 + k * Q_PITCH - 3
        for i in range(14, W - 14, 3):
            cv.dot(i, y, "g")
    return cv


Q_Y0, Q_PITCH = 50, 44
DLG2 = (12, 232, W - 24, 28)


# ---------- 產生 ----------
def main(preview=False):
    for k in SPR:
        rows = sprite(k)
        assert len({len(r) for r in rows}) == 1, f"{k} 每一列要一樣寬"
        assert all(ch == "." or ch in PAL for r in rows for ch in r), f"{k} 用了色盤以外的字元"
    bg = build_bg()
    E = []        # 版面資料：(層, 種類, x, y, 資料, class, style)

    def img(layer, cv, x, y, cls, style=""):
        E.append((layer, "img", x, y, cv, cls, style))

    def txt(layer, s, x, y, color, cls, d0=None, cps=0.045, style=""):
        E.append((layer, "txt", x, y, (s, color, d0, cps), cls, style))
        return x + text_w(s)

    # ---- 時間表（秒） ----
    T_ON, T_PRESS, T_BTN, T_WIN = 0.3, 0.8, 2.5, 3.1
    T_ROW = [3.7 + 2.0 * k for k in range(3)]
    T_BACK = T_ROW[-1] + 1.9
    T_DLG = T_BACK + 0.2
    T_SAY = T_DLG + 0.45
    T_END = T_SAY + len(SAY) * 0.06 + 0.2

    # 手機螢幕：狀態列、APP 名稱、PRESS START、三顆按鈕、游標
    img("p1", screen_top(), SC[0], SC[1], "on")
    lw = text_w("人力活化")
    lg = Canvas(lw + 24, 16)
    lg.put("star", 0, 2); lg.put("star", lw + 15, 2)
    lg.mask(text_mask("人力活化"), 12, 3, "W")
    img("p1", lg, SC[0] + (SC[2] - lg.w) // 2, SC[1] + 11, "logo")
    ps = text_mask("PRESS START")
    for cls, col in (("ps", "W"), ("ps2", "Y")):
        c = Canvas(len(ps[0]), len(ps)); c.mask(ps, 0, 0, col)
        img("p1", c, SC[0] + (SC[2] - len(ps[0])) // 2, SC[1] + 88, cls)
    for k, (name, icon, *_rest) in enumerate(ITEMS):
        by = CENTERS[k] - BTN_H // 2
        img("p1", button(name, icon), BTN_X, by, f"bt b{k}")
        txt("p1", name, BTN_X + 22, CENTERS[k] - 6, "W", f"bt b{k}")
    by3 = CENTERS[2] - BTN_H // 2
    img("p1", button(*ITEMS[2][:2], on=True), BTN_X, by3, "b2on")
    txt("p1", ITEMS[2][0], BTN_X + 22, CENTERS[2] - 6, "W", "b2on")
    cur = Canvas(5, 7); cur.put("cursor", 0, 0)
    for k in range(3):
        img("p1", cur, BTN_X - 5, CENTERS[k] - 3, f"cu cu{k}")
    img("p1", cur, BTN_X - 5, CENTERS[0] - 3, "cu cuE")
    img("p1", cur, BTN_X - 5, CENTERS[2] - 3, "cu cuN")
    # 右邊：試點成績視窗、頁籤、虛線、每一列
    img("p1", big_window(), WIN[0], WIN[1], "win wrap-y")
    img("p1", tab(), TABR[0], TABR[1], "tab")
    txt("p1", TAB, TABR[0] + 8, TABR[1] + 4, "Y", "tab")
    lk, lx0 = link()
    rolls = []
    dx = ROW_X + max(text_w(it[3]) for it in ITEMS) + 6      # 三列的分數對齊同一條直線
    for k, (name, icon, what, lab, vals, unit) in enumerate(ITEMS):
        c, t = CENTERS[k], T_ROW[k]
        img("p1", lk, lx0, c, f"lk{k} wrap-x")
        txt("p1", what, ROW_X, c - 19, "I", f"r{k}", d0=t + 0.35, cps=0.04)
        txt("p1", lab, dx - 6 - text_w(lab), c + 4, "i", f"l{k}")   # 標籤靠右貼著數字，短標籤不會留一大塊空白
        rc, rw, rh = roll(vals)
        rolls.append((k, rc, rw, rh, len(vals), dx, c - 2))
        txt("p1", unit, dx + rw + 3, c + 4, "I", f"u{k}")
    # 對話框
    img("p1", dialog(DLG), DLG[0], DLG[1], "dl wrap-y")
    npc = Canvas(16, 16); npc.put("npc", 0, 0)
    img("p1", npc, DLG[0] + 4, DLG[1] + 4, "face")
    txt("p1", SAY, DLG[0] + 24, DLG[1] + 6, "I", "say", d0=T_SAY, cps=0.06)
    dn = Canvas(7, 4); dn.put("down", 0, 0)
    img("p1", dn, DLG[0] + DLG[2] - 14, DLG[1] + 16, "dn")
    # 火焰
    fl = Canvas(16, 8); fl.put("flame0", 0, 0); fl.put("flame1", 8, 0)

    # ---- 下一頁：任務看板 ----
    p2bg = page2_bg()
    per = Canvas(7, 10); per.put("person", 0, 0)
    star = Canvas(9, 9); star.put("star", 0, 0)
    scr = Canvas(10, 9); scr.put("scroll", 0, 0)
    T2 = 1.3
    for k, (name, mine, meta, need) in enumerate(QUESTS):
        y = Q_Y0 + k * Q_PITCH
        d = T2 + 0.3 * k
        st = f"--d:{d:.2f}s"
        img("p2", scr, 24, y + 4, "q", st)
        x = txt("p2", name, 42, y + 2, "I", "q", style=st)
        if mine:
            img("p2", star, x + 4, y + 3, "q", st)
        txt("p2", meta, 42, y + 19, "i", "q", style=st)
        nx = 344
        txt("p2", f"缺 {need} 人", nx, y + 2, "I", "q", style=st)
        for i in range(need):
            img("p2", per, nx + i * 10, y + 18, "q", f"--d:{d + 0.08 * (i + 1):.2f}s")
    cur2 = Canvas(5, 7); cur2.put("cursor", 0, 0)
    img("p2", cur2, 14, Q_Y0 + 4, "q2c", f"--d:{T2 + 1.3:.2f}s")
    img("p2", dialog(DLG2), DLG2[0], DLG2[1], "q2d", f"--d:{T2 + 1.4:.2f}s")
    img("p2", npc, DLG2[0] + 5, DLG2[1] + 6, "q2d", f"--d:{T2 + 1.4:.2f}s")
    txt("p2", SAY2, DLG2[0] + 26, DLG2[1] + 8, "I", "say2", d0=T2 + 1.6, cps=0.045)

    if preview:
        return dict(bg=bg, E=E, rolls=rolls, p2bg=p2bg, fl=fl, T=dict(T_ROW=T_ROW, T_END=T_END))
    write_html(bg, E, rolls, p2bg, fl, dict(T_ON=T_ON, T_PRESS=T_PRESS, T_BTN=T_BTN, T_WIN=T_WIN, T_ROW=T_ROW,
                                            T_BACK=T_BACK, T_DLG=T_DLG, T_SAY=T_SAY, T_END=T_END, T2=T2))


# ---------- 換頁的鏡頭 ----------
ZOOM = 3
BC = ((BTN_X + BTN_W / 2) * Z, CENTERS[2] * Z)                      # 「接任務」按鈕中心（px）
CAM_TX, CAM_TY = 960 - BC[0] * ZOOM, 540 - BC[1] * ZOOM
P2_SX = BTN_W * Z * ZOOM / 1920                                     # 下一頁從按鈕的框撐開
P2_SY = BTN_H * Z * ZOOM / 1080


def px(v):
    return f"{round(v * Z)}px"


def write_html(bg, E, rolls, p2bg, fl, T):
    out, css = {"p1": [], "p2": []}, []
    n = 0
    for layer, kind, x, y, data, cls, style in E:
        n += 1
        if kind == "img":
            cv = data
            inner = f'<img src="{cv.png()}" alt="" style="width:{px(cv.w)};height:{px(cv.h)}">'
            if "wrap-y" in cls or "wrap-x" in cls:
                el = (f'<div class="wr {cls}" style="left:{px(x)};top:{px(y)};width:{px(cv.w)};height:{px(cv.h)};'
                      f'--hh:{px(cv.h)};--ww:{px(cv.w)}"><div class="wi">{inner}</div></div>')
            else:
                el = (f'<img class="{cls}" src="{cv.png()}" alt="" style="left:{px(x)};top:{px(y)};'
                      f'width:{px(cv.w)};height:{px(cv.h)};{style}">')
        else:
            s, color, d0, cps = data
            if d0 is None:
                cv = text_img(s, color)
                el = (f'<img class="{cls}" src="{cv.png()}" alt="" style="left:{px(x)};top:{px(y)};'
                      f'width:{px(cv.w)};height:{px(cv.h)};{style}">')
            else:                    # 打字：整行先畫好，再按每個字的寬度切成一片一片，各自的出場時間（跟整行畫的一模一樣）
                whole, body = text_img(s, color), ""
                for i, ch in enumerate(s):
                    x0 = round(FONT.getlength(s[:i]))
                    x1 = whole.w if i == len(s) - 1 else round(FONT.getlength(s[:i + 1]))
                    if ch == " " or x1 <= x0:
                        continue
                    cv = Canvas(x1 - x0, whole.h); cv.im = whole.im.crop((x0, 0, x1, whole.h))
                    body += (f'<img src="{cv.png()}" alt="" style="left:{px(x0)};top:0;'
                             f'width:{px(cv.w)};height:{px(cv.h)};--d:{d0 + i * cps:.2f}s">')
                el = f'<div class="tx ty {cls}" style="left:{px(x)};top:{px(y)};{style}">{body}</div>'
        out[layer].append(el)
    for k, rc, rw, rh, nv, x, y in rolls:
        out["p1"].append(
            f'<div class="roll rl{k}" style="left:{px(x)};top:{px(y)};width:{px(rw)};height:{px(rh)};--end:-{px(rh * (nv - 1))}">'
            f'<img src="{rc.png()}" alt="" style="width:{px(rc.w)};height:{px(rc.h)}"></div>')
    flames = "".join(f'<div class="fl" style="left:{px(x)};top:{px(TORCH_Y)}"></div>' for x in TORCH_X)
    t = T
    rows_css = ""
    for k, tk in enumerate(t["T_ROW"]):
        rows_css += ("" 
            + (f".play .p8 .cu{k}{{animation:p8on {(t['T_ROW'][k + 1] if k < 2 else t['T_BACK']) - tk:.2f}s linear {tk:.2f}s}}\n" if k else "")
            + f".play .p8 .lk{k}{{animation:p8revx .25s steps(4) {tk + .1:.2f}s backwards}}"
            f".play .p8 .lk{k}>.wi{{animation:p8revxi .25s steps(4) {tk + .1:.2f}s backwards}}\n"
            f".play .p8 .l{k}{{animation:p8show .01s {tk + .95:.2f}s backwards}}\n"
            f".play .p8 .rl{k}{{animation:p8show .01s {tk + 1.05:.2f}s backwards}}\n"
            f".play .p8 .rl{k}>img{{animation:p8roll .6s steps(9) {tk + 1.05:.2f}s backwards}}\n"
            f".play .p8 .u{k}{{animation:p8show .01s {tk + 1.65:.2f}s backwards}}\n")
    html = f"""<style>
/* 8bit 像素：員工訓練 APP（人力活化系統）上架推廣。整頁畫在 480×270 的像素格上放大 4 倍。內容為虛構。由 gen_p8.py 產生。 */
.p8{{position:absolute;inset:0;overflow:hidden;background:{PAL['K']}}}
.p8 img{{position:absolute;display:block;max-width:none;image-rendering:pixelated}}
.p8 .wr img,.p8 .roll img{{position:static}}
.p8 .cam,.p8 .pg2{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
.p8 .bg{{left:0;top:0;width:1920px;height:1080px}}
/* 字全部是點陣圖（第二版）：第一版用網頁字型排字，瀏覽器裡字會跑位、疊到別的字或跑出框；改成圖以後，瀏覽器看到的就是預覽圖。 */
.p8 .tx{{position:absolute;left:0;top:0}}
.p8 .wr,.p8 .roll{{position:absolute;overflow:hidden}}
.p8 .wi{{position:absolute;left:0;top:0}}
.p8 .sr{{position:absolute;left:0;top:0;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}}
.p8 .fl{{position:absolute;width:{px(8)};height:{px(8)};overflow:hidden}}
.p8 .fl::before{{content:"";position:absolute;left:0;top:0;width:{px(16)};height:{px(8)};background:url("{fl.png()}") 0 0/{px(16)} {px(8)} no-repeat;image-rendering:pixelated}}
.p8 .roll>img{{transform:translateY(var(--end))}}
.p8 .ps,.p8 .ps2,.p8 .b2on,.p8 .cu1,.p8 .cu2,.p8 .cuE,.p8 .cuN{{visibility:hidden}}
.play .p8 .cu0{{visibility:hidden;transition:none}}
/* 播放：全部逐格出現，不用透明度。
   第三版：動畫一律只填前段（backwards），結束時回到元素本來的樣子＝最後一格。
   第二版用 both，iPhone 的 Safari 停在倒數第二格：成績視窗只開到 3/4、分數停在 80／1,120／32。
   打字的規則只套在第一頁（.cam），不然第二頁藏起來的對話框字會被播放叫出來，縮小疊在第一頁中間。 */
@keyframes p8show{{from{{visibility:hidden}}to{{visibility:visible}}}}
@keyframes p8on{{0%,100%{{visibility:visible}}}}
@keyframes p8blink{{0%,49%{{visibility:visible}}50%,100%{{visibility:hidden}}}}
@keyframes p8fall{{0%{{transform:translateY(-{px(8)});visibility:hidden}}1%{{visibility:visible}}100%{{transform:none;visibility:visible}}}}
@keyframes p8rise{{0%{{transform:translateY({px(6)});visibility:hidden}}1%{{visibility:visible}}100%{{transform:none;visibility:visible}}}}
@keyframes p8revy{{0%{{transform:translateY(calc(var(--hh) * -1));visibility:hidden}}1%{{visibility:visible}}100%{{transform:none;visibility:visible}}}}
@keyframes p8revx{{0%{{transform:translateX(calc(var(--ww) * -1));visibility:hidden}}1%{{visibility:visible}}100%{{transform:none;visibility:visible}}}}
@keyframes p8revyi{{0%{{transform:translateY(var(--hh))}}100%{{transform:none}}}}
@keyframes p8revxi{{0%{{transform:translateX(var(--ww))}}100%{{transform:none}}}}
@keyframes p8roll{{from{{transform:translateY(0)}}to{{transform:translateY(var(--end))}}}}
@keyframes p8flick{{to{{transform:translateX(-{px(8)})}}}}
.play .p8 .scr{{animation:p8on {t['T_ON']:.2f}s linear 0s}}
.play .p8 .on{{animation:p8show .01s {t['T_ON']:.2f}s backwards}}
.play .p8 .logo{{animation:p8fall .3s steps(4) {t['T_ON'] + .1:.2f}s backwards}}
.play .p8 .ps{{animation:p8on {t['T_BTN'] - .2 - t['T_PRESS']:.2f}s linear {t['T_PRESS']:.2f}s,p8blink .5s steps(1) {t['T_PRESS']:.2f}s 3}}
.play .p8 .ps2{{animation:p8on .2s linear {t['T_BTN'] - .2:.2f}s}}
.play .p8 .bt.b0{{animation:p8rise .15s steps(3) {t['T_BTN']:.2f}s backwards}}
.play .p8 .bt.b1{{animation:p8rise .15s steps(3) {t['T_BTN'] + .15:.2f}s backwards}}
.play .p8 .bt.b2{{animation:p8rise .15s steps(3) {t['T_BTN'] + .3:.2f}s backwards}}
.play .p8 .cu0{{animation:p8on {t['T_ROW'][1] - t['T_WIN']:.2f}s linear {t['T_WIN']:.2f}s}}
.play .p8 .cuE{{visibility:visible;animation:p8show .01s {t['T_BACK']:.2f}s backwards}}
.play .p8 .win{{animation:p8revy .3s steps(4) {t['T_WIN']:.2f}s backwards}}.play .p8 .win>.wi{{animation:p8revyi .3s steps(4) {t['T_WIN']:.2f}s backwards}}
.play .p8 .tab{{animation:p8show .01s {t['T_WIN'] + .35:.2f}s backwards}}
{rows_css}.play .p8 .cam .ty>img{{animation:p8show .01s var(--d) backwards}}
.play .p8 .dl{{animation:p8revy .25s steps(3) {t['T_DLG']:.2f}s backwards}}.play .p8 .dl>.wi{{animation:p8revyi .25s steps(3) {t['T_DLG']:.2f}s backwards}}
.play .p8 .face{{animation:p8show .01s {t['T_DLG'] + .3:.2f}s backwards}}
.play .p8 .dn{{animation:p8show .01s {t['T_END']:.2f}s backwards,p8blink .5s steps(1) {t['T_END']:.2f}s 3}}
.play .p8 .fl::before{{animation:p8flick .4s steps(2) 0s {round((t['T_END'] + 1.5) / .4)}}}
/* 換頁：選單點進去。游標跳到「接任務」→ 按鈕變亮 → 整頁往按鈕推近 {ZOOM} 倍 → 按鈕的框撐開成下一頁。再按一次照原路退回。 */
.p8 .cam{{transform-origin:0 0;transition:transform .6s steps(6) .45s}}
.p8.p8-next .cam{{transform:translate({CAM_TX:.0f}px,{CAM_TY:.0f}px) scale({ZOOM});transition:transform .6s steps(6) .3s}}
.p8 .cu0,.p8 .bt.b2{{transition:visibility 0s linear 1.05s}}
.p8 .cuN,.p8 .b2on{{transition:visibility 0s linear 1.05s}}
.p8.p8-next .cu0,.p8.p8-next .bt.b2{{visibility:hidden;transition-delay:.15s}}
.p8.p8-next .cuN,.p8.p8-next .b2on{{visibility:visible;transition-delay:.15s}}
.p8 .pg2{{visibility:hidden;transform:scale({P2_SX:.4f},{P2_SY:.4f});transition:transform .4s steps(4) 0s,visibility 0s linear .4s}}
.p8.p8-next .pg2{{visibility:visible;transform:none;transition:transform .4s steps(4) .9s,visibility 0s linear .9s}}
.p8 .pg2 .q,.p8 .pg2 .q2c,.p8 .pg2 .q2d,.p8 .pg2 .say2>img{{visibility:hidden;transition:visibility 0s}}
.p8.p8-next .pg2 .q,.p8.p8-next .pg2 .q2c,.p8.p8-next .pg2 .q2d,.p8.p8-next .pg2 .say2>img{{visibility:visible;transition:visibility 0s linear var(--d)}}
.p8.p8-snap *,.p8.p8-snap{{transition:none!important}}
</style>
<div class="p8" id="p8">
  <div class="sr">{TITLE}。{TAB}。""" + "。".join(f"{a}：{c}，{d} {fmt(e[-1])}{f}" for a, b, c, d, e, f in ITEMS) + f"""。{SAY}</div>
  <div class="cam">
  <img class="bg" src="{bg.png()}" alt="地下關卡的磚牆與兩支火把，中間立著一台像素手機，右邊是 RPG 的狀態視窗">
  {flames}
  <img class="scr" src="{Canvas(SC[2], SC[3], 'K').png()}" alt="" style="left:{px(SC[0])};top:{px(SC[1])};width:{px(SC[2])};height:{px(SC[3])};visibility:hidden">
  {"".join(out["p1"])}
  </div>
  <div class="pg2">
  <div class="sr">{TITLE2}。""" + "。".join(f"{a}{'（跟你的技能對得上）' if b else ''}：{c}，缺 {d} 人" for a, b, c, d in QUESTS) + f"""。{SAY2}</div>
  <img class="bg" src="{p2bg.png()}" alt="任務看板">
  {"".join(out["p2"])}
  </div>
</div>
<script>
(function(){{
  var root = document.getElementById('p8'); if (!root) return;
  function page(p2){{
    /* 播放到一半就換頁：先停掉播放（整頁直接畫好），再點進去 */
    if (p2) {{ var sc = root.closest('.scale'); if (sc) sc.classList.remove('play'); }}
    root.classList.toggle('p8-next', p2);
    var b = document.getElementById('p8-next'); if (b) b.textContent = p2 ? '回到這一頁' : '換到下一頁';
  }}
  document.addEventListener('click', function(e){{
    if (!e.target) return;
    if (e.target.id === 'p8-next') page(!root.classList.contains('p8-next'));
    if (e.target.id === 'play-p8') {{ root.classList.add('p8-snap'); page(false); void root.offsetWidth; root.classList.remove('p8-snap'); }}
  }});
}})();
</script>
"""
    (HERE / "p8.html").write_text(html, encoding="utf-8")
    print(f"p8.html {len(html) // 1024} KB，元素 {n}，播放約 {t['T_END'] + 1.5:.1f} 秒")


# ---------- 預覽（PIL 合成；這個環境沒有瀏覽器） ----------
HIDDEN = ("ps", "ps2", "b2on", "cu1", "cu2", "cuE", "cuN")


def compose(data, layer, extra=(), skip=HIDDEN, logical=False):
    base = (data["bg"] if layer == "p1" else data["p2bg"]).im.copy()
    d = ImageDraw.Draw(base); d.fontmode = "1"
    if layer == "p1":
        for x in TORCH_X:
            base.alpha_composite(data["fl"].im.crop((0, 0, 8, 8)), (x, TORCH_Y))
    for lay, kind, x, y, obj, cls, style in data["E"]:
        names = cls.split()
        if lay != layer or (any(c in skip for c in names) and not any(c in extra for c in names)):
            continue
        if kind == "img":
            base.alpha_composite(obj.im, (x, y))
        else:
            s, color, *_ = obj
            d.text((x, y), s, font=FONT, fill=RGB[color] + (255,))
    if layer == "p1":
        for k, rc, rw, rh, nv, x, y in data["rolls"]:
            base.alpha_composite(rc.im.crop((0, rh * (nv - 1), rw, rh * nv)), (x, y))
    return base if logical else base.resize((W * Z, H * Z), Image.NEAREST)


def preview():
    out = pathlib.Path("/tmp/p8"); out.mkdir(exist_ok=True)
    data = main(preview=True)
    p1 = compose(data, "p1"); p1.convert("RGB").save(out / "static.png")
    p2 = compose(data, "p2"); p2.convert("RGB").save(out / "page2.png")
    # 開機：螢幕全黑 → 名稱與 PRESS START
    boot = data["bg"].im.copy()
    d = ImageDraw.Draw(boot)
    for lay, kind, x, y, obj, cls, style in data["E"]:
        if lay == "p1" and kind == "img" and (set(cls.split()) & {"on", "logo", "ps"}):
            boot.alpha_composite(obj.im, (x, y))
    boot.resize((W * Z, H * Z), Image.NEAREST).convert("RGB").save(out / "boot.png")
    # 換頁：游標跳到「接任務」、按鈕變亮 → 推近（6 格）→ 下一頁從按鈕的框撐開（4 格）
    sel = compose(data, "p1", extra=("b2on", "cuN"), skip=HIDDEN + ("cu0",))
    frames = [("turn-0-select", sel)]
    big = sel
    for i in (2, 4, 6):
        s_ = 1 + (ZOOM - 1) * i / 6
        tx, ty = CAM_TX * i / 6, CAM_TY * i / 6
        im = Image.new("RGBA", (1920, 1080), RGB["K"] + (255,))
        # 畫面上的 (X,Y) 對應原圖 ((X-tx)/s, (Y-ty)/s)
        src = big.crop((round(-tx / s_), round(-ty / s_), round((1920 - tx) / s_), round((1080 - ty) / s_)))
        im.paste(src.resize((1920, 1080), Image.NEAREST), (0, 0))
        frames.append((f"turn-1-zoom{i}", im))
    zoomed = frames[-1][1]
    p2blank = data["p2bg"].im.resize((W * Z, H * Z), Image.NEAREST)
    for i in (1, 2, 3):
        sx = P2_SX + (1 - P2_SX) * i / 4
        sy = P2_SY + (1 - P2_SY) * i / 4
        im = zoomed.copy()
        w_, h_ = round(1920 * sx), round(1080 * sy)
        im.paste(p2blank.resize((w_, h_), Image.NEAREST), ((1920 - w_) // 2, (1080 - h_) // 2))
        frames.append((f"turn-2-open{i}", im))
    frames.append(("turn-3-page2", p2))
    for name, im in frames:
        im.convert("RGB").save(out / f"{name}.png")
    sheet = Image.new("RGB", (480 * 3, 270 * ((len(frames) + 2) // 3)), (40, 40, 40))
    for i, (name, im) in enumerate(frames):
        sheet.paste(im.convert("RGB").resize((480, 270)), ((i % 3) * 480, (i // 3) * 270))
    sheet.save(out / "turn-sheet.jpg", quality=88)
    print("preview →", out)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        preview()
    else:
        main()
