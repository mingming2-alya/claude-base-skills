#!/usr/bin/env python3
"""產生 cs.html：顧問報告的招牌頁（2026-12-10，第一批的第一張；沒有送獨立審查，使用者自己看）。

題目：年度成果與次年規劃（虛構的「山雀科技 營運數位化辦公室」，指標是流程自動化率）。
原本的媒材是顧問公司的報告頁：一頁一張圖表，圖表本身就是論證。

顧問報告頁的講究（做的時候逐條對照）：
  1. 一頁一張圖，圖就是主視覺。年度成果與次年規劃接成同一座橋（瀑布圖）：
     左半是 2026 實績、右半是 2027 規劃，由左讀到右就是時間。
  2. 數字要對得起來。每一根增減加起來等於下一根總數；百分點背後有流程數
     （93／300、150／320、198／320），程式用 assert 檢查，圖、資料列、右欄、註腳用同一份資料。
  3. 長條從零開始，不截斷座標；小的增減就是薄薄一片，不放大。
  4. 顏色只有三種語意：墨色＝年底的總數、松石綠＝增加、紅＝減少。
     實績是實心、規劃是斜線（同一個顏色加斜線，不另外加顏色）。
  5. 圖的下面接一條資料列（流程數、生效時間、準備度），每一格跟上面的長條在同一條垂直線上。
     準備度用四分圓（顧問報告的慣用記號）。
  6. 圖上的 ①②③ 對到右欄的三段說明；右欄只講圖上看不出來的「為什麼」，不重抄圖上的數字標籤。
  7. 版面靠細線與對齊撐起來，不靠框與陰影：2px 的主線只有頁首一條與零軸一條，其餘都是 1px 細線；
     所有數字用同一套等寬數字（Archivo），欄位置中對齊。
  8. 字分三階：標題是襯線體（思源宋體 700）、數字是 Archivo 700–800、內文是黑體 400–500。
  9. 報告頁該有的東西都在：頁首的單位與章名、圖號與單位、圖例、註 1 註 2、資料來源、頁碼。
 10. 頁面標題寫「這一頁是什麼」（使用者的規則），結論放在右欄的三段說明。
 11. 動態照讀圖的順序：零軸先到，長條一根一根長出來，連接線先到、長條才長，數字跟著長條數上去；
     括線上的合計跟著每一根累加（+9、+15、+19，減項到了退回 +16）；
     2026 年底那一根長到頂時，右欄的大數字同時數到 47。整段慢而穩，不彈跳。
     全部到齊後，三段說明一段一段出現，圖上對應的那一欄同時亮一下。全長約 18 秒。
 12. 游標移到某一欄（或右欄的某一段），那一欄從長條到資料列整條亮起，其餘退後。

這一頁是最精緻的做法（招牌頁＝最精緻）。簡單版可以省的：紙的細紋、資料列的準備度、
數字跟著數上去、游標連動、說明出現時對應的那一欄亮一下、右欄大數字的斜線填色（改成灰色實心）。
不能省的：橋的加總對得起來、實績與規劃的區分、從零開始的座標、圖上標記與說明的對應、註腳與來源。

走過的彎路：
  - 年度目標與「超出 2 個百分點」原本想在 2026 年底那一根旁邊放實心小牌，
    但那裡同時有總數、連接線、減項的標籤，擠不下；改成圖上只留一條虛線、「目標 45」與標記 ①
    （標記放在虛線的尾端），「超出」放到右欄大數字底下。
  - 右欄兩個大數字第一版用 112px 並排，兩個數字與底下的說明互相碰到；改成 104px、% 縮小，
    說明各收成一行。2027 的數字用斜線填色，% 維持實心（小字填斜線會糊）。
  - 三段說明第一版各三行，行尾會落單一個「62%。」；每段改寫到兩行以內。
  - 右欄的小標若一開始就在，播放前半段會看到兩個小標底下是空的；改成跟著內容出現。
  - 長條若用 scaleY 長出來，斜線會被拉歪；改用 clip-path 由下往上揭開。
  - 進場動畫若用 forwards 留在最後一格，會蓋掉游標連動時的變淡；所以每個 keyframes 只寫 from、
    填充方式用 backwards。

字型：Noto Sans TC、Noto Serif TC、Archivo（都是 SIL Open Font License 1.1），取用到的字做成子集包在頁面裡，
所以連不到 Google Fonts 時看到的也是同一套字。字型檔不放進 repo，執行前先下載：
  mkdir -p /tmp/fonts/cs && cd /tmp/fonts/cs && npm pack @fontsource/archivo @fontsource/noto-sans-tc @fontsource/noto-serif-tc \
    && for f in *.tgz; do d=${f%.tgz}; mkdir -p $d && tar xzf $f -C $d; done

執行：python3 gen_cs.py（需要 fonttools、brotli）
"""
import base64
import glob
import html
import io
import pathlib
import urllib.parse

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).parent
FONTS = pathlib.Path("/tmp/fonts/cs")
PACE = 1.0            # 整段動態的快慢：所有時間乘上這個數

PAPER, CARD, INK, SUB, MUTE = "#F4F2EC", "#FBFAF6", "#16191E", "#434952", "#6C7078"
LINE, HAIR = "#CFC9BD", "#E2DDD2"
ACC, ACC_T, RED, RED_T, INK_T = "#0E6B4F", "#DCE7DF", "#B5381F", "#F0DCD4", "#E6E3DC"

