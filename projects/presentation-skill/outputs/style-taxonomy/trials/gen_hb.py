#!/usr/bin/env python3
"""產生 hb.html：手繪（黑板粉筆）的招牌頁（2026-12-11，第一批的第四張；不派獨立審查，使用者自己看）。

題目：新人上手地圖（內容虛構去敏）。虛構的「山雀科技 軟體研發部」3 樓，給新進的軟體工程師。
她用表單定的（2026-12-11）：媒材「黑板＋粉筆」；配色「大地色」（米白、赭黃、苔綠，磚紅當提醒，轉成粉筆的顏色）；
地圖的樣子「辦公室樓層圖」；內容「時間、系統工具、找誰三樣都放」；新人職位「研發部軟體工程師」；換頁「由模型決定」。
原本的媒材是報到那天，有人在白板／黑板上畫給你看的樓層圖：一邊畫一邊講「你先去這裡、再去那裡」。

黑板粉筆的講究（做的時候逐條對照）：
  1. 樓層圖就是整頁（背景跟內容拆不開）：整面黑板就是 3 樓，房間的牆是粉筆線，每一站的字寫在那個房間裡；
     走廊上一條虛線＝走的順序，從入口出發，每一站在門口轉進去。拿掉樓層圖，頁面只剩一堆字。
  2. 每一站同一個寫法，四行三層（字站在東西上）：圈起來的號碼＋什麼時候（赭黃）→ 房間名（最大）→ 要做的事 →
     人形＋找誰（苔綠）與方框＋系統（赭黃方框）合成一行、字小一號、顏色淡一點。人形＝找誰、方框＝系統，右上角畫一次圖例。
     每個房間只留一樣認得出的家具（櫃台、螢幕、你的四張桌、圓桌、機架、組長的桌椅）。
  3. 單位畫得出來：底下那把尺是前 90 天，一格＝一週（13 格），號碼照真正的天數落在尺上，
     看得出前兩週擠在左邊（四站），後面兩站隔很遠。「什麼時候」只寫在房間裡，尺上只落號碼（不重複寫）。下一頁五欄等寬＝五天，每一欄一個小時鐘＝每天一次對進度。
  4. 粉筆是粉筆：線有顆粒、斷斷續續、微微抖，沒有一條是電腦的直線；同一支筆的線粗細一致。
     字用手寫體（芫荽），也蓋上同一種顆粒。顏色是粉筆的顏色（偏粉、不飽和），只有四支：白、赭黃、苔綠、磚紅。
  5. 磚紅只用在「有期限、一定要做」：第 3 個月的轉正面談（地圖上圈起來、尺上那一點）、下一頁週五的第一個 PR（劃線）。
  6. 黑板是一個地方：黑板有木框與放粉筆的溝槽（三支粉筆），板面有擦過的舊粉筆灰、深淺不均；字不墊色塊。
  7. 動態照「一邊畫一邊講」的順序（約 22 秒，粉筆的速度，不回彈）：先寫標題 → 畫外牆與隔間 → 畫時間尺（全景）→
     鏡頭沿走廊推近 1.8 倍：滑到一站的同時虛線走到門口 → 到了就圈號碼、字一行一行寫 → 停一下 → 滑到下一站；
     第 6 站寫完用磚紅圈轉正面談 → 鏡頭拉回全景，尺上的號碼一個一個落下。畫完就靜止。
     鏡頭是她選的（2026-12-11：第一頁太密，選「刪重複＋分層＋鏡頭推近」）；靜止畫面＝拉回後的全景，資訊一樣多。
  8. 換頁＝板擦把黑板擦掉，只留下你的座位區，座位區放大成下一頁：
     板擦由左往右擦過去，擦過的地方留下粉筆灰；座位區的牆往外推開、變成下一頁的框；
     框裡寫第一週五天的安排。按到一半再按一次會從當下折回去（用 transition 做）。
     前三張用過沿時間推、圖變形、推進裝置，這張是媒材自己的動作（擦黑板）。
  9. 順（共用規則）：動態只改 transform 與 opacity；鏡頭是 .cam 一層的 transform（位移＋縮放），不加 will-change，
     讓瀏覽器推近後用推近的倍數重畫字。粉筆線用 2 倍解析度算（推近才不糊），檔案只多約 0.2 MB。粉筆線、粉筆灰、木框、板擦都在產生頁面時用 PIL 算成 WebP；
     「寫字、畫線」是外框往一個方向滑開、裡面反向滑回（兩層都是合成層），不改 dashoffset、不即時套濾鏡。
     不每格改根元素的自訂屬性（--t、--d 是每個元素固定的延遲與長度，寫死在 style 上）。
 10. 標題寫這一頁是什麼：這一頁「研發部 3 樓：新人上手地圖」、下一頁「第一週：五天的安排」。

這一頁是最精緻的做法（招牌頁＝最精緻）。簡單版可以省的：粉筆灰、線的抖動、家具小圖、板擦的換頁（改淡入淡出）、尺上的號碼。
不能省的：樓層圖就是整頁、每站同一個寫法（號碼、時間、事、人、系統）、走廊上的順序、一格一週的尺、四支粉筆的顏色分工。

自己看三輪（PIL 合成的原尺寸畫面，見下面 preview()）：
  第一輪：號碼圈、人形、方框的位置全部偏掉（圖示裁切後沒補回偏移）→ 圖示改用局部座標、回傳偏移再放；
          上排房間的門弧畫在門洞外面 → 門軸放在門洞左邊、門片沿牆；會議室的桌子壓到字 → 移到右下角；
          磚紅大圈蓋住第 6 站的字 → 只圈「轉正面談」；播放算出來 36 秒太長 → 每站的行改成錯開開始寫，全長約 13.6 秒；
          下一頁上半擠、下半空 → 字放大、時鐘下面加「那天導師會問的」。
  第二輪：板擦留下的粉筆灰像電視雜訊 → 改成柔的縱向擦痕；背景舊粉筆灰太像雲 → 調淡；實驗室機架壓到門 → 往下移。
  第三輪：座位區放大時裡面的桌子一開始就淡掉，看不出是「推進座位區」→ 讓它跟著放大到快推完才淡；
          板擦那一層沒有 overflow:hidden，外框滑走時內容不會被切掉 → 補上。
字型：芫荽 Iansui（SIL Open Font License 1.1，npm @fontsource/iansui），只包用到的分塊（見 hbfont.py）。
這個環境沒有瀏覽器：自己看用 preview()——用同一份版面資料、同一個字型、同一批圖在 PIL 裡合成原尺寸的畫面
（靜止、播放途中、換頁途中），不是瀏覽器截圖。
第二版（她說第一頁密密麻麻，選了刪重複＋分層＋鏡頭推近）自己看三輪：
  第一輪：①的櫃台貼到「員工入口網」的方框 → 移到右下角、字的下面；播放 26.8 秒太長 → 字寫快一點、停留短一點、
          尺上的號碼在拉回快結束時就開始落，約 22 秒。
  第二輪：推近第 ②、③ 站時畫面上緣切到半行標題 → 上排兩站框低一點，標題整個在畫面外。
  第三輪：換頁（板擦、座位區推開）與下一頁不受鏡頭影響（鏡頭播完已回到全景；播放到一半按換頁會先停掉播放）。
執行：python3 gen_hb.py（需要 numpy、Pillow）；python3 gen_hb.py --preview 另外輸出 /tmp/hb/*.png。
"""
import base64
import html
import io
import math
import pathlib
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import hbfont as F

HERE = pathlib.Path(__file__).parent
W, H = 1920, 1080
R = random.Random(11)
NR = np.random.default_rng(11)

# ───────── 用色：粉筆的顏色（大地色轉成粉筆）；色碼是示範，做簡報時問 ─────────
BOARD = (36, 47, 41)            # 板面：帶綠的石板色
CH_W = (236, 232, 219)          # 白粉筆（米白）
CH_D = (178, 182, 168)          # 白粉筆寫得輕（次要的字）
CH_Y = (226, 186, 104)          # 赭黃
CH_G = (172, 200, 140)          # 苔綠
CH_R = (231, 132, 106)          # 磚紅（提醒）；對板面 5.2:1（12-11 她選調亮到 ≥5:1，原本 226,124,98 只有 4.8:1）
mixc = lambda c, k: tuple(round(a * (1 - k) + b * k) for a, b in zip(c, BOARD))
CH_Gd = mixc(CH_G, 0.2)         # 找誰、系統那一行：同色但淡一點（次要）
CH_Yd = mixc(CH_Y, 0.2)
hexc = lambda c: "#%02X%02X%02X" % c

# ───────── 黑板的範圍 ─────────
BX0, BY0, BX1, BY1 = 24, 24, 1896, 1024      # 板面（木框裡面）

