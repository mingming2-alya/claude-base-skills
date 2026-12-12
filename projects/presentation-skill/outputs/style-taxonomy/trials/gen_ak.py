#!/usr/bin/env python3
"""產生 ak.html：ASCII 字元畫的驗證頁（2026-12-12，第三版）。

她用選項定的（「1A 2B 3D 4A」）：題目＝一次部署從 commit 到上線經過哪些站（流程圖）；淺色底（沒驗過）；
強調色她指定：墨藍（後來答 B）；換頁沿用招牌頁的粒子變形。內容虛構。

第三版為什麼重做（她兩次說同樣的問題）：
  - 第一頁：第一版六座一樣的機櫃看不出每站在做什麼；第二版換成各站的東西，但是用「一格一格的字」直接拼，
    造型太細（螢幕上的 git push、清單上的 [v]），手機寬度下一個字只剩 1.6px，全部糊成一樣的灰塊。
    → 第三版先在一張大圖上畫「實心的大造型」（每一站一個大家一看就懂的圖示），再把每一格換成字：
      推送＝筆電＋往上的箭頭、建置＝封好的紙箱、測試＝夾板上三個大勾、預備環境＝場記板（上線前先試拍一次；第三版原本是舞台，她認不出來，選了場記板）、
      審核＝沙漏（等兩位同事核准）、上線＝火箭。形狀靠「深淺的大塊面＋外框」認，不靠字的細節。
  - 第二頁：第二版是從上方斜看的立體盤，變成扁橢圓，字一列一列橫的，看起來像長條、不像時鐘、跟紙也沒融在一起。
    → 第三版是正面掛在紙上的圓時鐘：錶框有斜面（左上亮、右下暗）、右下有厚度和落在紙上的影子；
      一分鐘一個刻度（刻度用 | / - \\ 照方向畫）、12／3／6／9、時針和分針、中心的軸。
      十點整推送，扇形從 12 點開始，一站一塊；換頁時每一站的字照順序一塊一塊流進自己的扇形，分針跟著走到那一站的結束，
      最後停在 10:51。

這一張的講究：
  1. 字是墨點：淺色紙上，暗部是深色的密字，亮部是淺色的疏字。造型先畫成實心的大塊面，再一格一格換成字。
  2. 光從左上方來（兩頁同一個光）：頂面最淡（點）、正面中間（橫的筆畫）、右側面最深（H）；影子落在右下的紙上。
  3. 外框：淺色紙上最淡的面會消失在紙裡，所以造型碰到紙的那一圈用深墨描一圈（#）——這是淺色版才需要的。
  4. 格子的紀律：整頁同一張 8×13 的格子；字重 800，列與列之間不留白縫。
  5. 顏色極少、各有意思：紙色、三階墨、強調色兩階。墨藍只代表「卡最久的一站」（第一頁的沙漏、第二頁審核那一塊）。
  6. 圖與標註分兩層：圖是字元；標題、站號、站名、說明、時鐘的數字、分鐘數是正常的字。
  7. 每個字是一顆粒子：播放時從塵點聚成六樣東西；換頁時第 i 站的字流進時鐘上第 i 塊扇形，照站的順序一塊一塊進去。
  8. 是活的：管線裡的「>」一直往右流、沙漏的沙往下掉、火箭的火在閃；播放時一包改動沿管線走到哪一站，那一站才閃過、說明才出現。
  9. 單位畫得出來（共用規則）：時鐘一分鐘一個刻度，每 5 分鐘長一點，數得出來。
 10. 標題寫這一頁是什麼；副標帶數字。四邊留白一致（72px）。靜止時就是完成的樣子。

字型：字元畫用 JetBrains Mono 800（vendor/，整檔包進頁面）；標註用 Noto Sans TC 分塊（akfont.py）。
預覽（--preview）用 PIL 畫：字元畫用 DejaVu Sans Mono Bold 代替，位置與顏色跟頁面一樣；另外輸出手機寬度（390px）的縮圖。
執行：python3 gen_ak.py（寫 ak.html 並做檢查）；python3 gen_ak.py --preview（圖寫到 /tmp/ak）
"""
import base64
import html
import json
import math
import pathlib
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import akfont

HERE = pathlib.Path(__file__).parent
COLS, ROWS, CW, CH = 240, 83, 8, 13
W, H, M = 1920, 1080, 72

# ───────── 顏色（強調色：她選墨藍，B） ─────────
ACCENT = "#2B4C8C"
ACC_NAME = "墨藍"
PAPER = "#F3F0E8"
INK_TEXT = "#24221E"      # 標註的字
INK_SUB = "#5C5850"       # 次要的字


def mix(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(pa, pb))


# 顏色層：0 影子、1 淡墨、2 中墨、3 深墨、4 強調色（深）、5 強調色（淡）
def layers():
    return ["#C9C4B8", "#9C978C", "#5F5B54", "#24221E", ACCENT, mix(ACCENT, PAPER, 0.38)]


def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + .05) / (min(la, lb) + .05)


# ───────── 內容（虛構：山雀科技的一次部署） ─────────
TITLE1 = "一次部署：程式碼從 commit 到上線的六站"
SUB1 = "這一次花了 51 分鐘，其中 28 分鐘在等人審核"
TITLE2 = "一次部署：每一站花了幾分鐘"
SUB2 = "10:00 推送、10:51 上線；審核 28 分鐘，比其他五站加起來還久"
STATIONS = [  # 名稱、做什麼、誰・多久、分鐘
    ("推送", "git push 到 GitHub", "自己・1 分", 1),
    ("建置", "編譯、打包映像檔", "自動・6 分", 6),
    ("測試", "跑 1,240 個測試", "自動・9 分", 9),
    ("預備環境", "上線前先試拍一次", "自動・3 分", 3),
    ("審核", "等兩位同事核准", "人工・28 分", 28),
    ("上線", "先放 5% 流量", "自動・4 分", 4),
]
SLOW = 4                      # 卡最久的一站（從 0 數）
KEY = f"{ACC_NAME}：卡最久的一站"
FICT = "內容虛構"
assert sum(s[3] for s in STATIONS) == 51 and STATIONS[SLOW][3] == 28 and 51 - 28 == 23
SPLIT = [0]
for _s in STATIONS:
    SPLIT.append(SPLIT[-1] + _s[3])             # 0,1,7,16,19,47,51：第 i 站佔 [SPLIT[i], SPLIT[i+1]) 分

# ───────── 面（大圖上每個像素記「這是哪一種面」，再一格一格換成字） ─────────
TOP, FRONT, SIDE, DARK, MID, KEYS, FLAME, SAND, SHADOW, CURTAIN, BEAM, PIPE_C, PIPE_E = range(1, 14)
OUTLINED = {TOP, FRONT, MID, KEYS}              # 碰到紙要描一圈的面（淺的面）
EMPTYISH = {0, SHADOW, BEAM}                     # 對外框來說算「紙」的面

# ───────── 第一頁的幾何（px） ─────────
OW = 232                                         # 每一樣東西（含側面）畫的時候最寬 232px
GY = 650                                         # 畫的時候的地面（東西的底）
SX, SY = 1.1, 1.3                                # 畫好再放大：寬 ×1.1、高 ×1.3（手機上要大才認得出來）
OW2 = OW * SX                                    # 放大後最寬 255px
PITCH = (W - 2 * M - OW2) / 5                    # 第一樣左邊貼 72、最後一樣右邊貼 1848
X0 = [M + i * PITCH for i in range(6)]
GY2 = 730                                        # 頁面上的地面
LAB_Y = GY2 + 34                                 # 站號的上緣
PIPE_Y = GY2 - 64                                # 管線的中心（px）
PR = int(PIPE_Y // CH)                           # 管線中心那一列
DEPTH = (0.6, -0.45)                             # 往後一單位深度，畫面上往右、往上的比例（光從左上，看得到頂面與右側面）


class Canvas:
    """一張 1920×1080 的大圖：F 記面、G 記組別（第幾站）。後畫的蓋前畫的。"""

    def __init__(self):
        self.F = Image.new("L", (W, H), 0)
        self.G = Image.new("L", (W, H), 0)
        self.df, self.dg = ImageDraw.Draw(self.F), ImageDraw.Draw(self.G)

    def poly(self, pts, face, g):
        pts = [(round(x, 1), round(y, 1)) for x, y in pts]
        self.df.polygon(pts, fill=face)
        self.dg.polygon(pts, fill=g)

    def rect(self, x0, y0, x1, y1, face, g):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], face, g)

    def ellipse(self, cx, cy, rx, ry, face, g):
        box = [cx - rx, cy - ry, cx + rx, cy + ry]
        self.df.ellipse(box, fill=face)
        self.dg.ellipse(box, fill=g)

    def line(self, pts, width, face, g):
        self.df.line(pts, fill=face, width=width, joint="curve")
        self.dg.line(pts, fill=g, width=width, joint="curve")


