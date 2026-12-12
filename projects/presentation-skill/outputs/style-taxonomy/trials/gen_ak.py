#!/usr/bin/env python3
"""產生 ak.html：ASCII 字元畫的驗證頁（2026-12-12）。

她用選項定的（「1A 2B 3D 4A」）：題目＝一次部署從 commit 到上線經過哪些站（流程圖）；淺色底（沒驗過）；
強調色她指定：墨藍（後來答 B）；換頁沿用招牌頁的粒子變形。
驗的是招牌頁沒做過的兩種明暗圖來源：流程圖（第一頁）、資料圖表（第二頁，每一站花幾分鐘）。內容虛構。

這一張的講究（對照招牌頁 gen_as.py 的十一條，換成淺色紙）：
  1. 字是墨點：每一格的字由這一格「該有多少墨」決定。淺色紙上，暗部是深色的密字，亮部是淺色的疏字；不描輪廓。
  2. 看得出光從哪裡來：光從左上方來。每一站是一座立起來的機櫃：頂面最淡、正面中間、右側面最深，影子落在腳下。
     每種面有自己的一組字：頂面是點、正面是橫的筆畫（一層一層的機櫃，站號鏤空）、側面是直的筆畫、管線是「=」、影子是稀疏的點。
  3. 格子的紀律：整頁同一張 8×13 的格子；字重 800，列與列之間不留白縫。
  4. 顏色極少、各有意思：紙色、三階墨（淡、中、深）、強調色兩階。強調色只代表一個意思：「卡最久的一站」
     （第一頁是審核那座機櫃，第二頁是審核那一條）。
  5. 圖與標註分兩層：圖是字元；標題、站名、說明、分鐘數是正常的字，不畫進字元畫。
  6. 每個字是一顆粒子：播放時從塵點聚攏成六座機櫃與管線；換頁時每一座機櫃的字流過去，變成第二頁同一站的那一條
     （分組配對：第 1 站去第 1 條，不是整頁左上去左上）。
  7. 是活的：管線裡的「>」一直往右流；播放時一包改動（深色的 @）沿著管線走，走到哪一站，那一站的機櫃一層層閃過去、
     名稱與說明才出現；走到審核停最久，機櫃一格一格染成強調色。
  8. 單位畫得出來（共用規則）：第二頁一小塊＝1 分鐘（5 格寬、留 1 格縫），數得出來；下面有每 5 分鐘一格的刻度。
  9. 標題寫這一頁是什麼；副標帶數字。
 10. 四邊留白一致（72px）：上是標題、左是第一座機櫃、右是最後一座機櫃、下是說明列。
 11. 靜止時就是完成的樣子：頁面一載入就直接畫好最後的樣子（審核已染色、說明都在）；按「播放動態」才從塵點聚攏。

字型：字元畫用 JetBrains Mono 800（vendor/，整檔包進頁面）；標註用 Noto Sans TC 分塊（akfont.py，不用 fonttools）。
預覽（--preview）用 PIL 畫：字元畫用 DejaVu Sans Mono Bold 代替，位置與顏色跟頁面一樣。
執行：python3 gen_ak.py（寫 ak.html 並做檢查）；python3 gen_ak.py --preview（圖寫到 /tmp/ak）
"""
import base64
import hashlib
import html
import json
import pathlib
import random
import sys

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


