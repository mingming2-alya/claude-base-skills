#!/usr/bin/env python3
"""產生 av.html：Apple 發表款的驗證頁「成果揭曉（單一大數字）」（2026-12-11，第一批之後的第一張驗證頁）。

她定的（1B 2B 3B 4A、1A 2D 3A 4A 5A）：
  - 先做驗證頁，再一起改風格檔；第一張驗證 Apple 發表款的「成果揭曉」。
  - 題目接著招牌頁的故事：測試 Agent 上線一季的成果。數字的種類由我挑 → 省下的工程師工時。
  - 配色沿用招牌頁的晨光暖色；第二頁把大數字拆成它的組成。
  - 共用規則：四邊留白一致；動畫結尾寫在元素本來的樣式（只用 backwards，不用 both/forwards）。

這一頁怎麼長出來的（Apple 發表款的講究逐條對照）：
  1. 光就是成果：一季 13 週，每一套跑完的驗證是一格發光的方塊（一格＝一套）。一道光由左往右掃過 13 週，
     光掃到哪一週，那一週的方塊才亮起來，大數字跟著累加（加的是每一格真正省下的小時）。數字到位那一下才綻開光暈。
  2. 一頁一個主角：大數字「1,248 小時」是全頁最大的字（成果揭曉頁的主角是數字，不是產品名；
     G1-3「產品名最大」只適用發表頁，這裡記成驗證結果）。標題寫這一頁是什麼：「測試 Agent：第一季成果」。
  3. 單位畫得出來：一格＝一套驗證；底下的尺一格一週、標出月份，13 週剛好一季。64 格省下的小時加起來＝1,248（程式檢查）。
  4. 左右對稱的細線標註（兩層字），線落在它量的東西上：「19.5 小時」→ 第一週那一格（一格平均省多少）、
     「8 套」→ 第 13 週那一欄的頂端。
  5. 下一頁把 1,248 拆開：同樣那 64 格飛到四個組的列裡，格子的寬＝那套省下的小時（電源組一套 21 小時最寬），
     所以每列的長度就是那一組省下的時數；上面一把 0–500 小時的尺。換頁只動 transform 與 opacity。
  6. 四邊留白一致：兩頁都量了最外圈元素的框，上下左右都是 88px（程式檢查）。
  7. 動態只用 transition 與 JS 加 class（沒有 CSS 動畫），所以沒有 iPhone Safari「steps＋both 停在倒數第二步」的問題；
     元素本來的樣式就是完成的畫面，播放時才先藏起來。換頁按到一半再按一次會從當下折回去。

數字（虛構，程式檢查）：
  每週跑的套數 1,2,3,3,4,5,5,6,6,7,7,7,8 → 64 套。
  電源組 24 套 × 21 小時＝504、主機板組 20 × 20＝400、射頻組 12 × 18＝216、韌體組 8 × 16＝128 → 1,248 小時，
  平均每套 19.5 小時（招牌頁：原本 3 個工作天、Agent 4.5 小時）；1,248 ÷ 8＝156 個工作天；電源組 504 ÷ 1,248＝四成。

字型：Noto Sans TC、Geist（SIL Open Font License 1.1），fontsource 的分塊 woff2 原檔，只包用到的字所在的塊（fsfont.py）。
  下載方式見 fsfont.py 檔頭。不需要 fonttools／brotli。
執行：python3 gen_av.py（另外輸出預覽分鏡：python3 gen_av.py --preview）
"""
import base64
import html
import io
import json
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from fsfont import Family

HERE = pathlib.Path(__file__).parent

C = dict(
    STAGE="#0A0A0C", INK="#F5F5F7", GRAY="#A1A1A6", DIM="#6E6E73", HAIR="rgba(255,255,255,.26)",
    L0="#FFE6AE", L1="#F7C863", L2="#F3A346", L3="#EC7B57",
)

# ───────── 資料（虛構）─────────
WEEKS = [1, 2, 3, 3, 4, 5, 5, 6, 6, 7, 7, 7, 8]
# 組、套數、每套省下的小時、從第幾週開始用、顏色
GROUPS = [("電源組", 24, 21, 1, "L0"), ("主機板組", 20, 20, 2, "L1"), ("射頻組", 12, 18, 5, "L2"), ("韌體組", 8, 16, 8, "L3")]
TOTAL_RUNS, TOTAL_H = 64, 1248
assert sum(WEEKS) == TOTAL_RUNS == sum(g[1] for g in GROUPS)
assert sum(g[1] * g[2] for g in GROUPS) == TOTAL_H
assert TOTAL_H / TOTAL_RUNS == 19.5 and TOTAL_H / 8 == 156
assert round(GROUPS[0][1] * GROUPS[0][2] / TOTAL_H, 1) == 0.4


def assign():
    """每一格屬於哪一組：每週依序補「離目標最遠」的組（還沒開始用的組不算）。"""
    left = {g[0]: g[1] for g in GROUPS}
    out = []
    for wi, n in enumerate(WEEKS, 1):
        col = []
        for _ in range(n):
            ok = [g for g in GROUPS if g[3] <= wi and left[g[0]] > 0]
            remain = sum(WEEKS[wi - 1:]) - len(col)
            # 剩下的格數裡，這一組還要占幾成；占得越多越先補
            g = max(ok, key=lambda g: left[g[0]] / max(1, remain))
            left[g[0]] -= 1
            col.append(GROUPS.index(g))
        out.append(sorted(col))          # 同一欄由下往上：電源、主機板、射頻、韌體
    assert all(v == 0 for v in left.values()), left
    return out


COLS = assign()

# ───────── 版面（1920×1080；四邊留白 88）─────────
M = 88
W, H = 1920, 1080
CW, CP, BW, BH, BP = 80, 13, 52, 28, 36           # 欄寬、欄數、方塊寬高、方塊間距（由下往上）
CX0 = W / 2 - CW * CP / 2                          # 440
BASE = 872                                         # 最下面一格的底
RULE_Y = BASE + 18
col_cx = lambda i: CX0 + CW / 2 + CW * i
blk_top = lambda k: BASE - BH - BP * k
DAYS = 91                                          # 13 週
day_x = lambda d: CX0 + d / DAYS * CW * CP

