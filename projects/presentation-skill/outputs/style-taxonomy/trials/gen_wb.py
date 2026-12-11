#!/usr/bin/env python3
"""產生 wb.html：手繪的驗證頁（2026-12-11；不派獨立審查，使用者自己看）。

為什麼做這一張：手繪招牌頁（gen_hb.py，黑板粉筆）的心得（CANDIDATES H 節）裡最沒把握的兩條是
「先選一種真的媒材」與「沒有地點時不要硬畫地圖，改用媒材上自然的結構」。這一張換媒材、也換內容形狀，看這兩條站不站得住。
她用表單定的（2026-12-11「1A 2B 3B 4B 5A」）：媒材「白板＋馬克筆」；題目「人工測試和測試 Agent 怎麼分工」；
顏色「只用黑色加一支提醒色」；每一項「三層：名稱、要做的事、找誰和要多久」；換頁「由模型決定」。
題目接著前幾張的故事（虛構的「山雀科技」驗證實驗室、測試 Agent、一套驗證平均省 19.5 小時）。

原本的媒材是會議室的白板：有人拿黑色白板筆畫泳道，一邊畫一邊講「這一步誰做」，重要的地方換紅筆圈起來。

白板馬克筆的講究（做的時候逐條對照；括號是對應的 H1 條目）：
  1. 媒材是白板＋白板筆（H1-1）：亮白、有點反光的板面，鋁框、筆槽、黑紅兩支筆與板擦；
     筆畫是墨，不是粉：邊緣乾淨、顏色實、線的頭尾有一點積墨；不能有漸層、陰影、電腦的直線、色塊墊底。
  2. 畫就是整頁（H1-2）：內容的結構是「誰做哪一步」，白板上自然的畫法是泳道：兩條泳道（工程師、測試 Agent），
     六步照順序排過去，每一步寫在做的人那一道裡，箭頭跨泳道＝交手。沒有地點，所以不畫地圖（H2 的條件）。
  3. 每一步同一個寫法，三層（H1-3，她選 4B）：號碼圈 → 名稱（最大）→ 要做的事 → 找誰・要多久（最小、最淡）。
  4. 每件事只寫一次（H1-4）：「要多久」只寫在步驟裡；底下的時間尺只落號碼。
  5. 單位畫得出來（共用規則）：時間尺一格＝1 小時，27 格從第一天 9:00 到隔天 12:00；
     號碼照真正的時間落在尺上，看得出人做的四步擠在白天，Agent 那一段橫跨整個晚上（下班的那段打斜線）。
     這就是這一頁要比較的：步數看，人做得多；時間看，Agent 跑得久。
  6. 裝飾只留認得出的一樣（H1-5）：泳道名旁邊各一個小圖（人形、機器人頭），下一頁每一種狀況一個小圖。
  7. 顏色只有黑筆和紅筆（她選 3B，H1-6）：黑＝全部；淡一點的黑（筆快沒水）＝第三層；
     紅筆只用在「只有人能決定」的兩步（⑤ 看異常、⑥ 簽核）的號碼圈與圖例；下一頁只圈「板子過熱」那一種。
  8. 動態＝邊畫邊講（H1-8）：先寫標題 → 畫泳道 → 一步一步寫、箭頭畫到下一步 → 畫時間尺、號碼落下。
     筆的速度、不回彈，畫完就靜止。這一張字不密，所以不用鏡頭（H2：站少或字少時不用鏡頭）。
  9. 換頁＝板擦擦白板（H2 列的「擦白板」，沒做過）：板擦由左往右擦，擦過的地方留下白板特有的淡灰殘影；
     只留下 Agent 那一道的 ③ 號碼圈，它移到左上角變成下一頁標題的開頭，下一頁接著寫「③ 量測那 19 小時」。
     按到一半再按一次會從當下折回去（用 transition 做）。
 10. 順與共用規則：動態只改 transform 與 opacity；播放用 animation 只填前段（backwards），播完那一格＝元素本來的樣子；
     換頁用 transition。四邊留白一致：內容到白板內緣上下左右都是 72px（main() 裡用合成畫面量、assert）。
     標題寫這一頁是什麼：「一套電源驗證：人和測試 Agent 怎麼分工」、下一頁「量測那 19 小時：Agent 什麼時候會叫人」。

字型：芫荽 Iansui（SIL OFL 1.1），只包用到的分塊（hbfont.py）。
這個環境沒有瀏覽器：自己看用 preview()，在 PIL 裡用同一份版面、同一個字型、同一批圖合成原尺寸畫面，不是瀏覽器截圖。
執行：python3 gen_wb.py（需要 numpy、Pillow，字型先照 hbfont.py 的說明下載）；--preview 另外輸出 /tmp/wb/*.png。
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
NR = np.random.default_rng(23)
RES = 2                      # 筆畫圖用 2 倍解析度（手機高解析螢幕上線不糊）

# ───────── 用色：黑筆、筆快沒水的黑、紅筆；色碼是示範，做簡報時問 ─────────
BOARD = (246, 247, 245)
INK = (30, 34, 41)           # 黑色白板筆（偏一點藍的黑）
INK_L = (98, 104, 113)       # 第三層：同一支黑筆、寫得淡（對板面約 5.6:1）
RED = (200, 38, 45)          # 紅色白板筆（對板面約 5.4:1）
hexc = lambda c: "#%02X%02X%02X" % c


def contrast(a, b):
    def lum(c):
        v = [x / 255 for x in c]
        v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


assert contrast(INK_L, BOARD) >= 4.5 and contrast(RED, BOARD) >= 5.0

# ───────── 白板的範圍與留白 ─────────
BX0, BY0, BX1, BY1 = 24, 24, 1896, 1016      # 板面（鋁框裡面）；下緣之下是筆槽
M = 72                                        # 內容到板面內緣的留白（四邊一樣）
CX0, CY0, CX1, CY1 = BX0 + M, BY0 + M, BX1 - M, BY1 - M     # 96, 96, 1824, 944

# ───────── 第一頁的版面 ─────────
LBL_X1 = 336                 # 泳道名那一欄的右緣
COL_X0 = 358                 # 六步從這裡排到右緣
COLW = (CX1 - COL_X0) / 6
LT, LM, LB = 266, 502, 738   # 泳道：上緣、中線、下緣
RING_DY, RING_R = 44, 22     # 號碼圈：泳道上緣往下的距離、半徑
RU_Y = 888                   # 時間尺的線
HOURS = 27                   # 第一天 9:00 到隔天 12:00
hx = lambda h: COL_X0 + (CX1 - 3 - COL_X0) * h / HOURS

# 號碼、泳道（p＝工程師、a＝Agent）、名稱、要做的事、找誰・要多久、在尺上的起訖（從第一天 9:00 起算的小時）、紅筆
STEPS = [
    (1, "p", "寫測試計畫", "決定要測哪些條件", "電源組 阿凱・3 小時", (0, 3), False),
    (2, "p", "接線上機台", "接上 6 台儀器", "阿凱・1 小時", (4, 5), False),
    (3, "a", "跑整套量測", "掃完計畫裡的條件", "值班 小林・19 小時", (5, 24), False),
    (4, "a", "寫報告初稿", "超規格的點先圈出", "值班 小林・30 分鐘", (24, 24.5), False),
    (5, "p", "看異常", "決定要不要重測", "阿凱・30 分鐘", (25, 25.5), True),
    (6, "p", "簽核報告", "確認結論，簽名", "組長 周哥・30 分鐘", (26, 26.5), True),
]
# 這一頁的比較（副標寫的）跟資料一致
_hp = sum(b - a for _, l, *_r, (a, b), _x in STEPS if l == "p")
_ha = sum(b - a for _, l, *_r, (a, b), _x in STEPS if l == "a")
assert (_hp, _ha) == (5, 19.5) and sum(1 for s in STEPS if s[1] == "p") == 4

# ───────── 下一頁 ─────────
CASES = [   # 狀況、Agent 會做什麼、找誰・多久內、小圖、紅筆
    ("量到超出規格", "圈起來，照樣跑完", "隔天 9:00 交給阿凱", "spike", False),
    ("儀器斷線", "先跳過，跑別的條件", "傳訊息給小林・10 分鐘內", "plug", False),
    ("板子過熱", "立刻斷電，全部停下", "打電話給小林・馬上", "thermo", True),
]

# ───────── 素材 ─────────
IMGS = {}


def put_img(key, im):
    IMGS[key] = im
    return key


def webp_uri(im, q=82, lossless=False, aq=90):
    b = io.BytesIO()
    if lossless:
        im.save(b, "WEBP", lossless=True, method=6)
    else:
        im.save(b, "WEBP", quality=q, method=6, alpha_quality=aq)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def wobble(pts, amp=0.7, step=12.0, seed=None):
    """手畫的線：沿線切成小段，垂直方向加低頻的抖動。白板筆比粉筆穩，所以抖得少。"""
    rr = random.Random(seed)
    out = []
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        L = math.hypot(xb - xa, yb - ya)
        n = max(2, int(L / step))
        nx, ny = (-(yb - ya) / L, (xb - xa) / L) if L else (0, 0)
        ph, ph2 = rr.uniform(0, 6.3), rr.uniform(0, 6.3)
        for i in range(n):
            f = i / n
            d = amp * (math.sin(f * 4.3 + ph) * 0.75 + math.sin(f * 11.9 + ph2) * 0.25)
            out.append((xa + (xb - xa) * f + nx * d, ya + (yb - ya) * f + ny * d))
    out.append(pts[-1])
    return out


def stroke_img(polys, width, color, pad=10, amp=0.7, seed=None):
    """畫一組白板筆的線，回傳 (RGBA 圖, 左上 x, 左上 y)；圖是 RES 倍大。
    墨的樣子：邊緣乾淨、顏色實（不透明度 0.93），頭尾停筆處積一點墨（深一點、圓一點）。"""
    allp = [p for poly in polys for p in poly]
    x0 = max(0, int(min(p[0] for p in allp) - pad))
    y0 = max(0, int(min(p[1] for p in allp) - pad))
    x1 = min(W, int(max(p[0] for p in allp) + pad))
    y1 = min(H, int(max(p[1] for p in allp) + pad))
    S = 3
    m = Image.new("L", ((x1 - x0) * S, (y1 - y0) * S), 0)
    pool = Image.new("L", m.size, 0)
    d, dp = ImageDraw.Draw(m), ImageDraw.Draw(pool)
    for j, poly in enumerate(polys):
        pts = wobble(poly, amp=amp, seed=(seed or 0) * 31 + j)
        pts = [((x - x0) * S, (y - y0) * S) for x, y in pts]
        d.line(pts, fill=255, width=max(1, int(width * S)), joint="curve")
        r = width * S / 2
        for (x, y) in (pts[0], pts[-1]):
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)
            rp = r * 1.12
            dp.ellipse((x - rp, y - rp, x + rp, y + rp), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(S * 0.35)).resize(((x1 - x0) * RES, (y1 - y0) * RES), Image.LANCZOS)
    pool = pool.filter(ImageFilter.GaussianBlur(S * 0.8)).resize(m.size, Image.LANCZOS)
    a = np.asarray(m, np.float32) / 255
    p = np.asarray(pool, np.float32) / 255
    alpha = np.clip(a * 0.93 + p * 0.07, 0, 1)
    rgb = np.array(color, np.float32)[None, None, :] * (1 - 0.18 * p[..., None])
    rgba = np.zeros((m.size[1], m.size[0], 4), np.uint8)
    rgba[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    rgba[..., 3] = (alpha * 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA"), x0, y0


def ellipse_pts(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=48):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def ring_pts(cx, cy, r, seed):
    """手畫的圈：收尾超過起點一點。"""
    rr = random.Random(seed)
    a0 = rr.uniform(-2.3, -1.3)
    return [(cx + r * math.cos(a0 + 2 * math.pi * 1.07 * i / 60) * (1 + 0.035 * math.sin(i / 8)),
             cy + r * 0.95 * math.sin(a0 + 2 * math.pi * 1.07 * i / 60)) for i in range(61)]


def arrow_head(xa, ya, xb, yb, L=14, spread=0.5):
    ang = math.atan2(yb - ya, xb - xa)
    return [(xb - L * math.cos(ang - spread), yb - L * math.sin(ang - spread)), (xb, yb),
            (xb - L * math.cos(ang + spread), yb - L * math.sin(ang + spread))]


# ───────── 元素：畫面上每一個會「被寫出來」的東西 ─────────
# group：p1（第一頁，板擦擦掉）、kp（留下來的 ③ 號碼圈）、p2（下一頁）
EL = []
TEXT_ALL = []


def line_h(size):
    return round(size * 1.3)


class El:
    def __init__(self, group, t, d, dirn="l"):
        self.group, self.t, self.d, self.dirn = group, t, d, dirn
        self.kids = []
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


def text_el(group, x, y, text, size, color, t, cps=11.0):
    """一行手寫字，(x, y) 是行框左上。cps：每秒寫幾個字（白板筆比粉筆快一點）。"""
    n = len(text.replace(" ", ""))
    return El(group, t, max(0.2, n / cps), "l").txt(text, x, y, size, color)


def stroke_el(group, polys, width, color, t, d, dirn="l", amp=0.7, pad=10):
    im, x0, y0 = stroke_img(polys, width, color, pad, amp, seed=len(EL) + 5)
    return El(group, t, d, dirn).img(put_img(f"s{len(IMGS)}", im), x0, y0)


def number_el(group, n, cx, cy, r, size, color, t, d=0.3, width=3.0):
    im, x0, y0 = stroke_img([ring_pts(cx, cy, r, seed=n * 7 + r)], width, color, pad=6, amp=0.25, seed=n)
    e = El(group, t, d, "l").img(put_img(f"s{len(IMGS)}", im), x0, y0)
    e.txt(str(n), cx - F.width(str(n), size) / 2, cy - line_h(size) / 2 - 1, size, color)
    return e


# ════════════════════ 第一頁 ════════════════════
def ring_xy(n):
    i = n - 1
    lane = STEPS[i][1]
    return COL_X0 + COLW * i + 14 + RING_R, (LT if lane == "p" else LM) + RING_DY


def title(t):
    text_el("p1", CX0 - 1, CY0 - 12, "一套電源驗證：人和測試 Agent 怎麼分工", 72, INK, t, cps=14)
    t += 1.3
    parts = [("人做 4 步，共 5 小時；", INK), ("Agent 做 2 步，跑了 19.5 小時", INK)]
    x = CX0
    for s, c in parts:
        e = text_el("p1", x, 184, s, 32, c, t, cps=18)
        x += F.width(s, 32)
        t += e.d
    text_el("p1", CX1 - F.width("山雀科技 驗證實驗室（虛構）", 22), CY0 - 4, "山雀科技 驗證實驗室（虛構）", 22, INK_L, 0.9, cps=18)
    return t


def person_polys(x, y, k=1.0):
    p = [ellipse_pts(9, 7, 6.5, 6.5, n=24), [(9, 14), (9, 28)], [(0, 21), (9, 17), (18, 21)], [(9, 28), (3, 40)],
         [(9, 28), (15, 40)]]
    return [[(x + px * k, y + py * k) for px, py in q] for q in p]


def robot_polys(x, y):
    """機器人頭：方頭、兩個眼睛、天線、一條嘴。"""
    return [[(x, y + 10), (x + 34, y + 10), (x + 34, y + 38), (x, y + 38), (x, y + 10)],
            ellipse_pts(x + 10, y + 21, 3.2, 3.2, n=12), ellipse_pts(x + 24, y + 21, 3.2, 3.2, n=12),
            [(x + 10, y + 31), (x + 24, y + 31)], [(x + 17, y + 10), (x + 17, y + 2)], ellipse_pts(x + 17, y, 2.4, 2.4, n=10),
            [(x - 4, y + 18), (x - 4, y + 30)], [(x + 38, y + 18), (x + 38, y + 30)]]


def lanes(t):
    """泳道：三條橫線、一條直線（泳道名那一欄），泳道名＋小圖＋這一道做什麼。"""
    stroke_el("p1", [[(CX0 + 2, LT), (CX1 - 3, LT)]], 3.0, INK, t, 0.7, "l")
    stroke_el("p1", [[(CX0 + 2, LM), (CX1 - 3, LM)]], 3.0, INK, t + 0.25, 0.7, "l")
    stroke_el("p1", [[(CX0 + 2, LB), (CX1 - 3, LB)]], 3.0, INK, t + 0.5, 0.7, "l")
    stroke_el("p1", [[(LBL_X1, LT), (LBL_X1, LB)]], 3.0, INK, t + 0.6, 0.45, "t")
    tt = t + 0.9
    for lt, polys, name, does in ((LT, person_polys(CX0 + 4, LT + 26), "工程師", "訂計畫、做決定"),
                                  (LM, robot_polys(CX0 + 6, LM + 28), "測試 Agent", "跑量測、寫初稿")):
        stroke_el("p1", polys, 2.8, INK, tt, 0.35, "l", amp=0.3)
        text_el("p1", CX0 + 52, lt + 26, name, 34, INK, tt + 0.25, cps=12)
        text_el("p1", CX0, lt + 88, does, 24, INK_L, tt + 0.6, cps=16)
        tt += 0.9
    # 紅筆的圖例（工程師那一道）
    e = El("p1", tt - 0.2, 0.5, "l")
    im, x0, y0 = stroke_img([ring_pts(CX0 + 16, LT + 160, 13, 3)], 2.8, RED, pad=6, amp=0.2, seed=3)
    e.img(put_img(f"s{len(IMGS)}", im), x0, y0)
    e.txt("只有人能決定", CX0 + 36, LT + 160 - line_h(22) / 2, 22, RED)
    return tt + 0.4


def step(n, lane, name, todo, who, red, t):
    """一步，三層：號碼圈 → 名稱（最大）→ 要做的事 → 找誰・要多久（小、淡）。回傳寫完的時間。"""
    cx, cy = ring_xy(n)
    x = cx - RING_R
    top = LT if lane == "p" else LM
    g = "kp" if n == 3 else "p1"        # ③ 的號碼圈換頁時留下來
    number_el(g, n, cx, cy, RING_R, 26, RED if red else INK, t, 0.3, 3.2)
    text_el("p1", x - 2, top + 78, name, 40, INK, t + 0.3, cps=12)
    text_el("p1", x, top + 140, todo, 26, INK, t + 0.55, cps=18)
    text_el("p1", x, top + 182, who, 22, INK_L, t + 0.8, cps=22)
    return t + 1.0


def arrow(a, b, t):
    """第 a 步到第 b 步的箭頭：同一道就平的；換道就先沿著空的那一格走、再轉過去（不壓到字）。"""
    (ax, ay), (bx, by) = ring_xy(a), ring_xy(b)
    g = RING_R + 8
    if ay == by:
        pts = [(ax + g, ay), (bx - g, by)]
    elif by > ay:      # 往下：先平著走到下一步的正上方，再往下
        pts = [(ax + g, ay), (bx, ay), (bx, by - g)]
    else:              # 往上：先往上走到上一道，再平著走到下一步
        pts = [(ax, ay - g), (ax, by), (bx - g, by)]
    head = arrow_head(*pts[-2], *pts[-1])
    L = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts, pts[1:]))
    dirn = "t" if (by > ay and abs(bx - ax) < 2) else "l"
    stroke_el("p1", [pts, head], 2.8, INK, t, max(0.25, L / 700), dirn, amp=0.5)
    return t + max(0.25, L / 700)


def ruler(t):
    """時間尺：一格＝1 小時，第一天 9:00 到隔天 12:00；下班那段打斜線；號碼照真正的時間落在尺上。"""
    polys = [[(COL_X0, RU_Y), (CX1 - 3, RU_Y)]]
    for h in range(HOURS + 1):
        L = 10 if h in (0, 3, 9, 24, 27) else 6
        polys.append([(hx(h), RU_Y - L), (hx(h), RU_Y + L)])
    stroke_el("p1", polys, 2.6, INK, t, 1.0, "l", amp=0.35)
    # 下班：18:00 到隔天 9:00，尺下面一條斜線帶（筆快沒水的淡黑）
    hatch = []
    x = hx(9) + 4
    while x < hx(24) - 4:
        hatch.append([(x, RU_Y + 24), (x + 9, RU_Y + 12)])
        x += 11
    stroke_el("p1", hatch, 1.8, INK_L, t + 0.9, 0.6, "l", amp=0.1, pad=4)
    lab_y = RU_Y + 30
    for h, s in ((0, "9:00"), (3, "12:00"), (9, "18:00"), (24, "隔天 9:00")):
        text_el("p1", hx(h) - F.width(s, 22) / 2, lab_y, s, 22, INK_L, t + 0.4 + h / 40, cps=26)
    text_el("p1", CX1 - F.width("12:00", 22), lab_y, "12:00", 22, INK_L, t + 1.1, cps=26)
    s = "下班"
    text_el("p1", hx(16.5) - F.width(s, 22) / 2, lab_y, s, 22, INK_L, t + 1.2, cps=20)
    text_el("p1", CX0, RU_Y - line_h(24) / 2, "一格＝1 小時", 24, INK, t, cps=16)
    tt = t + 1.4
    for n, lane, name, todo, who, (a, b), red in STEPS:
        col = RED if red else INK
        xa, xb = hx(a), hx(b)
        cx = (xa + xb) / 2
        stroke_el("p1", [[(xa, RU_Y - 4), (xa, RU_Y - 22), (xb, RU_Y - 22), (xb, RU_Y - 4)]], 3.0, col, tt,
                  max(0.2, (xb - xa) / 900), "l", amp=0.3, pad=6)
        number_el("p1", n, cx, RU_Y - 46, 17, 21, col, tt + 0.1, 0.25, 2.6)
        tt += 0.32
    return tt


# ════════════════════ 下一頁 ════════════════════
KP_TO = (CX0 + 32, CY0 + 32)     # ③ 號碼圈移到下一頁標題的開頭（圈心）
KP_S = 1.4


def spike_polys(x, y):
    """量到超出規格：座標軸、一條曲線衝過虛線（規格上限）。"""
    curve = [(x + 6 + i * 7, y + 70 - 18 * math.sin(i / 3.2) - (34 if 9 <= i <= 11 else 0) - (14 if i in (8, 12) else 0))
             for i in range(19)]
    lim = [[(x + 4 + k * 18, y + 30), (x + 14 + k * 18, y + 30)] for k in range(8)]
    return [[(x, y), (x, y + 96), (x + 140, y + 96)], curve] + lim


def plug_polys(x, y):
    """儀器斷線：插頭和插座分開，中間一道閃電。"""
    return [[(x, y + 48), (x + 40, y + 48)], [(x + 40, y + 30), (x + 64, y + 30), (x + 64, y + 66), (x + 40, y + 66), (x + 40, y + 30)],
            [(x + 64, y + 38), (x + 76, y + 38)], [(x + 64, y + 58), (x + 76, y + 58)],
            [(x + 92, y + 30), (x + 82, y + 46), (x + 96, y + 50), (x + 86, y + 68)],
            [(x + 104, y + 28), (x + 124, y + 28), (x + 124, y + 68), (x + 104, y + 68), (x + 104, y + 28)],
            [(x + 124, y + 48), (x + 160, y + 48)]]


def thermo_polys(x, y):
    """板子過熱：溫度計，刻度、滿到頂。"""
    tube = [(x + 10, y + 70), (x + 10, y + 8)] + ellipse_pts(x + 18, y + 8, 8, 8, math.pi, 2 * math.pi, 10) + [(x + 26, y + 70)]
    bulb = ellipse_pts(x + 18, y + 84, 16, 16, -1.05, 2 * math.pi - 2.1, 30)
    marks = [[(x + 30, y + 16 + k * 14), (x + 40, y + 16 + k * 14)] for k in range(4)]
    fill = [(x + 18, y + 84), (x + 18, y + 10)]
    waves = [[(x + 52 + k * 16, y + 14), (x + 46 + k * 16, y + 24), (x + 54 + k * 16, y + 34), (x + 48 + k * 16, y + 44)] for k in range(3)]
    return [tube, bulb, fill] + marks + waves


def page2():
    """下一頁：③ 量測那 19 小時，Agent 遇到什麼會叫人。時間是換頁開始後的秒數。"""
    t = 2.2
    tx = KP_TO[0] + 30 * KP_S + 18
    text_el("p2", tx, CY0 - 14, "量測那 19 小時：Agent 什麼時候會叫人", 72, INK, t, cps=20)
    t += 1.0
    text_el("p2", CX0, 184, "半夜沒人在，遇到這三種狀況它才停下或找值班的小林", 32, INK, t, cps=26)
    # 上面一個起點，分三支箭頭到三種狀況
    cw = (CX1 - CX0) / 3
    s = "Agent 照計畫跑量測"
    nw = F.width(s, 30)
    ny0 = 268
    text_el("p2", 960 - nw / 2, ny0, s, 30, INK, 3.2, cps=24)
    box = [(960 - nw / 2 - 22, ny0 - 10), (960 + nw / 2 + 22, ny0 - 12), (960 + nw / 2 + 24, ny0 + 52), (960 - nw / 2 - 20, ny0 + 54),
           (960 - nw / 2 - 22, ny0 - 6)]
    stroke_el("p2", [box], 3.0, INK, 3.5, 0.4, "l", amp=0.4)
    for i, (case, does, who, ic, red) in enumerate(CASES):
        cx = CX0 + cw * i + cw / 2
        tt = 3.9 + i * 0.35
        x0 = CX0 + cw * i + 40
        y_a = ny0 + 64
        pts = [(960 + (i - 1) * 60, y_a), (x0 + 90, 424)]
        stroke_el("p2", [pts, arrow_head(*pts[0], *pts[1])], 2.8, INK, tt, 0.3, "t", amp=0.4)
        polys = [[(x0 + (px - x0) * 1.3, 452 + (py - 452) * 1.3) for px, py in q]
                 for q in {"spike": spike_polys, "plug": plug_polys, "thermo": thermo_polys}[ic](x0, 452)]
        stroke_el("p2", polys, 3.4, INK, tt + 0.3, 0.4, "l", amp=0.3)
        text_el("p2", x0, 620, case, 52, INK, tt + 0.6, cps=14)
        if red:
            w = F.width(case, 52)
            stroke_el("p2", [ellipse_pts(x0 + w / 2, 620 + line_h(52) / 2, w / 2 + 30, 44, 2.5, 2.5 + 2 * math.pi * 1.06, 60)],
                      3.4, RED, tt + 1.8, 0.5, "l", amp=0.9)
        text_el("p2", x0, 708, does, 32, INK, tt + 0.9, cps=20)
        text_el("p2", x0, 768, who, 28, INK_L, tt + 1.2, cps=24)
    # 底下：越往右越急
    s = "越往右越急"
    ly = CY1 - line_h(26) + 4
    text_el("p2", CX0, ly, s, 26, INK_L, 5.4, cps=18)
    xa = CX0 + F.width(s, 26) + 24
    pts = [(xa, ly + line_h(26) / 2), (CX1 - 3, ly + line_h(26) / 2)]
    stroke_el("p2", [pts, arrow_head(*pts[0], *pts[1], L=18)], 3.0, INK_L, 5.6, 0.6, "l", amp=0.4)


# ════════════════════ 背景：白板、鋁框、筆槽；板擦；殘影 ════════════════════
def board_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a = np.zeros((H, W, 3), np.float32)
    a[:] = BOARD
    # 反光：一道很淡的斜光（白板是亮面）
    band = np.exp(-(((xx * 0.55 + yy) - 900) / 260) ** 2) * 6 + np.exp(-(((xx * 0.55 + yy) - 1500) / 120) ** 2) * 3
    a += band[..., None]
    a -= (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)[..., None] * 18
    a += NR.normal(0, 0.8, (H, W))[..., None]
    # 以前擦過的淡灰殘影：幾道看不出字的手寫痕
    ghost = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(ghost)
    rr = random.Random(4)
    for _ in range(22):
        x, y = rr.uniform(120, 1760), rr.uniform(120, 920)
        pts = [(x + k * 9, y + 6 * math.sin(k * 1.7 + rr.uniform(0, 3)) + rr.uniform(-3, 3)) for k in range(rr.randint(12, 34))]
        d.line(pts, fill=rr.randint(10, 22), width=rr.randint(4, 7))
    for _ in range(9):
        cx, cy = rr.uniform(160, 1760), rr.uniform(140, 900)
        pts = ellipse_pts(cx, cy, rr.uniform(60, 180), rr.uniform(30, 70), rr.uniform(0, 6), rr.uniform(6.5, 9), 30)
        d.line(pts, fill=rr.randint(8, 14), width=5)
    g = np.asarray(ghost.filter(ImageFilter.GaussianBlur(3.5)), np.float32) / 255
    a = a * (1 - g[..., None]) + np.array((150, 156, 165), np.float32) * g[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
    # 鋁框
    frame = np.zeros((H, W, 3), np.float32)
    shade = 186 + 26 * np.sin(yy / 7.0 + xx / 900.0) * 0.15 + (1 - yy / H) * 18
    frame[:] = shade[..., None]
    frame += NR.normal(0, 1.4, (H, W))[..., None]
    fr = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8), "RGB")
    m = Image.new("L", (W, H), 255)
    ImageDraw.Draw(m).rectangle((BX0, BY0, BX1 - 1, BY1 - 1), fill=0)
    img.paste(fr, (0, 0), m)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(6):
        d.rectangle((BX0 + i, BY0 + i, BX1 - 1 - i, BY1 - 1 - i), outline=(0, 0, 0, int(34 * (1 - i / 6) ** 2)))
    d.rectangle((BX0 - 3, BY0 - 3, BX1 + 2, BY1 + 2), outline=(150, 154, 160, 255), width=2)
    d.rectangle((0, 0, W - 1, H - 1), outline=(140, 144, 150, 255), width=2)
    d.line((2, 2, W - 3, 2), fill=(222, 225, 229, 255), width=2)
    # 筆槽：板面下緣伸出來的一條鋁槽
    d.rectangle((0, BY1 + 6, W, BY1 + 18), fill=(168, 172, 178, 255))
    d.rectangle((0, BY1 + 18, W, H), fill=(204, 207, 211, 255))
    d.line((0, BY1 + 18, W, BY1 + 18), fill=(236, 238, 240, 255), width=2)
    img = img.filter(ImageFilter.GaussianBlur(0.3))
    d = ImageDraw.Draw(img, "RGBA")
    # 兩支白板筆（黑、紅）與一個板擦
    for x, c in ((1380, INK), (1560, RED)):
        y = BY1 + 24
        d.rounded_rectangle((x, y, x + 132, y + 22), radius=10, fill=(236, 237, 238, 255), outline=(170, 172, 176, 255))
        d.rounded_rectangle((x + 104, y - 1, x + 150, y + 23), radius=9, fill=c + (255,))
        d.rectangle((x + 14, y + 6, x + 74, y + 16), fill=c + (255,))
    ex = 1738
    d.rounded_rectangle((ex, BY1 + 20, ex + 150, BY1 + 48), radius=8, fill=(58, 92, 140, 255))
    d.rectangle((ex + 4, BY1 + 44, ex + 146, BY1 + 54), fill=(70, 70, 74, 255))
    return img


def eraser_img():
    """白板擦：藍色塑膠握把、底下一層深灰的毛氈；豎著拿、由左往右擦。"""
    w, h = 120, 300
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((36, 36, 36 + w, 36 + h), radius=16, fill=(0, 0, 0, 70))
    im = im.filter(ImageFilter.GaussianBlur(12))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((24, 24, 24 + w, 24 + h), radius=14, fill=(58, 92, 140, 255))
    d.rounded_rectangle((46, 40, 24 + w - 22, 24 + h - 16), radius=12, fill=(74, 110, 160, 255))
    d.rounded_rectangle((24, 24, 24 + 26, 24 + h), radius=8, fill=(64, 64, 68, 255))
    rr = random.Random(9)
    for _ in range(300):
        d.point((rr.uniform(26, 48), rr.uniform(28, 20 + h)), fill=(92, 92, 96, 255))
    return im


def ghost_img(p1_layer):
    """板擦擦過的地方留下白板特有的殘影：原本的字和線變成很淡、糊一點的灰，加上幾道擦痕。"""
    a = np.asarray(p1_layer.split()[3].filter(ImageFilter.GaussianBlur(2.6)), np.float32) / 255 * 0.035
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    rr = random.Random(31)
    x = BX0 - 30
    while x < BX1 + 30:
        pts = [(x + 18 * math.sin(i / 5 + x / 70), BY0 + (BY1 - BY0) * i / 29) for i in range(30)]
        d.line(pts, fill=rr.randint(6, 12), width=rr.randint(90, 120))
        x += rr.uniform(100, 130)
    s = np.asarray(m.filter(ImageFilter.GaussianBlur(18)), np.float32) / 255
    a = np.clip(a + s * 0.35, 0, 1)
    a[:BY0], a[BY1:], a[:, :BX0], a[:, BX1:] = 0, 0, 0, 0
    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., :3] = (120, 126, 136)
    rgba[..., 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


# ════════════════════ 組版 ════════════════════
def build_layout():
    t = title(0.15)
    t = lanes(t + 0.1)
    for i, (n, lane, name, todo, who, _span, red) in enumerate(STEPS):
        t = step(n, lane, name, todo, who, red, t)
        if i + 1 < len(STEPS):
            t = arrow(n, n + 1, t - 0.1) + 0.05
    t = ruler(t + 0.1)
    page2()
    for e in EL:
        e.fit()
    return t


def css_and_html(ghost):
    faces, nchunks = F.face_css("".join(TEXT_ALL) + "0123456789", family="WbPen")
    kcx, kcy = ring_xy(3)
    css = f"""<style>