# ───────── 樓層圖（1920×1080 的座標）─────────
PX0, PX1 = 96, 1824             # 外牆左右
TY0, TY1 = 216, 488             # 上排房間
CY0, CY1 = 488, 552             # 走廊
BY_0, BY_1 = 552, 824           # 下排房間
CORR = (CY0 + CY1) / 2
ROOMS = {   # 房間：x0, x1, 上排或下排, 門的 x（門開在走廊那一側）
    2: (96, 456, "top", 392),
    3: (456, 1824, "top", 492),
    1: (96, 456, "bot", 392),
    4: (456, 856, "bot", 780),
    5: (856, 1400, "bot", 1316),
    6: (1400, 1824, "bot", 1452),
}
DOOR = 56

# ───────── 內容（虛構）─────────
# 號碼、什麼時候、第幾天（落在尺上）、房間、要做的事、找誰、系統
STOPS = [
    (1, "第 1 天", 1, "櫃台・人資", "報到、領門禁卡與筆電", "人資 陳姐", "員工入口網"),
    (2, "第 1 天", 1, "IT 服務台", "開帳號、裝好 VPN", "IT 阿哲", "VPN、Email"),
    (3, "第 1 週", 7, "你的座位（導師在隔壁）", "把專案在自己電腦跑起來", "導師 小林", "GitLab"),
    (4, "第 2 週起", 14, "會議室 A", "每天 9:30 站會、認領工作", "PM 安妮", "Jira"),
    (5, "第 1 個月", 30, "測試實驗室", "第一個功能跑過整套測試", "測試組 老王", "Jenkins"),
    (6, "第 3 個月", 90, "組長辦公室", "轉正面談", "組長 周哥", "考核表"),
]
DAYS = 90
RU0, RU1, RUY = 176, 1760, 936          # 時間尺：第 0 天到第 90 天
day_x = lambda d: RU0 + (RU1 - RU0) * d / DAYS
assert DAYS % 7 == 6                    # 13 週又 6 天：尺畫 13 格整週，最後一小段到第 90 天

WEEK = [   # 下一頁：第一週
    ("週一", ["報到、領筆電", "開帳號、裝 VPN"], "陳姐、IT 阿哲", "員工入口網"),
    ("週二", ["把專案在自己", "電腦跑起來"], "導師 小林", "GitLab"),
    ("週三", ["聽導師講系統架構", "讀程式碼"], "導師 小林", "內部 Wiki"),
    ("週四", ["第一次站會", "認領第一張單"], "PM 安妮", "Jira"),
    ("週五", ["送出第一個 PR"], "導師 小林 審", "GitLab"),
]
# 下一頁的框＝座位區的牆推開後的位置
QX0, QX1, QY0, QY1 = 96, 1824, 216, 1000