# 第二頁
P2_ROW0, P2_PITCH, P2_BH = 364, 166, 44
P2_GAP = 4                                         # 格與格之間

G = Family("ApNum", "/tmp/fonts/ap/fontsource-geist-sans-*/package", cover="U+0000-00FF,U+2013-2014,U+2212")
N = Family("ApSans", "/tmp/fonts/ap/fontsource-noto-sans-tc-*/package")
ASC, DESC = 0.92, 0.22                              # Geist（字族排第一個，行高照它算）


def fam_of(ch):
    return G if G.covers(ch) else N


def text_w(s, size, w, ls=0.0):
    tot = 0.0
    for ch in s:
        tot += fam_of(ch).pil(ch, w, size).getlength(ch) + ls * size
    return tot


def baseline(top, size, lh):
    return top + (lh - (ASC + DESC) * size) / 2 + ASC * size


class T:
    """一段單行字：同一個字級、字重；runs 可以分顏色（'grad'＝暖色漸層）。x 依 align 是左、中、右。"""

    def __init__(self, cls, x, top, runs, size, lh, w, align="l", ls=0.0, color="INK", page=1, d=0.0):
        if isinstance(runs, str):
            runs = [(runs, color)]
        self.cls, self.x, self.top, self.runs, self.size, self.lh, self.w = cls, x, top, runs, size, lh, w
        self.align, self.ls, self.page, self.d = align, ls, page, d
        self.text = "".join(r[0] for r in runs)
        self.width = text_w(self.text, size, w, ls)
        for s, _ in runs:
            for ch in s:
                if not ch.isspace():
                    fam_of(ch).use(ch, w)

    @property
    def box(self):
        x0 = {"l": self.x, "c": self.x - self.width / 2, "r": self.x - self.width}[self.align]
        return (x0, self.top, x0 + self.width, self.top + self.lh)

    def html(self):
        x0, y0, x1, y1 = self.box
        st = f"left:{x0:.1f}px;top:{self.top:.1f}px;font-size:{self.size}px;line-height:{self.lh}px;font-weight:{self.w}"
        if self.ls:
            st += f";letter-spacing:{self.ls}em"
        inner = "".join(f'<em>{html.escape(s)}</em>' if c == "grad" else (html.escape(s) if c == "INK" else f'<span style="color:{C[c]}">{html.escape(s)}</span>')
                        for s, c in self.runs)
        if "av-num" in self.cls:
            st += f";width:{self.width:.1f}px;text-align:right"
        extra = f' style="{st};--d:{self.d:.2f}s"'
        return f'<div class="av-t {self.cls}"{extra}>{inner}</div>'

    def draw(self, img, dx=0.0, dy=0.0, alpha=1.0):
        if alpha <= 0.01:
            return
        x0, _, _, _ = self.box
        y = baseline(self.top, self.size, self.lh) + dy
        x = x0 + dx
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        mask = Image.new("L", img.size, 0)
        md = ImageDraw.Draw(mask)
        col_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        cd = ImageDraw.Draw(col_layer)
        gx0 = gx1 = None
        for s, c in self.runs:
            if c == "grad":
                gx0 = x
            for ch in s:
                f = fam_of(ch).pil(ch, self.w, self.size)
                adv = f.getlength(ch) + self.ls * self.size
                if not ch.isspace():
                    if c == "grad":
                        md.text((x, y), ch, font=f, fill=255, anchor="ls")
                    else:
                        cd.text((x, y), ch, font=f, fill=hexa(C[c]), anchor="ls")
                x += adv
            if c == "grad":
                gx1 = x
        g = grad_fill(img.size, gx0 or 0, gx1 or 1, mask)
        layer = Image.alpha_composite(col_layer, g)
        paste(img, layer, alpha)


def hexa(h, a=255):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)


def grad_fill(size, x0, x1, mask, stops=("L1", "L2", "L3"), pos=(0, .55, 1)):
    if not mask.getbbox():
        return Image.new("RGBA", size, (0, 0, 0, 0))
    xx = np.arange(size[0], dtype=np.float32)
    t = np.clip((xx - x0) / max(1, x1 - x0), 0, 1)
    rgb = np.zeros((size[0], 3), np.float32)
    cs = [np.array(hexa(C[s])[:3], np.float32) for s in stops]
    for (p0, c0), (p1, c1) in zip(zip(pos, cs), zip(pos[1:], cs[1:])):
        k = np.clip((t - p0) / (p1 - p0), 0, 1)[:, None]
        sel = ((t >= p0) & (t <= p1))[:, None]
        rgb = np.where(sel, c0 + (c1 - c0) * k, rgb)
    arr = np.broadcast_to(rgb[None], (size[1], size[0], 3))
    a = np.asarray(mask, np.float32)[..., None]
    return Image.fromarray(np.concatenate([arr, a], 2).astype(np.uint8), "RGBA")


def paste(img, layer, alpha):
    if alpha < 1:
        a = np.asarray(layer).copy()
        a[..., 3] = (a[..., 3] * alpha).astype(np.uint8)
        layer = Image.fromarray(a, "RGBA")
    img.alpha_composite(layer)