# ───────── 資料（虛構）─────────
TOTAL0, AUTO0 = 300, 93                      # 2025 年底：流程總數、已自動化
ACT = [("單據辨識", 27, "3 月"), ("自動排程", 18, "6 月"), ("知識問答", 12, "10 月")]
SCOPE, SCOPE_WHEN = 20, "7 月"               # 2026 年中新納入的流程
PLAN = [("據點複製", 22, "Q1", 3), ("異常預警", 19, "Q2", 2), ("報表生成", 13, "Q3", 1)]
HOLD = 6                                     # 2027 預留可能延後的流程數
TARGET26 = 45

pct = lambda a, b: round(a / b * 100)


def columns():
    cols = []
    v = pct(AUTO0, TOTAL0)
    cols.append(dict(kind="total", grp="act", label="2025 年底", lo=0, hi=v, val=v, cnt=str(AUTO0), when="", ready=None))
    auto = AUTO0
    for name, n, when in ACT:
        d = pct(n, TOTAL0)
        cols.append(dict(kind="delta", grp="act", label=name, lo=v, hi=v + d, val=d, cnt=f"+{n}", when=when, ready=4))
        v += d
        auto += n
    total1 = TOTAL0 + SCOPE
    v26 = pct(auto, total1)
    cols.append(dict(kind="delta", grp="act", label="範圍擴大", lo=v26, hi=v, val=v26 - v, cnt="", when=SCOPE_WHEN, ready=None))
    cols.append(dict(kind="total", grp="act", label="2026 年底", lo=0, hi=v26, val=v26, cnt=str(auto), when="", ready=None))
    v = v26
    for name, n, when, ready in PLAN:
        d = pct(n, total1)
        cols.append(dict(kind="delta", grp="plan", label=name, lo=v, hi=v + d, val=d, cnt=f"+{n}", when=when, ready=ready))
        v += d
        auto += n
    d = pct(HOLD, total1)
    cols.append(dict(kind="delta", grp="plan", label="風險保留", lo=v - d, hi=v, val=-d, cnt=f"−{HOLD}", when="", ready=None))
    v -= d
    auto -= HOLD
    v27 = pct(auto, total1)
    assert v == v27, (v, v27)                # 橋的加總要等於用流程數算出來的比率
    cols.append(dict(kind="total", grp="plan", label="2027 目標", lo=0, hi=v27, val=v27, cnt=str(auto), when="", ready=None))
    return cols, dict(total0=TOTAL0, total1=total1, v25=cols[0]["val"], v26=v26, v27=v27,
                      act_up=sum(c["val"] for c in cols[1:4]), plan_up=sum(c["val"] for c in cols[6:9]),
                      scope=-cols[4]["val"], hold=-cols[9]["val"])


# ───────── 版面 ─────────
ML, MR = 96, 1824
PX0, PITCH, GAP, BW = 240, 94, 78, 58       # 圖的左緣、欄距、實績與規劃之間的空隙、長條寬
Y0, S = 812, 6.0                             # 零軸的位置、每個百分點幾個像素
YTOP = 392
ST0, ROWH = 866, 34                          # 資料列的上緣、列高
RX, RW = 1416, 408                           # 右欄

cx = lambda i: PX0 + PITCH * (i + 0.5) + (GAP if i >= 6 else 0)
yv = lambda v: Y0 - v * S


class Reg:
    """記下每一種字重用到哪些字，最後只把這些字包進頁面。"""
    def __init__(self):
        self.used = {}

    def __call__(self, fam, w, s):
        self.used.setdefault((fam, w), set()).update(s)
        return html.escape(s)


reg = Reg()
t4 = lambda s: reg("sans", 400, s)
t5 = lambda s: reg("sans", 500, s)
t7 = lambda s: reg("sans", 700, s)
n6 = lambda s: reg("num", 600, s)
n7 = lambda s: reg("num", 700, s)
n8 = lambda s: reg("num", 800, s)
serif = lambda s: reg("serif", 700, s)


def st(**kw):
    """把位置與時間寫成 style。d、u 是動態的延遲與長度（秒）。"""
    out = []
    for k, v in kw.items():
        if k in ("d", "u"):
            out.append(f"--{k}:{v * PACE:.2f}s")
        else:
            out.append(f"{k.replace('_', '-')}:{v:.1f}px" if isinstance(v, (int, float)) else f"{k.replace('_', '-')}:{v}")
    return ";".join(out)


def harvey(q):
    """四分圓：q 是填滿幾格（0 到 4）。"""
    if q == 4:
        return f'<svg class="cs-hv" viewBox="0 0 22 22"><circle cx="11" cy="11" r="9.2" fill="{INK}"/></svg>'
    import math
    a = 2 * math.pi * q / 4
    x, y = 11 + 9.2 * math.sin(a), 11 - 9.2 * math.cos(a)
    return (f'<svg class="cs-hv" viewBox="0 0 22 22"><circle cx="11" cy="11" r="9.2" fill="{PAPER}" stroke="{INK}" stroke-width="1.6"/>'
            f'<path d="M11,11 L11,1.8 A9.2,9.2 0 {1 if q > 2 else 0} 1 {x:.2f},{y:.2f} Z" fill="{INK}"/></svg>')