def cuboid(cv, g, x, yb, w, h, d, faces=(TOP, FRONT, SIDE)):
    """立體方塊：正面左下角 (x, yb)、寬 w、高 h、往右上深 d（px）。回傳頂面後緣的 y。"""
    ox, oy = d * DEPTH[0], d * DEPTH[1]
    y0 = yb - h
    cv.poly([(x, y0), (x + w, y0), (x + w + ox, y0 + oy), (x + ox, y0 + oy)], faces[0], g)
    cv.poly([(x + w, y0), (x + w + ox, y0 + oy), (x + w + ox, yb + oy), (x + w, yb)], faces[2], g)
    cv.rect(x, y0, x + w, yb, faces[1], g)
    return y0 + oy


def shadow(cv, g, x, w):
    """落在右下紙上的影子（光從左上）。"""
    cv.poly([(x + 18, GY + 1), (x + w, GY + 1), (x + w, GY + 20), (x + 40, GY + 20)], SHADOW, 0)


# 1 推送：筆電，螢幕上一個大大的往上箭頭（上傳＝推出去）
def laptop(cv, g, x):
    shadow(cv, g, x, OW)
    sx, sb, sw, sh = x + 30, GY - 40, 176, 178
    cuboid(cv, g, sx, sb, sw, sh, 12, faces=(DARK, DARK, SIDE))
    cv.rect(sx + 14, sb - sh + 14, sx + sw - 14, sb - 14, BEAM, g)       # 螢幕亮著（淡淡的點）
    cx, top, bot = sx + sw / 2, sb - sh + 30, sb - 30
    cv.poly([(cx, top - 6), (cx + 62, top + 60), (cx + 26, top + 60), (cx + 26, bot), (cx - 26, bot),
             (cx - 26, top + 60), (cx - 62, top + 60)], DARK, g)
    cuboid(cv, g, x, GY, 196, 18, 62, faces=(KEYS, FRONT, SIDE))       # 鍵盤底座


# 2 建置：封好的紙箱，頂面一條封箱膠帶延伸到正面
def box(cv, g, x):
    shadow(cv, g, x, OW)
    bx, bw, bh, d = x + 8, 156, 150, 104
    ox, oy = d * DEPTH[0], d * DEPTH[1]
    y0 = cuboid(cv, g, bx, GY, bw, bh, d) - oy                         # 正面上緣
    mx = bx + bw / 2
    cv.poly([(mx - 11, y0), (mx + 11, y0), (mx + 11 + ox, y0 + oy), (mx - 11 + ox, y0 + oy)], DARK, g)   # 膠帶（頂面）
    cv.rect(mx - 11, y0, mx + 11, y0 + 46, DARK, g)                                                      # 膠帶（正面垂下來）
    cv.rect(bx + 18, GY - 52, bx + 68, GY - 22, 0, 0)                                                     # 貨運標籤（白）
    cv.rect(bx + 26, GY - 44, bx + 60, GY - 38, MID, g)


# 3 測試：夾板上三個大勾
def clipboard(cv, g, x):
    shadow(cv, g, x, OW)
    bx, bw, bh = x + 28, 168, 262
    cuboid(cv, g, bx, GY, bw, bh, 16, faces=(TOP, SIDE, SIDE))         # 夾板（深）
    top = GY - bh
    cv.rect(bx + 20, top + 24, bx + bw - 20, GY - 20, 0, 0)             # 紙（亮，留紙色）
    cv.rect(bx + bw / 2 - 40, top - 14, bx + bw / 2 + 40, top + 26, DARK, g)   # 夾子
    cv.rect(bx + bw / 2 - 14, top - 6, bx + bw / 2 + 14, top + 4, 0, 0)
    for j in range(3):
        y = top + 74 + j * 70
        cv.line([(bx + 32, y - 2), (bx + 54, y + 24), (bx + 96, y - 30)], 20, DARK, g)   # 勾
        cv.rect(bx + 108, y - 4, bx + bw - 30, y + 10, MID, g)                             # 一行字


# 4 預備環境：場記板（上線前先試拍一次）。黑色板身上幾行白字，上面兩根黑白斜條紋的拍桿，上面那根打開
def stick(cv, g, x, y, ang, L, T):
    """一根拍桿：左下角 (x, y)、往右沿 ang 度（負的往上翹）、長 L、厚 T。整根深色，中間挖出一條條白色斜塊＝黑白斜條紋。"""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)                 # 沿桿子
    vx, vy = uy, -ux                                  # 往桿子的上方

    def pt(s_, t_):
        return (x + ux * s_ + vx * t_, y + uy * s_ + vy * t_)
    cv.poly([pt(0, 0), pt(L, 0), pt(L, T), pt(0, T)], DARK, g)
    k = 0
    while k * 56 + 20 < L - 10:
        s0 = k * 56 + 20
        cv.poly([pt(s0, 8), pt(min(L - 8, s0 + 26), 8), pt(min(L - 8, s0 + 26 + 14), T - 8), pt(min(L - 8, s0 + 14), T - 8)], 0, 0)
        k += 1


def clapper(cv, g, x):
    shadow(cv, g, x, OW)
    bx, bw, bh = x + 12, 196, 140
    cuboid(cv, g, bx, GY, bw, bh, 16, faces=(TOP, SIDE, SIDE))                         # 板身（深）
    top = GY - bh
    for j, (a0, a1) in enumerate(((0.10, 0.42), (0.10, 0.80), (0.10, 0.60))):          # 板身上的白字
        y = top + 34 + j * 36
        cv.rect(bx + bw * a0, y, bx + bw * a1, y + 12, 0, 0)
    cv.rect(bx + bw * 0.55, top + 34, bx + bw * 0.88, top + 46, 0, 0)
    stick(cv, g, bx, top - 4, 0, bw, 40)                                                 # 下面那根拍桿（平的）
    stick(cv, g, bx, top - 52, -24, bw + 4, 40)                                          # 上面那根，打開
    cv.ellipse(bx + 10, top - 34, 14, 14, DARK, g)                                       # 樞紐


# 5 審核：沙漏（等兩位同事核准，最久的一站）
def hourglass(cv, g, x):
    shadow(cv, g, x, OW)
    px, pw, ph, d = x + 14, 176, 20, 56
    top_y = GY - 300
    cuboid(cv, g, px, top_y + ph, pw, ph, d)                           # 上板
    cuboid(cv, g, px, GY, pw, ph, d)                                   # 下板
    for cx in (px + 8, px + pw - 22):                                  # 兩根柱子
        cv.rect(cx, top_y + ph, cx + 14, GY - ph, SIDE, g)
    gx0, gx1 = px + 34, px + pw - 34
    gt, gb, mid = top_y + ph + 6, GY - ph - 6, (top_y + GY) / 2
    gc = (gx0 + gx1) / 2
    glass = [(gx0, gt), (gx1, gt), (gc + 10, mid), (gx1, gb), (gx0, gb), (gc - 10, mid)]
    cv.line(glass + [glass[0]], 12, MID, g)                            # 玻璃
    cv.poly([(gc - 34, mid - 60), (gc + 34, mid - 60), (gc + 6, mid - 6), (gc - 6, mid - 6)], DARK, g)   # 上面剩的沙
    cv.poly([(gx0 + 10, gb - 4), (gx1 - 10, gb - 4), (gc + 22, gb - 62), (gc - 22, gb - 62)], DARK, g)   # 下面堆的沙
    cv.rect(gc - 5, mid - 4, gc + 5, gb - 62, SAND, g)                 # 中間往下掉的沙


# 6 上線：火箭從發射台升空
def rocket(cv, g, x):
    shadow(cv, g, x, OW)
    cuboid(cv, g, x + 6, GY, 184, 16, 70)                              # 發射台
    cx, w, nose, body_b = x + 112, 100, GY - 338, GY - 112
    cv.poly([(cx - 74, body_b + 10), (cx - w / 2, body_b - 86), (cx - w / 2, body_b)], SIDE, g)   # 左翼
    cv.poly([(cx + 74, body_b + 10), (cx + w / 2, body_b - 86), (cx + w / 2, body_b)], SIDE, g)   # 右翼
    for f, a, b in ((TOP, -w / 2, -w / 6), (FRONT, -w / 6, w / 6), (SIDE, w / 6, w / 2)):     # 機身：左亮、中、右暗
        cv.rect(cx + a, nose + 70, cx + b, body_b, f, g)
    cv.poly([(cx, nose), (cx + w / 2, nose + 72), (cx - w / 2, nose + 72)], FRONT, g)            # 鼻錐
    cv.poly([(cx, nose), (cx + w / 2, nose + 72), (cx + w / 6, nose + 72)], SIDE, g)
    cv.ellipse(cx, nose + 122, 28, 28, DARK, g)                                                    # 窗
    cv.ellipse(cx, nose + 122, 13, 13, 0, 0)
    cv.rect(cx - 28, body_b, cx + 28, body_b + 14, DARK, g)                                       # 噴嘴
    cv.poly([(cx - 32, body_b + 14), (cx + 32, body_b + 14), (cx + 16, GY - 28), (cx, GY - 16), (cx - 16, GY - 28)], FLAME, g)