# ───────── 第一頁的字 ─────────
P1 = []
P1.append(T("av-kick av-p1t", W / 2, M, "山雀科技 驗證實驗室・2026 年 12 月 – 2027 年 2 月", 22, 30, 500, "c", .04, "GRAY", d=.15))
P1.append(T("av-ttl av-p1t", W / 2, 132, "測試 Agent：第一季成果", 64, 76, 700, "c", d=.3))
HERO_SIZE, HERO_LH, HERO_TOP = 230, 230, 224
HERO_TXT = f"{TOTAL_H:,}"
UNIT_SIZE = 60
hero_w = text_w(HERO_TXT, HERO_SIZE, 600, -0.03)
unit_w = text_w("小時", UNIT_SIZE, 700)
HERO_GAP = 22
hero_x0 = W / 2 - (hero_w + HERO_GAP + unit_w) / 2
HERO_BL = baseline(HERO_TOP, HERO_SIZE, HERO_LH)
HERO = T("av-num av-p1t", hero_x0, HERO_TOP, [(HERO_TXT, "grad")], HERO_SIZE, HERO_LH, 600, "l", -0.03, d=.85)
# 小時：基線跟數字對齊
unit_top = HERO_BL - baseline(0, UNIT_SIZE, 72)
UNIT = T("av-unit av-p1t", hero_x0 + hero_w + HERO_GAP, unit_top, "小時", UNIT_SIZE, 72, 700, "l", d=.85)
P1 += [HERO, UNIT]
SUB = T("av-sub av-p1t", W / 2, 470, [("64 套驗證交給它跑，工程師省下 ", "INK"), ("156 個工作天", "grad")], 36, 48, 500, "c")
P1.append(SUB)
P1.append(T("av-src", W - M, H - M - 26, "內容為虛構示範", 19, 26, 500, "r", color="DIM"))

# 尺：月份
MONTHS = [(0, "12 月 1 日上線"), (31, "1 月"), (62, "2 月")]
RULER = [T("av-rl av-p1t", day_x(d) + 10, RULE_Y + 14, s, 22, 30, 500, "l", color="GRAY") for d, s in MONTHS]
RULER.append(T("av-rl av-p1t", CX0 + CW * CP, RULE_Y + 14, "13 週", 22, 30, 700, "r", color="INK"))
P1 += RULER

# 標註（兩層字）：左「19.5 小時」→ 第一週那一格；右「8 套」→ 第 13 週頂端
CO_Y = blk_top(WEEKS[-1] - 1) + BH / 2           # 第 13 週最上面那一格的中心
CO_NUM, CO_UNIT, CO_LAB = 76, 28, 22


def callout(side, num, unit, lab):
    nw, uw = text_w(num, CO_NUM, 600, -.035), text_w(unit, CO_UNIT, 700)
    lw = text_w(lab, CO_LAB, 500)
    wid = max(nw + 8 + uw, lw)
    x_out = M if side == "l" else W - M
    top = CO_Y - CO_NUM / 2
    if side == "l":
        right = x_out + wid
        nx = right - uw - 8 - nw
        parts = [T(f"av-co av-co-{side} av-p1t", nx, top, num, CO_NUM, CO_NUM, 600, "l", -.035),
                 T(f"av-co av-co-{side} av-p1t", right - uw, baseline(top, CO_NUM, CO_NUM) - baseline(0, CO_UNIT, 34), unit, CO_UNIT, 34, 700, "l"),
                 T(f"av-co av-co-{side} av-p1t", right, top + CO_NUM + 14, lab, CO_LAB, 30, 500, "r", color="GRAY")]
        inner = right
    else:
        left = x_out - wid
        parts = [T(f"av-co av-co-{side} av-p1t", left, top, num, CO_NUM, CO_NUM, 600, "l", -.035),
                 T(f"av-co av-co-{side} av-p1t", left + nw + 8, baseline(top, CO_NUM, CO_NUM) - baseline(0, CO_UNIT, 34), unit, CO_UNIT, 34, 700, "l"),
                 T(f"av-co av-co-{side} av-p1t", left, top + CO_NUM + 14, lab, CO_LAB, 30, 500, "l", color="GRAY")]
        inner = left
    return parts, inner


COL, COL_IN = callout("l", "19.5", "小時", "一格＝一套，平均省下的工時")
COR, COR_IN = callout("r", "8", "套", "最後一週；第一週只有 1 套")
P1 += COL + COR
# 線：左邊橫過去再往下落到第一週那一格的頂端；右邊直接落到第 13 週頂端那一格
L_TGT = (col_cx(0), blk_top(0))
R_TGT = (col_cx(CP - 1) + BW / 2, CO_Y)
LINES = [
    ("l", f"M{COL_IN + 24:.1f} {CO_Y:.1f}H{L_TGT[0]:.1f}V{L_TGT[1] - 8:.1f}", (L_TGT[0], L_TGT[1] - 8)),
    ("r", f"M{COR_IN - 24:.1f} {CO_Y:.1f}H{R_TGT[0] + 10:.1f}", (R_TGT[0] + 10, R_TGT[1])),
]

# ───────── 第二頁 ─────────
P2 = []
P2.append(T("av-p2t", W / 2, M, f"省下的 {TOTAL_H:,} 小時：四個組各占多少", 64, 76, 700, "c", page=2, d=1.0))
P2.append(T("av-p2t", W / 2, 178, [("電源組占四成：", "grad"), ("跑得最多，每套也省得最多", "INK")], 36, 48, 500, "c", page=2, d=1.15))
P2.append(T("av-p2t", W / 2, H - M - 30, "一格是一套驗證；格子的寬，是那一套省下的小時", 22, 30, 500, "c", color="GRAY", page=2, d=2.1))
# 左欄：組名＋套數；右邊：時數
LAB_W = max(max(text_w(g[0], 34, 700) for g in GROUPS), max(text_w(f"{g[1]} 套", 22, 500) for g in GROUPS))
X2 = M + LAB_W + 48
VAL_GAP = 32
val_w = lambda g: max(text_w(f"{g[1] * g[2]}", 56, 600, -.03) + 8 + text_w("小時", 26, 700), text_w(f"每套 {g[2]} 小時", 22, 500))
# 每小時幾像素：讓最右邊的字剛好碰到右邊的留白
K = min((W - M - X2 - VAL_GAP - val_w(g)) / (g[1] * g[2]) for g in GROUPS)
row_top = lambda r: P2_ROW0 + P2_PITCH * r
for r, g in enumerate(GROUPS):
    cy = row_top(r) + P2_BH / 2
    hrs = g[1] * g[2]
    P2.append(T("av-p2t", M, cy - 37, g[0], 34, 44, 700, "l", page=2, d=1.35 + .12 * r))
    P2.append(T("av-p2t", M, cy - 37 + 44, f"{g[1]} 套", 22, 30, 500, "l", color="GRAY", page=2, d=1.35 + .12 * r))
    vx = X2 + hrs * K + VAL_GAP
    vt = cy - 37 - 6
    num = T("av-p2t", vx, vt, [(f"{hrs}", g[4])], 56, 56, 600, "l", -.03, page=2, d=1.75 + .12 * r)
    nb = baseline(vt, 56, 56)
    P2.append(num)
    P2.append(T("av-p2t", vx + num.width + 8, nb - baseline(0, 26, 34), "小時", 26, 34, 700, "l", page=2, d=1.75 + .12 * r))
    P2.append(T("av-p2t", vx, vt + 56 + 8, f"每套 {g[2]} 小時", 22, 30, 500, "l", color="GRAY", page=2, d=1.75 + .12 * r))