def build():
    cols, k = columns()
    H, svg, top = [], [], []                 # 一般的元素、線、最上層的元素
    T = {}

    # ── 頁首 ──
    H.append(f'<div class="cs-trk" style="left:{ML}px;top:46px"><i></i>{t5("山雀科技")}<b>{t5("營運數位化辦公室")}</b><em>{t4("2026 年度報告")}</em></div>')
    H.append(f'<div class="cs-trk cs-r" style="right:{1920 - MR}px;top:46px"><em>{t4("第三章")}</em><b>{t5("成果與規劃")}</b></div>')
    H.append(f'<h3 class="cs-ttl" style="left:{ML}px;top:104px">{serif("2026 年度成果與 2027 年規劃")}</h3>')
    H.append(f'<p class="cs-sub" style="left:{ML}px;top:186px">{t4("以流程自動化率說明：2025 年底的起點、2026 年各項目的增減，與 2027 年的目標")}</p>')
    svg.append(f'<line class="cs-l2" x1="{ML}" y1="86" x2="{MR}" y2="86"/>')
    svg.append(f'<line class="cs-l1" x1="{ML}" y1="250" x2="{MR}" y2="250"/>')
    svg.append(f'<line class="cs-l1" x1="1384" y1="274" x2="1384" y2="{ST0 + ROWH * 3}"/>')

    # ── 圖號、單位、圖例 ──
    H.append(f'<div class="cs-cap" style="left:{ML}px;top:272px"><b>{t7("圖 1")}</b>{t5("流程自動化率")}<sup>{n6("1")}</sup>{t5("（%）與各項目的增減（百分點）")}</div>')
    H.append(f'<div class="cs-lg" style="right:{1920 - 1352}px;top:274px">'
             f'<span><i class="cs-sw cs-b-pos"></i>{t4("實績")}</span><span><i class="cs-sw cs-b-ppos"></i>{t4("規劃")}</span>'
             f'<span><i class="cs-sw cs-b-neg"></i>{t4("減項")}</span><span><i class="cs-sw cs-dash"></i>{t4("年度目標")}</span></div>')

    # ── 規劃那一半的底、格線、零軸 ──
    px1 = PX0 + PITCH * 11 + GAP
    plan_x = PX0 + PITCH * 6 + GAP
    t = 0.2
    for v in (20, 40, 60):
        svg.append(f'<line class="cs-l1 cs-grid cs-fade" style="{st(d=t)}" x1="{PX0}" y1="{yv(v):.1f}" x2="{px1}" y2="{yv(v):.1f}"/>')
    for v in (0, 20, 40, 60):
        H.append(f'<div class="cs-tick cs-fade" style="{st(left=PX0 - 60, top=yv(v) - 13, d=t + 0.15)}">{n6(str(v))}</div>')
    svg.append(f'<path class="cs-l2 cs-draw" pathLength="1" style="{st(d=t, u=0.9)}" d="M{PX0},{Y0} H{px1}"/>')

    # ── 長條 ──
    t = 1.0
    bars, seq, run = {}, {"act": [], "plan": []}, {"act": 0, "plan": 0}
    for i, c in enumerate(cols):
        x = cx(i) - BW / 2
        neg = c["val"] < 0 and c["kind"] == "delta"
        typ = ("tot" if c["kind"] == "total" else "neg" if neg else "pos")
        if c["grp"] == "plan":
            typ = "p" + typ
        if i == 6:                           # 換到 2027：先停一下，底色先到
            t += 0.55
            H.insert(0, f'<div class="cs-plan cs-fade" style="{st(left=plan_x - 6, top=YTOP - 88, width=px1 - plan_x + 12, height=ST0 + ROWH * 3 - YTOP + 88 + 8, d=t, u=0.9)}"></div>')
            t += 0.5
        if c["kind"] == "delta":
            # 連接線：從上一根的頂端接過來
            lvl = c["hi"] if neg else c["lo"]
            xa = cx(i - 1) + BW / 2
            svg.append(f'<path class="cs-conn cs-draw" pathLength="1" style="{st(d=t, u=0.3)}" d="M{xa:.1f},{yv(lvl):.1f} H{x:.1f}"/>')
            tb, dur = t + 0.22, 0.7
            if not seq[c["grp"]]:
                T["g_" + c["grp"]] = t
            seq[c["grp"]].append(f'{(tb + 0.1) * PACE:.2f}:{0.6 * PACE:.2f}:{run[c["grp"]]}:{run[c["grp"]] + c["val"]}')
            run[c["grp"]] += c["val"]
        else:
            if i > 0:
                xa = cx(i - 1) + BW / 2
                svg.append(f'<path class="cs-conn cs-draw" pathLength="1" style="{st(d=t, u=0.3)}" d="M{xa:.1f},{yv(c["hi"]):.1f} H{x:.1f}"/>')
            tb, dur = t + (0.22 if i else 0), 1.05
        H.append(f'<div class="cs-bar cs-b-{typ} {"cs-dn" if neg else "cs-up"}" data-k="{i}" '
                 f'style="{st(left=x, top=yv(c["hi"]), width=BW, height=(c["hi"] - c["lo"]) * S, d=tb, u=dur)}"></div>')
        bars[i] = (tb, dur)
        # 數字標籤
        if c["kind"] == "total":
            H.append(f'<div class="cs-val cs-tv cs-fade" data-k="{i}" style="{st(left=cx(i) - PITCH / 2 - 10, top=yv(c["hi"]) - 58, width=PITCH + 20, d=tb, u=0.4)}">'
                     f'<span data-cs-n="{c["val"]}" data-cs-d="{tb * PACE:.2f}" data-cs-u="{dur * PACE:.2f}">{n8(str(c["val"]))}</span><small>{n7("%")}</small></div>')
        else:
            sign = "−" if neg else "+"
            ytxt = yv(c["lo"]) + 6 if neg else yv(c["hi"]) - 38
            H.append(f'<div class="cs-val cs-dv {"cs-neg" if neg else ""} cs-fade" data-k="{i}" style="{st(left=cx(i) - PITCH / 2, top=ytxt, width=PITCH, d=tb + 0.1, u=0.4)}">'
                     f'{n7(sign)}<span data-cs-n="{abs(c["val"])}" data-cs-d="{(tb + 0.1) * PACE:.2f}" data-cs-u="{0.6 * PACE:.2f}">{n7(str(abs(c["val"])))}</span></div>')
        # 欄名
        lab = t7(c["label"]) if c["kind"] == "total" else t5(c["label"])
        H.append(f'<div class="cs-lab {"cs-b" if c["kind"] == "total" else ""} cs-fade" data-k="{i}" style="{st(left=cx(i) - PITCH / 2 - 4, top=Y0 + 13, width=PITCH + 8, d=t, u=0.4)}">{lab}</div>')
        # 游標連動用的整欄底色與感應區
        H.insert(0, f'<div class="cs-band" data-k="{i}" style="{st(left=cx(i) - PITCH / 2, top=YTOP - 8, width=PITCH, height=ST0 + ROWH * 3 - YTOP + 8)}"></div>')
        top.append(f'<div class="cs-hit" data-k="{i}" style="{st(left=cx(i) - PITCH / 2, top=YTOP - 8, width=PITCH, height=ST0 + ROWH * 3 - YTOP + 8)}"></div>')
        t = tb + (dur if c["kind"] == "total" else 0.6)

        if i == 5:
            T["v26"] = bars[5]
            # 年度目標：一條虛線穿過 2026 年底那一根，伸到空隙裡
            yt = yv(TARGET26)
            H.append(f'<div class="cs-tgt cs-wipe" style="{st(left=cx(5) - BW / 2 - 12, top=yt - 1, width=BW + 12 + GAP - 40, d=t, u=0.6)}"></div>')
            H.append(f'<div class="cs-tgt cs-in cs-wipe" style="{st(left=cx(5) - BW / 2, top=yt - 1, width=BW, d=t + 0.08, u=0.35)}"></div>')
            H.append(f'<div class="cs-tgl cs-fade" style="{st(left=cx(5) + BW / 2 + 9, top=yt + 15, d=t + 0.4, u=0.4)}">{t4("目標")}<b>{n6(str(TARGET26))}</b></div>')
            T["tgt"] = t
            t += 0.8
    T["v27"] = bars[10]
    T["end27"] = t
    t += 0.5

    # ── 兩段的括線與合計 ──
    for (a, b, name, total, key) in ((1, 4, "2026 實績", k["v26"] - k["v25"], "act"), (6, 9, "2027 規劃", k["v27"] - k["v26"], "plan")):
        xa, xb, tb = cx(a) - BW / 2, cx(b) + BW / 2, T["g_" + key] - 0.1
        assert run[key] == total
        svg.append(f'<path class="cs-brk cs-draw" pathLength="1" style="{st(d=tb, u=0.7)}" d="M{xa:.1f},374 V364 H{xb:.1f} V374"/>')
        H.append(f'<div class="cs-brl cs-fade" style="{st(left=xa, top=306, width=xb - xa, d=tb + 0.2, u=0.5)}"><span>{t5(name)}</span>'
                 f'<b>{n8("+")}<span data-cs-seq="{"|".join(seq[key])}">{n8(str(total))}</span></b><span>{t5("個百分點")}</span></div>')

    # ── 資料列 ──
    rows = [("流程數（項）", "", lambda c: (n7 if c["kind"] == "total" else n6)(c["cnt"]) if c["cnt"] else ""),
            ("生效時間", "cs-tx", lambda c: (t5(c["when"]) if c["when"] else "")),
            ("準備度", "", lambda c: harvey(c["ready"]) if c["ready"] is not None else "")]
    for r, (name, cls, fn) in enumerate(rows):
        cells = [f'<span class="cs-rl">{t4(name)}{"<sup>" + n6("2") + "</sup>" if r == 2 else ""}</span>']
        for i, c in enumerate(cols):
            v = fn(c)
            cells.append(f'<span class="cs-cell {cls if v else "cs-nil"} {"cs-b" if c["kind"] == "total" else ""}" data-k="{i}" style="left:{cx(i) - PITCH / 2 - ML:.1f}px;width:{PITCH}px">{v or n6("–")}</span>')
        H.append(f'<div class="cs-row cs-wipe {"cs-last" if r == 2 else "cs-first" if r == 0 else ""}" style="{st(left=ML, top=ST0 + ROWH * r, width=px1 - ML, height=ROWH, d=t + r * 0.28, u=0.9)}">{"".join(cells)}</div>')
    t += 0.28 * 2 + 1.0

    # ── 右欄：兩個大數字 ──
    d26, u26 = T["v26"]
    H.append(f'<div class="cs-cap cs-fade" style="{st(left=RX, top=272, d=d26 - 0.2, u=0.5)}"><b>{t7("年底的自動化率")}</b></div>')
    d27, u27 = T["v27"]
    H.append(f'<div class="cs-big cs-fade" style="{st(left=RX, top=312, d=d26, u=0.4)}"><span class="cs-bl">{t4("2026 年底實績")}</span>'
             f'<span class="cs-bn"><span data-cs-n="{k["v26"]}" data-cs-d="{d26 * PACE:.2f}" data-cs-u="{u26 * PACE:.2f}">{n8(str(k["v26"]))}</span><small>{n8("%")}</small></span></div>')
    H.append(f'<div class="cs-bs cs-fade" style="{st(left=RX, top=452, d=T["tgt"] + 0.3, u=0.5)}">{t4("年度目標 " + str(TARGET26))}<b class="cs-chip">{t7("超出")}{n7(" +" + str(k["v26"] - TARGET26))}</b></div>')
    H.append(f'<div class="cs-big cs-pl cs-fade" style="{st(left=RX + 212, top=312, d=d27, u=0.4)}"><span class="cs-bl">{t4("2027 年底目標")}</span>'
             f'<span class="cs-bn"><span data-cs-n="{k["v27"]}" data-cs-d="{d27 * PACE:.2f}" data-cs-u="{u27 * PACE:.2f}">{n8(str(k["v27"]))}</span><small>{n8("%")}</small></span></div>')
    H.append(f'<div class="cs-bs cs-fade" style="{st(left=RX + 212, top=452, d=T["end27"] + 0.1, u=0.5)}">{t4("比 2026 年底")}<b class="cs-num">{n7("+" + str(k["v27"] - k["v26"]))}</b></div>')
    svg.append(f'<line class="cs-l1" x1="{RX}" y1="506" x2="{MR}" y2="506"/>')

    # ── 右欄：三段說明，對到圖上的 ①②③ ──
    H.append(f'<div class="cs-cap cs-fade" style="{st(left=RX, top=526, d=t - 0.2, u=0.5)}"><b>{t7("圖上的三個標記")}</b></div>')
    notes = [
        (5, (cx(5) + BW / 2 + GAP - 26, yv(TARGET26)), "實績超出年度目標",
         f"三項上線合計帶來 {k['act_up']} 個百分點，年底 {k['v26']}%，高於年初訂的 {TARGET26}%。"),
        (4, (cx(4), yv(cols[4]["hi"]) - 26), "唯一的減項來自範圍擴大",
         f"{SCOPE_WHEN}新納入 {SCOPE} 項流程，總數由 {k['total0']} 增為 {k['total1']} 項，比率因此少 {k['scope']} 個百分點。"),
        (9, (cx(9), yv(cols[9]["hi"]) - 26), "2027 年的目標已先扣掉風險",
         f"三項計畫合計 {k['plan_up']} 個百分點，先保留 {k['hold']} 個百分點給可能延後的項目。"),
    ]
    ny = 578
    for j, (col, (mx, my), head, body) in enumerate(notes):
        tn = t + j * 1.15
        H.append(f'<div class="cs-mk cs-pop" data-k="{col}" style="{st(left=mx - 13, top=my - 13, d=tn, u=0.45)}">{n7(str(j + 1))}</div>')
        H.append(f'<div class="cs-note cs-fade" data-k="{col}" data-note style="{st(left=RX, top=ny, width=RW, d=tn + 0.1, u=0.6)}">'
                 f'<i class="cs-mk">{n7(str(j + 1))}</i><h4>{t7(head)}</h4><p>{t4(body)}</p></div>')
        H.insert(0, f'<div class="cs-band cs-pulse" style="{st(left=cx(col) - PITCH / 2, top=YTOP - 8, width=PITCH, height=ST0 + ROWH * 3 - YTOP + 8, d=tn, u=1.5)}"></div>')
        ny += 132
    t += 1.15 * 2 + 1.0

    # ── 頁尾：註、來源、頁碼 ──
    svg.append(f'<line class="cs-l1" x1="{ML}" y1="990" x2="{MR}" y2="990"/>')
    hv = lambda q, s: f'<span class="cs-fh">{harvey(q)}{t4(s)}</span>'
    H.append(f'<div class="cs-ft" style="left:{ML}px;top:1001px"><p><b>{t5("註 1")}</b>{t4("自動化率＝已自動化的流程數 ÷ 流程總數。流程總數在 2025 年底是 " + str(k["total0"]) + " 項，2026 年 " + SCOPE_WHEN + "起是 " + str(k["total1"]) + " 項。")}'
             f'<b class="cs-g">{t5("註 2")}</b>{t4("準備度：")}{hv(4, "已上線")}{hv(3, "預算已核定")}{hv(2, "規格確認中")}{hv(1, "評估中")}</p>'
             f'<p>{t4("資料來源：營運數位化辦公室流程盤點，2026 年 11 月。本頁內容為虛構示範。")}</p></div>')
    H.append(f'<div class="cs-pg" style="right:{1920 - MR}px;top:1027px">{n6("12")}</div>')
    return H, svg, top, t