/* 手繪（白板＋白板筆）驗證頁：泳道畫一套驗證裡人和測試 Agent 各做哪一步；換頁時板擦擦掉，只留 ③ 變成下一頁的開頭。內容為虛構。由 gen_wb.py 產生。 */
{faces}
.wb{{position:absolute;inset:0;overflow:hidden;background:#F6F7F5;font-family:"WbPen","Noto Sans TC",sans-serif;font-weight:400;contain:strict}}
.wb img{{position:absolute;display:block;max-width:none;user-select:none;pointer-events:none}}
.wb .bg{{left:0;top:0;width:1920px;height:1080px}}
.wb .ly{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
.wb .w{{position:absolute;overflow:hidden}}
.wb .wi{{position:absolute;left:0;top:0;width:100%;height:100%}}
.wb .wi span{{position:absolute;white-space:nowrap;line-height:1.3;opacity:.95}}
/* 播放：每個元素外框往一個方向滑開、裡面反向滑回（只動 transform）。
   共用規則：動畫只填前段（backwards），播完那一格＝元素本來的樣子（transform:none）。 */
@keyframes wbwl{{from{{transform:translateX(-100%)}}to{{transform:none}}}}
@keyframes wbil{{from{{transform:translateX(100%)}}to{{transform:none}}}}
@keyframes wbwt{{from{{transform:translateY(-100%)}}to{{transform:none}}}}
@keyframes wbit{{from{{transform:translateY(100%)}}to{{transform:none}}}}
.play .wb .p1 .w,.play .wb .kp .w{{animation:var(--a) var(--d) linear var(--t) backwards}}
.play .wb .p1 .wi,.play .wb .kp .wi{{animation:var(--b) var(--d) linear var(--t) backwards}}
.wb .dl{{--a:wbwl;--b:wbil}}.wb .dt{{--a:wbwt;--b:wbit}}
/* 換頁：板擦由左往右擦掉第一頁（外框往右滑走、裡面反向留在原地＝左邊越來越空），擦過的地方露出殘影 */
.wb .er,.wb .gh{{overflow:hidden}}
.wb .er,.wb .er>.ly{{transition:transform 1.3s cubic-bezier(.45,.05,.55,.95) 1.1s}}
.wb.wb-next .er{{transform:translateX(1920px);transition-delay:0s}}
.wb.wb-next .er>.ly{{transform:translateX(-1920px);transition-delay:0s}}
.wb .gh{{transform:translateX(-1920px);transition:transform 1.3s cubic-bezier(.45,.05,.55,.95) 1.1s}}
.wb .gh>.ly{{transform:translateX(1920px);transition:transform 1.3s cubic-bezier(.45,.05,.55,.95) 1.1s}}
.wb.wb-next .gh,.wb.wb-next .gh>.ly{{transform:none;transition-delay:0s}}
.wb .eraser{{left:-90px;top:330px;opacity:0;transition:none}}
.wb.wb-next .eraser{{opacity:1;transform:translateX(1920px);transition:transform 1.3s cubic-bezier(.45,.05,.55,.95) 0s}}
/* 板擦擦到右邊就淡掉：外層一按就出現，裡層 1.3 秒後淡掉（回到這一頁時直接收起來） */
.wb .eraser>.eo{{position:absolute;inset:0;opacity:1;transition:none}}
.wb.wb-next .eraser>.eo{{opacity:0;transition:opacity .15s linear 1.3s}}
.wb .eraser img{{left:0;top:0}}
.wb.wb-next .eraser img{{animation:wbbob .32s ease-in-out 0s 4 alternate backwards}}
@keyframes wbbob{{from{{transform:translateY(-200px) rotate(-3deg)}}to{{transform:translateY(220px) rotate(2deg)}}}}
/* 留下來的 ③：板擦擦完，移到左上角、放大成下一頁標題的開頭 */
.wb .kp{{transform-origin:{kcx:.1f}px {kcy:.1f}px;transition:transform .8s cubic-bezier(.5,0,.2,1) 0s}}
.wb.wb-next .kp{{transform:translate({KP_TO[0] - kcx:.1f}px,{KP_TO[1] - kcy:.1f}px) scale({KP_S});transition-delay:1.25s}}
/* 下一頁：字與線照順序寫出來（transition）；回去時整頁先淡掉 */
.wb .p2{{opacity:0;transition:opacity .3s linear 0s}}
.wb.wb-next .p2{{opacity:1;transition-delay:0s}}
.wb .p2 .w,.wb .p2 .wi{{transition:transform .01s linear .35s}}
.wb .p2 .dl{{transform:translateX(-100%)}}.wb .p2 .dl>.wi{{transform:translateX(100%)}}
.wb .p2 .dt{{transform:translateY(-100%)}}.wb .p2 .dt>.wi{{transform:translateY(100%)}}
.wb.wb-next .p2 .w,.wb.wb-next .p2 .wi{{transform:none;transition:transform var(--d) linear var(--t)}}
.wb.wb-snap *,.wb.wb-snap{{transition:none!important}}
@media (prefers-reduced-motion:reduce){{.wb *{{animation:none!important}}}}
</style>"""
    URI = {k: webp_uri(im, q=82, aq=80) for k, im in IMGS.items()}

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
        return f'<div class="w d{e.dirn}" style="{style}"><div class="wi">{"".join(kids)}</div></div>'

    out = [css, '<div class="wb" id="wb">', f'<img class="bg" alt="" src="{webp_uri(board_bg(), q=84)}">']
    out.append(f'<div class="ly gh"><div class="ly"><img alt="" src="{webp_uri(ghost, q=70)}" style="left:0;top:0;width:1920px;height:1080px"></div></div>')
    out.append('<div class="ly er"><div class="ly p1">' + "".join(el_html(e) for e in EL if e.group == "p1") + '</div></div>')
    out.append('<div class="ly kp">' + "".join(el_html(e) for e in EL if e.group == "kp") + '</div>')
    out.append('<div class="ly p2">' + "".join(el_html(e) for e in EL if e.group == "p2") + '</div>')
    out.append(f'<div class="ly eraser" style="width:180px;height:360px"><div class="eo"><img alt="" src="{webp_uri(eraser_img(), q=85)}" style="width:180px;height:360px"></div></div>')
    out.append('</div>')
    out.append(r"""<script>
(function(){
  var root = document.getElementById('wb'); if (!root) return;
  function page(p2){
    /* 播放到一半就換頁：先停掉播放（整頁直接畫好），再擦白板 */
    if (p2) { var sc = root.closest('.scale'); if (sc) sc.classList.remove('play'); }
    root.classList.toggle('wb-next', p2);
    var b = document.getElementById('wb-next'); if (b) b.textContent = p2 ? '回到這一頁' : '換到下一頁';
  }
  document.addEventListener('click', function(e){
    if (!e.target) return;
    if (e.target.id === 'wb-next') page(!root.classList.contains('wb-next'));
    if (e.target.id === 'play-wb') { root.classList.add('wb-snap'); page(false); void root.offsetWidth; root.classList.remove('wb-snap'); }
  });
})();
</script>""")
    return "\n".join(out), nchunks


# ════════════════════ 自己看：在 PIL 裡合成畫面（不是瀏覽器）════════════════════
def draw_text(layer, x, y, text, size, col, alpha=0.95):
    """照 CSS 的 line-height:1.3 放字：基線＝上緣＋半個行距＋ascent。"""
    asc, desc = F.metrics(size)
    base = y + (line_h(size) - (asc + desc)) / 2 + asc
    d = ImageDraw.Draw(layer)
    cx = x
    for ch in text:
        f = F.char_font(ch, size)
        d.text((cx, base), ch, font=f, fill=col + (int(255 * alpha),), anchor="ls")
        cx += f.getlength(ch)


def paint(e, f, layer, dx=0.0, dy=0.0):
    if f <= 0:
        return
    sub = Image.new("RGBA", (int(math.ceil(e.w)) + 2, int(math.ceil(e.h)) + 2), (0, 0, 0, 0))
    for k in e.rel:
        if k[0] == "img":
            im = IMGS[k[1]]
            sub.alpha_composite(im.resize((max(1, round(im.width / RES)), max(1, round(im.height / RES))), Image.LANCZOS),
                                (int(round(k[2])), int(round(k[3]))))
        else:
            draw_text(sub, k[2], k[3], k[1], k[4], k[5])
    if f < 1:
        w, h = sub.size
        m = Image.new("L", sub.size, 0)
        if e.dirn == "t":
            ImageDraw.Draw(m).rectangle((0, 0, w, h * f), fill=255)
        else:
            ImageDraw.Draw(m).rectangle((0, 0, w * f, h), fill=255)
        sub.putalpha(Image.fromarray((np.asarray(sub)[..., 3] * (np.asarray(m) / 255)).astype(np.uint8)))
    layer.alpha_composite(sub, (int(round(e.x + dx)), int(round(e.y + dy))))


_BG = []


def layer_of(groups, fr):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for e in EL:
        if e.group in groups:
            paint(e, fr(e), L)
    return L


def ease(x):
    return x * x * (3 - 2 * x)


def render(time_play=None, turn=None, ghost=None):
    """time_play：播放第幾秒（None＝完成的畫面）；turn：換頁開始後第幾秒（None＝第一頁）。"""
    if not _BG:
        _BG.append(board_bg().convert("RGBA"))
    base = _BG[0].copy()
    fr1 = (lambda e: 1) if time_play is None else (lambda e: min(1, max(0, (time_play - e.t) / e.d)))
    l1 = layer_of({"p1"}, fr1)
    lk = layer_of({"kp"}, fr1)
    if turn is not None:
        er = ease(min(1, max(0, turn / 1.3)))
        cut = int(er * W)
        a = np.asarray(l1).copy()
        a[:, :cut, 3] = 0
        l1 = Image.fromarray(a, "RGBA")
        g = np.asarray(ghost).copy()
        g[:, cut:, 3] = 0
        base.alpha_composite(Image.fromarray(g, "RGBA"))
        mv = ease(min(1, max(0, (turn - 1.25) / 0.8)))
        if mv > 0:
            kcx, kcy = ring_xy(3)
            s = 1 + (KP_S - 1) * mv
            big = lk.resize((int(W * s), int(H * s)), Image.LANCZOS)
            nx, ny = kcx + (KP_TO[0] - kcx) * mv, kcy + (KP_TO[1] - kcy) * mv
            lk = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            lk.alpha_composite(big, (int(nx - kcx * s), int(ny - kcy * s)))
    base.alpha_composite(l1)
    base.alpha_composite(lk)
    if turn is not None:
        base.alpha_composite(layer_of({"p2"}, lambda e: min(1, max(0, (turn - e.t) / e.d))))
        if 0 < turn < 1.3:
            x = -90 + 1920 * ease(turn / 1.3)
            y = 330 + (-200 + 420 * (0.5 + 0.5 * math.sin(turn / 0.32 * math.pi - math.pi / 2)))
            base.alpha_composite(eraser_img().resize((180, 360)), (int(x), int(y)))
    return base.convert("RGB")


def ink_bbox(groups):
    L = layer_of(groups, lambda e: 1)
    a = np.asarray(L)[..., 3] > 40
    ys, xs = np.nonzero(a)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def margins(groups):
    x0, y0, x1, y1 = ink_bbox(groups)
    return x0 - BX0, y0 - BY0, BX1 - x1, BY1 - y1


def page2_layer_with_kp():
    """下一頁的墨：p2 加上移到左上角的 ③。"""
    L = layer_of({"p2"}, lambda e: 1)
    lk = layer_of({"kp"}, lambda e: 1)
    kcx, kcy = ring_xy(3)
    big = lk.resize((int(W * KP_S), int(H * KP_S)), Image.LANCZOS)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(big, (int(KP_TO[0] - kcx * KP_S), int(KP_TO[1] - kcy * KP_S)))
    out.alpha_composite(L)
    return out


def overlaps(groups):
    """同一頁的字與字、字與線有沒有疊在一起（用行框量；同一個元素裡的不算）。"""
    boxes = []
    for e in EL:
        if e.group not in groups:
            continue
        for k in e.kids:
            if k[0] == "txt":
                asc, desc = F.metrics(k[4])
                top = k[3] + (line_h(k[4]) - (asc + desc)) / 2
                boxes.append((id(e), k[1], k[2], top, k[2] + F.width(k[1], k[4]), top + asc + desc))
    bad = []
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if a[0] != b[0] and a[2] < b[4] and b[2] < a[4] and a[3] < b[5] and b[3] < a[5]:
                bad.append((a[1], b[1]))
    return bad


def main():
    end = build_layout()
    l1 = layer_of({"p1", "kp"}, lambda e: 1)
    ghost = ghost_img(l1)
    body, nch = css_and_html(ghost)
    (HERE / "wb.html").write_text(body, encoding="utf-8")
    m1 = margins({"p1", "kp"})
    L2 = page2_layer_with_kp()
    a = np.asarray(L2)[..., 3] > 40
    ys, xs = np.nonzero(a)
    m2 = (xs.min() - BX0, ys.min() - BY0, BX1 - xs.max() - 1, BY1 - ys.max() - 1)
    print(f"wb.html {len(body) // 1024} KB，字型分塊 {nch}，元素 {len(EL)}，播放約 {end:.1f} 秒")
    print("留白（左、上、右、下）第一頁", m1, "下一頁", m2)
    print("字疊字：第一頁", overlaps({"p1", "kp"}), "下一頁", overlaps({"p2"}))
    assert all(abs(v - M) <= 1 for v in (*m1, *m2)), "四邊留白要一樣"
    assert not overlaps({"p1", "kp"}) and not overlaps({"p2"})
    if "--preview" in sys.argv:
        out = pathlib.Path("/tmp/wb")
        out.mkdir(exist_ok=True)
        for f in out.glob("*.png"):
            f.unlink()
        render().save(out / "static.png")
        for tp in (1.6, 4.0, 7.5, 11.0, end - 1.0):
            render(time_play=tp).save(out / f"play-{tp:05.2f}.png")
        for k in (0.5, 0.9, 1.6, 2.6, 4.0):
            render(turn=k, ghost=ghost).save(out / f"turn-{k}.png")
        render(turn=99, ghost=ghost).save(out / "page2.png")
        print("preview → /tmp/wb")
    return m1, m2


if __name__ == "__main__":
    main()