AX_Y = 324
P2_TICKS = list(range(0, 501, 100))
for h in P2_TICKS:
    s = f"{h}" if h < 500 else "500 小時"
    tx = X2 + h * K
    t = T("av-p2t", tx, AX_Y - 42, s, 22, 30, 500, "l", color="GRAY", page=2, d=1.3)
    # 數字置中在刻度上（「500 小時」也讓數字置中）
    nw = text_w(f"{h}", 22, 500)
    t.x = tx - nw / 2
    P2.append(t)

# 64 格：第一頁的位置與第二頁的位置
BLOCKS = []
order = {gi: 0 for gi in range(len(GROUPS))}
for wi, col in enumerate(COLS):
    for k, gi in enumerate(col):
        g = GROUPS[gi]
        j = order[gi]
        order[gi] += 1
        x1, y1 = col_cx(wi) - BW / 2, blk_top(k)
        w2 = g[2] * K - P2_GAP
        x2, y2 = X2 + j * g[2] * K, row_top(gi)
        BLOCKS.append(dict(w=wi, k=k, g=gi, j=j, h=g[2], x1=x1, y1=y1, x2=x2, y2=y2, sx=w2 / BW, sy=P2_BH / BH,
                           d=.12 + .1 * gi + .014 * j, dr=.02 * (3 - gi) + .006 * (g[1] - j)))
assert len(BLOCKS) == TOTAL_RUNS and sum(b["h"] for b in BLOCKS) == TOTAL_H


def margins():
    """兩頁各自量最外圈的框：上下左右都要是 M。"""
    out = {}
    for name, texts, extra in (("p1", P1, [(b["x1"], b["y1"], b["x1"] + BW, b["y1"] + BH) for b in BLOCKS]),
                               ("p2", P2 + [t for t in P1 if "av-src" in t.cls],
                                [(b["x2"], b["y2"], b["x2"] + b["sx"] * BW, b["y2"] + P2_BH) for b in BLOCKS])):
        bx = [t.box for t in texts] + extra
        x0, y0 = min(b[0] for b in bx), min(b[1] for b in bx)
        x1, y1 = max(b[2] for b in bx), max(b[3] for b in bx)
        out[name] = (round(x0, 1), round(y0, 1), round(W - x1, 1), round(H - y1, 1))
    return out


# ───────── 光：先用 PIL 算好（瀏覽器只貼圖）─────────
def webp(img):
    buf = io.BytesIO()
    img.save(buf, "WEBP", quality=82, alpha_quality=70, method=6)
    return buf.getvalue()


def hero_glow():
    """大數字的光暈：數字的形狀模糊後乘上暖色。到位那一下才淡入。"""
    pad = 110
    x0, y0, x1, y1 = HERO.box
    gx, gy = int(x0 - pad), int(HERO_BL - .8 * HERO_SIZE - pad)
    gw, gh = int(x1 - x0 + 2 * pad), int(.8 * HERO_SIZE + 2 * pad)
    mask = Image.new("L", (gw, gh), 0)
    md = ImageDraw.Draw(mask)
    x = x0 - gx
    for ch in HERO_TXT:
        f = G.pil(ch, 600, HERO_SIZE)
        md.text((x, HERO_BL - gy), ch, font=f, fill=255, anchor="ls")
        x += f.getlength(ch) - .03 * HERO_SIZE
    m1 = mask.filter(ImageFilter.GaussianBlur(34))
    m2 = mask.filter(ImageFilter.GaussianBlur(12))
    a = np.clip(np.asarray(m1, np.float32) * .55 + np.asarray(m2, np.float32) * .35, 0, 255)
    g = grad_fill((gw, gh), x0 - gx, x1 - gx, Image.fromarray(a.astype(np.uint8)), ("L1", "L2", "L3"))
    return g, (gx, gy)


def sweep_img():
    w, h = 220, 440
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    a = np.clip(1 - r, 0, 1) ** 2 * 120
    col = np.array(hexa(C["L1"])[:3], np.float32)
    rgb = np.broadcast_to(col, (h, w, 3))
    return Image.fromarray(np.concatenate([rgb, a[..., None]], 2).astype(np.uint8), "RGBA")


SWEEP_Y = BASE - 8 * BP - 70                        # 光柱的上緣
SWEEP_H = 440