# ───────── 字型：只包用到的字 ─────────
def face(family, weight, files, chars):
    need = set(chars) - {" "}
    out, total = [], 0
    for f in files:
        if not need:
            break
        cm = TTFont(str(f)).getBestCmap()
        have = {c for c in need if ord(c) in cm}
        if not have:
            continue
        opt = subset.Options()
        opt.flavor = "woff2"
        opt.layout_features = ["kern", "tnum", "palt"]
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
        out.append(f'@font-face{{font-family:"{family}";font-weight:{weight};src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format("woff2");unicode-range:{rng}}}')
        need -= have
    assert not need, f"{family} {weight} 找不到：{need}"
    return out, total


def font_faces():
    faces, total = [], 0
    src = {
        "sans": ("CsSans", lambda w: sorted(glob.glob(str(FONTS / f"fontsource-noto-sans-tc-*/package/files/noto-sans-tc-*-{w}-normal.woff2")))),
        "serif": ("CsSerif", lambda w: sorted(glob.glob(str(FONTS / f"fontsource-noto-serif-tc-*/package/files/noto-serif-tc-*-{w}-normal.woff2")))),
        "num": ("CsNum", lambda w: sorted(glob.glob(str(FONTS / f"fontsource-archivo-*/package/files/archivo-latin*-{w}-normal.woff2")))),
    }
    for (fam, w), chars in sorted(reg.used.items()):
        name, files = src[fam]
        fs = files(w)
        assert fs, f"沒有字型檔：{fam} {w}（下載方式見檔頭）"
        out, n = face(name, w, fs, chars)
        faces += out
        total += n
    return "\n".join(faces), total