OBJECTS = [laptop, box, clipboard, clapper, hourglass, rocket]


def sample(cv):
    """大圖 → 每一格一個面：深色細節（DARK）佔三成就算；其他面要佔四成五以上。"""
    F = np.asarray(cv.F)[:ROWS * CH, :COLS * CW].reshape(ROWS, CH, COLS, CW).transpose(0, 2, 1, 3).reshape(ROWS, COLS, -1)
    G = np.asarray(cv.G)[:ROWS * CH, :COLS * CW].reshape(ROWS, CH, COLS, CW).transpose(0, 2, 1, 3).reshape(ROWS, COLS, -1)
    n = F.shape[-1]
    face = np.zeros((ROWS, COLS), np.uint8)
    grp = np.zeros((ROWS, COLS), np.uint8)
    for r in range(ROWS):
        for q in range(COLS):
            px = F[r, q]
            nz = px[px > 0]
            if not len(nz):
                continue
            cnt = np.bincount(nz, minlength=16)
            if cnt[DARK] >= 0.3 * n:
                f = DARK
            elif cnt[SAND] >= 0.2 * n:
                f = SAND
            elif len(nz) >= 0.45 * n:
                f = int(np.argmax(cnt))
            else:
                continue
            face[r, q] = f
            gz = G[r, q][px == f]
            grp[r, q] = int(np.bincount(gz).argmax()) if len(gz) else 0
    return face, grp


def outline(face):
    """淺的面碰到紙（上下左右任一格是紙）就描一圈。"""
    emp = np.isin(face, list(EMPTYISH))
    pad = np.pad(emp, 1, constant_values=True)
    nb = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    return np.isin(face, list(OUTLINED)) & nb


def char_of(f, r, q, edge):
    """面 → (字, 顏色層, 旗標)。旗標：f 正面、t 頂面、s 側面、x 細節、o 外框、p 管線中心、q 管線邊、w 沙、m 火、0 影子。"""
    if edge:
        return ("#", 3, "o")
    if f == TOP:
        return (":" if (r + q) % 2 == 0 else ".", 1, "t")
    if f == FRONT:
        return ("-", 1, "f") if r % 3 == 2 else ("=", 2, "f")
    if f == SIDE:
        return ("H", 3, "s")
    if f == DARK:
        return ("#", 3, "x")
    if f == MID:
        return ("+", 2, "x")
    if f == KEYS:
        return ("#", 2, "t") if (r % 2 == 0 and q % 2 == 0) else (":", 1, "t")
    if f == CURTAIN:
        return ("|", 2, "s") if q % 3 == 0 else ("H", 3, "s")
    if f == BEAM:
        return (".", 1, "t") if (r + q) % 2 == 0 else None
    if f == SAND:
        return (":", 3, "w")
    if f == FLAME:
        return ("*", 3, "m")
    if f == SHADOW:
        return (":", 0, "0") if (r + q) % 2 == 0 else (".", 0, "0")
    if f == PIPE_C:
        return ("=", 3, "p")
    if f == PIPE_E:
        return ("-", 2, "q")
    return None


class Cells:
    """一頁的字元格：每格一個字、顏色層、組別（第幾站；0＝影子，7＝時鐘本體，9＝指針）、旗標。"""

    def __init__(self):
        self.c = {}

    def put(self, r, q, ch, k, g, f="0"):
        assert 0 <= r < ROWS and 0 <= q < COLS, (r, q)
        self.c[(r, q)] = (ch, k, g, f)


def pipes():
    """兩樣東西之間的管線（px）：(起點, 終點)；屬於它要去的那一站。"""
    return [(X0[i] + OW2 + 4, X0[i + 1] - 6) for i in range(5)]