# ───────── HTML ─────────
CSS = """
/* Apple 發表款・驗證頁「成果揭曉」：一季 13 週，每一套跑完的驗證是一格光；大數字是全頁最大的字。內容為虛構。由 gen_av.py 產生。 */
@FACES
.av{position:absolute;inset:0;overflow:hidden;background:@STAGE;color:@INK;font-family:"ApNum","ApSans","Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;
  --spring:cubic-bezier(.22,1,.36,1);--turn:cubic-bezier(.5,0,.15,1)}
.av *{box-sizing:border-box}
.av>*{position:absolute;margin:0}
.av-t{white-space:nowrap}
.av-t em{font-style:normal;background:linear-gradient(90deg,@L1,@L2 55%,@L3);-webkit-background-clip:text;background-clip:text;color:transparent}
.av-num em{display:inline-block}
.av-grain{inset:0;z-index:5;pointer-events:none;opacity:.035;background-image:@NOISE}
/* 舞台的光：只有這些方塊 */
.av-amb{left:260px;top:430px;width:1400px;height:760px;border-radius:50%;pointer-events:none;will-change:opacity;
  background:radial-gradient(closest-side,rgba(243,163,70,.16),rgba(236,123,87,.05) 55%,transparent)}
.av-glow{pointer-events:none;will-change:opacity;transition:opacity 1.4s ease}
.av-sweep{left:0;top:@SWYpx;width:220px;height:@SWHpx;pointer-events:none;opacity:0;will-change:transform,opacity;background:@SWEEP center/100% 100% no-repeat}
/* 方塊：第一頁在週的欄裡，第二頁飛到組的列裡（只動 transform）；換頁時染成組的顏色 */
.av-b{display:block;width:@BWpx;height:@BHpx;border-radius:5px;transform-origin:0 0;
  background:linear-gradient(180deg,@L0,@L1);box-shadow:0 0 14px rgba(247,200,99,.30);
  transition:transform 1.1s var(--turn) var(--dr),opacity .5s}
.av-b>i{position:absolute;inset:0;border-radius:inherit;opacity:0;transition:opacity .6s ease var(--dr)}
.av.av-p2 .av-b{transform:translate(var(--tx),var(--ty)) scale(var(--sx),var(--sy));transition:transform 1.15s var(--turn) var(--d),opacity .5s}
.av.av-p2 .av-b>i{opacity:1;transition:opacity .8s ease var(--d)}
.av-turning .av-b{will-change:transform}
/* 尺 */
.av-axis{left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none}
.av-axis path{fill:none;stroke:rgba(255,255,255,.22);stroke-width:1.5}
.av-axis .mt{stroke:rgba(255,255,255,.5)}
/* 細線標註 */
.av-lines{left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none}
.av-ln{fill:none;stroke:@HAIR;stroke-width:1.5;stroke-dasharray:1 1;stroke-dashoffset:0;transition:stroke-dashoffset .9s cubic-bezier(.4,0,.2,1)}
.av-lines circle{fill:@INK;transition:opacity .4s .7s}
/* 換頁：第一頁的字往上淡出；第二頁的字照順序進來（每個元素自己的 --d）；回來時反過來 */
.av-p1t,.av-axis,.av-lines,.av-glow{transition:opacity .6s ease .95s,transform .8s var(--spring) .95s}
.av.av-p2 .av-p1t,.av.av-p2 .av-axis,.av.av-p2 .av-lines,.av.av-p2 .av-glow{opacity:0;transform:translateY(-14px);transition:opacity .35s,transform .5s}
.av.av-p2 .av-amb{opacity:.5}
.av-amb{transition:opacity 1s}
.av-p2t,.av-axis2{opacity:0;transform:translateY(14px);pointer-events:none;transition:opacity .3s,transform .4s}
.av.av-p2 .av-p2t,.av.av-p2 .av-axis2{opacity:1;transform:none;transition:opacity .7s ease var(--d),transform .9s var(--spring) var(--d)}
.av-axis2{left:0;top:0;width:1920px;height:1080px;overflow:visible}
.av-axis2 path{fill:none;stroke:rgba(255,255,255,.22);stroke-width:1.5}
/* 播放中：還沒輪到的先藏起來（JS 依時間加上 .on）；元素本來的樣式就是完成的畫面。重來時先關掉補間 */
.av-snap,.av-snap *{transition:none!important}
.av-run .av-p1t:not(.on),.av-run .av-axis:not(.on){opacity:0;transform:translateY(14px)}
.av-run .av-p1t,.av-run .av-axis{transition:opacity .8s ease,transform 1s var(--spring)}
.av-ttl{overflow:hidden}
.av-ttl b{display:inline-block;font-weight:inherit;transition:transform 1.2s var(--spring)}
.av-run .av-ttl:not(.on){opacity:1;transform:none}
.av-run .av-ttl:not(.on) b{transform:translateY(105%)}
.av-run .av-b:not(.on){opacity:0;transform:translateY(18px)}
.av-run .av-b{transition:opacity .35s ease,transform .7s var(--spring)}
.av-run .av-glow{transition:opacity 1.4s ease}
.av-run .av-glow:not(.on){opacity:0}
.av-run .av-lines g:not(.on) .av-ln{stroke-dashoffset:1}
.av-run .av-lines g:not(.on) circle{opacity:0;transition:opacity .1s}
.av-running .av-sweep{opacity:1}
@media (prefers-reduced-motion:reduce){.av *{transition:none!important}}
"""