def hatch(color, bg, w=1.5):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="8" height="8"><rect width="8" height="8" fill="{bg}"/>'
         f'<path d="M-2,2 L2,-2 M-1,9 L9,-1 M6,10 L10,6" stroke="{color}" stroke-width="{w}"/></svg>')
    return "url(\"data:image/svg+xml," + urllib.parse.quote(s) + "\")"


CSS = """
/* 顧問報告：一頁一張圖，圖就是論證。內容為虛構。由 gen_cs.py 產生。 */
@FACES
.cs{position:absolute;inset:0;background:@PAPER;color:@INK;font-family:"CsSans","Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;font-weight:400;overflow:hidden;line-height:1.3;font-feature-settings:"palt" 0}
.cs *{box-sizing:border-box}
.cs>div,.cs>h3,.cs>p{position:absolute;margin:0}
.cs>svg{position:absolute;inset:0;width:1920px;height:1080px}
.cs-grain{opacity:.5;mix-blend-mode:multiply;pointer-events:none}
.cs-l1{stroke:@LINE;stroke-width:1;fill:none}
.cs-l2{stroke:@INK;stroke-width:2;fill:none}
.cs-grid{stroke:@HAIR}
.cs-conn{stroke:@INK;stroke-width:1;stroke-opacity:.55;fill:none}
.cs-brk{stroke:@INK;stroke-width:1.2;fill:none}
.cs b,.cs em,.cs i{font-style:normal}
.cs-trk{font-size:18px;font-weight:500;letter-spacing:.08em;color:@SUB;white-space:nowrap;display:flex;align-items:center}
.cs-trk i{width:10px;height:10px;background:@ACC;margin-right:14px}
.cs-trk b{font-weight:500;margin-left:18px;color:@INK}
.cs-trk em{margin-left:18px;padding-left:18px;border-left:1px solid @LINE;font-weight:400}
.cs-trk.cs-r em{margin:0 0 0 0;padding:0;border:0}
.cs-ttl{font-family:"CsSerif","Noto Serif TC","Songti TC",serif;font-weight:700;font-size:60px;line-height:72px;letter-spacing:.02em;white-space:nowrap}
.cs-sub{font-size:25px;line-height:36px;color:@SUB;white-space:nowrap}
.cs-cap{font-size:20px;font-weight:500;line-height:28px;white-space:nowrap}
.cs-cap b{font-weight:700;color:@ACC;letter-spacing:.06em;margin-right:16px}
.cs-cap b:only-child{margin:0}
.cs sup{font-family:"CsNum";font-weight:600;font-size:.62em;vertical-align:top;position:relative;top:-.25em;margin-left:2px;color:@SUB}
.cs-lg{display:flex;gap:26px;font-size:18px;color:@SUB;line-height:24px;white-space:nowrap}
.cs-lg span{display:flex;align-items:center;gap:9px}
.cs-sw{width:15px;height:15px;display:block}
.cs-sw.cs-dash{height:2px;width:31px;background:repeating-linear-gradient(90deg,@INK 0 7px,transparent 7px 12px)}
.cs-tick{width:48px;text-align:right;font:600 17px/26px "CsNum";color:@MUTE;font-variant-numeric:tabular-nums}
.cs-plan{background:@CARD;border-radius:8px;box-shadow:0 0 0 1px rgba(22,25,30,.05),0 2px 12px rgba(20,22,25,.04)}
.cs-bar{clip-path:inset(0 0 0 0)}
.cs-b-tot{background:@INK}
.cs-b-pos{background:@ACC}
.cs-b-neg{background:@RED}
.cs-b-ppos{background:@H_ACC;box-shadow:inset 0 0 0 1.5px @ACC}
.cs-b-pneg{background:@H_RED;box-shadow:inset 0 0 0 1.5px @RED}
.cs-b-ptot{background:@H_INK;box-shadow:inset 0 0 0 1.5px @INK}
.cs-val{text-align:center;font-family:"CsNum";font-variant-numeric:tabular-nums;white-space:nowrap}
.cs-tv{font-weight:800;font-size:46px;line-height:52px;letter-spacing:-.01em}
.cs-tv small{font-weight:700;font-size:23px;margin-left:2px}
.cs-dv{font-weight:700;font-size:27px;line-height:32px;color:@ACC}
.cs-dv.cs-neg{color:@RED}
.cs-lab{text-align:center;font-size:19px;font-weight:500;line-height:26px;white-space:nowrap}
.cs-lab.cs-b{font-weight:700}
.cs-tgt{height:2px;background:repeating-linear-gradient(90deg,@INK 0 7px,transparent 7px 12px)}
.cs-tgt.cs-in{background:repeating-linear-gradient(90deg,@PAPER 0 7px,transparent 7px 12px)}
.cs-tgl{font-size:17px;line-height:22px;color:@SUB;white-space:nowrap}
.cs-tgl b{font:600 17px/22px "CsNum";margin-left:5px;color:@INK}
.cs-brl{display:flex;justify-content:center;align-items:baseline;gap:12px;font-size:19px;font-weight:500;color:@SUB;white-space:nowrap;line-height:48px}
.cs-brl b{font:800 40px/48px "CsNum";color:@ACC;font-variant-numeric:tabular-nums;letter-spacing:-.01em}
.cs-row{border-top:1px solid @HAIR;font-size:19px;line-height:33px;white-space:nowrap}
.cs-row.cs-first{border-top-color:@LINE}
.cs-row.cs-last{border-bottom:1px solid @LINE;height:35px!important}
.cs-row>span{position:absolute;top:0;height:33px}
.cs-rl{left:0;font-size:18px;color:@SUB}
.cs-cell{text-align:center;font-family:"CsNum","CsSans";font-weight:600;font-variant-numeric:tabular-nums}
.cs-cell.cs-b{font-weight:700}
.cs-cell.cs-tx{font-family:"CsSans";font-weight:500}
.cs-cell.cs-nil{color:@LINE;font-weight:600}
.cs-hv{width:20px;height:20px;vertical-align:-4px}
.cs-big{display:flex;flex-direction:column;width:196px}
.cs-bl{font-size:19px;line-height:26px;color:@SUB}
.cs-bn{font:800 104px/104px "CsNum";letter-spacing:-.03em;font-variant-numeric:tabular-nums;margin-top:8px;white-space:nowrap}
.cs-bn small{font-size:42px;letter-spacing:0;margin-left:5px}
.cs-pl .cs-bn>span{color:transparent;background:@H_BIG;-webkit-background-clip:text;background-clip:text;-webkit-text-stroke:2px @INK;paint-order:stroke fill}
.cs-bs{font-size:18px;line-height:28px;color:@SUB;white-space:nowrap;display:flex;align-items:center}
.cs-chip{font-family:"CsNum","CsSans";font-weight:700;font-size:17px;line-height:26px;background:@ACC;color:#fff;border-radius:4px;padding:0 8px;margin-left:10px}
.cs-num{font:700 21px/28px "CsNum";color:@ACC;margin-left:8px}
.cs-mk{width:26px;height:26px;border-radius:50%;background:@INK;color:@PAPER;font:700 15px/26px "CsNum";text-align:center;box-shadow:0 0 0 3px @PAPER}
.cs-note{padding-left:42px}
.cs-note .cs-mk{position:absolute;left:0;top:3px;display:block;box-shadow:none}
.cs-note h4{margin:0;font-size:24px;font-weight:700;line-height:32px}
.cs-note p{margin:6px 0 0;font-size:20px;line-height:32px;color:@SUB}
.cs-ft{font-size:17px;line-height:26px;color:@SUB;white-space:nowrap}
.cs-ft p{margin:0}
.cs-ft b{font-weight:500;color:@INK;margin-right:10px}
.cs-ft b.cs-g{margin-left:36px}
.cs-fh{margin-right:16px}
.cs-fh .cs-hv{width:16px;height:16px;vertical-align:-2.5px;margin-right:6px}
.cs-pg{font:600 17px/26px "CsNum";color:@SUB}
.cs-band{background:@ACC;opacity:0;transition:opacity .25s}
.cs-hit{cursor:default}
/* 游標連動：這一欄亮，其餘退後 */
.cs [data-k]{transition:opacity .25s}
.cs.cs-focus [data-k]:not(.cs-hot):not(.cs-hit):not(.cs-band){opacity:.28}
.cs.cs-focus .cs-band.cs-hot{opacity:.07}
/* 動態：只在按下播放時跑；每個 keyframes 只寫起點，跑完就交還給平常的樣式 */
@keyframes cs-fade{from{opacity:0;transform:translateY(7px)}}
@keyframes cs-pop{from{opacity:0;transform:scale(.5)}}
@keyframes cs-up{from{clip-path:inset(100% 0 0 0)}}
@keyframes cs-dn{from{clip-path:inset(0 0 100% 0)}}
@keyframes cs-wipe{from{clip-path:inset(0 100% 0 0)}}
@keyframes cs-draw{from{stroke-dashoffset:1}}
@keyframes cs-pulse{0%{opacity:0}25%{opacity:.09}70%{opacity:.09}100%{opacity:0}}
.cs-wipe{clip-path:inset(0 0 0 0)}
.play .cs-fade{animation:cs-fade var(--u,.5s) cubic-bezier(.22,1,.36,1) var(--d) backwards}
.play .cs-pop{animation:cs-pop var(--u,.45s) cubic-bezier(.22,1,.36,1) var(--d) backwards}
.play .cs-bar.cs-up{animation:cs-up var(--u) cubic-bezier(.22,1,.36,1) var(--d) backwards}
.play .cs-bar.cs-dn{animation:cs-dn var(--u) cubic-bezier(.22,1,.36,1) var(--d) backwards}
.play .cs-wipe{animation:cs-wipe var(--u) cubic-bezier(.3,.6,.2,1) var(--d) backwards}
.play .cs-draw{stroke-dasharray:1;animation:cs-draw var(--u) cubic-bezier(.4,0,.2,1) var(--d) backwards}
.play .cs-pulse{animation:cs-pulse var(--u) ease-in-out var(--d) backwards}
"""