# ───────── 粉筆的顆粒（整面黑板共用一張，線與字落在同一個板面上）─────────
_n = NR.random((H, W)).astype(np.float32)
TOOTH = np.asarray(Image.fromarray((_n * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.75)), np.float32) / 255
TOOTH = (TOOTH - TOOTH.mean()) / TOOTH.std()
_lf = NR.random((H // 40 + 2, W // 40 + 2)).astype(np.float32)
LOWF = np.asarray(Image.fromarray((_lf * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
# 粉筆線用 2 倍解析度畫（鏡頭推近 1.8 倍時線才不會糊）；顆粒也做一張 2 倍的，顯示回 1 倍時大小跟原本一樣
RES = 2
_n2 = NR.random((H * RES, W * RES)).astype(np.float32)
TOOTH2 = np.asarray(Image.fromarray((_n2 * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.75 * RES)), np.float32) / 255
TOOTH2 = (TOOTH2 - TOOTH2.mean()) / TOOTH2.std()
LOWF2 = np.asarray(Image.fromarray((_lf * 255).astype(np.uint8)).resize((W * RES, H * RES), Image.BICUBIC), np.float32) / 255


def chalk_alpha(mask, x0, y0, press=1.0, res=1):
    """把筆畫的遮罩（0–1）變成粉筆：板面的凹處沾不到粉，邊緣散開。x0, y0 是這個解析度下的像素座標。"""
    h, w = mask.shape
    t = (TOOTH2 if res == 2 else TOOTH)[y0:y0 + h, x0:x0 + w]
    lf = (LOWF2 if res == 2 else LOWF)[y0:y0 + h, x0:x0 + w]
    k = np.clip((t + 1.05 * press - 0.15) / 1.1, 0, 1)
    k = k ** 0.9
    a = mask * k * (0.80 + 0.2 * lf)
    return np.clip(a, 0, 1)


def wobble(pts, amp=1.1, step=10.0, seed=None):
    """手畫的線：沿線切成小段，垂直方向加低頻的抖動（不是每點亂跳）。"""
    rr = random.Random(seed)
    out = []
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        L = math.hypot(xb - xa, yb - ya)
        n = max(2, int(L / step))
        nx, ny = (-(yb - ya) / L, (xb - xa) / L) if L else (0, 0)
        ph, ph2 = rr.uniform(0, 6.3), rr.uniform(0, 6.3)
        for i in range(n):
            f = i / n
            d = amp * (math.sin(f * 5.1 + ph) * 0.7 + math.sin(f * 13.7 + ph2) * 0.3)
            out.append((xa + (xb - xa) * f + nx * d, ya + (yb - ya) * f + ny * d))
    out.append(pts[-1])
    return out


def stroke_img(polys, width, color, press=1.0, pad=10, dashes=None, amp=1.1, seed=None):
    """畫一組粉筆線，回傳 (RGBA 圖, 左上 x, 左上 y)。polys：多條折線。
    座標都是 1920×1080 的；回傳的圖是 RES 倍大（顯示時寬高除以 RES）。"""
    allp = [p for poly in polys for p in poly]
    x0 = int(min(p[0] for p in allp) - pad)
    y0 = int(min(p[1] for p in allp) - pad)
    x1 = int(max(p[0] for p in allp) + pad)
    y1 = int(max(p[1] for p in allp) + pad)
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    S = 3
    m = Image.new("L", ((x1 - x0) * S, (y1 - y0) * S), 0)
    d = ImageDraw.Draw(m)
    for j, poly in enumerate(polys):
        pts = wobble(poly, amp=amp, seed=(seed or 0) * 31 + j)
        pts = [((x - x0) * S, (y - y0) * S) for x, y in pts]
        if dashes:
            on, off = dashes
            acc, draw_on, seg = 0.0, True, [pts[0]]
            for a, b in zip(pts, pts[1:]):
                L = math.hypot(b[0] - a[0], b[1] - a[1]) / S
                acc += L
                seg.append(b)
                if acc >= (on if draw_on else off):
                    if draw_on and len(seg) > 1:
                        d.line(seg, fill=255, width=int(width * S), joint="curve")
                    draw_on, acc, seg = not draw_on, 0.0, [b]
            if draw_on and len(seg) > 1:
                d.line(seg, fill=255, width=int(width * S), joint="curve")
        else:
            d.line(pts, fill=255, width=int(width * S), joint="curve")
            r = width * S / 2
            for (x, y) in (pts[0], pts[-1]):
                d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(S * 0.6)).resize(((x1 - x0) * RES, (y1 - y0) * RES), Image.LANCZOS)
    a = chalk_alpha(np.asarray(m, np.float32) / 255, x0 * RES, y0 * RES, press, RES)
    rgba = np.zeros(((y1 - y0) * RES, (x1 - x0) * RES, 4), np.uint8)
    rgba[..., :3] = color
    rgba[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA"), x0, y0


def ellipse_pts(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=48, over=0.0):
    a1 = a1 + over
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def rect_pts(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


# ───────── 素材登記：每一張圖存成 WebP（data URI）─────────
IMGS = {}


def put_img(key, im):
    IMGS[key] = im
    return key


def webp_uri(im, q=82, lossless=False, aq=100):
    b = io.BytesIO()
    if lossless:
        im.save(b, "WEBP", lossless=True, method=6)
    else:
        im.save(b, "WEBP", quality=q, method=6, alpha_quality=aq)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


# ───────── 元素：畫面上每一個會「被寫出來」的東西 ─────────
# group：p1（板擦擦掉的那一層）、r3w（座位區的牆，換頁時推開）、r3c（座位區裡的東西，換頁時放大淡掉）、
#        p2（下一頁，照順序寫出來）、p2f（下一頁的框，推完才淡入）
# 子元素都用整張 1920×1080 的絕對座標放，最後 fit() 算出外框。
EL = []
TEXT_ALL = []


class El:
    def __init__(self, group, t, d, dirn="l"):
        self.group, self.t, self.d, self.dirn = group, t, d, dirn
        self.kids = []
        self.zoom = None
        self.x = self.y = self.w = self.h = 0
        EL.append(self)

    def img(self, key, ax, ay):
        self.kids.append(["img", key, ax, ay])
        return self

    def txt(self, text, ax, ay, size, color):
        TEXT_ALL.append(text)
        self.kids.append(["txt", text, ax, ay, size, color])
        return self

    def fit(self, m=3):
        boxes = []
        for k in self.kids:
            if k[0] == "img":
                im = IMGS[k[1]]
                boxes.append((k[2], k[3], k[2] + im.width / RES, k[3] + im.height / RES))
            else:
                boxes.append((k[2], k[3], k[2] + F.width(k[1], k[4]) + 4, k[3] + line_h(k[4])))
        x0 = math.floor(min(b[0] for b in boxes)) - m
        y0 = math.floor(min(b[1] for b in boxes)) - m
        x1 = math.ceil(max(b[2] for b in boxes)) + m
        y1 = math.ceil(max(b[3] for b in boxes)) + m
        self.x, self.y, self.w, self.h = x0, y0, x1 - x0, y1 - y0
        self.rel = [[k[0], k[1], k[2] - x0, k[3] - y0] + k[4:] for k in self.kids]


def line_h(size):
    return round(size * 1.3)


def text_el(group, x, y, text, size, color, t, cps=9.0):
    """一行粉筆字，(x, y) 是行框左上。cps：每秒寫幾個字（粉筆約 9；簡報裡的小字可以快一點）。"""
    n = len(text.replace(" ", ""))
    e = El(group, t, max(0.2, n / cps), "l")
    e.txt(text, x, y, size, color)
    return e


def stroke_el(group, polys, width, color, t, d, dirn, press=1.0, dashes=None, amp=1.1, pad=10):
    im, x0, y0 = stroke_img(polys, width, color, press, pad, dashes, amp, seed=len(EL) + 7)
    k = put_img(f"s{len(IMGS)}", im)
    return El(group, t, d, dirn).img(k, x0, y0)


# 小圖示（人形、方框、號碼圈）：用局部座標畫，回傳 (key, 偏移 x, 偏移 y)；同一支筆
_ICON = {}


def icon(name, polys, width, color, amp=0.5, press=1.0):
    if name not in _ICON:
        P = 40
        im, x0, y0 = stroke_img([[(x + P, y + P) for x, y in p] for p in polys], width, color, press, pad=4, amp=amp,
                                seed=sum(map(ord, name)))
        _ICON[name] = (put_img("i" + name, im), x0 - P, y0 - P)
    return _ICON[name]


def person(color, tag="", k=1.0):
    """人形，局部座標 0–18 寬、0–37 高（乘上 k）。"""
    polys = [ellipse_pts(9, 6.5, 6, 6, n=24, over=0.5), [(9, 13), (9, 26)], [(1, 19), (9, 16), (17, 19)],
             [(9, 26), (3, 37)], [(9, 26), (15, 37)]]
    polys = [[(x * k, y * k) for x, y in p] for p in polys]
    return icon(f"person{tag}{k}{hexc(color)}", polys, 2.8 * max(k, 0.85), color, amp=0.35)


def box(w, h, color, seed):
    rr = random.Random(seed)
    j = lambda: rr.uniform(-1.6, 1.6)
    p = [(0 + j(), 0 + j()), (w + j(), 0 + j()), (w + j(), h + j()), (0 + j(), h + j()), (3 + j(), -1 + j())]
    return icon(f"box{w:.0f}x{h:.0f}-{seed}", [p], 2.6, color, amp=0.6)


def ring(r, color, width, seed):
    """圈起來的號碼：手畫的圈，收尾超過起點一點。中心 (0, 0)。"""
    rr = random.Random(seed)
    a0 = rr.uniform(-2.2, -1.2)
    pts = [(r * math.cos(a0 + 2 * math.pi * 1.08 * i / 60) * (1 + 0.04 * math.sin(i / 9)),
            r * 0.95 * math.sin(a0 + 2 * math.pi * 1.08 * i / 60)) for i in range(61)]
    return icon(f"ring{r}-{seed}-{hexc(color)}", [pts], width, color, amp=0.3)


def put_icon(e, ic, ax, ay):
    key, ox, oy = ic
    e.img(key, ax + ox, ay + oy)


def number_el(group, n, cx, cy, r, size, color, t, d=0.3, width=3.0, seed=0):
    e = El(group, t, d, "l")
    put_icon(e, ring(r, color, width, seed), cx, cy)
    e.txt(str(n), cx - F.width(str(n), size) / 2, cy - line_h(size) / 2 - 1, size, color)
    return e


def who_el(group, x, y, who, size, t, cps=12.0):
    """人形＋找誰（苔綠）：(x, y) 是人形頭頂左邊。"""
    e = El(group, t, 0.15 + len(who) / cps, "l")
    put_icon(e, person(CH_G), x, y)
    e.txt(who, x + 30, y + 18 - line_h(size) / 2, size, CH_G)
    return e


def sys_el(group, x, y, system, size, t, h=40, seed=0, cps=12.0):
    """方框＋系統（赭黃）：(x, y) 是方框左上。"""
    sw = F.width(system, size) + 26
    e = El(group, t, 0.15 + len(system) / cps, "l")
    put_icon(e, box(sw, h, CH_Y, seed), x, y)
    e.txt(system, x + 13, y + h / 2 - line_h(size) / 2, size, CH_Y)
    return e


# ════════════════════ 版面與時間表 ════════════════════
def walls(t):
    """外牆與隔間，依畫的順序。回傳畫完的時間。"""
    WW = 5.2
    segs = []

    def hseg(x0, x1, y, group, dirn="l"):
        segs.append((group, [[(x0, y), (x1, y)]], dirn, abs(x1 - x0)))

    def vseg(x, y0, y1, group, dirn="t"):
        segs.append((group, [[(x, y0), (x, y1)]], dirn, abs(y1 - y0)))

    # 外牆：上（②、③）→ 右 → 下 → 左（入口在走廊左端，留空）
    hseg(PX0, 456, TY0, "p1")
    hseg(456, PX1, TY0, "r3w:top")
    vseg(PX1, TY0, TY1, "r3w:right")
    vseg(PX1, BY_0, BY_1, "p1")
    hseg(PX1, PX0, BY_1, "p1", "r")
    vseg(PX0, BY_1, BY_0, "p1", "b")
    vseg(PX0, TY1, TY0, "p1", "b")
    t0 = t
    for g, polys, dirn, L in segs:
        d = L / 2600 + 0.08
        e = stroke_el(g.split(":")[0], polys, WW, CH_W, t, d, dirn, press=1.05)
        if g.startswith("r3w"):
            e.zoom = g.split(":")[1]
        t += d
    end_outer = t
    # 隔間（跟外牆同時開始畫另一半，較快）：走廊兩側的牆（留門）、房間之間的牆
    t = t0 + 0.9
    inner = []
    x2d, x3d = ROOMS[2][3], ROOMS[3][3]
    inner.append(("p1", [[(PX0, TY1), (x2d, TY1)], [(x2d + DOOR, TY1), (456, TY1)]], "l"))
    inner.append(("r3w:bottom", [[(456, TY1), (x3d, TY1)], [(x3d + DOOR, TY1), (PX1, TY1)]], "l"))
    polys = []
    for k, (a, b) in zip((1, 4, 5, 6), ((96, 456), (456, 856), (856, 1400), (1400, 1824))):
        dx = ROOMS[k][3]
        polys += [[(a, BY_0), (dx, BY_0)], [(dx + DOOR, BY_0), (b, BY_0)]]
    inner.append(("p1", polys, "l"))
    inner.append(("r3w:left", [[(456, TY0), (456, TY1)]], "t"))
    inner.append(("p1", [[(456, BY_0), (456, BY_1)], [(856, BY_0), (856, BY_1)], [(1400, BY_0), (1400, BY_1)]], "t"))
    for g, polys, dirn in inner:
        e = stroke_el(g.split(":")[0], polys, WW * 0.85, CH_W, t, 0.5, dirn, press=1.0)
        if g.startswith("r3w"):
            e.zoom = g.split(":")[1]
        t += 0.18
    # 門：門軸在門洞左邊，門片沿牆、開弧往房間裡
    for k, (x0, x1, row, dx) in ROOMS.items():
        g = "r3c" if k == 3 else "p1"
        if row == "top":
            y = TY1
            arc = ellipse_pts(dx, y, DOOR, DOOR, 1.5 * math.pi, 2 * math.pi, 16)
            leaf = [(dx, y), (dx, y - DOOR)]
        else:
            y = BY_0
            arc = ellipse_pts(dx, y, DOOR, DOOR, 0, 0.5 * math.pi, 16)
            leaf = [(dx, y), (dx, y + DOOR)]
        stroke_el(g, [leaf, arc], 2.0, CH_D, t + 0.1, 0.3, "l", press=0.8, amp=0.3)
    return max(end_outer, t + 0.4)


def ruler(t):
    """底下的時間尺：一格＝一週。"""
    weeks = DAYS // 7
    polys = [[(RU0, RUY), (RU1, RUY)]]
    for k in range(weeks + 1):
        x = day_x(7 * k)
        polys.append([(x, RUY - 9), (x, RUY + 9)])
    polys.append([(RU1, RUY - 14), (RU1, RUY + 14)])
    stroke_el("p1", polys, 2.6, CH_D, t, 0.9, "l", press=0.9, amp=0.5)
    bx0, bx1 = day_x(49), day_x(56)
    stroke_el("p1", [[(bx0, RUY - 20), (bx0, RUY - 27), (bx1, RUY - 27), (bx1, RUY - 20)]], 2.0, CH_D, t + 0.8, 0.25, "l",
              press=0.8, amp=0.3)
    text_el("p1", (bx0 + bx1) / 2 - F.width("1 週", 22) / 2, RUY - 62, "1 週", 22, CH_D, t + 0.95)
    text_el("p1", 92, RUY - line_h(24) / 2, "時間", 24, CH_D, t)
    text_el("p1", RU1 - F.width("90 天", 22) / 2, RUY + 18, "90 天", 22, CH_D, t + 0.9)
    return t + 0.9


def ruler_mark(n, when, day, t, red=False):
    x = day_x(day)
    col = CH_R if red else CH_Y
    off = {1: -19, 2: 19}.get(n, 0)
    cx, cy, r = x + off, RUY - 36, 15
    number_el("p1", n, cx, cy, r, 21, col, t, 0.25, 2.6, seed=n)
    stroke_el("p1", [[(cx, cy + r + 2), (x, RUY - 3)]], 2.0, col, t + 0.2, 0.12, "t", press=0.8, amp=0.2)
    # 什麼時候只寫在房間裡；尺上只落號碼（不重複寫一次）


def whosys_el(group, x, y, who, system, size, t, h=34, seed=0, cps=14.0):
    """找誰＋系統合成一行（次要：字小一號、顏色淡一點）。(x, y) 是這一行的左上。"""
    e = El(group, t, 0.2 + (len(who) + len(system)) / cps, "l")
    k = 0.72
    put_icon(e, person(CH_Gd, "s", k), x, y + h / 2 - 37 * k / 2)
    e.txt(who, x + 22, y + h / 2 - line_h(size) / 2, size, CH_Gd)
    bx = x + 22 + F.width(who, size) + 20
    sw = F.width(system, size) + 22
    put_icon(e, box(sw, h, CH_Yd, seed), bx, y)
    e.txt(system, bx + 11, y + h / 2 - line_h(size) / 2, size, CH_Yd)
    return e


def station(n, when, room, todo, who, system, t, group):
    """一站四行，三層：號碼圈＋什麼時候 → 房間名（最大）→ 要做的事 → 找誰＋系統（一行，小、淡）。
    每一行比前一行晚一點開始寫（像邊講邊寫）。回傳寫完的時間。"""
    x0, x1, row, dx = ROOMS[n]
    ry = TY0 if row == "top" else BY_0
    lx = 712 if n == 3 else x0 + 26
    y = ry + 20
    r = 20
    col = CH_R if n == 6 else CH_W
    number_el(group, n, lx + r, y + r, r, 27, col, t, 0.3, 3.0, seed=n + 40)
    e = text_el(group, lx + 2 * r + 12, y + r - line_h(27) / 2, when, 27, CH_R if n == 6 else CH_Y, t + 0.12, cps=16)
    end = e.t + e.d
    y += 2 * r + 10
    e = text_el(group, lx, y, room, 40, CH_W, t + 0.3, cps=16)
    end = max(end, e.t + e.d)
    y += line_h(40)
    e = text_el(group, lx, y, todo, 26, CH_W, t + 0.55, cps=22)
    end = max(end, e.t + e.d)
    y += line_h(26) + 12
    e = whosys_el(group, lx, y, who, system, 22, t + 0.8, seed=n, cps=24)
    return max(end, e.t + e.d)


def furniture(t):
    """每個房間只留一樣認得出的家具（不寫字），放在字旁邊的空處。"""
    fx = []
    # ① 櫃台：L 形檯面（右下角、字的下面）
    fx.append(("p1", [[(300, 808), (300, 776), (440, 776)], [(318, 808), (318, 794), (440, 794)]], CH_D))
    # ② IT：螢幕
    fx.append(("p1", [rect_pts(372, 252, 432, 294), [(402, 294), (402, 308)], [(388, 310), (416, 310)]], CH_D))
    # ③ 座位區：你的那一組四張桌（星號＝你的座位，旁邊那張＝導師）
    desks = []
    for i in range(2):
        for j in range(2):
            x, y = 506 + j * 84, 262 + i * 70
            desks.append(rect_pts(x, y, x + 74, y + 54))
    fx.append(("r3c", desks, CH_D))
    star = []
    cx, cy = 543, 289
    for k in range(6):
        a = -math.pi / 2 + k * 4 * math.pi / 5
        star.append((cx + 15 * math.cos(a), cy + 15 * math.sin(a)))
    fx.append(("r3c", [star], CH_Y))
    # ④ 會議室：右下角的圓桌與椅子
    tab = [ellipse_pts(780, 770, 34, 20, n=28)]
    for k in range(6):
        a = k * math.pi / 3
        tab.append(ellipse_pts(780 + 50 * math.cos(a), 770 + 34 * math.sin(a), 7, 7, n=10))
    fx.append(("p1", tab, CH_D))
    # ⑤ 測試實驗室：機架
    lab = [rect_pts(1250, 640, 1340, 800)]
    for k in range(4):
        lab.append([(1258, 676 + k * 32), (1332, 676 + k * 32)])
    fx.append(("p1", lab, CH_D))
    # ⑥ 組長室：桌子與椅子
    fx.append(("p1", [rect_pts(1700, 650, 1790, 704), ellipse_pts(1745, 728, 14, 10, n=14)], CH_D))
    for i, (g, polys, c) in enumerate(fx):
        stroke_el(g, polys, 2.4, c, t + i * 0.05, 0.45, "l", press=0.85, amp=0.6)


# ───────── 鏡頭：播放時先看全景，沿走廊推近到每一站，最後拉回全景 ─────────
CAM_S = 1.8                      # 推近的倍數
CAM_MOVE = 0.9                   # 鏡頭從一站滑到下一站的秒數
CAM_BACK = 1.1                   # 最後拉回全景的秒數
CAM_EASE = (0.45, 0.0, 0.25, 1.0)
CAM = [(0.0, 1.0, 0.0, 0.0)]     # (秒, 倍數, tx, ty)：螢幕座標＝原座標×倍數＋(tx, ty)；兩點之間是一段移動或停留
VIEW = {   # 每一站鏡頭要框住的範圍（房間＋門口那一段走廊）
    # 上排兩站往下框一點，標題和副標整個留在畫面外（不切半行字）
    1: (96, CY0 - 10, 456, BY_1), 2: (96, 204, 456, 784), 3: (470, 204, 1090, 784),
    4: (456, CY0 - 10, 856, BY_1), 5: (856, CY0 - 10, 1400, BY_1), 6: (1400, CY0 - 10, 1824, BY_1),
}


def cam_at(n):
    x0, y0, x1, y1 = VIEW[n]
    s = CAM_S
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    tx = min(0.0, max(W - W * s, W / 2 - cx * s))   # 不推到黑板外面
    ty = min(0.0, max(H - H * s, H / 2 - cy * s))
    return s, tx, ty


def route_and_stops(t):
    """入口 → 沿走廊 → 每一站：鏡頭滑過去的同時虛線走到門口、轉進去；到了就寫那一站，停一下再走。
    最後一站寫完用磚紅圈「轉正面談」，鏡頭拉回全景，尺上的號碼一個一個落下。"""
    text_el("p1", PX0 + 12, CORR - line_h(22) / 2, "入口", 22, CH_D, t - 0.6)
    x = PX0 + 66
    head = lambda xx, yy, dy: [(xx - 7, yy - 8 * dy), (xx, yy), (xx + 7, yy - 8 * dy)]
    for (n, when, day, room, todo, who, system) in STOPS:
        x0, x1, row, dx = ROOMS[n]
        # 鏡頭移動：從 t 到 t + CAM_MOVE
        CAM.append((t, *CAM[-1][1:]))
        CAM.append((t + CAM_MOVE, *cam_at(n)))
        door_c = dx + DOOR / 2 + (-8 if n == 1 else 8 if n == 2 else 0)
        tt = t + 0.15
        if door_c - x > 20:
            L = door_c - x
            d = min(CAM_MOVE - 0.35, L / 1700 + 0.08)
            stroke_el("p1", [[(x, CORR), (door_c, CORR)]], 3.0, CH_Y, tt, d, "l", press=0.95, dashes=(14, 11), amp=0.4)
            tt += d
            x = door_c
        dy = -1 if row == "top" else 1
        yb = TY1 + 10 if row == "top" else BY_0 - 10
        stroke_el("p1", [[(door_c, CORR), (door_c, yb)], head(door_c, yb, dy)], 3.0, CH_Y, tt, 0.18,
                  "b" if row == "top" else "t", press=0.95, amp=0.3)
        t += CAM_MOVE - 0.1
        grp = "r3c" if n == 3 else "p1"
        end = station(n, when, room, todo, who, system, t, grp)
        if n == 6:
            end = red_ring(end + 0.1)
        t = end + 0.4                 # 寫完停一下，讓人讀
    # 拉回全景
    CAM.append((t, *CAM[-1][1:]))
    CAM.append((t + CAM_BACK, 1.0, 0.0, 0.0))
    t += CAM_BACK * 0.7             # 拉回快到全景時，尺上的號碼開始一個一個落下
    for k, (n, when, day, *_rest) in enumerate(STOPS):
        ruler_mark(n, when, day, t + k * 0.16, red=(n == 6))
    return max(CAM[-1][0], t + 5 * 0.16 + 0.4)


def title(t):
    text_el("p1", 92, 52, "研發部 3 樓：新人上手地圖", 72, CH_W, t, cps=13)
    t += 0.95
    parts = [("前 90 天會走過 ", CH_W), ("6 個地方", CH_Y), ("，每一站都有人帶你", CH_W)]
    x = 96
    for s, c in parts:
        e = text_el("p1", x, 146, s, 32, c, t, cps=16)
        x += F.width(s, 32)
        t += e.d
    lx = 1456
    text_el("p1", lx, 56, "山雀科技 軟體研發部（虛構）", 22, CH_D, t - 0.6, cps=16)
    who_el("p1", lx, 104, "找誰", 22, t - 0.3)
    sys_el("p1", lx + 104, 103, "系統", 22, t - 0.1, h=36, seed=99)
    stroke_el("p1", [[(lx + 214, 121), (lx + 266, 121)], [(lx + 258, 114), (lx + 267, 121), (lx + 258, 128)]], 3.0, CH_Y, t,
              0.25, "l", dashes=(12, 9), amp=0.3)
    text_el("p1", lx + 276, 121 - line_h(22) / 2, "順序", 22, CH_Y, t + 0.2)
    return t


def red_ring(t):
    """最後：用磚紅圈起「轉正面談」。"""
    lx = ROOMS[6][0] + 26
    ty = BY_0 + 20 + 40 + 10 + line_h(40)
    w = F.width("轉正面談", 26)
    cx, cy = lx + w / 2, ty + line_h(26) / 2
    pts = ellipse_pts(cx, cy, w / 2 + 26, 27, 2.6, 2.6 + 2 * math.pi, 56, over=0.45)
    stroke_el("p1", [pts], 3.2, CH_R, t, 0.55, "l", press=1.0, amp=1.0)
    return t + 0.55


Q2 = [("帳號都開好了嗎"), ("跑起來了嗎"), ("哪裡看不懂"), ("這張單做到哪"), ("PR 的意見")]


def page2():
    """下一頁：第一週。時間是換頁開始後的秒數（transition 的延遲）。"""
    im, x0, y0 = stroke_img([rect_pts(QX0, QY0, QX1, QY1)], 5.2, CH_W, press=1.05, seed=5)
    El("p2f", 2.25, 0.35, "l").img(put_img("p2frame", im), x0, y0)
    t = 2.5
    text_el("p2", 92, 52, "第一週：五天的安排", 72, CH_W, t, cps=16)
    t += 0.6
    x = 96
    for s, c in [("導師小林每天陪你，", CH_W), ("週五送出第一個 PR", CH_R)]:
        e = text_el("p2", x, 146, s, 32, c, t, cps=20)
        x += F.width(s, 32)
        t += e.d
    cw = (QX1 - QX0) / 5
    stroke_el("p2", [[(QX0 + cw * i, QY0 + 18), (QX0 + cw * i, QY1 - 18)] for i in range(1, 5)], 2.2, CH_D, 2.6, 0.4, "t",
              press=0.85, amp=0.7)
    for i, (day, lines, who, system) in enumerate(WEEK):
        lx = QX0 + cw * i + 30
        tt = 2.8 + i * 0.3
        text_el("p2", lx, QY0 + 30, day, 48, CH_Y, tt, cps=12)
        y = QY0 + 130
        for j, ln in enumerate(lines):
            text_el("p2", lx, y, ln, 34, CH_W, tt + 0.2 + j * 0.25, cps=22)
            y += line_h(34) + 6
        if day == "週五":
            ww = F.width(lines[0], 34)
            stroke_el("p2", [[(lx - 4, y - 4), (lx + ww + 6, y - 8)]], 3.6, CH_R, tt + 0.6, 0.3, "l", amp=0.6)
        who_el("p2", lx, QY0 + 318, who, 28, tt + 0.5, cps=22)
        sys_el("p2", lx - 6, QY0 + 382, system, 28, tt + 0.65, h=46, seed=i + 20, cps=22)
    # 每天 17:30：一條綠色虛線穿過五天，每一欄一個時鐘，下面寫那天導師會問的
    yl = QY0 + 610
    text_el("p2", QX0 + 30, yl - 90, "每天 17:30，跟導師對 10 分鐘", 28, CH_G, 3.3, cps=22)
    stroke_el("p2", [[(QX0 + 30, yl), (QX1 - 30, yl)]], 2.4, CH_G, 3.4, 0.5, "l", dashes=(14, 11), amp=0.3)
    for i in range(5):
        cx = QX0 + cw * i + cw / 2
        polys = [ellipse_pts(cx, yl, 26, 26, n=30, over=0.3), [(cx, yl), (cx + 14, yl)], [(cx, yl), (cx - 8, yl + 14)]]
        stroke_el("p2", polys, 2.6, CH_G, 3.5 + i * 0.12, 0.25, "l", press=0.95, amp=0.3)
        q = Q2[i] + "？"
        text_el("p2", cx - F.width(q, 26) / 2, yl + 44, q, 26, CH_D, 3.65 + i * 0.12, cps=22)


# ════════════════════ 背景：黑板、木框、溝槽、粉筆；板擦；粉筆灰 ════════════════════
def board_bg():
    a = np.zeros((H, W, 3), np.float32)
    a[:] = BOARD
    mott = np.asarray(Image.fromarray((NR.random((H // 30, W // 30)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40)), np.float32) / 255
    a += ((mott - 0.5) * 14)[..., None]
    a += (NR.normal(0, 2.2, (H, W)))[..., None]
    # 擦過的舊粉筆灰：幾道很淡的大弧
    dust = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(dust)
    rr = random.Random(3)
    for _ in range(26):
        cx, cy = rr.uniform(100, 1820), rr.uniform(80, 1000)
        rx, ry = rr.uniform(120, 300), rr.uniform(40, 120)
        a0 = rr.uniform(0, 6.3)
        pts = ellipse_pts(cx, cy, rx, ry, a0, a0 + rr.uniform(1.2, 2.6), 30)
        d.line(pts, fill=rr.randint(6, 13), width=rr.randint(40, 90))
    dust = np.asarray(dust.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
    dust = dust * np.clip(TOOTH * 0.35 + 0.8, 0, 1.4)
    a = a * (1 - dust[..., None]) + np.array(CH_W, np.float32) * dust[..., None]
    # 四周暗一點
    yy, xx = np.mgrid[0:H, 0:W]
    v = ((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2
    a *= (1 - 0.18 * np.clip(v, 0, 1))[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
    # 木框
    wood = np.zeros((H, W, 3), np.float32)
    base = np.array((104, 74, 48), np.float32)
    grain = np.sin(xx / 3.1 + np.sin(xx / 47.0) * 3 + yy * 0.02) * 0.5 + np.sin(yy / 2.3 + np.sin(yy / 31.0) * 2) * 0.5
    wood[:] = base
    wood += (grain * 9)[..., None] + NR.normal(0, 3, (H, W))[..., None]
    wd = Image.fromarray(np.clip(wood, 0, 255).astype(np.uint8), "RGB")
    m = Image.new("L", (W, H), 255)
    ImageDraw.Draw(m).rectangle((BX0, BY0, BX1 - 1, BY1 - 1), fill=0)
    img.paste(wd, (0, 0), m)
    d = ImageDraw.Draw(img, "RGBA")
    # 框的內緣陰影、外緣亮邊
    for i in range(10):
        d.rectangle((BX0 + i, BY0 + i, BX1 - 1 - i, BY1 - 1 - i), outline=(0, 0, 0, int(70 * (1 - i / 10) ** 2)))
    d.rectangle((0, 0, W - 1, H - 1), outline=(150, 112, 76, 255), width=3)
    # 溝槽（放粉筆）：板面下緣到底
    d.rectangle((BX0 - 8, BY1, BX1 + 8, BY1 + 14), fill=(84, 58, 37, 255))
    d.rectangle((BX0 - 8, BY1 + 14, BX1 + 8, H - 6), fill=(122, 88, 58, 255))
    d.line((BX0 - 8, BY1 + 14, BX1 + 8, BY1 + 14), fill=(160, 120, 82, 255), width=2)
    img = img.filter(ImageFilter.GaussianBlur(0.4))
    # 粉筆三支（白、赭黃、磚紅）與溝裡的粉
    d = ImageDraw.Draw(img, "RGBA")
    for x, c, L in ((1430, CH_W, 120), (1590, CH_Y, 84), (1712, CH_R, 64)):
        y = BY1 + 2
        d.rounded_rectangle((x, y, x + L, y + 13), radius=6, fill=c + (255,))
        d.rounded_rectangle((x, y, x + L, y + 5), radius=3, fill=tuple(min(255, v + 14) for v in c) + (255,))
        d.ellipse((x + L - 9, y, x + L + 3, y + 13), fill=tuple(int(v * 0.85) for v in c) + (255,))
    rr = random.Random(5)
    for _ in range(700):
        x = rr.uniform(BX0, BX1)
        y = BY1 + rr.uniform(0, 13)
        d.point((x, y), fill=(230, 226, 214, rr.randint(30, 120)))
    return img


def eraser_img():
    w, h = 150, 330
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((28, 28, 28 + w, 28 + h), radius=14, fill=(0, 0, 0, 90))
    sh = im.filter(ImageFilter.GaussianBlur(10))
    im = Image.new("RGBA", im.size, (0, 0, 0, 0))
    im.alpha_composite(sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), radius=12, fill=(150, 104, 62, 255))
    for k in range(9):
        x = 30 + k * 15
        d.line((x, 26, x + 4, 14 + h), fill=(132, 90, 52, 255), width=2)
    d.rounded_rectangle((20, 20, 20 + 46, 20 + h), radius=10, fill=(214, 210, 200, 255))
    rr = random.Random(9)
    for _ in range(500):
        d.point((rr.uniform(22, 64), rr.uniform(24, 16 + h)), fill=(240, 238, 230, 255))
    d.line((66, 24, 66, 16 + h), fill=(120, 84, 50, 255), width=3)
    return im


def smear_img():
    """板擦擦過留下的粉筆灰：直的、彎彎的一道一道。"""
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    rr = random.Random(21)
    x = BX0 - 40
    while x < BX1 + 40:
        pts = []
        for i in range(30):
            y = BY0 + (BY1 - BY0) * i / 29
            pts.append((x + 26 * math.sin(i / 4.5 + x / 90), y))
        d.line(pts, fill=rr.randint(26, 42), width=rr.randint(110, 150))
        x += rr.uniform(95, 130)
    m = m.filter(ImageFilter.GaussianBlur(16))
    a = np.asarray(m, np.float32) / 255
    # 板擦的毛擦出來的直紋：很柔的縱向深淺，不是雜訊
    st = NR.random((H // 60 + 2, W // 5)).astype(np.float32)
    st = np.asarray(Image.fromarray((st * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    a = a * (0.7 + 0.6 * st) * np.clip(0.9 + 0.12 * TOOTH, 0.6, 1.2)
    a[:BY0], a[BY1:] = 0, 0
    a[:, :BX0], a[:, BX1:] = 0, 0
    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., :3] = CH_W
    rgba[..., 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def grain_img():
    """字上的粉筆顆粒（CSS mask，256×256 平鋪）：白＝有粉。"""
    n = NR.random((256, 256)).astype(np.float32)
    g = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255
    g = (g - g.mean()) / g.std()
    a = np.clip((g + 1.25) / 1.1, 0, 1) ** 0.9
    a = 0.12 + 0.88 * a
    rgba = np.zeros((256, 256, 4), np.uint8)
    rgba[..., :3] = 255
    rgba[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


# ════════════════════ 組版 ════════════════════
def build_layout():
    title(0.15)
    t = walls(1.1)
    furniture(t - 0.5)
    ruler(t - 0.4)
    t = route_and_stops(t + 0.1)
    page2()
    for e in EL:
        e.fit()
    return t


# 座位區的牆推開：每一道牆從原位置變到下一頁框的位置（transform-origin 放在牆的起點）
SX = (QX1 - QX0) / (PX1 - 456)
SY = (QY1 - QY0) / (TY1 - TY0)


def zoom_tf(e):
    """回傳 (origin_x, origin_y, tx, ty, sx, sy)，origin 是元素內的座標。"""
    if e.zoom == "top":
        ox, oy, nx, ny, sx, sy = 456, TY0, QX0, QY0, SX, SX
    elif e.zoom == "bottom":
        ox, oy, nx, ny, sx, sy = 456, TY1, QX0, QY1, SX, SX
    elif e.zoom == "left":
        ox, oy, nx, ny, sx, sy = 456, TY0, QX0, QY0, SX, SY
    else:  # right
        ox, oy, nx, ny, sx, sy = PX1, TY0, QX1, QY0, SX, SY
    return ox - e.x, oy - e.y, nx - ox, ny - oy, sx, sy


# 座位區的東西（桌子、字）：跟著放大、淡掉。以座位區左上為原點，縮放 SX
R3O = (456, TY0)


def css_and_html(end_t):
    grain = webp_uri(grain_img(), lossless=True)
    faces, nchunks = F.face_css("".join(TEXT_ALL) + "0123456789")
    dirs = {"l": ("translateX(-100%)", "translateX(100%)"), "r": ("translateX(100%)", "translateX(-100%)"),
            "t": ("translateY(-100%)", "translateY(100%)"), "b": ("translateY(100%)", "translateY(-100%)")}
    cam_d = CAM[-1][0]
    kf = []
    for i, (tc, sc, tx, ty) in enumerate(CAM):
        moving = i + 1 < len(CAM) and CAM[i + 1][1:] != (sc, tx, ty)
        fn = "cubic-bezier(%g,%g,%g,%g)" % CAM_EASE if moving else "linear"
        kf.append(f"{100 * tc / cam_d:.3f}%{{transform:translate({tx:.1f}px,{ty:.1f}px) scale({sc:.3f});animation-timing-function:{fn}}}")
    cam_kf = "@keyframes hbcam{" + "".join(kf) + "}"
    css = [f"""<style>
/* 手繪（黑板粉筆）：整面黑板就是研發部 3 樓的樓層圖；換頁時板擦擦掉、只留座位區放大成第一週。內容為虛構。由 gen_hb.py 產生。 */
{faces}
.hb{{position:absolute;inset:0;overflow:hidden;background:#242F29;font-family:"HbChalk","Noto Sans TC",sans-serif;font-weight:400;contain:strict}}
.hb img{{position:absolute;display:block;max-width:none;user-select:none;pointer-events:none}}
.hb .bg{{left:0;top:0;width:1920px;height:1080px}}
.hb .ly{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
.hb .w{{position:absolute;overflow:hidden}}
.hb .wi{{position:absolute;left:0;top:0;width:100%;height:100%}}
/* 鏡頭：第一頁整塊（黑板、樓層圖、座位區）放在 .cam 裡，播放時只改它的 transform（位移＋縮放）。
   不加 will-change：讓瀏覽器在推近後用推近的倍數重畫字，字才不會糊。 */
.hb .cam{{transform-origin:0 0}}
/* 共用規則（2026-12-11）：動畫只填前段（backwards），播完那一格＝元素本來的樣子。鏡頭最後一格是 scale(1)、不位移，
   各元素最後是 transform:none，都跟本來的樣式一樣，所以不需要 both（iPhone Safari 的逐格動畫加 both 會停在倒數第二格）。 */
.play .hb .cam{{animation:hbcam {cam_d:.2f}s linear 0s backwards}}
{cam_kf}
.hb .wi span{{position:absolute;white-space:nowrap;line-height:1.3;-webkit-mask-image:url({grain});mask-image:url({grain});-webkit-mask-size:256px 256px;mask-size:256px 256px}}
/* 播放：每個元素外框往一個方向滑開、裡面反向滑回（只動 transform） */
@keyframes hbwl{{from{{transform:translateX(-100%)}}to{{transform:none}}}}
@keyframes hbil{{from{{transform:translateX(100%)}}to{{transform:none}}}}
@keyframes hbwr{{from{{transform:translateX(100%)}}to{{transform:none}}}}
@keyframes hbir{{from{{transform:translateX(-100%)}}to{{transform:none}}}}
@keyframes hbwt{{from{{transform:translateY(-100%)}}to{{transform:none}}}}
@keyframes hbit{{from{{transform:translateY(100%)}}to{{transform:none}}}}
@keyframes hbwb{{from{{transform:translateY(100%)}}to{{transform:none}}}}
@keyframes hbib{{from{{transform:translateY(-100%)}}to{{transform:none}}}}
.play .hb .p1 .w,.play .hb .r3 .w{{animation:var(--a) var(--d) linear var(--t) backwards}}
.play .hb .p1 .wi,.play .hb .r3 .wi{{animation:var(--b) var(--d) linear var(--t) backwards}}
.hb .dl{{--a:hbwl;--b:hbil}}.hb .dr{{--a:hbwr;--b:hbir}}.hb .dt{{--a:hbwt;--b:hbit}}.hb .db{{--a:hbwb;--b:hbib}}
/* 換頁：板擦由左往右擦掉第一頁（外框往右滑走、裡面反向留在原地＝左邊越來越空） */
.hb .er,.hb .sm{{overflow:hidden}}
.hb .er,.hb .er>.ly{{transition:transform 1.35s cubic-bezier(.45,.05,.55,.95) 1.25s}}
.hb.hb-next .er{{transform:translateX(1920px);transition-delay:0s}}
.hb.hb-next .er>.ly{{transform:translateX(-1920px);transition-delay:0s}}
.hb .sm{{transform:translateX(-1920px);transition:transform 1.35s cubic-bezier(.45,.05,.55,.95) 1.25s}}
.hb .sm>.ly{{transform:translateX(1920px);transition:transform 1.35s cubic-bezier(.45,.05,.55,.95) 1.25s}}
.hb.hb-next .sm,.hb.hb-next .sm>.ly{{transform:none;transition-delay:0s}}
.hb .eraser{{left:-260px;top:300px;opacity:0;transition:transform 1.35s cubic-bezier(.45,.05,.55,.95) 1.25s,opacity .2s linear 2.6s}}
.hb.hb-next .eraser{{transform:translateX(2280px);opacity:1;transition-delay:0s,0s}}
.hb .eraser>img{{left:0;top:0;animation:none}}
.hb.hb-next .eraser>img{{animation:hbbob .34s ease-in-out 0s 4 alternate}}
@keyframes hbbob{{from{{transform:translateY(-170px) rotate(-4deg)}}to{{transform:translateY(240px) rotate(3deg)}}}}
/* 座位區：牆推開成下一頁的框，裡面的東西跟著放大、淡掉 */
.hb .zw{{transition:transform 1.0s cubic-bezier(.5,0,.15,1) .3s,opacity .2s linear 0s}}
.hb.hb-next .zw{{transition-delay:1.25s,2.3s;opacity:0}}
.hb .r3c{{transform-origin:{R3O[0]}px {R3O[1]}px;transition:transform 1.0s cubic-bezier(.5,0,.15,1) .3s,opacity .5s linear .7s}}
.hb.hb-next .r3c{{transform:translate({QX0 - R3O[0]}px,{QY0 - R3O[1]}px) scale({SX:.4f});opacity:0;transition-delay:1.25s,1.75s}}
/* 下一頁：框淡入；字與線照順序寫出來（transition）；回去時整頁先淡掉 */
.hb .p2{{opacity:0;transition:opacity .3s linear 0s}}
.hb.hb-next .p2{{opacity:1;transition-delay:0s}}
.hb .p2 .w{{transition:transform .01s linear .35s}}
.hb .p2 .wi{{transition:transform .01s linear .35s}}
.hb .p2 .dl{{transform:translateX(-100%)}}.hb .p2 .dl>.wi{{transform:translateX(100%)}}
.hb .p2 .dt{{transform:translateY(-100%)}}.hb .p2 .dt>.wi{{transform:translateY(100%)}}
.hb.hb-next .p2 .w,.hb.hb-next .p2 .wi{{transform:none;transition:transform var(--d) linear var(--t)}}
.hb .p2f{{opacity:0;transition:opacity .2s linear 0s}}
.hb.hb-next .p2f{{opacity:1;transition:opacity .35s linear 2.25s}}
.hb.hb-snap *,.hb.hb-snap{{transition:none!important}}
@media (prefers-reduced-motion:reduce){{.hb *{{animation:none!important}}}}
</style>"""]
    # ─── HTML ───
    def el_html(e):
        style = f"left:{e.x:.1f}px;top:{e.y:.1f}px;width:{e.w:.1f}px;height:{e.h:.1f}px;--t:{e.t:.2f}s;--d:{e.d:.2f}s"
        kids = []
        for k in e.rel:
            if k[0] == "img":
                im = IMGS[k[1]]
                kids.append(f'<img alt="" src="{URI[k[1]]}" style="left:{k[2]:.1f}px;top:{k[3]:.1f}px;width:{im.width / RES:g}px;height:{im.height / RES:g}px">')
            else:
                _, text, rx, ry, size, col = k
                kids.append(f'<span style="left:{rx:.1f}px;top:{ry:.1f}px;font-size:{size}px;color:{hexc(col)}">{html.escape(text)}</span>')
        cls = "w d" + (e.dirn if e.dirn != "fade" else "l")
        extra = ""
        if e.zoom:
            ox, oy, tx, ty, sx, sy = zoom_tf(e)
            return (f'<div class="zw" data-z="translate({tx:.1f}px,{ty:.1f}px) scale({sx:.4f},{sy:.4f})" '
                    f'style="position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:{e.x + ox:.1f}px {e.y + oy:.1f}px">'
                    f'<div class="{cls}" style="{style}"><div class="wi">{"".join(kids)}</div></div></div>')
        return f'<div class="{cls}" style="{style}"><div class="wi">{"".join(kids)}</div></div>{extra}'

    URI = {}
    for k, im in IMGS.items():
        URI[k] = webp_uri(im, q=80, aq=70)
    bgu = webp_uri(board_bg(), q=82)
    smu = webp_uri(smear_img(), q=70)
    eru = webp_uri(eraser_img(), q=85)
    out = [css[0], '<div class="hb" id="hb">', '<div class="ly cam">', f'<img class="bg" alt="" src="{bgu}">']
    out.append(f'<div class="ly sm"><div class="ly"><img alt="" src="{smu}" style="left:0;top:0;width:1920px;height:1080px"></div></div>')
    out.append('<div class="ly er"><div class="ly p1">')
    out += [el_html(e) for e in EL if e.group == "p1"]
    out.append('</div></div>')
    out.append('<div class="ly r3"><div class="ly r3c">')
    out += [el_html(e) for e in EL if e.group == "r3c"]
    out.append('</div>')
    out += [el_html(e) for e in EL if e.group == "r3w"]
    out.append('</div>')
    out.append('</div>')   # .cam
    out.append('<div class="ly p2f">' + "".join(el_html(e) for e in EL if e.group == "p2f") + '</div>')
    out.append('<div class="ly p2">' + "".join(el_html(e) for e in EL if e.group == "p2") + '</div>')
    out.append(f'<div class="ly eraser" style="width:240px;height:400px"><img alt="" src="{eru}" style="width:190px;height:370px"></div>')
    out.append('</div>')
    js = r"""<script>
(function(){
  var root = document.getElementById('hb'); if (!root) return;
  /* 座位區的牆：換頁時套上各自的 transform（data-z），回來時拿掉 */
  var zs = Array.prototype.slice.call(root.querySelectorAll('.zw'));
  function page(p2){
    /* 播放到一半就換頁：先停掉播放（整頁直接畫好、鏡頭回到全景），再擦黑板 */
    if (p2) { var sc = root.closest('.scale'); if (sc) sc.classList.remove('play'); }
    root.classList.toggle('hb-next', p2);
    zs.forEach(function(z){ z.style.transform = p2 ? z.dataset.z : ''; });
    var b = document.getElementById('hb-next'); if (b) b.textContent = p2 ? '回到這一頁' : '換到下一頁';
  }
  document.addEventListener('click', function(e){
    if (!e.target) return;
    if (e.target.id === 'hb-next') page(!root.classList.contains('hb-next'));
    if (e.target.id === 'play-hb') { root.classList.add('hb-snap'); page(false); void root.offsetWidth; root.classList.remove('hb-snap'); }
  });
})();
</script>"""
    out.append(js)
    return "\n".join(out), nchunks


# ════════════════════ 自己看：在 PIL 裡合成畫面（不是瀏覽器）════════════════════
GRAIN = None


def draw_text(layer, x, y, text, size, col):
    """照 CSS 的 line-height:1.3 放字：基線＝上緣＋半個行距＋ascent。"""
    asc, desc = F.metrics(size)
    lh = line_h(size)
    base = y + (lh - (asc + desc)) / 2 + asc
    d = ImageDraw.Draw(layer)
    cx = x
    for ch in text:
        f = F.char_font(ch, size)
        d.text((cx, base), ch, font=f, fill=col + (255,), anchor="ls")
        cx += f.getlength(ch)


_IMG_RS = {}


def img_rs(key, rs):
    """素材是 RES 倍大；合成 rs 倍的畫面時縮成 rs 倍。"""
    if rs == RES:
        return IMGS[key]
    if (key, rs) not in _IMG_RS:
        im = IMGS[key]
        _IMG_RS[key, rs] = im.resize((max(1, round(im.width * rs / RES)), max(1, round(im.height * rs / RES))), Image.LANCZOS)
    return _IMG_RS[key, rs]


_BG = {}


def bezier(p, x):
    """CSS cubic-bezier(p) 在 x 的值。"""
    x1, y1, x2, y2 = p
    bx = lambda u: 3 * x1 * u * (1 - u) ** 2 + 3 * x2 * u * u * (1 - u) + u ** 3
    by = lambda u: 3 * y1 * u * (1 - u) ** 2 + 3 * y2 * u * u * (1 - u) + u ** 3
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if bx(mid) < x else (lo, mid)
    return by((lo + hi) / 2)


def cam_state(tp):
    """播放第 tp 秒時鏡頭的 (倍數, tx, ty)，跟 CSS 的 hbcam 一樣插值。"""
    if tp is None or tp >= CAM[-1][0]:
        return CAM[-1][1:]
    for a, b in zip(CAM, CAM[1:]):
        if a[0] <= tp < b[0]:
            if a[1:] == b[1:]:
                return a[1:]
            f = bezier(CAM_EASE, (tp - a[0]) / (b[0] - a[0]))
            return tuple(u + (v - u) * f for u, v in zip(a[1:], b[1:]))
    return CAM[0][1:]


def render_cam(time_play):
    """播放途中、鏡頭推近時的畫面：先用 2 倍解析度合成整頁，再照鏡頭裁切、縮回 1920×1080。"""
    sc, tx, ty = cam_state(time_play)
    full = render(time_play, rs=2)
    x0, y0 = -tx / sc, -ty / sc
    box = tuple(round(v * 2) for v in (x0, y0, x0 + W / sc, y0 + H / sc))
    return full.crop(box).resize((W, H), Image.LANCZOS)


def render(time_play=None, turn=None, rs=1):
    """time_play：播放第幾秒（None＝完成的畫面）；turn：換頁進度 0–1（以 2.6 秒為全長；None＝第一頁）。
    rs：合成的倍數（2＝看鏡頭推近時線和字夠不夠清楚；只用在第一頁，不含鏡頭）。"""
    global GRAIN
    if GRAIN is None:
        GRAIN = {}
    if rs not in GRAIN:
        g = grain_img().resize((256 * rs, 256 * rs), Image.BILINEAR)
        g = np.asarray(g)[..., 3]
        GRAIN[rs] = np.tile(g, (H // 256 + 1, W // 256 + 1))[:H * rs, :W * rs].astype(np.float32) / 255
    if rs not in _BG:
        b = board_bg()
        _BG[rs] = b if rs == 1 else b.resize((W * rs, H * rs), Image.BICUBIC)
    base = _BG[rs].convert("RGBA")
    tsec = None if turn is None else (99 if turn == "end" else turn * 4.2)

    def frac(e, page2=False):
        if page2:
            if tsec is None:
                return 0
            return min(1, max(0, (tsec - e.t) / e.d))
        if time_play is None:
            return 1
        return min(1, max(0, (time_play - e.t) / e.d))

    def paint(e, f, layer):
        if f <= 0:
            return
        sub = Image.new("RGBA", (int(math.ceil(e.w * rs)) + 2, int(math.ceil(e.h * rs)) + 2), (0, 0, 0, 0))
        for k in e.rel:
            if k[0] == "img":
                sub.alpha_composite(img_rs(k[1], rs), (int(round(k[2] * rs)), int(round(k[3] * rs))))
            else:
                tl = Image.new("RGBA", sub.size, (0, 0, 0, 0))
                draw_text(tl, k[2] * rs, k[3] * rs, k[1], k[4] * rs, k[5])
                gx, gy = int(e.x * rs), int(e.y * rs)
                gm = GRAIN[rs][gy:gy + sub.size[1], gx:gx + sub.size[0]]
                arr = np.asarray(tl).copy()
                hh, ww = gm.shape
                arr[:hh, :ww, 3] = (arr[:hh, :ww, 3] * gm).astype(np.uint8)
                sub.alpha_composite(Image.fromarray(arr, "RGBA"))
        if f < 1:
            w, h = sub.size
            m = Image.new("L", sub.size, 0)
            dd = ImageDraw.Draw(m)
            if e.dirn in ("l", "fade"):
                dd.rectangle((0, 0, w * f, h), fill=255)
            elif e.dirn == "r":
                dd.rectangle((w * (1 - f), 0, w, h), fill=255)
            elif e.dirn == "t":
                dd.rectangle((0, 0, w, h * f), fill=255)
            else:
                dd.rectangle((0, h * (1 - f), w, h), fill=255)
            sub.putalpha(Image.fromarray((np.asarray(sub)[..., 3] * (np.asarray(m) / 255)).astype(np.uint8)))
        layer.alpha_composite(sub, (int(round(e.x * rs)), int(round(e.y * rs))))

    # 換頁的各段進度
    ease = lambda x: x * x * (3 - 2 * x)
    erase = 0 if tsec is None else ease(min(1, max(0, tsec / 1.35)))
    zoom = 0 if tsec is None else ease(min(1, max(0, (tsec - 1.25) / 1.0)))
    l1 = Image.new("RGBA", (W * rs, H * rs), (0, 0, 0, 0))
    for e in EL:
        if e.group == "p1":
            paint(e, frac(e), l1)
    if erase > 0:
        cut = int(erase * W)
        sm = smear_img()
        a = np.asarray(l1).copy()
        a[:, :cut, 3] = 0
        l1 = Image.fromarray(a, "RGBA")
        sa = np.asarray(sm).copy()
        sa[:, cut:, 3] = 0
        base.alpha_composite(Image.fromarray(sa, "RGBA"))
    base.alpha_composite(l1)
    # 座位區
    lc = Image.new("RGBA", (W * rs, H * rs), (0, 0, 0, 0))
    for e in EL:
        if e.group == "r3c":
            paint(e, frac(e), lc)
    if zoom > 0:
        s = 1 + (SX - 1) * zoom
        ox, oy = R3O
        nx, ny = ox + (QX0 - ox) * zoom, oy + (QY0 - oy) * zoom
        big = lc.resize((int(W * s), int(H * s)), Image.BILINEAR)
        lc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        lc.alpha_composite(big.crop((int(ox * s - nx), int(oy * s - ny), int(ox * s - nx) + W, int(oy * s - ny) + H)))
        a = np.asarray(lc).copy()
        a[..., 3] = (a[..., 3] * min(1, max(0, 1 - (tsec - 1.75) / 0.5))).astype(np.uint8)
        lc = Image.fromarray(a, "RGBA")
    base.alpha_composite(lc)
    fadew = 1 if tsec is None else max(0, 1 - max(0, tsec - 2.3) / 0.3)
    for e in EL:
        if e.group == "r3w":
            lw = Image.new("RGBA", (W * rs, H * rs), (0, 0, 0, 0))
            paint(e, frac(e), lw)
            if zoom > 0:
                ox, oy, tx, ty, sx, sy = zoom_tf(e)
                sxx, syy = 1 + (sx - 1) * zoom, 1 + (sy - 1) * zoom
                crop = lw.crop((int(e.x), int(e.y), int(e.x + e.w), int(e.y + e.h)))
                crop = crop.resize((max(1, int(e.w * sxx)), max(1, int(e.h * syy))), Image.BILINEAR)
                px = e.x + ox + tx * zoom - ox * sxx
                py = e.y + oy + ty * zoom - oy * syy
                lw = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                lw.alpha_composite(crop, (int(px), int(py)))
            if fadew < 1:
                a = np.asarray(lw).copy()
                a[..., 3] = (a[..., 3] * fadew).astype(np.uint8)
                lw = Image.fromarray(a, "RGBA")
            base.alpha_composite(lw)
    if tsec is not None:
        for e in EL:
            if e.group == "p2f":
                f = min(1, max(0, (tsec - 2.25) / 0.35))
                if f > 0:
                    lw = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    paint(e, 1, lw)
                    a = np.asarray(lw).copy()
                    a[..., 3] = (a[..., 3] * f).astype(np.uint8)
                    base.alpha_composite(Image.fromarray(a, "RGBA"))
        l2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for e in EL:
            if e.group == "p2":
                paint(e, frac(e, True), l2)
        base.alpha_composite(l2)
        if 0 < erase < 1 and tsec < 2:
            er = eraser_img()
            x = -260 + 2280 * erase
            y = 300 + (-170 + 410 * (0.5 + 0.5 * math.sin(tsec / 0.34 * math.pi - math.pi / 2)))
            base.alpha_composite(er.resize((190, 370)), (int(x), int(y)))
    return base.convert("RGB")


def main():
    end = build_layout()
    body, nch = css_and_html(end)
    (HERE / "hb.html").write_text(body, encoding="utf-8")
    print(f"hb.html {len(body) // 1024} KB，字型分塊 {nch}，元素 {len(EL)}，播放約 {end:.1f} 秒")
    if "--preview" in sys.argv:
        out = pathlib.Path("/tmp/hb")
        out.mkdir(exist_ok=True)
        render().save(out / "static.png")
        for f in out.glob("play-*.png"):
            f.unlink()
        # 播放：每一站推近寫完的那一刻、鏡頭移動途中、拉回途中
        marks = [1.2, CAM[1][0] - 0.2]
        for a, b in zip(CAM[1::2], CAM[2::2]):
            marks += [(a[0] + b[0]) / 2, b[0] + 1.5]
        marks += [CAM[-1][0] + 0.6]
        for t in marks:
            render_cam(t).save(out / f"play-{t:05.2f}.png")
        for k in (0.15, 0.3, 0.45, 0.6, 0.75, 1.0):
            render(turn=k).resize((960, 540), Image.LANCZOS).save(out / f"turn-{k}.png")
        render(turn="end").save(out / "page2.png")
        print("preview → /tmp/hb")


if __name__ == "__main__":
    main()