JS = """
<script>
(function(){
  var root = document.getElementById('av-root'); if (!root) return;
  var D = @DATA;
  var q = function(s){ return root.querySelector(s); }, qa = function(s){ return [].slice.call(root.querySelectorAll(s)); };
  var blocks = qa('.av-b'), num = q('.av-num em'), sweep = q('.av-sweep'), amb = q('.av-amb');
  var cols = D.weeks.map(function(){ return []; });
  blocks.forEach(function(b){ cols[+b.dataset.w].push(b); });
  function fmt(n){ return String(n).replace(/\\B(?=(\\d{3})+(?!\\d))/g, ','); }
  function on(sel){ qa(sel).forEach(function(e){ e.classList.add('on'); }); }
  var raf = 0, timers = [], tt = 0;
  function clear(){ cancelAnimationFrame(raf); timers.forEach(clearTimeout); timers = []; }
  function finish(){
    clear();
    root.classList.remove('av-run', 'av-running');
    num.textContent = D.final; sweep.style.transform = ''; amb.style.opacity = '';
  }
  function page(p2){
    if (root.classList.contains('av-run')) finish();
    if (root.classList.contains('av-p2') !== p2) { root.classList.add('av-turning'); clearTimeout(tt); tt = setTimeout(function(){ root.classList.remove('av-turning'); }, 2600); }
    root.classList.toggle('av-p2', p2);
    var b = document.getElementById('av-next'); if (b) b.textContent = p2 ? '回到這一頁' : '換到下一頁';
  }
  document.addEventListener('click', function(e){ if (e.target && e.target.id === 'av-next') page(!root.classList.contains('av-p2')); });
  function play(){
    clear();
    if (window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches) { finish(); return; }
    if (root.classList.contains('av-p2')) { root.classList.add('av-snap'); root.classList.remove('av-p2'); var b = document.getElementById('av-next'); if (b) b.textContent = '換到下一頁'; }
    qa('.on').forEach(function(e){ e.classList.remove('on'); });
    root.classList.add('av-snap', 'av-run');
    num.textContent = '0'; amb.style.opacity = '0';
    void root.offsetWidth; root.classList.remove('av-snap');
    var t0 = performance.now(), fired = {}, shown = 0, target = 0, disp = 0, done = {};
    var ev = [
      [0.15, function(){ on('.av-kick'); }], [0.3, function(){ on('.av-ttl'); }], [0.6, function(){ on('.av-src'); }],
      [0.85, function(){ on('.av-num'); on('.av-unit'); }], [1.2, function(){ on('.av-axis'); on('.av-rl'); }],
      [D.run0, function(){ root.classList.add('av-running'); }],
      [D.run1, function(){ root.classList.remove('av-running'); }],
      [D.run1 + 0.35, function(){ on('.av-glow'); }],
      [D.run1 + 0.6, function(){ on('.av-sub'); }],
      [D.run1 + 1.3, function(){ on('.av-co-l'); on('.av-lines .gl'); }],
      [D.run1 + 1.55, function(){ on('.av-co-r'); on('.av-lines .gr'); }],
      [D.run1 + 3.2, function(){ finish(); }]
    ];
    (function tick(now){
      var t = (now - t0) / 1000;
      ev.forEach(function(e, i){ if (t >= e[0] && !fired[i]) { fired[i] = 1; e[1](); } });
      if (fired[ev.length - 1]) return;
      if (t >= D.run0) {
        var x = Math.min(1, (t - D.run0) / (D.run1 - D.run0));
        var sx = D.sx0 + x * (D.sx1 - D.sx0);
        if (x < 1) sweep.style.transform = 'translate3d(' + sx.toFixed(1) + 'px,0,0)';
        cols.forEach(function(c, i){
          if (!done[i] && sx + D.lead >= D.cx[i]) {
            done[i] = 1;
            c.forEach(function(b, k){ timers.push(setTimeout(function(){ b.classList.add('on'); target += +b.dataset.h; }, k * 55)); });
          }
        });
        amb.style.opacity = Math.min(1, target / D.total).toFixed(3);
      }
      if (disp !== target) {
        disp = target - disp < 1 ? target : disp + (target - disp) * 0.16;
        var v = Math.round(disp);
        if (v !== shown) { shown = v; num.textContent = fmt(v); }
      }
      raf = requestAnimationFrame(tick);
    })(t0);
  }
  var sc = root.closest('.scale');
  if (sc && window.MutationObserver) {
    new MutationObserver(function(){ if (sc.classList.contains('play')) play(); }).observe(sc, {attributes:true, attributeFilter:['class']});
  }
})();
</script>
"""

NOISE = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='240' height='240'%3E%3Cfilter id='n'%3E"
         "%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E"
         "%3Crect width='240' height='240' filter='url(%23n)'/%3E%3C/svg%3E\")")

RUN0, RUN1 = 1.6, 6.8
LEAD = 180                                          # 光柱左緣＋這個距離碰到欄的中心，那一欄就亮（光的中心剛好在欄上時方塊正在升起）
SX0, SX1 = CX0 - 110 - 60, CX0 + CW * CP - 110 + 60   # 光柱左緣的起訖（中心從第一欄左邊外一點掃到最後一欄右邊外一點）


def axis_svg():
    p = [f'<path d="M{CX0:.1f} {RULE_Y}H{CX0 + CW * CP:.1f}"/>']
    p += [f'<path d="M{CX0 + CW * i:.1f} {RULE_Y}v6"/>' for i in range(CP + 1)]
    p += [f'<path class="mt" d="M{day_x(d):.1f} {RULE_Y}v14"/>' for d, _ in MONTHS]
    return f'<svg class="av-axis av-p1t" viewBox="0 0 1920 1080">{"".join(p)}</svg>'


def axis2_svg():
    p = [f'<path d="M{X2:.1f} {AX_Y}H{X2 + 500 * K:.1f}"/>']
    p += [f'<path d="M{X2 + h * K:.1f} {AX_Y}v8"/>' for h in P2_TICKS]
    return f'<svg class="av-axis2" viewBox="0 0 1920 1080" style="--d:1.3s">{"".join(p)}</svg>'


def lines_svg():
    out = []
    for side, d, (cx, cy) in LINES:
        out.append(f'<g class="g{side}"><path class="av-ln" pathLength="1" d="{d}"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5"/></g>')
    return f'<svg class="av-lines" viewBox="0 0 1920 1080">{"".join(out)}</svg>'


def blocks_html():
    out = []
    for b in BLOCKS:
        col = C[GROUPS[b["g"]][4]]
        st = (f'left:{b["x1"]:.1f}px;top:{b["y1"]:.1f}px;--tx:{b["x2"] - b["x1"]:.1f}px;--ty:{b["y2"] - b["y1"]:.1f}px;'
              f'--sx:{b["sx"]:.4f};--sy:{b["sy"]:.4f};--d:{b["d"]:.3f}s;--dr:{b["dr"]:.3f}s')
        out.append(f'<i class="av-b" data-w="{b["w"]}" data-h="{b["h"]}" style="{st}"><i style="background:{col}"></i></i>')
    return out