def page1():
    cv = Canvas()
    F, G = cv.F, cv.G
    for i in range(6):                                   # 每一樣先在原尺寸畫好，再放大貼到頁面上
        t = Canvas()
        OBJECTS[i](t, i + 1, 100)
        box = (70, 0, 100 + OW + 40, GY + 30)
        nw, nh = round((box[2] - box[0]) * SX), round((box[3] - box[1]) * SY)
        f = t.F.crop(box).resize((nw, nh), Image.NEAREST)
        gg = t.G.crop(box).resize((nw, nh), Image.NEAREST)
        at = (round(X0[i] - 30 * SX), round(GY2 - GY * SY))
        mask = f.point(lambda v: 255 if v else 0)
        F.paste(f, at, mask)
        G.paste(gg, at, mask)
    face, grp = sample(cv)
    edge = outline(face)
    P = Cells()
    for r in range(ROWS):
        for q in range(COLS):
            if face[r, q]:
                c = char_of(int(face[r, q]), r, q, bool(edge[r, q]))
                if c:
                    P.put(r, q, c[0], c[1], int(grp[r, q]), c[2])
    for i, (a, b) in enumerate(pipes()):                                 # 管線：三列，中間那列的「>」會流
        q0, q1 = int(math.ceil(a / CW)), int(b // CW)
        for q in range(q0, q1):
            if (PR, q) in P.c:
                continue
            P.put(PR - 1, q, "-", 2, i + 2, "q")
            P.put(PR, q, "=", 3, i + 2, "p")
            P.put(PR + 1, q, "-", 2, i + 2, "q")
        P.put(PR, q1 - 1, ">", 3, i + 2, "x")
    return P


# ───────── 第二頁的幾何（px）：一個正面的圓時鐘 ─────────
CX, CY = 960, 600
R_OUT, R_IN = 304, 284                 # 錶框外緣、內緣
R_WEDGE, R_HUB = 184, 22               # 扇形外緣、中心軸
TICK = (262, 268)                      # 一分鐘的刻度（一個點）
TICK5 = (246, 268)                     # 五分鐘的刻度（一條粗線）
R_NUM = 214                            # 12/3/6/9 的中心
HAND_MIN, HAND_HR = 252, 150
LIGHT = (-0.7071, -0.7071)             # 光從左上方來（往光源的方向）
START_HOUR = 10                        # 十點整推送


def ang_of(m):
    return m / 60 * 2 * math.pi


def dir_char(th):
    """沿著半徑方向的筆畫：直、橫、斜。"""
    s, c = math.sin(th), math.cos(th)
    if abs(c) > 0.92:
        return "|"
    if abs(s) > 0.92:
        return "-"
    return "/" if s * c > 0 else "\\"


def station_of(m):
    for i in range(6):
        if SPLIT[i] <= m < SPLIT[i + 1]:
            return i
    return -1


WEDGE_TEX = [("#", 3), ("+", 2), ("#", 3), ("+", 2), ("#", 4), ("+", 2)]   # 相鄰兩站一深一淺；審核是墨藍


def hand_cells(minute):
    """分針、時針、中心軸在第 minute 分（10 點起算）的格子：{(r,q): (字, 層)}。
    指針四周留一圈空格（字是空白），指針才不會跟底下的扇形糊在一起。"""
    out = {}
    for length, width, a in ((HAND_HR, 26, ang_of((START_HOUR % 12 + minute / 60) * 5)), (HAND_MIN, 12, ang_of(minute))):
        s, c = math.sin(a), math.cos(a)
        t = -20.0
        while t <= length:
            hw = width / 2 * (1 - 0.4 * max(0, t) / length)
            u = -hw
            while u <= hw:
                px, py = CX + s * t + c * u, CY - c * t + s * u
                out[(int(py // CH), int(px // CW))] = ("H", 3)
                u += 2.5
            t += 2.5
    for r in range(ROWS):
        for q in range(COLS):
            px, py = (q + .5) * CW, (r + .5) * CH
            if math.hypot(px - CX, py - CY) <= R_HUB:
                out[(r, q)] = ("@", 3)
    halo = {}
    for (r, q) in out:
        for dr in (-1, 0, 1):
            for dq in (-1, 0, 1):
                if (r + dr, q + dq) not in out:
                    halo[(r + dr, q + dq)] = (" ", 0)
    halo.update(out)
    return halo


def page2(minute=None):
    P = Cells()
    nums = [box_of(l) for l in labels2() if l[0][0] == "z"]
    for r in range(ROWS):
        for q in range(COLS):
            px, py = (q + .5) * CW, (r + .5) * CH
            dx, dy = px - CX, py - CY
            d = math.hypot(dx, dy)
            if d > R_OUT:
                if math.hypot(px - CX - 10, py - CY - 12) <= R_OUT:        # 厚度：右下露出的側面
                    P.put(r, q, "H", 3, 7, "s")
                elif math.hypot(px - CX - 26, py - CY - 32) <= R_OUT:      # 落在紙上的影子
                    P.put(r, q, ":" if (r + q) % 2 == 0 else ".", 0, 0, "0")
            elif d >= R_IN:                                                # 錶框：朝光的那一側淡一階
                lit = dx / d * LIGHT[0] + dy / d * LIGHT[1]
                P.put(r, q, "=" if lit > 0.55 else "#", 2 if lit > 0.55 else 3, 7, "x")
            elif d > R_WEDGE + 6 and (r + q) % 4 == 0:                     # 錶面：淡淡的點，跟紙分開（數字周圍留白）
                if not any(b[0] - 10 < px < b[2] + 10 and b[1] - 8 < py < b[3] + 8 for b in nums):
                    P.put(r, q, ".", 0, 7, "t")
    for r in range(ROWS):                                                # 扇形：一站一塊，從 12 點開始
        for q in range(COLS):
            px, py = (q + .5) * CW, (r + .5) * CH
            dx, dy = px - CX, py - CY
            d = math.hypot(dx, dy)
            if d > R_WEDGE or d < R_HUB + 4:
                continue
            m = (math.atan2(dx, -dy) / (2 * math.pi) * 60) % 60
            arc = min(abs(m - b) for b in SPLIT + [60]) / 60 * 2 * math.pi * d
            if arc < 3:
                continue                                                 # 兩站之間留一道縫
            i = station_of(m)
            if i < 0:
                if (r + q) % 2 == 0:
                    P.put(r, q, ".", 1, 7, "t")                          # 這次沒用到的 9 分
            else:
                ch, k = WEDGE_TEX[i]
                P.put(r, q, ch, k, i + 1, "t")
    for m in range(60):                                                  # 刻度：一分鐘一個點，五分鐘一條粗線
        a = ang_of(m)
        r0, r1 = TICK5 if m % 5 == 0 else TICK
        t = r0
        while t <= r1:
            for u in ((-4, 0, 4) if m % 5 == 0 else (0,)):
                px = CX + math.sin(a) * t + math.cos(a) * u
                py = CY - math.cos(a) * t + math.sin(a) * u
                P.put(int(py // CH), int(px // CW), "#" if m % 5 == 0 else ":", 3 if m % 5 == 0 else 2, 7, "x")
            t += 3
    if minute is not None:                                               # 只有預覽用；頁面上的指針由程式照分鐘畫
        with_hands(P, minute)
    return P


def with_hands(P, minute):
    for (rq, (ch, k)) in hand_cells(minute).items():
        if ch == " ":
            P.c.pop(rq, None)
        else:
            P.put(rq[0], rq[1], ch, k, 9, "x")


def accent_k(k):
    """第一頁沙漏染色後的顏色層。"""
    return {0: 0, 1: 5, 2: 4, 3: 4, 4: 4, 5: 5}[k]


def pack(P):
    ch, kk, gg, ff = [" "] * (COLS * ROWS), ["0"] * (COLS * ROWS), ["0"] * (COLS * ROWS), ["0"] * (COLS * ROWS)
    for (r, q), (c, k, g, f) in P.c.items():
        i = r * COLS + q
        ch[i], kk[i], gg[i], ff[i] = c, str(k), str(g), f
    return "".join(ch), "".join(kk), "".join(gg), "".join(ff)


# ───────── 標註（正常的字）：位置都在這裡算，檢查與預覽共用 ─────────
def labels1():
    out = []   # (key, x, y, size, weight, color, text)
    out.append(("t1", M, M, 52, 700, INK_TEXT, TITLE1))
    out.append(("s1", M, M + 80, 24, 400, INK_SUB, SUB1))
    for i, (nm, what, who, mins) in enumerate(STATIONS):
        x = X0[i]
        out.append((f"d{i}", x, LAB_Y, 56, 700, INK_TEXT, f"{i + 1}"))
        nx = x + akfont.width(f"{i + 1}", 700, 56) + 12
        out.append((f"n{i}", nx, LAB_Y + 22, 28, 700, INK_TEXT, nm))
        out.append((f"w{i}", x, LAB_Y + 84, 20, 400, INK_TEXT, what))
        out.append((f"h{i}", x, LAB_Y + 116, 20, 400, INK_SUB, who))
    return out


# 第二頁每一塊的標註：(扇形上那一點的分鐘, 點的半徑, 標註在左或右, 標註中心的 y)；標註放在那一塊旁邊，線先沿半徑出錶框再橫著接到字
R_LEAD = R_OUT + 34
SPOTS = [(0.5, 150, "R", CY - 370), (4, 150, "R", CY - 300), (11.5, 150, "R", CY - 121),
         (17.5, 160, "R", CY + 87), (33, 130, "L", CY + 321), (49, 165, "L", CY - 138), (55.5, 150, "L", CY - 310)]
COL_R, COL_L = CX + R_OUT + 96, CX - R_OUT - 96


def labels2():
    out = [("t2", M, M, 52, 700, INK_TEXT, TITLE2), ("s2", M, M + 80, 24, 400, INK_SUB, SUB2)]
    for num, m in (("12", 0), ("3", 15), ("6", 30), ("9", 45)):              # 錶面的數字
        a = ang_of(m)
        w = akfont.width(num, 700, 34)
        cx, cy = CX + R_NUM * math.sin(a), CY - R_NUM * math.cos(a)
        out.append((f"z{num}", cx - w / 2, cy - 34 * 0.62, 34, 700, INK_TEXT, num))
    texts = [(f"{i + 1} {st[0]}", f"{st[3]} 分") for i, st in enumerate(STATIONS)] + [("沒用到", "9 分")]
    for j, ((m, rad, side, y), (a, b)) in enumerate(zip(SPOTS, texts)):
        wa, wb = akfont.width(a, 700, 28), akfont.width(b, 400 if j == 6 else 700, 28)
        x = COL_R if side == "R" else COL_L - wa - 10 - wb
        col = INK_SUB if j == 6 else INK_TEXT
        out.append((f"bn{j}", x, y - 18, 28, 700, col, a))
        out.append((f"bv{j}", x + wa + 10, y - 18, 28, 400 if j == 6 else 700, col, b))
    return out


def leaders():
    """每一塊扇形拉到標註的線：扇形上一個點 → 沿半徑出到錶框外 → 轉成橫的接到標註。推送那一條先往右繞過 12。"""
    out = []
    for j, (m, rad, side, y) in enumerate(SPOTS):
        a = ang_of(m)
        sg = 1 if side == "R" else -1
        p0 = (CX + rad * math.sin(a), CY - rad * math.cos(a))
        end = (COL_R - 12 if side == "R" else COL_L + 12, y)
        if j == 0:
            pts = [p0, (CX + 46, CY - 200), (CX + 86, y), end]
        else:
            p1 = (CX + R_LEAD * math.sin(a), CY - R_LEAD * math.cos(a))
            pts = [p0, p1, (p1[0] + 16 * sg, y), end]
        out.append((j, pts))
    return out


def foot():
    y = H - M - 24
    return [("key", M + 26, y, 18, 400, INK_SUB, KEY),
            ("fict", W - M - akfont.width(FICT, 400, 18), y, 18, 400, INK_SUB, FICT)]


def box_of(lab):
    _, x, y, size, weight, _, text = lab
    return (x, y, x + akfont.width(text, weight, size), y + size * 1.25)


# ───────── 檢查 ─────────
def ink_box(P):
    rs = [r for r, q in P.c]
    qs = [q for r, q in P.c]
    return (min(qs) * CW, min(rs) * CH, (max(qs) + 1) * CW, (max(rs) + 1) * CH)


def seg_hits_box(p, q, b, pad=3):
    for t in np.linspace(0, 1, 80):
        x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        if b[0] - pad < x < b[2] + pad and b[1] - pad < y < b[3] + pad:
            return True
    return False


def seg_cross(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def checks(P1, P2):
    L = layers()
    out = []
    for name, P, labs in (("p1", P1, labels1() + foot()), ("p2", P2, labels2() + foot())):
        bs = [box_of(l) for l in labs] + [ink_box(P)]
        x0, y0 = min(b[0] for b in bs), min(b[1] for b in bs)
        x1, y1 = max(b[2] for b in bs), max(b[3] for b in bs)
        out.append(f"{name} 四邊留白（左上右下）{(round(x0), round(y0), round(W - x1), round(H - y1 - 1))}")
        tb = [(l[0], box_of(l)) for l in labs]
        for a in range(len(tb)):
            for b in range(a + 1, len(tb)):
                A, B = tb[a][1], tb[b][1]
                assert not (A[0] < B[2] and B[0] < A[2] and A[1] < B[3] and B[1] < A[3]), f"{name} 字重疊：{tb[a][0]} {tb[b][0]}"
        for key, b in tb:
            for (r, q) in P.c:
                cx, cy = q * CW, r * CH
                assert not (b[0] < cx + CW and cx < b[2] and b[1] < cy + CH and cy < b[3]), f"{name} 字壓到字元畫：{key} 在 {r},{q} {P.c[(r, q)]}"
            assert b[0] >= M - 0.5 and b[2] <= W - M + 0.5, f"{name} {key} 超出左右留白"
    for j, pts in leaders():                                             # 引線不穿過任何標註的字，也不互相交叉
        for key, b in [(l[0], box_of(l)) for l in labels2()]:
            if key in (f"bn{j}", f"bv{j}"):
                continue
            assert not any(seg_hits_box(pts[i], pts[i + 1], b) for i in range(len(pts) - 1)), f"引線 {j} 穿過 {key}"
    L2 = leaders()
    for j, A in L2:
        for k, B in L2:
            if k <= j:
                continue
            for i in range(len(A) - 1):
                for h in range(len(B) - 1):
                    assert not seg_cross(A[i], A[i + 1], B[h], B[h + 1]), f"引線 {j} 跟 {k} 交叉"
    for i in range(6):                                                   # 每一塊扇形都有字（最小的推送也看得到）
        n = sum(1 for v in P2.c.values() if v[2] == i + 1)
        assert n >= 6, f"第 {i + 1} 塊扇形只有 {n} 格"
    out.append("扇形格數：" + "、".join(f"{STATIONS[i][0]} {sum(1 for v in P2.c.values() if v[2] == i + 1)}" for i in range(6)))
    out.append(f"標註字 對紙 {contrast(INK_TEXT, PAPER):.2f}:1，次要字 {contrast(INK_SUB, PAPER):.2f}:1")
    out.append(f"深墨 對紙 {contrast(L[3], PAPER):.2f}:1，中墨 {contrast(L[2], PAPER):.2f}:1，強調色（深）{contrast(L[4], PAPER):.2f}:1")
    assert contrast(INK_SUB, PAPER) >= 4.5
    return out


# ───────── 頁面 ─────────
CSS = """
.ak{position:absolute;inset:0;overflow:hidden;background:@PAPER;color:@INK;font-family:"AkSans","PingFang TC","Microsoft JhengHei",sans-serif}
.ak .ak-cv{position:absolute;left:0;top:0;width:1920px;height:1080px}
.ak .ak-l{position:absolute;white-space:nowrap;line-height:1.25;transition:opacity .45s ease}
.ak .ak-ln{position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none}
.ak .ak-ln g{transition:opacity .45s ease}
.ak .ak-sw{position:absolute;width:16px;height:16px;background:@ACC}
.ak .ak-p2 .ak-l,.ak .ak-ln g{opacity:0}
.ak.ak-go2 .ak-p2 .ak-l:not([data-w]){opacity:1}
.ak.ak-go2 .ak-p2 .ak-l[data-k^="z"]{transition-delay:2.2s}
.ak.ak-go2 .ak-p2 .ak-l.on,.ak.ak-go2 .ak-ln g.on{opacity:1}
.ak.ak-on2 .ak-p2 .ak-l,.ak.ak-on2 .ak-ln g{opacity:1}
.ak.ak-on2 .ak-p1 .ak-l,.ak.ak-go2 .ak-p1 .ak-l{opacity:0}
.ak.ak-wait .ak-p1 .ak-l:not(.on){opacity:0}
.ak.ak-wait .ak-ft{opacity:0}
.ak .ak-ft{transition:opacity .45s ease}
"""

JS = r"""
(function () {
  "use strict";
  var root = document.currentScript.parentNode, cv = root.querySelector('.ak-cv'), ctx = cv && cv.getContext ? cv.getContext('2d') : null;
  if (!ctx) return;
  var D = __DATA__;
  var COLS = D.cols, ROWS = D.rows, CW = D.cw, CH = D.ch, W = 1920, HH = 1080, N = COLS * ROWS, COLORS = D.colors;
  function arr(s) { var a = new Uint16Array(N), i; for (i = 0; i < N; i++) a[i] = s.charCodeAt(i); return a; }
  var P1 = { c: arr(D.p1[0]), k: arr(D.p1[1]), g: arr(D.p1[2]), f: D.p1[3] }, P2 = { c: arr(D.p2[0]), k: arr(D.p2[1]), g: arr(D.p2[2]), f: D.p2[3] };
  var HSH = new Float32Array(N); (function () { for (var i = 0; i < N; i++) { var x = Math.sin(i * 12.9898) * 43758.5453; HSH[i] = x - Math.floor(x); } })();

  /* ---------- 字的小圖：每種顏色一排 ---------- */
  var K = 1, PAD = 2, TW = 0, TH = 0, atlas = null;
  function buildAtlas() {
    var b = root.getBoundingClientRect(), k = (window.devicePixelRatio || 1) * b.width / W > 1.2 ? 2 : 1;
    if (atlas && k === K) return false;
    K = k; cv.width = W * K; cv.height = HH * K; TW = (CW + 2 * PAD) * K; TH = (CH + 2 * PAD) * K;
    atlas = document.createElement('canvas'); atlas.width = TW * 96; atlas.height = TH * COLORS.length;
    var a = atlas.getContext('2d'); a.font = '800 ' + (13.3333 * K) + 'px AkArt, monospace'; a.textBaseline = 'alphabetic';
    for (var kk = 0; kk < COLORS.length; kk++) {
      a.fillStyle = COLORS[kk];
      for (var g = 1; g < 95; g++) a.fillText(String.fromCharCode(g + 32), (g * (CW + 2 * PAD) + PAD) * K, (kk * (CH + 2 * PAD) + PAD + 11.3) * K);
    }
    return true;
  }
  function spr(code, k, x, y) {
    if (code <= 32 || k > 5) return;
    ctx.drawImage(atlas, (code - 32) * TW, k * TH, TW, TH, (x - PAD) * K, (y - PAD) * K, TW, TH);
  }
  function clear() { ctx.clearRect(0, 0, cv.width, cv.height); }

  /* ---------- 第一頁：管線在流、沙在掉、火在閃、一包改動在走、處理中的那一站在閃、沙漏在染色 ---------- */
  var S = { clock: 0, pkt: -1, busy: 0, acc: 1 };
  var C1 = new Uint16Array(N), K1 = new Uint8Array(N), FL = [42, 94, 39, 42];
  function cells1() {
    var i, r, q, ch, k, f, g, ph = Math.floor(S.clock * 9), fl = Math.floor(S.clock * 14), sd = Math.floor(S.clock * 6), fm = Math.floor(S.clock * 8);
    for (i = 0, r = 0; r < ROWS; r++) for (q = 0; q < COLS; q++, i++) {
      ch = P1.c[i]; k = P1.k[i] - 48; f = P1.f.charCodeAt(i); g = P1.g[i] - 48;
      if (ch === 32) { C1[i] = 32; continue; }
      if (f === 112) ch = ((q - ph) % 6 + 6) % 6 === 0 ? 62 : 61;                                   // 管線中心：「>」往右流
      if (f === 119) { if (((r - sd) % 3 + 3) % 3) { C1[i] = 32; continue; } ch = 58; }                // 沙：一粒一粒往下掉
      if (f === 109) { ch = FL[(fm + ((HSH[i] * 4) | 0)) % 4]; k = HSH[(i + fm) % N] < 0.35 ? 2 : 3; }   // 火：閃
      if (S.pkt >= 0 && (f === 112 || f === 113)) {                                                 // 那包改動
        var dx = q * CW - S.pkt, rr = Math.abs(r - D.pr);
        if (dx > -10 && dx < 18 && rr <= 1) { ch = rr ? 35 : 64; k = 3; }
        else if (dx <= -10 && dx > -40 && rr === 0) { ch = 42; k = 3; }
      }
      if (g === S.busy && f === 102 && ((r + fl) % 3 === 0)) { ch = 61; k = 3; }                    // 處理中：正面一層層閃過去
      if (g === D.slow && f !== 48 && f !== 112 && f !== 113 && HSH[i] < S.acc) k = D.acck[k];     // 沙漏：一格一格染成墨藍
      C1[i] = ch; K1[i] = k;
    }
  }
  function draw1() { cells1(); clear(); for (var i = 0, r = 0; r < ROWS; r++) for (var q = 0; q < COLS; q++, i++) if (C1[i] !== 32) spr(C1[i], K1[i], q * CW, r * CH); }

  /* ---------- 第二頁：時鐘＋指針（指針照分鐘畫） ---------- */
  function drawHands(m) {
    var h = D.hands[Math.max(0, Math.min(D.hands.length - 1, Math.round(m)))];
    for (var j = 0; j < h.length; j += 3) { var x = (h[j] % COLS) * CW, y = ((h[j] / COLS) | 0) * CH; if (h[j + 1] === 32) ctx.clearRect(x * K, y * K, CW * K, CH * K); else spr(h[j + 1], h[j + 2], x, y); }
  }
  function draw2() { clear(); for (var i = 0, r = 0; r < ROWS; r++) for (var q = 0; q < COLS; q++, i++) if (P2.c[i] !== 32 && P2.g[i] !== 57) spr(P2.c[i], P2.k[i] - 48, q * CW, r * CH); drawHands(D.split[6]); }

  /* ---------- 變形：每一顆字從原位置流到新位置；分組配對（第 i 站去第 i 塊），每組有自己的出發時間 ---------- */
  function listOf(c, k, gfn, skip) {
    var L = {}, i, r, q;
    for (i = 0, r = 0; r < ROWS; r++) for (q = 0; q < COLS; q++, i++) if (c[i] !== 32) {
      var g = gfn(i); if (skip && skip(g)) continue; (L[g] = L[g] || { x: [], y: [], c: [], k: [] });
      L[g].x.push(q * CW); L[g].y.push(r * CH); L[g].c.push(c[i]); L[g].k.push(k[i]);
    }
    return L;
  }
  function list1() { cells1(); return listOf(C1, K1, function (i) { return P1.g[i] - 48; }); }
  function list2(withHands) { var k = new Uint8Array(N); for (var i = 0; i < N; i++) k[i] = P2.k[i] - 48; return listOf(P2.c, k, function (i) { return P2.g[i] - 48; }, withHands ? null : function (g) { return g === 9; }); }
  function dustNear(T, n) {
    var o = { x: [], y: [], c: [], k: [] }, i, h;
    for (i = 0; i < n; i++) { h = Math.random(); o.x.push(T ? T.x[(Math.random() * T.x.length) | 0] + (Math.random() - 0.5) * 600 : Math.random() * (W + 80) - 40); o.y.push(T ? T.y[(Math.random() * T.y.length) | 0] + (Math.random() - 0.5) * 300 : Math.random() * (HH + 60) - 30); o.c.push(h < 0.7 ? 46 : 58); o.k.push(h < 0.6 ? 0 : 1); }
    return o;
  }
  var GB = 12;
  function bbox(L) { var a = [1e9, 1e9, -1e9, -1e9], i; for (i = 0; i < L.x.length; i++) { a[0] = Math.min(a[0], L.x[i]); a[1] = Math.min(a[1], L.y[i]); a[2] = Math.max(a[2], L.x[i]); a[3] = Math.max(a[3], L.y[i]); } return a; }
  function slot(L, b, i) { return Math.min(GB - 1, Math.floor((L.y[i] - b[1]) / (b[3] - b[1] + 1e-6) * GB)) * GB + Math.min(GB - 1, Math.floor((L.x[i] - b[0]) / (b[2] - b[0] + 1e-6) * GB)); }
  function buckets(L, b) { var B = [], i; for (i = 0; i < GB * GB; i++) B.push([]); for (i = 0; i < L.x.length; i++) B[slot(L, b, i)].push(i); return B; }
  function nearest(B, g) {
    if (B[g].length) return g;
    var gu = g % GB, gv = (g / GB) | 0, rad, du, dv, u, v;
    for (rad = 1; rad < GB; rad++) for (dv = -rad; dv <= rad; dv++) for (du = -rad; du <= rad; du++) {
      if (Math.max(Math.abs(du), Math.abs(dv)) !== rad) continue;
      u = gu + du; v = gv + dv; if (u < 0 || v < 0 || u >= GB || v >= GB) continue;
      if (B[v * GB + u].length) return v * GB + u;
    }
    return -1;
  }
  var morph = null, pending = null;
  function pairs(A, B, g, out) {
    var ba = bbox(A), bb = bbox(B), BA = buckets(A, ba), BB = buckets(B, bb), ptr = new Int32Array(GB * GB), used = new Uint8Array(A.x.length), i, gg, a;
    for (i = 0; i < B.x.length; i++) { gg = nearest(BA, slot(B, bb, i)); a = BA[gg][ptr[gg]++ % BA[gg].length]; used[a] = 1; out.push([A, a, B, i, g]); }
    for (i = 0; i < A.x.length; i++) if (!used[i]) { gg = nearest(BB, slot(A, ba, i)); out.push([A, i, B, BB[gg][(Math.random() * BB[gg].length) | 0], g]); }
  }
  /* sched(g) → [出發秒, 出發時間的散開秒, 每顆飛行秒] */
  /* via(g)：這一組先縮小飛到排隊的位置 {x, y, s（縮放）, t0, fl}，輪到它時再從那裡出發；沒有就直接飛 */
  function startMorph(LA, LB, sched, done, onTick, via) {
    var P = [], g;
    for (g in LB) pairs(LA[g] && LA[g].x.length ? LA[g] : dustNear(LB[g], Math.max(60, LB[g].x.length >> 1)), LB[g], +g, P);
    for (g in LA) if (!LB[g]) { var A = LA[g], i, gone = { x: [], y: [], c: [], k: [] }; for (i = 0; i < A.x.length; i++) { gone.x.push(A.x[i] + (Math.random() - 0.5) * 300); gone.y.push(A.y[i] + (Math.random() - 0.5) * 200); gone.c.push(46); gone.k.push(9); } pairs(A, gone, +g, P); }
    var n = P.length, m = { n: n, sx: new Float32Array(n), sy: new Float32Array(n), tx: new Float32Array(n), ty: new Float32Array(n), sc: new Uint16Array(n), sk: new Uint8Array(n), tc: new Uint16Array(n), tk: new Uint8Array(n), st: new Float32Array(n), fl: new Float32Array(n), sw: new Float32Array(n), t0: performance.now(), end: 0, done: done, tick: onTick,
      ox: new Float32Array(n), oy: new Float32Array(n), hv: new Uint8Array(n), vt: new Float32Array(n), vf: new Float32Array(n) };
    var VB = {};
    for (var j = 0; j < n; j++) {
      var p = P[j], a = p[0], s = p[1], b = p[2], t = p[3], sc = sched(p[4]);
      m.sx[j] = a.x[s]; m.sy[j] = a.y[s];
      var v = via && a === LA[p[4]] ? via(p[4]) : null;
      if (v) {
        var bb = VB[p[4]] || (VB[p[4]] = bbox(a));
        m.hv[j] = 1; m.ox[j] = a.x[s]; m.oy[j] = a.y[s]; m.vt[j] = v.t0 + 0.2 * Math.random(); m.vf[j] = v.fl;
        m.sx[j] = v.x + (a.x[s] - bb[0]) * v.s; m.sy[j] = v.y + (a.y[s] - bb[1]) * v.s;
      } m.sc[j] = a.c[s]; m.sk[j] = a.k[s]; m.tx[j] = b.x[t]; m.ty[j] = b.y[t]; m.tc[j] = b.c[t]; m.tk[j] = b.k[t];
      m.st[j] = sc[0] + sc[1] * (0.6 * (1 - b.y[t] / HH) + 0.4 * Math.random()); m.fl[j] = sc[2];
      m.end = Math.max(m.end, m.st[j] + m.fl[j]);
      m.sw[j] = 0.3 * Math.sin(a.x[s] * 0.011 + a.y[s] * 0.017) * Math.cos(a.x[s] * 0.007 - a.y[s] * 0.013);
    }
    morph = m;
  }
  var MID = [46, 58, 43];
  function drawMorph(now) {
    var m = morph, u = (now - m.t0) / 1000, i, e, dx, dy, s, x, y;
    clear();
    for (i = 0; i < m.n; i++) {
      if (m.hv[i] && u < m.st[i]) {                       /* 先縮小、去左邊排隊 */
        e = (u - m.vt[i]) / m.vf[i]; e = e < 0 ? 0 : e > 1 ? 1 : e; e = e * e * (3 - 2 * e);
        spr(m.sc[i], m.sk[i], m.ox[i] + (m.sx[i] - m.ox[i]) * e, m.oy[i] + (m.sy[i] - m.oy[i]) * e);
        continue;
      }
      e = (u - m.st[i]) / m.fl[i]; e = e < 0 ? 0 : e > 1 ? 1 : e; e = e * e * (3 - 2 * e);
      dx = m.tx[i] - m.sx[i]; dy = m.ty[i] - m.sy[i]; s = Math.sin(Math.PI * e) * m.sw[i];
      x = m.sx[i] + dx * e - dy * s; y = m.sy[i] + dy * e + dx * s;
      if (e < 0.1) spr(m.sc[i], m.sk[i], x, y);
      else if (e > 0.9) spr(m.tc[i], m.tk[i], x, y);
      else spr(MID[(i + ((e * 7) | 0)) % 3], e < 0.5 ? m.sk[i] : Math.min(m.tk[i], 3), x, y);
    }
    if (m.tick) m.tick(u);
    if (u >= m.end) { morph = null; if (m.done) m.done(); if (pending) { var f = pending; pending = null; f(); } }
  }

  /* ---------- 標註 ---------- */
  var labs = root.querySelectorAll('.ak-p1 .ak-l[data-s]'), wlabs = root.querySelectorAll('[data-w]');
  function showStation(s) { labs.forEach(function (e) { if (+e.dataset.s === s) e.classList.add('on'); }); }
  function waitNotes() { root.classList.add('ak-wait'); labs.forEach(function (e) { e.classList.remove('on'); }); }
  function doneNotes() { root.classList.remove('ak-wait'); }
  function wedgeOn(w, on) { wlabs.forEach(function (e) { if (+e.dataset.w === w) { if (on) e.classList.add('on'); else e.classList.remove('on'); } }); }

  /* ---------- 時間表 ---------- */
  var timers = [];
  function wait(sec, fn) { timers.push({ at: performance.now() + sec * 1000, fn: fn }); }
  var page = 0, visible = false, raf = 0, last = 0, tween = null;
  function travel(x0, x1, sec, done) { tween = { x0: x0, x1: x1, t0: performance.now(), d: sec * 1000, done: done }; }
  var DWELL = [0.6, 0.8, 0.9, 0.6, 2.2, 0.8];
  function station(i) {
    S.busy = i + 1; S.pkt = -1; showStation(i);
    if (i === D.slow - 1) { var t0 = performance.now(); timers.push({ at: 0, every: true, fn: function (now) { S.acc = Math.min(1, (now - t0 - 300) / 1500); return S.acc >= 1; } }); }
    wait(DWELL[i], function () {
      S.busy = 0;
      if (i === 5) { wait(0.4, doneNotes); return; }
      travel(D.pipe[i][0], D.pipe[i][1], 0.6, function () { station(i + 1); });
    });
  }
  function together() { return [0, 1.5, 1.6]; }
  function play() {
    if (morph) { pending = play; return; }
    if (page === 1) { goPage(0); return; }
    timers = []; tween = null; S.pkt = -1; S.busy = 0; S.acc = 0; waitNotes();
    var LB = list1(), LA = {}; for (var g in LB) LA[g] = g === '1' ? dustNear(null, 2600) : dustNear(null, Math.max(200, LB[g].x.length >> 1));
    startMorph(LA, LB, together, function () { wait(0.5, function () { station(0); }); });
    kick();
  }
  /* 換到第二頁：時鐘本體先聚好、指針指 10:00；第 1 站到第 6 站照順序一塊一塊流進自己的扇形，分針跟著走到那一站的結束 */
  var WS = D.ws[0], WG = D.ws[1], WF = D.ws[2], WSP = D.ws[3];
  function toClock(g) { return g >= 1 && g <= 6 ? [WS + (g - 1) * WG, WSP, WF] : [0.9, 0.5, 1.4]; }   /* 錶框等六站收走才出現 */
  /* 換頁一開始，六站縮小收到左邊排隊（兩欄三列），時鐘在中間出現，輪到誰誰才飛進扇形：彼此不會擋住 */
  function queue(g) { if (g < 1 || g > 6) return null; var q = D.queue[g - 1]; return { x: q[0], y: q[1], s: D.queue_s, t0: 0, fl: D.queue_f }; }
  function minuteAt(u) {
    var m = 0, g, p;
    for (g = 1; g <= 6; g++) { p = (u - (WS + (g - 1) * WG + WSP * 0.5)) / WF; if (p <= 0) break; m = D.split[g - 1] + (D.split[g] - D.split[g - 1]) * Math.min(1, p); }
    return m;
  }
  var btn = function () { return document.getElementById('ak-next'); };
  function goPage(n) {
    if (morph) { pending = function () { goPage(n); }; return; }
    if (n === page) return;
    timers = []; tween = null; S.pkt = -1; S.busy = 0; S.acc = 1; doneNotes();
    var A = page === 0 ? list1() : list2(true); page = n; if (btn()) btn().textContent = n ? '回到上一頁' : '換到下一頁';
    if (n === 1) {
      for (var w = 0; w < 7; w++) wedgeOn(w, false);
      root.classList.add('ak-go2');
      startMorph(A, list2(false), toClock, function () { root.classList.add('ak-on2'); root.classList.remove('ak-go2'); draw2(); },
        function (u) { if (u > 1.4) drawHands(minuteAt(u)); for (var g = 1; g <= 6; g++) if (u > WS + (g - 1) * WG + WSP + WF * 0.8) wedgeOn(g - 1, true); if (u > WS + 5 * WG + WSP + WF) wedgeOn(6, true); }, page === 1 ? queue : null);
    } else { root.classList.remove('ak-on2'); root.classList.remove('ak-go2'); startMorph(A, list1(), function () { return [0, 1.3, 1.5]; }, function () { }); }
    kick();
  }
  function frame(now) {
    raf = 0;
    var dt = Math.min(0.1, (now - last) / 1000), i; last = now;
    for (i = 0; i < timers.length; i++) {
      var t = timers[i];
      if (t.every) { if (t.fn(now)) timers.splice(i--, 1); }
      else if (t.at <= now) { timers.splice(i--, 1); t.fn(now); }
    }
    if (tween) { var e = Math.min(1, (now - tween.t0) / tween.d); S.pkt = tween.x0 + (tween.x1 - tween.x0) * e; if (e >= 1) { var f = tween.done; tween = null; f(); } }
    if (morph) drawMorph(now);
    else if (page === 0) { S.clock += dt; draw1(); }
    if (visible && (page === 0 || morph)) raf = requestAnimationFrame(frame);
  }
  function kick() { if (!raf && atlas) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  function start() {
    buildAtlas(); draw1();
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) kick(); }, { threshold: 0.1 }).observe(root);
    else { visible = true; kick(); }
    window.addEventListener('resize', function () { if (buildAtlas()) { if (page === 0) draw1(); else draw2(); } });
  }
  if (document.fonts && document.fonts.load) document.fonts.load('800 13px AkArt').then(start, start); else start();
  var sc = root.closest('.scale');
  if (sc && window.MutationObserver) new MutationObserver(function () { if (sc.classList.contains('play')) play(); }).observe(sc, { attributes: true, attributeFilter: ['class'] });
  document.addEventListener('click', function (e) { if (e.target && e.target.id === 'ak-next') goPage(page ? 0 : 1); });
})();
"""


def label_html(lab, extra=""):
    key, x, y, size, weight, color, text = lab
    return (f'<div class="ak-l" data-k="{key}"{extra} style="left:{x:.1f}px;top:{y:.1f}px;font-size:{size}px;font-weight:{weight};color:{color}">'
            f'{html.escape(text)}</div>')


def leader_svg():
    gs = []
    for j, pts in leaders():
        col = INK_SUB if j == 6 else INK_TEXT
        p0 = pts[0]
        gs.append(f'<g data-w="{j}"><polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" '
                  f'fill="none" stroke="{col}" stroke-width="1.5"/><circle cx="{p0[0]:.1f}" cy="{p0[1]:.1f}" r="5" fill="{PAPER}" stroke="{col}" stroke-width="2"/></g>')
    return '<svg class="ak-ln" viewBox="0 0 1920 1080" aria-hidden="true">' + "".join(gs) + "</svg>"


def hands_data():
    out = []
    for m in range(0, 61):
        flat = []
        for (r, q), (ch, k) in sorted(hand_cells(m).items(), key=lambda it: (it[1][0] != " ", it[0])):
            if 0 <= r < ROWS and 0 <= q < COLS:
                flat += [r * COLS + q, ord(ch), k]
        out.append(flat)
    return out


WS, WG, WF, WSP = 2.4, 1.5, 1.4, 0.35        # 換頁：第 g 塊在 WS+(g-1)*WG 出發，散開 WSP 秒，每顆飛 WF 秒
QS, QF = 0.3, 1.2                              # 換頁一開始：六站縮成 0.3 倍、花 1.2 秒收到兩側排隊（她說第二頁動效太快，第三版後放慢）


def queue_slots():
    """六站排隊的位置（左上角，px）：1、2、3 往左收成一欄，4、5、6 往右收成一欄，路線不會穿過彼此；
    兩欄都在時鐘和標註的外面。"""
    w, h = 310 * QS, 460 * QS
    return [(M if i < 3 else W - M - w, 330 + (i % 3) * (h + 26)) for i in range(6)]


def write_html(P1, P2):
    L = layers()
    used = {400: "", 700: ""}
    for lab in labels1() + labels2() + foot():
        used[lab[4]] += lab[6]
    faces, fbytes = akfont.face_css(used)
    jb = base64.b64encode((HERE / "vendor" / "jetbrains-mono-latin-800-normal.woff2").read_bytes()).decode()
    faces += '\n@font-face{font-family:"AkArt";font-weight:800;font-display:block;src:url(data:font/woff2;base64,%s) format("woff2")}' % jb
    data = dict(cols=COLS, rows=ROWS, cw=CW, ch=CH, colors=L, p1=pack(P1), p2=pack(P2), pr=PR, slow=SLOW + 1,
                acck=[accent_k(k) for k in range(6)], pipe=pipes(), split=SPLIT, hands=hands_data(), ws=[WS, WG, WF, WSP],
                queue=queue_slots(), queue_s=QS, queue_f=QF)
    p1 = "".join(label_html(l, f' data-s="{int(l[0][1:])}"' if l[0][0] in "dnwh" else "") for l in labels1())
    p2 = "".join(label_html(l, f' data-w="{int(l[0][2:])}"' if l[0][:2] in ("bn", "bv") else "") for l in labels2())
    ft = "".join(label_html(l) for l in foot())
    sw = f'<div class="ak-sw" style="left:{M}px;top:{H - M - 24 + 5}px"></div>'
    css = CSS.replace("@PAPER", PAPER).replace("@INK", INK_TEXT).replace("@ACC", ACCENT)
    aria = ("一次部署的六站：筆電、紙箱、打勾的夾板、場記板、沙漏、火箭，用管線串起來，審核那一站的沙漏是" + ACC_NAME
            + "；下一頁是一個時鐘，每一站一塊扇形")
    body = (f'<style>{faces}\n{css}</style>\n<div class="ak" id="ak">'
            f'<canvas class="ak-cv" width="1920" height="1080" aria-label="{aria}"></canvas>{leader_svg()}'
            f'<div class="ak-p1">{p1}</div><div class="ak-p2">{p2}</div><div class="ak-ft">{sw}{ft}</div>'
            f'<script>{JS.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))}</script></div>')
    (HERE / "ak.html").write_text(body)
    return len(body), fbytes


# ───────── 預覽（PIL） ─────────
MONO = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 13)


def render(cells, labs, lines=()):
    L = layers()
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    for (x, y, ch, k) in cells:
        if 0 <= k <= 5 and ch != " ":
            d.text((x, y + 0.5), ch, font=MONO, fill=L[k])
    for j, pts in lines:
        col = INK_SUB if j == 6 else INK_TEXT
        p0 = pts[0]
        d.line(pts, fill=col, width=2)
        d.ellipse([p0[0] - 5, p0[1] - 5, p0[0] + 5, p0[1] + 5], fill=PAPER, outline=col, width=2)
    for lab in labs:
        key, x, y, size, weight, color, text = lab
        cx = x
        for ch in text:
            if ch == " ":
                cx += size * 0.26
                continue
            f = akfont.pil_font(ch, weight, size)
            d.text((cx, y + size * 0.1), ch, font=f, fill=color)
            cx += f.getlength(ch)
    if any(l[0] == "key" for l in labs):
        d.rectangle([M, H - M - 24 + 5, M + 15, H - M - 24 + 20], fill=ACCENT)
    return im


def cells_of(P, acc=1.0, acc_group=None, skip=()):
    out = []
    for (r, q), (ch, k, g, f) in P.c.items():
        if g in skip:
            continue
        if acc_group and g == acc_group and f not in ("0", "p", "q"):
            h = (r * COLS + q) * 0.6180339887 % 1
            if h < acc:
                k = accent_k(k)
        out.append((q * CW, r * CH, ch, k, g))
    return out


def morph_frames(A, B, ts, sched, via=None):
    """預覽用的變形：分組、依相對位置配對、每組自己的出發時間（跟頁面同一個意思，細節較粗）。"""
    rnd = random.Random(7)
    ga, gb = {}, {}
    for c in A:
        ga.setdefault(c[4], []).append(c)
    for c in B:
        gb.setdefault(c[4], []).append(c)
    P = []
    for g, tb in gb.items():
        sa = ga.get(g) or [(rnd.uniform(0, W), rnd.uniform(0, H), ".", 0, g) for _ in range(len(tb) // 2)]
        sa = sorted(sa, key=lambda c: (c[1] // 40, c[0]))
        tb = sorted(tb, key=lambda c: (c[1] // 40, c[0]))
        n = max(len(sa), len(tb))
        for j in range(n):
            P.append((sa[j * len(sa) // n], tb[j * len(tb) // n], g))
    for g, sa in ga.items():
        if g not in gb:
            for c in sa:
                P.append((c, (c[0] + rnd.uniform(-150, 150), c[1] + rnd.uniform(-100, 100), ".", 9, g), g))
    bb = {g: (min(c[0] for c in v), min(c[1] for c in v)) for g, v in ga.items()}
    frames = []
    for u in ts:
        cells = []
        for j, (a, b, g) in enumerate(P):
            s0, sp, fl = sched(g)
            st = s0 + sp * (0.6 * (1 - b[1] / H) + 0.4 * ((j * 0.618) % 1))
            if via and g in via and g in ga:
                qx, qy, qs, qt, qf = via[g]
                ax, ay = qx + (a[0] - bb[g][0]) * qs, qy + (a[1] - bb[g][1]) * qs
                if u < st:
                    e = min(1, max(0, (u - qt - 0.2 * ((j * 0.37) % 1)) / qf))
                    e = e * e * (3 - 2 * e)
                    cells.append((a[0] + (ax - a[0]) * e, a[1] + (ay - a[1]) * e, a[2], a[3]))
                    continue
                a = (ax, ay) + tuple(a[2:])
            e = min(1, max(0, (u - st) / fl))
            e = e * e * (3 - 2 * e)
            x, y = a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e
            if e < 0.1:
                cells.append((x, y, a[2], a[3]))
            elif e > 0.9:
                cells.append((x, y, b[2], b[3]))
            else:
                cells.append((x, y, ".:+"[j % 3], min(3, b[3]) if e > 0.5 else a[3]))
        frames.append(cells)
    return frames


def to_clock(g):
    return (WS + (g - 1) * WG, WSP, WF) if 1 <= g <= 6 else (0.9, 0.5, 1.4)


def minute_at(u):
    m = 0
    for g in range(1, 7):
        p = (u - (WS + (g - 1) * WG + WSP * 0.5)) / WF
        if p <= 0:
            break
        m = SPLIT[g - 1] + (SPLIT[g] - SPLIT[g - 1]) * min(1, p)
    return m


def phone(im, path):
    """手機寬度（390px）看起來的樣子：整頁縮到 390 寬。"""
    s = im.resize((390, round(390 * H / W)), Image.LANCZOS)
    s.save(path)
    return s


def preview(P1, P2):
    out = pathlib.Path("/tmp/ak")
    out.mkdir(exist_ok=True)
    s1 = render([c[:4] for c in cells_of(P1, 1.0, SLOW + 1)], labels1() + foot())
    s1.save(out / "static.png")
    P2h = Cells()
    P2h.c = dict(P2.c)
    with_hands(P2h, SPLIT[6])
    s2 = render([c[:4] for c in cells_of(P2h)], labels2() + foot(), leaders())
    s2.save(out / "page2.png")
    a, b = phone(s1, out / "phone1.png"), phone(s2, out / "phone2.png")
    duo = Image.new("RGB", (390 * 2 + 20, a.height), "#888")
    duo.paste(a, (0, 0))
    duo.paste(b, (410, 0))
    duo.save(out / "phone-both.png")
    duo.resize((duo.width * 2, duo.height * 2), Image.NEAREST).save(out / "phone-both-x2.png")
    # 分鏡：塵點 → 聚攏 → 一包改動走到審核（染一半）→ 換頁（照順序一塊一塊進扇形、分針跟著走）→ 第二頁
    A1 = cells_of(P1, 1.0, SLOW + 1)
    B2 = cells_of(P2, skip=(9,))
    head = [l for l in labels1() if l[0] in ("t1", "s1")]
    shots = []
    for c in morph_frames([], [x[:4] + (1,) for x in A1], [0.4, 1.2], lambda g: (0, 1.5, 1.6)):
        shots.append(render(c, head))
    shots.append(render([c[:4] for c in cells_of(P1, 0.5, SLOW + 1)], head + [l for l in labels1() if l[0][0] in "dnwh" and int(l[0][1:]) <= SLOW]))
    via = {g + 1: (q[0], q[1], QS, 0, QF) for g, q in enumerate(queue_slots())}
    for u in (0.7, 2.2, 4.4, 9.0):
        fr = morph_frames(A1, B2, [u], to_clock, via)[0]
        m = minute_at(u)
        hc = [(q * CW, r * CH, ch, k) for (r, q), (ch, k) in hand_cells(round(m)).items()] if u > 1.4 else []
        done = [j for j in range(6) if u > WS + j * WG + WSP + WF * 0.8]
        labs = [l for l in labels2() if (l[0][:2] not in ("bn", "bv") or int(l[0][2:]) in done) and (l[0][0] != "z" or u > 2.5)]
        shots.append(render(fr + hc, labs, [x for x in leaders() if x[0] in done]))
    shots.append(s2)
    strip = Image.new("RGB", (W // 2 * 2, H // 2 * 2), "#333")       # 換頁四格，大一點看有沒有互相擋住
    for j, im in enumerate(shots[3:7]):
        strip.paste(im.resize((W // 2, H // 2)), ((j % 2) * W // 2, (j // 2) * H // 2))
    strip.save(out / "turn.jpg", quality=88)
    sheet = Image.new("RGB", (W // 4 * 2, H // 4 * 4), "#333")
    for j, im in enumerate(shots[:8]):
        sheet.paste(im.resize((W // 4, H // 4)), ((j % 2) * W // 4, (j // 2) * H // 4))
    sheet.save(out / "sheet.jpg", quality=88)
    return out


def main():
    P1, P2 = page1(), page2()
    if "--preview" in sys.argv:
        print("預覽：", preview(P1, P2))
        try:
            for line in checks(P1, P2):
                print(line)
        except AssertionError as e:
            print("檢查沒過：", e)
        return
    for line in checks(P1, P2):
        print(line)
    n, fb = write_html(P1, P2)
    h = (HERE / "ak.html").read_text()
    assert " both" not in h and "forwards" not in h
    print(f"ak.html {n // 1024} KB（標註字型 {fb // 1024} KB），第一頁 {len(P1.c)} 格、第二頁 {len(P2.c)} 格")


if __name__ == "__main__":
    main()