# 顏色層：0 影子與地面、1 淡墨、2 中墨、3 深墨、4 強調色（深）、5 強調色（淡）
def layers():
    return ["#CFCABE", "#A6A196", "#6E6A62", "#2A2824", ACCENT, mix(ACCENT, PAPER, 0.42)]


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
SUB2 = "審核 28 分鐘，比其他五站加起來的 23 分鐘還久"
STATIONS = [  # 名稱、做什麼、誰・多久、分鐘
    ("推送", "git push 到 GitHub", "自己・1 分", 1),
    ("建置", "編譯、打包映像檔", "自動・6 分", 6),
    ("測試", "跑 1,240 個測試", "自動・9 分", 9),
    ("預備環境", "在 staging 試跑", "自動・3 分", 3),
    ("審核", "等兩位同事核准", "人工・28 分", 28),
    ("上線", "先放 5% 流量", "自動・4 分", 4),
]
SLOW = 4                      # 卡最久的一站（從 0 數）
KEY = f"{ACC_NAME}：卡最久的一站"
FICT = "內容虛構"
assert sum(s[3] for s in STATIONS) == 51 and STATIONS[SLOW][3] == 28 and 51 - 28 == 23

# ───────── 第一頁的幾何（格子） ─────────
FW, DEP, DR, GAP, FH = 16, 6, 4, 18, 28       # 正面寬、側面寬（欄）、頂面高（列）、管線長、正面高
X0 = [9 + i * (FW + DEP + GAP) for i in range(6)]
F0 = 28                                         # 正面第一列
PR = F0 + FH // 2                               # 管線中心列
assert X0[-1] + FW + DEP == COLS - 9            # 右邊也留 9 欄（72px）
DIGITS = {
    1: ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    2: [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    3: ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    4: ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    5: ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    6: ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
}
LAB_Y = (F0 + FH + 2) * CH + 22                 # 站名的上緣（px）

# ───────── 第二頁的幾何 ─────────
BX0, UNIT, BH, BGAP, BY0 = 37, 6, 6, 3, 18      # 長條起點欄、一分鐘幾欄、長條高、間隔、第一條的列
AXIS_ROW = BY0 + 6 * (BH + BGAP) - BGAP          # 刻度那一列
AXIS_MAX = 30


class Cells:
    """一頁的字元格：每格一個字、顏色層、組別（第幾站，0＝不屬於任何一站，7＝刻度）、旗標。"""

    def __init__(self):
        self.c = {}

    def put(self, r, q, ch, k, g, f="0"):
        assert 0 <= r < ROWS and 0 <= q < COLS, (r, q)
        self.c[(r, q)] = (ch, k, g, f)


def page1():
    P = Cells()
    for i, x0 in enumerate(X0):
        g = i + 1
        # 地面與影子（光從左上方來，影子落在腳下偏右）
        for q in range(x0 + 1, x0 + FW + DEP + 2):
            if q < COLS - 9:
                P.put(F0 + FH, q, ":" if q < x0 + FW + 2 else ".", 0, g)
                if (q - x0) % 2 == 0:
                    P.put(F0 + FH + 1, q, ".", 0, g)
        # 正面：一層一層的機櫃（橫的筆畫）：每三列一道接縫；下面三成比較暗（離光遠）
        for r in range(F0, F0 + FH):
            low = (r - F0) / FH > 0.7
            for q in range(x0, x0 + FW):
                if (r - F0) % 3 == 2:
                    P.put(r, q, "-", 1 if not low else 2, g, "f")
                else:
                    P.put(r, q, "=", 2 if not low else 3, g, "f")
        # 正面的站號：鏤空（5×7 點陣放大兩倍，那幾格不放字，露出紙色）
        for j, row in enumerate(DIGITS[g]):
            for u, b in enumerate(row):
                if b == "#":
                    for dr in range(2):
                        for dq in range(2):
                            P.c.pop((F0 + 4 + 2 * j + dr, x0 + 3 + 2 * u + dq), None)
        # 右側面：最暗，直的筆畫
        for d in range(1, DEP + 1):
            sh = (d * (DR - 1) + DEP // 2) // DEP
            for r in range(F0 - sh, F0 + FH - sh):
                frac = (r - (F0 - sh)) / FH
                P.put(r, x0 + FW - 1 + d, "H" if frac < 0.5 else "#", 3, g, "s")
        # 頂面：最淡，點
        for t in range(DR):
            o = (t * DEP + (DR - 1) // 2) // (DR - 1)
            for q in range(x0 + o, x0 + FW + o):
                P.put(F0 - 1 - t, q, ":" if t < 2 else ".", 1, g, "t")
        # 管線：從這一座的側面接到下一座的正面（屬於下一站：這一段是「往下一站去」）
        if i < 5:
            for q in range(x0 + FW + DEP, X0[i + 1]):
                for dr, (ch, k, f) in zip(range(-2, 3), [(":", 1, "q"), ("-", 2, "q"), ("=", 3, "p"), ("=", 2, "q"), ("-", 3, "q")]):
                    P.put(PR + dr, q, ch, k, g + 1, f)
    return P


def page2():
    P = Cells()
    shade = [(":", 1), ("=", 2), ("=", 2), ("=", 3), ("#", 3), ("#", 3)]
    for i, st in enumerate(STATIONS):
        g = i + 1
        r0 = BY0 + i * (BH + BGAP)
        for m in range(st[3]):
            for u in range(UNIT - 1):
                q = BX0 + m * UNIT + u
                for dr in range(BH):
                    ch, k = shade[dr]
                    if i == SLOW:
                        k = 5 if dr < 2 else 4
                    P.put(r0 + dr, q, ch, k, g)
    for q in range(BX0, BX0 + AXIS_MAX * UNIT):
        m = q - BX0
        if m % (5 * UNIT) == 0:
            P.put(AXIS_ROW, q, "|", 2, 7)
            P.put(AXIS_ROW + 1, q, "|", 2, 7)
        elif m % 2 == 0:
            P.put(AXIS_ROW, q, ".", 1, 7)
    P.put(AXIS_ROW, BX0 + AXIS_MAX * UNIT, "|", 2, 7)
    P.put(AXIS_ROW + 1, BX0 + AXIS_MAX * UNIT, "|", 2, 7)
    return P


def accent_k(k):
    """第一頁審核那一座染色後的顏色層。"""
    return {0: 0, 1: 5, 2: 4, 3: 4}[k]


def pack(P, accent_group=None):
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
        x = X0[i] * CW
        out.append((f"n{i}", x, LAB_Y, 26, 700, INK_TEXT, f"{i + 1} {nm}"))
        out.append((f"w{i}", x, LAB_Y + 44, 19, 400, INK_TEXT, what))
        out.append((f"h{i}", x, LAB_Y + 74, 19, 400, INK_SUB, who))
    return out


def labels2():
    out = [("t2", M, M, 52, 700, INK_TEXT, TITLE2), ("s2", M, M + 80, 24, 400, INK_SUB, SUB2)]
    for i, st in enumerate(STATIONS):
        y = (BY0 + i * (BH + BGAP)) * CH + BH * CH / 2 - 17
        out.append((f"bn{i}", M, y, 26, 700, INK_TEXT, f"{i + 1} {st[0]}"))
        v = f"{st[3]} 分"
        out.append((f"bv{i}", W - M - akfont.width(v, 700, 26), y, 26, 700, INK_TEXT, v))
    for m in range(0, AXIS_MAX + 1, 5):
        t = f"{m}" if m < AXIS_MAX else f"{m} 分"
        cx = (BX0 + m * UNIT) * CW + CW / 2
        out.append((f"ax{m}", cx - akfont.width(str(m), 400, 18) / 2, (AXIS_ROW + 2) * CH + 6, 18, 400, INK_SUB, t))
    return out


def foot():
    y = H - M - 24
    return [("key", M + 26, y, 18, 400, INK_SUB, KEY),
            ("fict", W - M - akfont.width(FICT, 400, 18), y, 18, 400, INK_SUB, FICT)]


def box(lab):
    _, x, y, size, weight, _, text = lab
    return (x, y, x + akfont.width(text, weight, size), y + size * 1.25)


# ───────── 檢查 ─────────
def ink_box(P):
    rs = [r for r, q in P.c]
    qs = [q for r, q in P.c]
    return (min(qs) * CW, min(rs) * CH, (max(qs) + 1) * CW, (max(rs) + 1) * CH)


def checks(P1, P2):
    L = layers()
    out = []
    for name, P, labs in (("p1", P1, labels1() + foot()), ("p2", P2, labels2() + foot())):
        bs = [box(l) for l in labs] + [ink_box(P)]
        x0, y0 = min(b[0] for b in bs), min(b[1] for b in bs)
        x1, y1 = max(b[2] for b in bs), max(b[3] for b in bs)
        out.append(f"{name} 四邊留白（左上右下）{(round(x0), round(y0), round(W - x1), round(H - y1 - 1))}")
        # 字跟字不重疊；字不壓在字元畫上
        tb = [(l[0], box(l)) for l in labs]
        for a in range(len(tb)):
            for b in range(a + 1, len(tb)):
                A, B = tb[a][1], tb[b][1]
                assert not (A[0] < B[2] and B[0] < A[2] and A[1] < B[3] and B[1] < A[3]), f"{name} 字重疊：{tb[a][0]} {tb[b][0]}"
        for key, b in tb:
            for (r, q) in P.c:
                cx, cy = q * CW, r * CH
                assert not (b[0] < cx + CW and cx < b[2] and b[1] < cy + CH and cy < b[3]), f"{name} 字壓到字元畫：{key} 在 {r},{q}"
            assert b[0] >= M - 0.5 and b[2] <= W - M + 0.5, f"{name} {key} 超出左右留白"
    out.append(f"標註字 對紙 {contrast(INK_TEXT, PAPER):.2f}:1，次要字 {contrast(INK_SUB, PAPER):.2f}:1")
    out.append(f"深墨 對紙 {contrast(L[3], PAPER):.2f}:1，強調色（深）對紙 {contrast(L[4], PAPER):.2f}:1，強調色（淡）對紙 {contrast(L[5], PAPER):.2f}:1")
    assert contrast(INK_SUB, PAPER) >= 4.5
    return out


# ───────── 頁面 ─────────
CSS = """
.ak{position:absolute;inset:0;overflow:hidden;background:@PAPER;color:@INK;font-family:"AkSans","PingFang TC","Microsoft JhengHei",sans-serif}
.ak .ak-cv{position:absolute;left:0;top:0;width:1920px;height:1080px}
.ak .ak-l{position:absolute;white-space:nowrap;line-height:1.25;transition:opacity .45s ease}
.ak .ak-sw{position:absolute;width:16px;height:16px;background:@ACC}
.ak .ak-p2 .ak-l,.ak .ak-p2t{opacity:0}
.ak.ak-on2 .ak-p2 .ak-l,.ak.ak-on2 .ak-p2t{opacity:1}
.ak.ak-on2 .ak-p1 .ak-l{opacity:0}
.ak.ak-go2 .ak-p1 .ak-l{opacity:0}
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

  /* ---------- 第一頁：每一張的字（管線在流、一包改動在走、機櫃在閃、審核在染色） ---------- */
  var S = { clock: 0, pkt: -1, busy: 0, acc: 1 };     // pkt：那包改動的 x（px），-1＝不在；busy：正在處理的站；acc：審核染了幾成
  var C1 = new Uint16Array(N), K1 = new Uint8Array(N);
  function cells1() {
    var i, r, q, ch, k, f, g, ph = Math.floor(S.clock * 9), fl = Math.floor(S.clock * 14);
    for (i = 0, r = 0; r < ROWS; r++) for (q = 0; q < COLS; q++, i++) {
      ch = P1.c[i]; k = P1.k[i] - 48; f = D.p1[3].charCodeAt(i); g = P1.g[i] - 48;
      if (ch === 32) { C1[i] = 32; continue; }
      if (f === 112) ch = ((q - ph) % 6 + 6) % 6 === 0 ? 62 : 61;                                   // 管線中心：「>」往右流
      if (S.pkt >= 0 && (f === 112 || f === 113)) {                                                 // 那包改動
        var dx = q * CW - S.pkt, rr = Math.abs(r - D.pr);
        if (dx > -10 && dx < 18 && rr <= 1) { ch = rr ? 35 : 64; k = 3; }
        else if (dx <= -10 && dx > -46 && rr === 0) { ch = 42; k = 3; }
      }
      if (g === S.busy && f === 102 && ((r + fl) % 3 === 0)) { ch = 61; k = 3; }                    // 處理中：一層層閃過去
      if (g === D.slow && f !== 48 && f !== 112 && f !== 113 && HSH[i] < S.acc) k = D.acck[k];     // 審核：一格一格染色
      C1[i] = ch; K1[i] = k;
    }
  }
  function draw1() { cells1(); clear(); for (var i = 0, r = 0; r < ROWS; r++) for (var q = 0; q < COLS; q++, i++) if (C1[i] !== 32) spr(C1[i], K1[i], q * CW, r * CH); }
  function draw2() { clear(); for (var i = 0, r = 0; r < ROWS; r++) for (var q = 0; q < COLS; q++, i++) if (P2.c[i] !== 32) spr(P2.c[i], P2.k[i] - 48, q * CW, r * CH); }

  /* ---------- 變形：每一顆字從原位置流到新位置，配對分組做（第 i 站去第 i 條） ---------- */
  function listOf(c, k, gfn) {
    var L = {}, i, r, q;
    for (i = 0, r = 0; r < ROWS; r++) for (q = 0; q < COLS; q++, i++) if (c[i] !== 32) {
      var g = gfn(i); (L[g] = L[g] || { x: [], y: [], c: [], k: [] });
      L[g].x.push(q * CW); L[g].y.push(r * CH); L[g].c.push(c[i]); L[g].k.push(k[i]);
    }
    return L;
  }
  function list1() { cells1(); return listOf(C1, K1, function (i) { return P1.g[i] - 48; }); }
  function list2() { var k = new Uint8Array(N); for (var i = 0; i < N; i++) k[i] = P2.k[i] - 48; return listOf(P2.c, k, function (i) { return P2.g[i] - 48; }); }
  function dustNear(T, n) {                                   // 塵點：撒滿整頁，或撒在目標附近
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
  function pairs(A, B, out) {                                 // 一組的配對：相對位置（左上去左上）
    var ba = bbox(A), bb = bbox(B), BA = buckets(A, ba), BB = buckets(B, bb), ptr = new Int32Array(GB * GB), used = new Uint8Array(A.x.length), i, g, a;
    for (i = 0; i < B.x.length; i++) { g = nearest(BA, slot(B, bb, i)); a = BA[g][ptr[g]++ % BA[g].length]; used[a] = 1; out.push([A, a, B, i]); }
    for (i = 0; i < A.x.length; i++) if (!used[i]) { g = nearest(BB, slot(A, ba, i)); out.push([A, i, B, BB[g][(Math.random() * BB[g].length) | 0]]); }
  }
  function startMorph(LA, LB, dur, done) {
    var P = [], g, gone = { x: [], y: [], c: [], k: [] };
    for (g in LB) pairs(LA[g] && LA[g].x.length ? LA[g] : dustNear(LB[g], Math.max(60, LB[g].x.length >> 1)), LB[g], P);
    for (g in LA) if (!LB[g]) { var A = LA[g], i; for (i = 0; i < A.x.length; i++) { gone.x.push(A.x[i] + (Math.random() - 0.5) * 300); gone.y.push(A.y[i] + (Math.random() - 0.5) * 200); gone.c.push(46); gone.k.push(9); } pairs(A, gone, P); }
    var n = P.length, m = { n: n, sx: new Float32Array(n), sy: new Float32Array(n), tx: new Float32Array(n), ty: new Float32Array(n), sc: new Uint16Array(n), sk: new Uint8Array(n), tc: new Uint16Array(n), tk: new Uint8Array(n), dl: new Float32Array(n), sw: new Float32Array(n), t0: performance.now(), dur: dur * 1000, done: done };
    for (var j = 0; j < n; j++) {
      var p = P[j], a = p[0], s = p[1], b = p[2], t = p[3];
      m.sx[j] = a.x[s]; m.sy[j] = a.y[s]; m.sc[j] = a.c[s]; m.sk[j] = a.k[s]; m.tx[j] = b.x[t]; m.ty[j] = b.y[t]; m.tc[j] = b.c[t]; m.tk[j] = b.k[t];
      m.dl[j] = 0.05 + 0.3 * (1 - b.y[t] / HH) + 0.18 * Math.random();
      m.sw[j] = 0.3 * Math.sin(a.x[s] * 0.011 + a.y[s] * 0.017) * Math.cos(a.x[s] * 0.007 - a.y[s] * 0.013);
    }
    morph = m;
  }
  var MID = [46, 58, 43];
  function drawMorph(now) {
    var m = morph, u = (now - m.t0) / m.dur, i, e, dx, dy, s, x, y;
    clear();
    for (i = 0; i < m.n; i++) {
      e = (u - m.dl[i]) / 0.45; e = e < 0 ? 0 : e > 1 ? 1 : e; e = e * e * (3 - 2 * e);
      dx = m.tx[i] - m.sx[i]; dy = m.ty[i] - m.sy[i]; s = Math.sin(Math.PI * e) * m.sw[i];
      x = m.sx[i] + dx * e - dy * s; y = m.sy[i] + dy * e + dx * s;
      if (e < 0.1) spr(m.sc[i], m.sk[i], x, y);
      else if (e > 0.9) spr(m.tc[i], m.tk[i], x, y);
      else spr(MID[(i + ((e * 7) | 0)) % 3], e < 0.5 ? m.sk[i] : Math.min(m.tk[i], 3), x, y);
    }
    if (u >= 1) { morph = null; if (m.done) m.done(); if (pending) { var f = pending; pending = null; f(); } }
  }

  /* ---------- 標註 ---------- */
  var labs = root.querySelectorAll('.ak-p1 .ak-l[data-s]');
  function showStation(s) { labs.forEach(function (e) { if (+e.dataset.s === s) e.classList.add('on'); }); }
  function waitNotes() { root.classList.add('ak-wait'); labs.forEach(function (e) { e.classList.remove('on'); }); }
  function doneNotes() { root.classList.remove('ak-wait'); }

  /* ---------- 時間表 ---------- */
  var timers = [];
  function wait(sec, fn) { timers.push({ at: performance.now() + sec * 1000, fn: fn }); }
  var page = 0, visible = false, raf = 0, last = 0, tween = null;
  function travel(x0, x1, sec, done) { tween = { x0: x0, x1: x1, t0: performance.now(), d: sec * 1000, done: done }; }
  var DWELL = [0.6, 0.8, 0.9, 0.6, 2.2, 0.7];
  function station(i) {
    S.busy = i + 1; S.pkt = -1; showStation(i);
    if (i === D.slow) { var t0 = performance.now(); timers.push({ at: 0, every: true, fn: function (now) { S.acc = Math.min(1, (now - t0 - 300) / 1500); return S.acc >= 1; } }); }
    wait(DWELL[i], function () {
      S.busy = 0;
      if (i === 5) { wait(0.4, doneNotes); return; }
      travel(D.pipe[i][0], D.pipe[i][1], 0.7, function () { station(i + 1); });
    });
  }
  function play() {
    if (morph) { pending = play; return; }
    if (page === 1) { goPage(0); return; }
    timers = []; tween = null; S.pkt = -1; S.busy = 0; S.acc = 0; waitNotes();
    var LB = list1(), LA = {}; for (var g in LB) LA[g] = { x: [], y: [], c: [], k: [] };
    var all = dustNear(null, 2600); LA[1] = all;                         // 第一站從整頁的塵點聚過來，其他站從自己附近的塵點
    for (g in LB) if (g !== '1') LA[g] = dustNear(null, Math.max(200, LB[g].x.length >> 1));
    startMorph(LA, LB, 3.6, function () { wait(0.5, function () { station(0); }); });
    kick();
  }
  var btn = function () { return document.getElementById('ak-next'); };
  function goPage(n) {
    if (morph) { pending = function () { goPage(n); }; return; }
    if (n === page) return;
    timers = []; tween = null; S.pkt = -1; S.busy = 0; S.acc = 1; doneNotes();
    var A = page === 0 ? list1() : list2(); page = n; if (btn()) btn().textContent = n ? '回到上一頁' : '換到下一頁';
    if (n === 1) { root.classList.add('ak-go2'); startMorph(A, list2(), 3.2, function () { root.classList.add('ak-on2'); root.classList.remove('ak-go2'); draw2(); }); }
    else { root.classList.remove('ak-on2'); startMorph(A, list1(), 3.2, function () { }); }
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


def write_html(P1, P2):
    L = layers()
    used = {400: "", 700: ""}
    for lab in labels1() + labels2() + foot():
        used[lab[4]] += lab[6]
    faces, fbytes = akfont.face_css(used)
    jb = base64.b64encode((HERE / "vendor" / "jetbrains-mono-latin-800-normal.woff2").read_bytes()).decode()
    faces += '\n@font-face{font-family:"AkArt";font-weight:800;font-display:block;src:url(data:font/woff2;base64,%s) format("woff2")}' % jb
    pipe = [(X0[i] * CW + (FW + DEP) * CW - 20, X0[i + 1] * CW + 10) for i in range(5)]
    data = dict(cols=COLS, rows=ROWS, cw=CW, ch=CH, colors=L, p1=pack(P1), p2=pack(P2), pr=PR, slow=SLOW + 1,
                acck=[accent_k(k) for k in range(4)] + [4, 5], pipe=pipe)
    p1 = "".join(label_html(l, f' data-s="{int(l[0][1:])}"' if l[0][0] in "nwh" else "") for l in labels1())
    p2 = "".join(label_html(l) for l in labels2())
    ft = "".join(label_html(l) for l in foot())
    sw = f'<div class="ak-sw" style="left:{M}px;top:{H - M - 24 + 5}px"></div>'
    css = CSS.replace("@PAPER", PAPER).replace("@INK", INK_TEXT).replace("@ACC", ACCENT)
    body = (f'<style>{faces}\n{css}</style>\n<div class="ak" id="ak">'
            f'<canvas class="ak-cv" width="1920" height="1080" aria-label="一次部署的六站：六座機櫃用管線連起來，審核那一座是{ACC_NAME}"></canvas>'
            f'<div class="ak-p1">{p1}</div><div class="ak-p2">{p2}</div><div class="ak-ft">{sw}{ft}</div>'
            f'<script>{JS.replace("__DATA__", json.dumps(data, ensure_ascii=False))}</script></div>')
    (HERE / "ak.html").write_text(body)
    return len(body), fbytes


# ───────── 預覽（PIL） ─────────
MONO = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 13)


def render(cells, labs, accent=1.0):
    L = layers()
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    for (x, y, ch, k) in cells:
        if 0 <= k <= 5 and ch != " ":
            d.text((x, y + 0.5), ch, font=MONO, fill=L[k])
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


def cells_of(P, acc=1.0, acc_group=None):
    out = []
    for (r, q), (ch, k, g, f) in P.c.items():
        if acc_group and g == acc_group and f not in ("0", "p", "q"):
            h = (r * COLS + q) * 0.6180339887 % 1
            if h < acc:
                k = accent_k(k)
        out.append((q * CW, r * CH, ch, k))
    return out


def morph_frames(A, B, ts):
    """預覽用的變形：分組、依相對位置配對（跟頁面上的做法同一個意思，細節較粗）。"""
    rnd = random.Random(7)
    ga, gb = {}, {}
    for (x, y, ch, k, g) in A:
        ga.setdefault(g, []).append((x, y, ch, k))
    for (x, y, ch, k, g) in B:
        gb.setdefault(g, []).append((x, y, ch, k))
    P = []
    for g, tb in gb.items():
        sa = ga.get(g) or [(rnd.uniform(0, W), rnd.uniform(0, H), ".", 0) for _ in range(len(tb) // 2)]
        sa = sorted(sa, key=lambda c: (c[1] // 40, c[0]))
        tb = sorted(tb, key=lambda c: (c[1] // 40, c[0]))
        n = max(len(sa), len(tb))
        for j in range(n):
            P.append((sa[j * len(sa) // n], tb[j * len(tb) // n]))
    for g, sa in ga.items():
        if g not in gb:
            for c in sa:
                P.append((c, (c[0] + rnd.uniform(-150, 150), c[1] + rnd.uniform(-100, 100), ".", 9)))
    frames = []
    for u in ts:
        cells = []
        for j, (a, b) in enumerate(P):
            dl = 0.05 + 0.3 * (1 - b[1] / H) + 0.18 * ((j * 0.618) % 1)
            e = min(1, max(0, (u - dl) / 0.45))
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


def preview(P1, P2):
    out = pathlib.Path("/tmp/ak")
    out.mkdir(exist_ok=True)
    s1 = render(cells_of(P1, 1.0, SLOW + 1), labels1() + foot())
    s1.save(out / "static.png")
    s2 = render(cells_of(P2), labels2() + foot())
    s2.save(out / "page2.png")
    # 播放：塵點 → 聚攏 → 一包改動走到審核（染一半）→ 完成
    A1 = [(x, y, ch, k, g) for (x, y, ch, k), ((r, q), (_, _, g, _)) in zip(cells_of(P1, 1.0, SLOW + 1), P1.c.items())]
    B2 = [(x, y, ch, k, g) for (x, y, ch, k), ((r, q), (_, _, g, _)) in zip(cells_of(P2), P2.c.items())]
    shots = []
    head = [l for l in labels1() if l[0] in ("t1", "s1")]
    for c in morph_frames([], [(x, y, ch, k, 1) for (x, y, ch, k, g) in A1], [0.0, 0.45, 0.75]):
        shots.append(render(c, head))
    mid = render(cells_of(P1, 0.5, SLOW + 1), head + [l for l in labels1() if l[0][0] in "nwh" and int(l[0][1:]) <= SLOW])
    shots.append(mid)
    shots.append(s1)
    for c in morph_frames(A1, B2, [0.35, 0.6, 0.85]):
        shots.append(render(c, []))
    shots.append(s2)
    sheet = Image.new("RGB", (W // 4 * 3, H // 4 * 3), "#333")
    for j, im in enumerate(shots[:9]):
        sheet.paste(im.resize((W // 4, H // 4)), ((j % 3) * W // 4, (j // 3) * H // 4))
    sheet.save(out / "sheet.jpg", quality=88)
    return out


def main():
    P1, P2 = page1(), page2()
    for line in checks(P1, P2):
        print(line)
    if "--preview" in sys.argv:
        print("預覽：", preview(P1, P2))
        return
    n, fb = write_html(P1, P2)
    h = (HERE / "ak.html").read_text()
    assert " both" not in h and "forwards" not in h
    print(f"ak.html {n // 1024} KB（標註字型 {fb // 1024} KB），第一頁 {len(P1.c)} 格、第二頁 {len(P2.c)} 格")


if __name__ == "__main__":
    main()