GRAIN = ('<svg class="cs-grain" viewBox="0 0 1920 1080" aria-hidden="true"><filter id="cs-gr" x="0" y="0" width="100%" height="100%">'
         '<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7"/>'
         '<feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.42  0 0 0 0 0.36  0 0 0 -0.9 0.62"/></filter>'
         '<rect width="1920" height="1080" filter="url(#cs-gr)"/></svg>')

JS = """
<script>
(function(){
  var root = document.getElementById('cs-root'); if (!root) return;
  /* 游標連動 */
  function hot(k){
    root.querySelectorAll('.cs-hot').forEach(function(e){ e.classList.remove('cs-hot'); });
    if (k == null) { root.classList.remove('cs-focus'); return; }
    root.classList.add('cs-focus');
    root.querySelectorAll('[data-k="' + k + '"]').forEach(function(e){ e.classList.add('cs-hot'); });
  }
  root.querySelectorAll('.cs-hit,[data-note]').forEach(function(e){
    e.addEventListener('pointerenter', function(){ hot(e.dataset.k); });
    e.addEventListener('pointerleave', function(){ hot(null); });
  });
  /* 數字跟著長條數上去：跟長條用同一條緩動 */
  var nums = [].slice.call(root.querySelectorAll('[data-cs-n],[data-cs-seq]')), raf = 0;
  function ease(x){ return 1 - Math.pow(1 - x, 4); }
  function run(){
    cancelAnimationFrame(raf);
    if (window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches) return;
    var t0 = performance.now();
    var items = nums.map(function(e){
      var segs = e.dataset.csSeq ? e.dataset.csSeq.split('|').map(function(p){ p = p.split(':'); return {d:p[0] * 1000, u:p[1] * 1000, a:+p[2], b:+p[3]}; })
                                 : [{d:e.dataset.csD * 1000, u:e.dataset.csU * 1000, a:0, b:+e.dataset.csN}];
      return {e:e, segs:segs, last:segs[segs.length - 1].b};
    });
    var end = Math.max.apply(null, items.map(function(i){ var g = i.segs[i.segs.length - 1]; return g.d + g.u; }));
    (function tick(now){
      var t = now - t0;
      items.forEach(function(i){
        var v = i.segs[0].a;
        i.segs.forEach(function(g){ if (t >= g.d) v = g.a + (g.b - g.a) * ease(Math.min(1, (t - g.d) / g.u)); });
        i.e.textContent = Math.round(v);
      });
      if (t < end + 50) raf = requestAnimationFrame(tick);
      else items.forEach(function(i){ i.e.textContent = i.last; });
    })(t0);
  }
  var sc = root.closest('.scale');
  if (sc && window.MutationObserver) {
    new MutationObserver(function(){ if (sc.classList.contains('play')) run(); }).observe(sc, {attributes:true, attributeFilter:['class']});
  }
})();
</script>
"""