def main():
    m = margins()
    print("留白（左、上、右、下）", m)
    for k, v in m.items():
        assert all(abs(x - M) < 0.6 for x in v), (k, v)
    glow, (gx, gy) = hero_glow()
    gb, sb = webp(glow), webp(sweep_img())
    faces = []
    nbytes = 0
    for fam in (G, N):
        css, n = fam.face_css()
        faces.append(css)
        nbytes += n
    css = CSS
    rep = [("@FACES", "\n".join(faces)), ("@NOISE", NOISE), ("@SWEEP", "url(data:image/webp;base64," + base64.b64encode(sb).decode() + ")"),
           ("@SWYpx", f"{SWEEP_Y}px"), ("@SWHpx", f"{SWEEP_H}px"), ("@BWpx", f"{BW}px"), ("@BHpx", f"{BH}px")]
    rep += sorted(((f"@{k}", v) for k, v in C.items()), key=lambda kv: -len(kv[0]))
    for k, v in rep:
        css = css.replace(k, v)
    data = dict(weeks=WEEKS, run0=RUN0, run1=RUN1, sx0=SX0, sx1=SX1, total=TOTAL_H, final=f"{TOTAL_H:,}",
                cx=[col_cx(i) for i in range(CP)], lead=LEAD)
    js = JS.replace("@DATA", json.dumps(data))
    body = ['<div class="av" id="av-root">', '<i class="av-amb"></i>',
            f'<i class="av-glow" style="left:{gx}px;top:{gy}px;width:{glow.width}px;height:{glow.height}px;background:url(data:image/webp;base64,{base64.b64encode(gb).decode()}) center/100% 100% no-repeat"></i>',
            '<i class="av-sweep"></i>', axis_svg(), axis2_svg(), lines_svg(), *blocks_html()]
    for t in P1 + P2:
        h = t.html()
        if "av-ttl" in t.cls:
            h = h.replace(">測試", "><b>測試", 1).replace("</div>", "</b></div>")
        body.append(h)
    body += ['<i class="av-grain"></i>', '</div>']
    out = "<style>" + css + "</style>\n" + "\n".join(body) + "\n" + js
    (HERE / "av.html").write_text(out, encoding="utf-8")
    print(f"av.html：{len(out.encode()) // 1024} KB（字型 {nbytes // 1024} KB、光暈 {len(gb) // 1024} KB）；每小時 {K:.3f}px；欄：{COLS}")
    if "--preview" in sys.argv:
        preview(glow, (gx, gy))


# ───────── 預覽（PIL 合成；不是瀏覽器）─────────
def ease_turn(x):
    """cubic-bezier(.5,0,.15,1) 的近似：用二分法解 x→t。"""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    p1x, p1y, p2x, p2y = .5, 0, .15, 1
    bx = lambda t: 3 * (1 - t) ** 2 * t * p1x + 3 * (1 - t) * t ** 2 * p2x + t ** 3
    by = lambda t: 3 * (1 - t) ** 2 * t * p1y + 3 * (1 - t) * t ** 2 * p2y + t ** 3
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if bx(mid) < x:
            lo = mid
        else:
            hi = mid
    return by((lo + hi) / 2)


def frame(glow, gpos, tp=None, turn=None):
    """tp：播放的第幾秒（None＝完成畫面）；turn：換頁後的第幾秒（None＝第一頁）。"""
    img = Image.new("RGBA", (W, H), hexa(C["STAGE"]))
    # 進度
    if tp is None:
        on_t = lambda d: 1.0
        revealed = set(range(len(BLOCKS)))
        sweep_x = None
        num_txt = HERO_TXT
        glow_a = 1.0
        co_a = 1.0
    else:
        on_t = lambda d: max(0.0, min(1.0, (tp - d) / .8))
        x = max(0.0, min(1.0, (tp - RUN0) / (RUN1 - RUN0)))
        sweep_x = SX0 + x * (SX1 - SX0) if RUN0 <= tp < RUN1 else None
        revealed, tot = set(), 0
        for i, b in enumerate(BLOCKS):
            tcol = RUN0 + (col_cx(b["w"]) - LEAD - SX0) / (SX1 - SX0) * (RUN1 - RUN0) + b["k"] * .055
            if tp >= tcol + .25:
                revealed.add(i)
                tot += b["h"]
        num_txt = f"{tot:,}" if tp < RUN1 + .8 else HERO_TXT
        glow_a = on_t(RUN1 + .35)
        co_a = on_t(RUN1 + 1.3)
    p2k = 0.0 if turn is None else 1.0
    # 環境光
    amb = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(amb)
    amb_a = len(revealed) / len(BLOCKS)
    ad.ellipse([260, 430, 1660, 1190], fill=hexa(C["L2"], int(40 * amb_a)))
    amb = amb.filter(ImageFilter.GaussianBlur(160))
    img.alpha_composite(amb)
    # 第一頁的字與線
    p1a = 1.0 if turn is None else max(0.0, 1 - turn / .35)
    if p1a > 0:
        if glow_a > 0:
            paste(img, _place(glow, gpos), glow_a * p1a)
        d = ImageDraw.Draw(img)
        for t in P1:
            a = p1a
            if tp is not None:
                key = next((dd for c, dd in ((".av-kick", .15), ("av-ttl", .3), ("av-src", .6), ("av-num", .85), ("av-unit", .85),
                                              ("av-rl", 1.2), ("av-sub", RUN1 + .6), ("av-co-l", RUN1 + 1.3), ("av-co-r", RUN1 + 1.55))
                            if c.strip(".") in t.cls), 0)
                a *= on_t(key)
            if "av-num" in t.cls and num_txt != HERO_TXT:
                tt = T("x", HERO.box[2] - text_w(num_txt, HERO_SIZE, 600, -.03), HERO_TOP, [(num_txt, "grad")], HERO_SIZE, HERO_LH, 600, "l", -.03)
                tt.draw(img, alpha=a)
                continue
            if "av-src" in t.cls:
                a = 1.0 if tp is None else on_t(.6)
            t.draw(img, alpha=a)
        ax_a = p1a * (1 if tp is None else on_t(1.2))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        c = (255, 255, 255, int(56 * ax_a))
        ld.line([CX0, RULE_Y, CX0 + CW * CP, RULE_Y], fill=c, width=2)
        for i in range(CP + 1):
            ld.line([CX0 + CW * i, RULE_Y, CX0 + CW * i, RULE_Y + 6], fill=c, width=2)
        for dd, _ in MONTHS:
            ld.line([day_x(dd), RULE_Y, day_x(dd), RULE_Y + 14], fill=(255, 255, 255, int(128 * ax_a)), width=2)
        if co_a > 0:
            for side, dpath, (cx, cy) in LINES:
                la = co_a * p1a if side == "l" or tp is None else on_t(RUN1 + 1.55) * p1a
                pts = _path_pts(dpath)
                ld.line(pts, fill=(255, 255, 255, int(66 * la)), width=2)
                ld.ellipse([cx - 4.5, cy - 4.5, cx + 4.5, cy + 4.5], fill=hexa(C["INK"], int(255 * la)))
        img.alpha_composite(lay)
    # 光柱
    if sweep_x is not None:
        sw = sweep_img().resize((220, SWEEP_H))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        lay.alpha_composite(sw, (int(sweep_x), SWEEP_Y))
        img.alpha_composite(lay)
    # 方塊
    glow_l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd, bd = ImageDraw.Draw(glow_l), ImageDraw.Draw(bl)
    for i, b in enumerate(BLOCKS):
        if i not in revealed:
            continue
        if turn is None:
            k = 0.0
            ck = 0.0
        else:
            k = ease_turn((turn - b["d"]) / 1.15)
            ck = max(0.0, min(1.0, (turn - b["d"]) / .8))
        x = b["x1"] + (b["x2"] - b["x1"]) * k
        y = b["y1"] + (b["y2"] - b["y1"]) * k
        w = BW * (1 + (b["sx"] - 1) * k)
        h = BH * (1 + (b["sy"] - 1) * k)
        c0 = np.array(hexa(C["L1"])[:3], float)
        c1 = np.array(hexa(C[GROUPS[b["g"]][4]])[:3], float)
        col = tuple(int(v) for v in c0 + (c1 - c0) * ck) + (255,)
        gd.rounded_rectangle([x - 6, y - 6, x + w + 6, y + h + 6], radius=10, fill=col[:3] + (70,))
        bd.rounded_rectangle([x, y, x + w, y + h], radius=5, fill=col)
        if ck < 1:
            # 第一頁的方塊上淡下濃（L0 → L1）：逐行疊一層淡色，越上面越淡
            top = hexa(C["L0"])[:3]
            for yy in range(int(y), int(y + h)):
                a = (1 - (yy - y) / h) * (1 - ck)
                bd.line([x + 2, yy, x + w - 2, yy], fill=tuple(int(t * a + cc * (1 - a)) for t, cc in zip(top, col[:3])) + (255,))
    img.alpha_composite(glow_l.filter(ImageFilter.GaussianBlur(8)))
    img.alpha_composite(bl)
    # 第二頁
    if turn is not None:
        for t in P2:
            a = max(0.0, min(1.0, (turn - t.d) / .7))
            dy = 14 * (1 - ease_out(a))
            t.draw(img, dy=dy, alpha=a)
        a = max(0.0, min(1.0, (turn - 1.3) / .7))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        c = (255, 255, 255, int(56 * a))
        ld.line([X2, AX_Y, X2 + 500 * K, AX_Y], fill=c, width=2)
        for h in P2_TICKS:
            ld.line([X2 + h * K, AX_Y, X2 + h * K, AX_Y + 8], fill=c, width=2)
        img.alpha_composite(lay)
        if turn < .35:
            pass
    return img.convert("RGB")


def ease_out(a):
    return 1 - (1 - a) ** 3


def _place(img, pos):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay.alpha_composite(img, (max(0, pos[0]), max(0, pos[1])))
    return lay


def _path_pts(d):
    import re
    pts, x, y = [], 0.0, 0.0
    for cmd, val in re.findall(r"([MHV])([-\d.]+(?: [-\d.]+)?)", d):
        nums = [float(v) for v in val.split()]
        if cmd == "M":
            x, y = nums
        elif cmd == "H":
            x = nums[0]
        else:
            y = nums[0]
        pts.append((x, y))
    return pts


def preview(glow, gpos):
    out = HERE
    frame(glow, gpos).save(out / "apple-verify-static.jpg", quality=88)
    frame(glow, gpos, turn=4).save(out / "apple-verify-next-page.jpg", quality=88)
    tps = [("0.9 秒", 0.9, None), ("2.6 秒", 2.6, None), ("4.6 秒", 4.6, None), ("6.6 秒", 6.6, None),
           ("8.4 秒", 8.4, None), ("換頁 0.4 秒", None, .4), ("換頁 0.9 秒", None, .9), ("換頁 1.6 秒", None, 1.6)]
    tw, th = 640, 360
    sheet = Image.new("RGB", (tw * 3 + 40, (th + 44) * 3 + 20), (24, 24, 26))
    sd = ImageDraw.Draw(sheet)
    lf = N.pil("換", 500, 22)
    for i, (lab, tp, tn) in enumerate(tps + [("完成", None, None)]):
        f = frame(glow, gpos, tp=tp, turn=tn).resize((tw, th), Image.LANCZOS)
        x, y = 10 + (i % 3) * (tw + 10), 10 + (i // 3) * (th + 44)
        sheet.paste(f, (x, y + 34))
        cx = x
        for ch in lab:
            fnt = fam_of(ch).pil(ch, 500, 22)
            sd.text((cx, y + 26), ch, font=fnt, fill=(220, 220, 225), anchor="ls")
            cx += fnt.getlength(ch)
    sheet.save(out / "apple-verify-motion-and-page-turn.jpg", quality=86)
    print("預覽：apple-verify-static.jpg、apple-verify-next-page.jpg、apple-verify-motion-and-page-turn.jpg")


if __name__ == "__main__":
    main()