def main():
    H, svg, top, total = build()
    faces, nbytes = font_faces()
    css = CSS
    for key, val in (("@FACES", faces), ("@PAPER", PAPER), ("@CARD", CARD), ("@INK", INK), ("@SUB", SUB), ("@MUTE", MUTE),
                     ("@LINE", LINE), ("@HAIR", HAIR), ("@H_ACC", hatch(ACC, ACC_T)), ("@H_RED", hatch(RED, RED_T)),
                     ("@H_INK", hatch(INK, INK_T, 1.3)), ("@H_BIG", hatch(INK, PAPER, 1.1)), ("@ACC", ACC), ("@RED", RED)):
        css = css.replace(key, val)
    out = ["<style>" + css + "</style>", '<div class="cs" id="cs-root">', GRAIN,
           *[h for h in H if 'class="cs-plan' in h or 'class="cs-band' in h],
           '<svg viewBox="0 0 1920 1080" aria-hidden="true">', *svg, "</svg>",
           *[h for h in H if not ('class="cs-plan' in h or 'class="cs-band' in h)], *top, "</div>", JS]
    (HERE / "cs.html").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"cs.html：動態 {total * PACE:.1f} 秒，字型 {nbytes} bytes，檔案 {len(chr(10).join(out).encode()) // 1024} KB")


if __name__ == "__main__":
    main()
