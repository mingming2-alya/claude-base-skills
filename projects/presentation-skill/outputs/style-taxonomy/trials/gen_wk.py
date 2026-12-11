#!/usr/bin/env python3
"""產生 wk.html：日常工作款的招牌頁（2026-12-11，第一批的第二張；不派獨立審查，使用者自己看）。

題目：每週專案進度總覽（虛構的「山雀科技 數位專案室」W50 週會，七個專案）。
原本的媒材是部門週會的進度儀表板（便當格）：一格一個專案，主管三秒看懂誰照進度、誰要拍板。

這是第二版。第一版（格子面積＝人天、淡綠／深綠兩套）她的回覆：
  「質感不夠精緻」「每個卡片的寬度怎麼決定的？要有邏輯」「怎麼不靠額外文字描述，卻能讓人知道面積等於人天？」
  「顏色不要定下，真正做簡報再問 user 配色」。表單裡她選了「寬＝週數、高＝人數」，
  質感最不夠的是：格子像儀表板模板、填色太平、字與數字、細節與收邊；高級的方向是「Apple／Linear 的產品介面」。

日常工作款的講究（做的時候逐條對照）：
  1. 便當格本身就是圖，而且格子的大小有邏輯、不用文字解釋：
     整個便當格是一張「人 × 週」的方格（43 週寬、9 人高）。每個專案佔幾欄＝做幾週、佔幾列＝幾個人，
     所以面積就是人週。格子左邊緣每一列一個人形、格子裡每一週一條很淡的直線，起訖日期寫在底邊的兩個角，
     看得出來「一列一個人、一欄一週」，不用寫「面積＝人週」。程式檢查七個專案剛好鋪滿這張方格、不重疊。
  2. 整格就是一條進度條：由左往右填到完成度；本週多做的是一段亮色；字畫兩份，填色走過的字變色。
     完成度的大數字站在上週的前緣（夠寬就靠在前緣裡面，不夠寬就站在前緣右邊），本週推進的量寫在數字底下。
  3. 「照不照進度」是畫出來的：每格一條點線＝今天該到的進度（照起訖日期線性算）。
     前緣在點線左邊的，中間補上紅斜線，寫落後幾個百分點、約幾人週。只有落後的那一格有 A／B 決策。
  4. 頁首那條細線就是整體的進度條（人週加權），整體的數字固定在它最後的前緣旁邊。
  5. 顏色不寫死（使用者 2026-12-11 的決定：真正做簡報時再問配色）。結構是：一個主色＝進度（淡的填色、亮的本週、深的前緣），
     一個警示色＝落後，其餘是中性的底、面、墨。頁面上的綠與陶磚紅只是示範。
  6. 質感照 Apple／Linear 的產品介面（她選的方向）：大量留白、極細的線、柔和的層次、克制的顏色。
     三種做法給她挑（WK_TREAT）：float 浮起的面（白色的面、髮絲邊、很柔的層次陰影、填色帶一點光）；
     sheet 一張紙上的方格（沒有陰影，整張人 × 週的方格線鋪在紙上，專案是方格上的一塊）；
     solid 實心填色（填色用深的主色、字反白，面與線同 float）。
     不論哪一種：填色不是平的（上淡下深、前緣有一點光暈、方格線透出來）；前緣 2px 實線；點線頂上一個小圓點。
  7. 字：中文思源黑體（標題 700、名稱 600 的感覺用 700、說明 500），數字用 Inter（600，字距收緊、% 小一號用淺色）。
     字一律 20px 以上（來源一行 19px）。每格最多兩層字：專案名＋下一個里程碑；數字一組。
  8. 頁面標題寫「這一頁是什麼」：「W50 專案進度總覽」；結論寫在標題下面那一行（帶數字）。
  9. 動態俐落快停：格子依閱讀順序落下 → 所有格子一起填到上週 → 本週那一段補上、數字跟著數、頁首整體一起前進 →
     點線落下、落後的那一段補上紅斜線 → 其他格退到後面，只亮要拍板的那一格，A、B 一行一行出來 → 全部亮回來。
 10. 換頁用「圖直接變形成另一種圖」：同一批方塊搬到日曆上排成甘特圖，高度仍然是人數、寬度仍然是週數（換了比例尺），
     所以每一塊的面積意思不變；每格的點線移到「今天」，七條連成一直線；落後的那一條後面多一段紅虛線框＝不加人延到哪天。
     做法是格子帶著兩頁的位置與方格大小（--cw、--rh 用 @property 註冊，可以補間），換頁只切一個 class。

這一頁是最精緻的做法（招牌頁＝最精緻）。簡單版可以省的：字的變色（改成字都放在填色外面）、人形與方格線
（改成格子角落寫「5 人・26 週」）、光暈與漸層、數字跟著數、聚焦時其他格退後、換頁的變形（改成淡入淡出）。
不能省的：格子寬＝週數、高＝人數、整格就是進度條、上週與本週分開、今天該到的點線與落後的紅斜線、加總對得起來。

走過的彎路：
  第一版（她看過）：
  - 格子面積＝人天，但寬與高各自沒有意思，是解方程式解出來的；頁尾要寫「格子大小＝人天」才看得懂。
    她問「寬度怎麼決定的？要有邏輯」「怎麼不靠額外文字就知道面積等於人天」。改成人 × 週的方格。
    教訓：面積要有意思，最好寬與高各自有意思，而且畫得出單位（人形、週線），讀的人自己數得出來。
  - 白卡片＋細邊＋陰影＋圓角，她說像儀表板模板；淡綠與亮綠兩塊平的色塊，她說太平。
  第一版自己看的三輪：
  - 深綠填色太重（佔頁面一半以上），改淡綠；她後來說顏色不要定，做簡報時再問。
  - 點線不再穿過專案名與數字；大數字靠在上週的前緣；結束的專案不畫點線；
    頁首整體數字固定位置、不壓過副標；下一頁「100%」移進長條；換頁時標題空白的時間縮短。

字型：Noto Sans TC、Inter（都是 SIL Open Font License 1.1），取用到的字做成子集包在頁面裡。
字型檔不放進 repo，執行前先下載：
  mkdir -p /tmp/fonts/wk && cd /tmp/fonts/wk && npm pack @fontsource/inter @fontsource/noto-sans-tc \
    && for f in *.tgz; do d=${f%.tgz}; mkdir -p $d && tar xzf $f -C $d; done

執行：python3 gen_wk.py（需要 fonttools、brotli）；WK_TREAT=float｜sheet｜solid 換質感（預設 float）。
"""
import base64
import datetime as dt
import glob
import html
import io
import math
import os
import pathlib
import urllib.parse

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).parent
FONTS = pathlib.Path("/tmp/fonts/wk")
PACE = 1.0
TREAT = os.environ.get("WK_TREAT", "float")
OUT = os.environ.get("WK_OUT", "wk.html")

# ───────── 用色：只有結構是固定的，色碼是示範（做簡報時問）─────────
C = dict(
    CANVAS="#F3F5F7", SURF="#FFFFFF", LINE="rgba(15,23,42,.08)", GRID="rgba(15,23,42,.055)",
    INK="#0F1729", SUB="#3D4757", MUTE="#6B7585",
    TINT_A="#E6F4EE", TINT_B="#D2EBDF", BAND_A="#3FBF8A", BAND_B="#25A06F", EDGE="#0E7A57", GLOW="rgba(37,160,111,.22)",
    ON_TINT="#0B5A40", ON_TINT_SUB="#167252", ACC_T="#0E7A57",
    RISK="#C2410C", RISK_T="#A3330A", RISK_BG="#FFF4ED", RISK_LN="#F2C9B3",
)
if TREAT == "solid":
    C.update(TINT_A="#138A62", TINT_B="#0C6B4B", BAND_A="#3FCB92", BAND_B="#27B07A", EDGE="#B6F2D6", GLOW="rgba(182,242,214,.25)",
             ON_TINT="#FFFFFF", ON_TINT_SUB="#C4F1DC")
if TREAT == "sheet":
    C.update(CANVAS="#FCFCFD", SURF="transparent", LINE="rgba(15,23,42,.16)", GRID="rgba(15,23,42,.07)")

# ───────── 資料（虛構）─────────
TODAY = dt.date(2026, 12, 11)
D = lambda s: dt.date.fromisoformat(s)
# 代號、名稱、人數、週數、開始、上週%、本週%、下一個里程碑、在方格上的位置（第幾列、第幾欄，從 0 起算）
PROJ = [
    ("sch", "排程系統升級", 5, 26, "2026-09-14", 33, 36, "12/18 整合測試", (0, 0)),
    ("kb", "客服知識庫", 3, 17, "2026-09-21", 67, 74, "12/22 試營運", (0, 26)),
    ("rpt", "報表自動化", 2, 17, "2026-08-17", 92, 100, "12/8 已上線", (3, 26)),
    ("ocr", "單據辨識二期", 4, 18, "2026-10-12", 45, 52, "1/6 第二批供應商", (5, 0)),
    ("sign", "行動簽核", 4, 13, "2026-11-09", 28, 37, "1/12 兩個據點試點", (5, 18)),
    ("poc", "異常預警 POC", 2, 12, "2026-11-23", 12, 24, "1/8 展示", (5, 31)),
    ("mtg", "會議紀錄摘要", 2, 12, "2026-10-26", 49, 57, "12/23 內部試用", (7, 31)),
]
COLS, ROWS = 43, 9
TOL = 2                                       # 落後 2 個百分點以內算照進度


def story():
    ps = []
    for key, name, ppl, wks, s, lw, tw, nxt, (r0, c0) in PROJ:
        s = D(s)
        e = s + dt.timedelta(weeks=wks)
        plan = min(1.0, (TODAY - s).days / (e - s).days) * 100
        ps.append(dict(key=key, name=name, ppl=ppl, wks=wks, s=s, e=e, lw=lw, tw=tw, nxt=nxt, r0=r0, c0=c0,
                       pw=ppl * wks, plan=plan, behind=round(plan) - tw if tw < round(plan) - TOL else 0))
    # 七個專案剛好鋪滿 43 週 × 9 人的方格、不重疊
    cells = set()
    for p in ps:
        for r in range(p["r0"], p["r0"] + p["ppl"]):
            for c in range(p["c0"], p["c0"] + p["wks"]):
                assert (r, c) not in cells, p["key"]
                cells.add((r, c))
    assert len(cells) == COLS * ROWS
    total = sum(p["pw"] for p in ps)
    o_lw = round(sum(p["pw"] * p["lw"] for p in ps) / total)
    o_tw = round(sum(p["pw"] * p["tw"] for p in ps) / total)
    risk = [p for p in ps if p["behind"]]
    assert len(risk) == 1 and risk[0]["key"] == "sch", [p["key"] for p in risk]
    r = risk[0]
    r["behind_pw"] = round(r["behind"] / 100 * r["pw"])
    rate = 100 / (r["e"] - r["s"]).days           # 照原本計畫的速度，剩下的做完要幾天（取那一週的星期五）
    late = TODAY + dt.timedelta(days=math.ceil((100 - r["tw"]) / rate))
    late += dt.timedelta(days=(4 - late.weekday()) % 7)
    r["late"] = late
    assert late == dt.date(2027, 4, 9), late
    return dict(ps=ps, total=total, o_lw=o_lw, o_tw=o_tw, risk=r)


# ───────── 版面 ─────────
ML, MR = 96, 1824
CT, CB, G = 276, 1004, 12                    # 便當格的上下緣、格與格的間距
CW = (MR - ML + G) / COLS                    # 一週幾像素（含間距）
RH = (CB - CT + G) / ROWS                    # 一個人幾像素（含間距）
# 下一頁：甘特圖（同樣是寬＝週、高＝人，換一個比例尺）
AX0, AX1 = D("2026-08-10"), D("2027-04-30")
CW2 = (MR - ML) / ((AX1 - AX0).days / 7)
XD = lambda d: ML + (d - AX0).days / 7 * CW2
LANE0, LANE1, G2 = 318, 966, 10
TALL = 220                                    # 比這個高的格子，數字放在下面；比較矮的放在上面


class Reg:
    def __init__(self):
        self.used = {}

    def __call__(self, fam, w, s):
        self.used.setdefault((fam, w), set()).update(s)
        return html.escape(s)


reg = Reg()
t4 = lambda s: reg("sans", 400, s)
t5 = lambda s: reg("sans", 500, s)
t7 = lambda s: reg("sans", 700, s)
n4 = lambda s: reg("num", 400, s)
n5 = lambda s: reg("num", 500, s)
n6 = lambda s: reg("num", 600, s)


def tw(var, *segs):
    """動態：var 是 CSS 變數名或 text；segs 是 (開始秒, 長度秒, 起, 迄, 曲線)。"""
    return f'data-wk-tw="{var}~' + "|".join(f"{d * PACE:.2f}:{u * PACE:.2f}:{a}:{b}:{e}" for d, u, a, b, e in segs) + '"'


def tw_(s, fs):
    """估中文混英數字串的寬度。"""
    return sum(fs if ord(ch) > 0x2E80 else fs * 0.56 for ch in s)


def numw(n, fs):
    return len(str(n)) * 0.62 * fs + 0.4 * fs * 0.7 + 4


PERSON = ('<svg class="wk-pp" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="5" r="3.1"/>'
          '<path d="M2.2 15c.4-3.4 2.8-5.4 5.8-5.4s5.4 2 5.8 5.4z"/></svg>')


def build():
    k = story()
    ps = k["ps"]
    order = sorted(ps, key=lambda p: (p["r0"] >= 5, p["c0"], p["r0"]))      # 閱讀順序：上面一列左到右，再下面一列
    idx = {p["key"]: i for i, p in enumerate(order)}
    p2 = sorted(ps, key=lambda p: p["s"])
    rh2 = (LANE1 - LANE0 + G2) / sum(p["ppl"] for p in ps)
    y = LANE0
    for p in p2:
        p["y2"], p["h2"] = y, p["ppl"] * rh2 - G2
        y += p["ppl"] * rh2
    els, back = [], []
    n6("0123456789"), n5("0123456789")

    T_IN, T_FILL, T_WEEK, T_PLAN, T_FOCUS = 0.45, 1.25, 2.6, 3.4, 4.55

    for p in ps:
        i = idx[p["key"]]
        x, yy = ML + p["c0"] * CW, CT + p["r0"] * RH
        w, h = p["wks"] * CW - G, p["ppl"] * RH - G
        x2, w2 = XD(p["s"]), p["wks"] * CW2 - 4
        tall = h >= TALL
        fs = 84 if tall else 56
        nwid = numw(p["tw"], fs)
        text_end = 52 + max(tw_(p["name"], 26), tw_("→ " + p["nxt"], 20))
        lo = 52 if tall else text_end + 28                     # 數字最左可以到哪裡
        inside = p["lw"] / 100 * w - 20 - nwid >= lo
        risk = p is k["risk"]
        tfill, tweek = T_FILL + 0.07 * i, T_WEEK + 0.06 * i
        segs = [(tfill, 1.05, 0, p["lw"], "o3"), (tweek, 0.55, p["lw"], p["tw"], "o4")]
        style = (f"left:{x:.1f}px;top:{yy:.1f}px;width:{w:.1f}px;height:{h:.1f}px;"
                 f"--f:{p['tw']};--lw:{p['lw']};--pl:{p['plan']:.2f};--nm:{lo + nwid:.0f}px;--no:{lo:.0f}px;"
                 f"--cw:{CW:.2f}px;--rh:{RH:.2f}px;--plt:{96 if tall else 92}px;--plb:{fs * 0.92 + 30 + 14 + 46 if tall else 40:.0f}px;"
                 f"--x2:{x2:.1f}px;--y2:{p['y2']:.1f}px;--w2:{w2:.1f}px;--h2:{p['h2']:.1f}px;--cw2:{CW2:.2f}px;--rh2:{rh2:.2f}px;"
                 f"--md:{0.04 * p2.index(p):.2f}s;--di:{T_IN + 0.09 * i:.2f}s")
        cls = "wk-card" + (" wk-risk" if risk else " wk-dim") + (" wk-tall" if tall else " wk-short")
        done = p["tw"] >= 100

        def content():
            c = [f'<div class="wk-ppl">{PERSON * p["ppl"]}</div>',
                 f'<div class="wk-nm">{t7(p["name"])}</div>',
                 f'<div class="wk-sb wk-p1">{t5(("✓ " if done else "→ ") + p["nxt"])}</div>',
                 f'<div class="wk-dt wk-p1" style="left:52px">{n5(f"{p["s"].month}/{p["s"].day}")}</div>',
                 f'<div class="wk-dt wk-p1" style="right:18px">{n5(f"{p["e"].month}/{p["e"].day}")}</div>',
                 f'<div class="wk-nb {"in" if inside else "out"} wk-p1" style="--fs:{fs}px">'
                 f'<span class="wk-n"><span {tw("text", *segs)}>{n6(str(p["tw"]))}</span><small>{n5("%")}</small></span>'
                 f'<span class="wk-wk wk-late" style="--d:{tweek + 0.25:.2f}s">{t5("本週 ")}<b>{n6("+" + str(p["tw"] - p["lw"]))}</b></span></div>']
            if risk:
                gx = p["plan"] / 100 * w
                lt = k["risk"]["late"]
                c.append(f'<div class="wk-dc wk-p1" style="left:{gx + 44:.0f}px">'
                         f'<span class="wk-pill wk-late" style="--d:{T_FOCUS + 0.2:.2f}s">{t7("要拍板")}</span>'
                         f'<span class="wk-op wk-late" style="--d:{T_FOCUS + 0.5:.2f}s"><b>{n6("A")}</b>{t5("加派 2 人，3/15 如期上線")}<em>{t7("建議")}</em></span>'
                         f'<span class="wk-op wk-late" style="--d:{T_FOCUS + 0.8:.2f}s"><b>{n6("B")}</b>{t5(f"人力不變，延到 {lt.month}/{lt.day}")}</span></div>')
            return "".join(c)

        pl = "" if p["plan"] >= 95 and done else f'<i class="wk-pl wk-late" style="--d:{T_PLAN + 0.05 * i:.2f}s"></i>'
        gap = ""
        if risk:
            gap = (f'<i class="wk-gap wk-late" style="--d:{T_PLAN + 0.35:.2f}s"></i>'
                   f'<div class="wk-gl wk-p1 wk-late" style="--d:{T_PLAN + 0.55:.2f}s"><b>{t7("落後 " + str(p["behind"]))}</b>'
                   f'<span>{t5("約 " + str(p["behind_pw"]) + " 人週")}</span></div>')
        base = f'<div class="wk-base"><i class="wk-grid"></i>{gap}{pl}{content()}</div>'
        fill = (f'<div class="wk-fill"><i class="wk-grid"></i><i class="wk-glow"></i><i class="wk-bd"></i>{pl}'
                f'{content()}<i class="wk-fe"></i></div>')
        els.append(f'<div class="{cls}" style="{style}" {tw("--f", *segs)}>{base}{fill}</div>')

        # 下一頁：長條後面的完成度（落後的那一條後面多一段「不加人的話」）
        if risk:
            xl = XD(k["risk"]["late"])
            lt = k["risk"]["late"]
            back.append(f'<div class="wk-ext wk-p2o" style="left:{x2 + w2 + 8:.1f}px;top:{p["y2"]:.1f}px;width:{xl - x2 - w2 - 8:.1f}px;height:{p["h2"]:.1f}px">'
                        f'<span>{t5(f"延到 {lt.month}/{lt.day}")}</span></div>')
            lx, inn = xl + 16, False
        else:
            inn = done
            lx = x2 + w2 - 18 if inn else x2 + w2 + 16
        els.append(f'<div class="wk-p2n wk-p2o{" wk-p2in" if inn else ""}" style="left:{lx:.1f}px;top:{p["y2"] + p["h2"] / 2 - 16:.1f}px">{n6(str(p["tw"]))}<small>{n5("%")}</small></div>')

    # ── 頁首 ──
    r = k["risk"]
    els.append(f'<div class="wk-nav wk-fade" style="left:{ML}px;top:40px;--d:0s"><span class="on">{t7("專案進度")}</span><span>{t5("待決事項")}</span><span>{t5("下週重點")}</span></div>')
    els.append(f'<div class="wk-wkp wk-fade" style="right:{1920 - MR}px;top:40px;--d:0s">{t5("山雀科技 數位專案室")}<b>{n6("W50")}<i></i>{n5("12/7 – 12/11")}</b></div>')
    els.append(f'<h3 class="wk-ttl wk-fade wk-p1" style="left:{ML}px;top:106px;--d:.1s">{t7("W50 專案進度總覽")}</h3>')
    els.append(f'<h3 class="wk-ttl wk-p2o" style="left:{ML}px;top:106px">{t7("W50 各專案時程")}</h3>')
    sub1 = f'{len(ps)} 個專案、{k["total"]} 人週：{len(ps) - 1} 個照進度，{r["name"]}落後 {r["behind"]} 個百分點，要拍板'
    sub2 = f'點線是今天該到的進度：{r["name"]}還差 {r["behind"]} 個百分點，不加人要延到 {r["late"].month}/{r["late"].day}'
    els.append(f'<p class="wk-sub wk-fade wk-p1" style="left:{ML}px;top:188px;--d:.25s">{t4(sub1)}</p>')
    els.append(f'<p class="wk-sub wk-p2o" style="left:{ML}px;top:188px">{t4(sub2)}</p>')

    # ── 頁首的整體進度條 ──
    osegs = [(T_FILL, 1.1, 0, k["o_lw"], "o3"), (T_WEEK, 0.55, k["o_lw"], k["o_tw"], "o4")]
    els.append(f'<div class="wk-ob" style="left:{ML}px;top:248px;width:{MR - ML}px;--f:{k["o_tw"]};--fx:{k["o_tw"]};--lw:{k["o_lw"]}" {tw("--f", *osegs)}>'
               f'<i class="wk-obt wk-fade" style="--d:.3s"></i><i class="wk-obd"></i><i class="wk-obw"></i><i class="wk-obf"></i>'
               f'<div class="wk-on"><span class="wk-onn"><span {tw("text", *osegs)}>{n6(str(k["o_tw"]))}</span><small>{n5("%")}</small></span>'
               f'<span class="wk-onl">{t5("整體完成")}<b class="wk-late" style="--d:{T_WEEK + 0.3:.2f}s">{t5("本週 ")}{n6("+" + str(k["o_tw"] - k["o_lw"]))}</b></span></div></div>')

    # ── 一張紙上的方格（sheet）：整片人 × 週的方格線，線落在格與格的間距正中間 ──
    if TREAT == "sheet":
        back.insert(0, f'<i class="wk-lat wk-p1" style="left:{ML - G / 2:.1f}px;top:{CT - G / 2:.1f}px;width:{MR - ML + G:.1f}px;height:{CB - CT + G:.1f}px"></i>')

    # ── 下一頁：月份、格線、今天（畫在長條後面，所以穿過長條時看到的是每條自己的點線）──
    m = dt.date(2026, 9, 1)
    while m <= AX1:
        xm = XD(m)
        back.append(f'<div class="wk-mg wk-p2o" style="left:{xm:.1f}px;top:{LANE0 - 18}px;height:{LANE1 - LANE0 + 36}px"></div>')
        back.append(f'<div class="wk-ml wk-p2o" style="left:{xm + 10:.1f}px;top:{LANE0 - 50}px">{t5(f"{m.month} 月" if m.month != 1 else "2027 年 1 月")}</div>')
        m = dt.date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    xt = XD(TODAY)
    back.append(f'<div class="wk-td wk-p2o" style="left:{xt - 1:.1f}px;top:{LANE0 - 30}px;height:{LANE1 - LANE0 + 50}px"></div>')
    back.append(f'<div class="wk-tdl wk-p2o" style="left:{xt:.1f}px;top:{LANE1 + 26}px">{t7("今天 ")}{n6("12/11")}</div>')

    # ── 頁尾：怎麼讀、來源、頁碼 ──
    key1 = (f'<span><i class="k-ok"></i>{t5("已完成")}</span><span><i class="k-wk"></i>{t5("本週做的")}</span>'
            f'<span><i class="k-pl"></i>{t5("今天該到的進度")}</span><span><i class="k-gap"></i>{t5("落後")}</span>')
    key2 = key1.replace(f'<span><i class="k-gap"></i>{t5("落後")}</span>', f'<span><i class="k-ext"></i>{t5("不加人的話")}</span>')
    els.append(f'<div class="wk-key wk-fade wk-p1" style="left:{ML}px;top:1032px;--d:.5s">{key1}</div>')
    els.append(f'<div class="wk-key wk-p2o" style="left:{ML}px;top:1032px">{key2}</div>')
    els.append(f'<div class="wk-src wk-fade" style="right:{1920 - MR + 48}px;top:1033px;--d:.5s">{t4("資料來源：專案管理系統，2026-12-11 更新。內容為虛構示範。")}</div>')
    els.append(f'<div class="wk-src wk-fade" style="right:{1920 - MR}px;top:1033px;--d:.5s">{n5("5")}</div>')
    return back + els, k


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
        opt.layout_features = ["kern", "tnum", "palt", "cv11", "ss01"]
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
        "sans": ("WkSans", lambda w: sorted(glob.glob(str(FONTS / f"fontsource-noto-sans-tc-*/package/files/noto-sans-tc-*-{w}-normal.woff2")))),
        "num": ("WkNum", lambda w: sorted(glob.glob(str(FONTS / f"fontsource-inter-*/package/files/inter-latin-{w}-normal.woff2")))),
    }
    for (fam, w), chars in sorted(reg.used.items()):
        name, files = src[fam]
        fs = files(w)
        assert fs, f"沒有字型檔：{fam} {w}（下載方式見檔頭）"
        out, n = face(name, w, fs, chars)
        faces += out
        total += n
    return "\n".join(faces), total


def hatch(color, bg, w=1.0, n=6):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{n}" height="{n}"><rect width="{n}" height="{n}" fill="{bg}"/>'
         f'<path d="M{-n / 4},{n / 4} L{n / 4},{-n / 4} M-1,{n + 1} L{n + 1},-1 M{n * 3 / 4},{n * 5 / 4} L{n * 5 / 4},{n * 3 / 4}" stroke="{color}" stroke-width="{w}"/></svg>')
    return "url(\"data:image/svg+xml," + urllib.parse.quote(s) + "\")"


CSS = """
/* 日常工作款：便當格是一張「人 × 週」的方格，格子寬＝週數、高＝人數，整格是進度條。內容為虛構。由 gen_wk.py 產生。 */
@FACES
@property --cw{syntax:'<length>';inherits:true;initial-value:40px}
@property --rh{syntax:'<length>';inherits:true;initial-value:80px}
.wk{position:absolute;inset:0;color:@INK;font-family:"WkSans","Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;font-weight:400;line-height:1.3;overflow:hidden;
  background:radial-gradient(1600px 700px at 30% -10%,rgba(255,255,255,.9),transparent 60%),@CANVAS;--ez:cubic-bezier(.45,0,.12,1)}
.wk *{box-sizing:border-box}
.wk>div,.wk>h3,.wk>p,.wk>i{position:absolute;margin:0}
.wk>i{display:block}
.wk b,.wk em,.wk i,.wk small{font-style:normal}
/* 頁首 */
.wk-nav{display:flex;gap:2px;padding:4px;border-radius:999px;background:rgba(255,255,255,.7);box-shadow:inset 0 0 0 1px @LINE}
.wk-nav span{font-size:20px;line-height:28px;padding:6px 18px;border-radius:999px;color:@MUTE}
.wk-nav span.on{background:@INK;color:#fff;font-weight:700}
.wk-wkp{display:flex;align-items:center;gap:16px;font-size:20px;line-height:28px;color:@MUTE;white-space:nowrap}
.wk-wkp b{display:flex;align-items:center;gap:10px;color:@INK;padding:6px 18px;border-radius:999px;background:rgba(255,255,255,.7);box-shadow:inset 0 0 0 1px @LINE;font-family:"WkNum","WkSans";font-weight:600;letter-spacing:-.01em}
.wk-wkp b i{width:1px;height:16px;background:@LINE}
.wk-wkp b span:last-child{font-weight:500;color:@SUB}
.wk-ttl{font-size:56px;line-height:68px;font-weight:700;letter-spacing:-.005em;white-space:nowrap}
.wk-sub{font-size:24px;line-height:34px;color:@SUB;white-space:nowrap}
/* 頁首的整體進度條：線就是條 */
.wk-ob{height:3px}
.wk-ob>i{position:absolute;top:0;height:3px;border-radius:2px}
.wk-obt{left:0;right:0;background:rgba(15,23,42,.1)}
.wk-obd{left:0;width:calc(min(var(--f),var(--lw)) * 1%);background:@ACC_T}
.wk-obw{left:calc(var(--lw) * 1%);width:calc(max(0,var(--f) - var(--lw)) * 1%);background:@BAND_A}
.wk-obf{left:calc(var(--f) * 1% - 1px);width:2px;top:-7px!important;height:17px!important;background:@INK}
.wk-on{position:absolute;left:calc(var(--fx) * 1% + 18px);bottom:12px;display:flex;align-items:flex-end;gap:14px;white-space:nowrap}
.wk-onn{font:600 60px/.9 "WkNum";letter-spacing:-.035em;font-variant-numeric:tabular-nums}
.wk-onn small{font-size:.4em;font-weight:500;color:@MUTE;margin-left:4px;letter-spacing:0}
.wk-onl{display:flex;flex-direction:column;font-size:20px;line-height:26px;color:@MUTE}
.wk-onl b{font-weight:500;color:@ACC_T}
.wk-onl b span:last-child{font-family:"WkNum";font-weight:600}
/* 格子：兩份一模一樣的內容疊在一起，填色的那一份照完成度裁切 */
.wk-card{border-radius:16px;--cwx:var(--cw);transition:left .9s var(--ez) var(--md),top .9s var(--ez) var(--md),width .9s var(--ez) var(--md),height .9s var(--ez) var(--md),border-radius .9s var(--ez) var(--md),--cw .9s var(--ez) var(--md),--rh .9s var(--ez) var(--md)}
.wk-base,.wk-fill{position:absolute;inset:0;border-radius:inherit;overflow:hidden}
.wk-base{background:@SURF;box-shadow:@SHADOW}
.wk-risk .wk-base{box-shadow:@SHADOW_RISK}
.wk-fill{background:linear-gradient(180deg,@TINT_A,@TINT_B);color:@ON_TINT;clip-path:inset(0 calc((100 - var(--f)) * 1%) 0 0)}
.wk-fill::before{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(255,255,255,.22),transparent 40%);pointer-events:none}
.wk-card i{position:absolute;display:block}
/* 人 × 週的方格線：一欄一週、一列一個人，線落在相鄰兩格的間距正中間 */
.wk-grid{inset:0;background:
  repeating-linear-gradient(90deg,transparent 0 calc(var(--cw) - 1px),@GRID calc(var(--cw) - 1px) var(--cw)),
  repeating-linear-gradient(180deg,transparent 0 calc(var(--rh) - 1px),@GRID calc(var(--rh) - 1px) var(--rh));
  background-position:-6px -6px}
.wk-fill .wk-grid{background:
  repeating-linear-gradient(90deg,transparent 0 calc(var(--cw) - 1px),@GRID_ON calc(var(--cw) - 1px) var(--cw)),
  repeating-linear-gradient(180deg,transparent 0 calc(var(--rh) - 1px),@GRID_ON calc(var(--rh) - 1px) var(--rh));background-position:-6px -6px}
.wk-glow{top:0;bottom:0;left:calc(var(--lw) * 1% - 220px);width:220px;background:linear-gradient(90deg,transparent,@GLOW)}
.wk-bd{top:0;bottom:0;left:calc(var(--lw) * 1%);width:calc(max(0,var(--f) - var(--lw)) * 1%);background:linear-gradient(180deg,@BAND_A,@BAND_B);box-shadow:inset 1px 0 0 rgba(255,255,255,.45)}
.wk-fe{top:0;bottom:0;left:calc(var(--f) * 1% - 2px);width:2px;background:@EDGE;box-shadow:0 0 14px 2px @GLOW}
.wk-pl{top:var(--plt);bottom:var(--plb);left:calc(var(--pl) * 1% - .75px);width:0;border-left:1.5px dotted currentColor;opacity:.55;transition:top .9s var(--ez) var(--md),bottom .9s var(--ez) var(--md)}
.wk-pl::before{content:"";position:absolute;left:-4.25px;top:-7px;width:7px;height:7px;border-radius:50%;background:currentColor;transition:opacity .3s}
.wk-gap{top:0;bottom:0;left:calc(var(--f) * 1%);width:calc(max(0,var(--pl) - var(--f)) * 1%);background:@H_RISK;box-shadow:inset -1px 0 0 @RISK_LN}
.wk-gl{left:calc((var(--f) + var(--pl)) / 2 * 1%);top:50%;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;padding:10px 16px;border-radius:12px;background:@RISK_BG;box-shadow:0 0 0 1px @RISK_LN,0 8px 20px -12px rgba(163,51,10,.35);white-space:nowrap}
.wk-gl b{font-size:24px;line-height:30px;font-weight:700;color:@RISK_T}
.wk-gl span{font-size:20px;line-height:26px;color:@RISK_T}
.wk-fill .wk-gl,.wk-fill .wk-dc{visibility:hidden}
.wk-base>div,.wk-fill>div{position:absolute}
/* 人：每一列一個人形，排在格子左邊緣 */
.wk-ppl{left:0;top:0;bottom:0;width:44px;display:flex;flex-direction:column;padding:0 0 0 16px}
.wk-pp{flex:1;width:19px;height:100%;fill:currentColor;opacity:.4;overflow:visible}
.wk-fill .wk-pp{opacity:.6}
.wk-nm{left:52px;top:20px;font-size:26px;line-height:34px;font-weight:700;letter-spacing:.01em;white-space:nowrap;transition:top .9s var(--ez) var(--md),font-size .9s var(--ez) var(--md),line-height .9s var(--ez) var(--md)}
.wk-sb{left:52px;top:56px;font-size:20px;line-height:28px;font-weight:500;white-space:nowrap;color:@SUB}
.wk-fill .wk-sb{color:@ON_TINT_SUB}
.wk-dt{bottom:10px;font:500 20px/26px "WkNum";color:@MUTE;opacity:.85;letter-spacing:-.01em}
.wk-fill .wk-dt{color:@ON_TINT_SUB}
.wk-nb{display:flex;flex-direction:column;white-space:nowrap}
.wk-tall .wk-nb{bottom:46px}
.wk-short .wk-nb{top:16px}
.wk-nb.in{left:max(calc(min(var(--f),var(--lw)) * 1% - 20px),var(--nm));transform:translateX(-100%);align-items:flex-end}
.wk-nb.out{left:max(calc(var(--f) * 1% + 22px),var(--no));align-items:flex-start}
.wk-n{font:600 var(--fs)/.92 "WkNum";letter-spacing:-.04em;font-variant-numeric:tabular-nums}
.wk-n small{font-size:.4em;font-weight:500;margin-left:5px;letter-spacing:0;opacity:.55}
.wk-wk{font-size:20px;line-height:28px;font-weight:500;margin-top:8px;color:@ACC_T}
.wk-wk b{font-family:"WkNum";font-weight:600;margin-left:2px}
.wk-fill .wk-wk{color:@ON_TINT_SUB}
/* 要拍板 */
.wk-dc{bottom:46px;display:flex;flex-direction:column;align-items:flex-start;gap:10px;white-space:nowrap;color:@INK}
.wk-pill{font-size:20px;line-height:28px;font-weight:700;color:@RISK_T;background:@RISK_BG;box-shadow:inset 0 0 0 1px @RISK_LN;border-radius:999px;padding:2px 14px;margin-bottom:4px}
.wk-op{display:flex;align-items:center;font-size:22px;line-height:32px;font-weight:500}
.wk-op b{width:30px;height:30px;border-radius:50%;box-shadow:inset 0 0 0 1.25px currentColor;display:inline-flex;align-items:center;justify-content:center;font-family:"WkNum";font-size:16px;font-weight:600;margin-right:12px}
.wk-op em{font-size:20px;line-height:26px;font-weight:700;color:@ACC_T;box-shadow:inset 0 0 0 1px currentColor;border-radius:8px;padding:0 8px;margin-left:12px}
/* 一張紙上的方格（sheet） */
.wk-lat{background:
  repeating-linear-gradient(90deg,@GRID 0 1px,transparent 1px @CWpx),
  repeating-linear-gradient(180deg,@GRID 0 1px,transparent 1px @RHpx)}
/* 頁尾 */
.wk-key{display:flex;gap:30px;font-size:20px;line-height:28px;color:@MUTE;white-space:nowrap}
.wk-key span{display:flex;align-items:center;gap:9px}
.wk-key i{display:block;width:22px;height:14px;border-radius:4px}
.k-ok{background:linear-gradient(180deg,@TINT_A,@TINT_B);box-shadow:inset 0 0 0 1px @LINE}
.k-wk{background:@BAND_A}
.wk-sheet .wk-base>.wk-grid{display:none}
.wk-sheet .wk-card .wk-fill::before{display:none}
.k-pl{width:0!important;height:20px!important;border-radius:0!important;border-left:1.5px dotted @INK;opacity:.7;margin:0 10px;position:relative}
.k-pl::before{content:"";position:absolute;left:-4.25px;top:-5px;width:7px;height:7px;border-radius:50%;background:@INK}
.k-gap{background:@H_RISK;box-shadow:inset 0 0 0 1px @RISK_LN}
.k-ext{border:1.5px dashed @RISK}
.wk-src{font-size:19px;line-height:28px;color:@MUTE;white-space:nowrap}
/* 下一頁才有的：月份、格線、今天、不加人的那一段、長條後面的數字 */
.wk-mg{width:1px;background:@LINE}
.wk-ml{font-size:20px;line-height:28px;color:@MUTE;white-space:nowrap}
.wk-td{width:1.5px;background:repeating-linear-gradient(180deg,@INK 0 2px,transparent 2px 5px)}
.wk-tdl{transform:translateX(-50%);font-size:20px;line-height:28px;font-weight:700;white-space:nowrap}
.wk-tdl span:last-child{font-family:"WkNum";font-weight:600}
.wk-ext{border:1.5px dashed @RISK;border-radius:12px;background:rgba(255,244,237,.7);display:flex;align-items:center;padding-left:18px}
.wk-ext span{font-size:20px;line-height:28px;font-weight:500;color:@RISK_T;white-space:nowrap}
.wk-p2n{font:600 28px/32px "WkNum";letter-spacing:-.02em;font-variant-numeric:tabular-nums;white-space:nowrap}
.wk-p2n small{font-size:.55em;font-weight:500;margin-left:3px;opacity:.55}
.wk-p2n.wk-p2in{transform:translateX(-100%);color:@ON_TINT;z-index:1}
/* 換頁：同一批方塊搬到日曆上（位置、大小、方格的比例尺都由 CSS 補間，按到一半再按會從當下折回去）*/
.wk.wk-p2 .wk-card{left:var(--x2)!important;top:var(--y2)!important;width:var(--w2)!important;height:var(--h2)!important;border-radius:10px;--cw:var(--cw2);--rh:var(--rh2)}
.wk.wk-p2 .wk-nm{top:calc(50% - 15px);font-size:20px;line-height:30px}
.wk.wk-p2 .wk-pl{top:0;bottom:0}
.wk.wk-p2 .wk-pl::before{opacity:0}
.wk.wk-p2 .wk-ppl{opacity:.0}
.wk .wk-ppl{transition:opacity .4s}
.wk .wk-p1{transition:opacity .3s}
.wk.wk-p2 .wk-p1{opacity:0!important;pointer-events:none}
.wk .wk-p2o{opacity:0;transition:opacity .25s;pointer-events:none}
.wk.wk-p2 .wk-p2o{opacity:1;transition:opacity .45s .4s}
.wk.wk-p2 .wk-p2n,.wk.wk-p2 .wk-ext,.wk.wk-p2 .wk-td,.wk.wk-p2 .wk-tdl{transition:opacity .45s .8s}
/* 動態：俐落快停。每個 keyframes 只寫起點，跑完交還給平常的樣式 */
@keyframes wk-fade{from{opacity:0;transform:translateY(8px)}}
@keyframes wk-in{from{opacity:0;transform:translateY(14px)}}
@keyframes wk-late{from{opacity:0}}
@keyframes wk-wipe{from{clip-path:inset(0 100% 0 0)}}
@keyframes wk-drop{from{clip-path:inset(0 0 100% 0)}}
@keyframes wk-dim{0%,100%{opacity:1;filter:none}12%,88%{opacity:.38;filter:saturate(.1)}}
.play .wk-fade{animation:wk-fade .5s cubic-bezier(.2,.8,.2,1) var(--d) backwards}
.play .wk-card{animation:wk-in .5s cubic-bezier(.2,.8,.2,1) var(--di) backwards}
.play .wk-card.wk-dim{animation:wk-in .5s cubic-bezier(.2,.8,.2,1) var(--di) backwards,wk-dim @DIMs ease @FOCUSs}
.play .wk-late{animation:wk-late .35s ease-out var(--d) backwards}
.play .wk-pl.wk-late{animation:wk-drop .45s cubic-bezier(.2,.8,.2,1) var(--d) backwards}
.play .wk-gap.wk-late{animation:wk-wipe .5s cubic-bezier(.2,.8,.2,1) var(--d) backwards}
.play .wk-obt.wk-fade{animation:wk-wipe .7s cubic-bezier(.2,.8,.2,1) var(--d) backwards}
"""

SHADOWS = {
    "float": ("inset 0 0 0 1px @LINE,inset 0 1px 0 rgba(255,255,255,.9),0 1px 2px rgba(15,23,42,.04),0 14px 34px -22px rgba(15,23,42,.28)",
              "inset 0 0 0 1px @RISK_LN,inset 0 1px 0 rgba(255,255,255,.9),0 1px 2px rgba(15,23,42,.04),0 14px 34px -22px rgba(15,23,42,.28)"),
    "sheet": ("inset 0 0 0 1px @LINE", "inset 0 0 0 1.25px @RISK_LN"),
    "solid": ("inset 0 0 0 1px @LINE,0 1px 2px rgba(15,23,42,.04),0 14px 34px -22px rgba(15,23,42,.28)",
              "inset 0 0 0 1px @RISK_LN,0 1px 2px rgba(15,23,42,.04),0 14px 34px -22px rgba(15,23,42,.28)"),
}

JS = """
<script>
(function(){
  var root = document.getElementById('wk-root'); if (!root) return;
  function page(p2){
    root.classList.toggle('wk-p2', p2);
    var b = document.getElementById('wk-next'); if (b) b.textContent = p2 ? '回到這一頁' : '換到下一頁';
  }
  document.addEventListener('click', function(e){ if (e.target && e.target.id === 'wk-next') page(!root.classList.contains('wk-p2')); });
  /* 填色與數字：data-wk-tw="變數~開始:長度:起:迄:曲線|…"，變數是 text 就改字 */
  var E = {o3:function(x){return 1 - Math.pow(1 - x, 3);}, o4:function(x){return 1 - Math.pow(1 - x, 4);}};
  var items = [].slice.call(root.querySelectorAll('[data-wk-tw]')).map(function(e){
    var p = e.dataset.wkTw.split('~');
    var segs = p[1].split('|').map(function(s){ s = s.split(':'); return {d:s[0] * 1000, u:s[1] * 1000, a:+s[2], b:+s[3], e:E[s[4]]}; });
    return {e:e, v:p[0], segs:segs, last:segs[segs.length - 1].b};
  });
  function set(i, v){ if (i.v === 'text') i.e.textContent = Math.round(v); else i.e.style.setProperty(i.v, v.toFixed(2)); }
  var raf = 0;
  function run(){
    cancelAnimationFrame(raf);
    if (window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches) return;
    var t0 = performance.now();
    var end = Math.max.apply(null, items.map(function(i){ var g = i.segs[i.segs.length - 1]; return g.d + g.u; }));
    (function tick(now){
      var t = now - t0;
      items.forEach(function(i){
        var v = i.segs[0].a;
        i.segs.forEach(function(g){ if (t >= g.d) v = g.a + (g.b - g.a) * g.e(Math.min(1, (t - g.d) / g.u)); });
        set(i, v);
      });
      if (t < end + 50) raf = requestAnimationFrame(tick);
      else items.forEach(function(i){ set(i, i.last); });
    })(t0);
  }
  var sc = root.closest('.scale');
  if (sc && window.MutationObserver) {
    new MutationObserver(function(){ if (sc.classList.contains('play')) { page(false); run(); } }).observe(sc, {attributes:true, attributeFilter:['class']});
  }
})();
</script>
"""


def main():
    els, k = build()
    faces, nbytes = font_faces()
    sh, shr = SHADOWS[TREAT]
    grid_on = "rgba(255,255,255,.14)" if TREAT == "solid" else "rgba(11,90,64,.08)"
    css = CSS.replace("@SHADOW_RISK", shr).replace("@SHADOW", sh)
    rep = [("@FACES", faces), ("@H_RISK", hatch(C["RISK"], C["RISK_BG"])), ("@GRID_ON", grid_on),
           ("@DIMs", f"{3.1 * PACE:.2f}s"), ("@FOCUSs", f"{4.55 * PACE:.2f}s"), ("@CWpx", f"{CW:.2f}px"), ("@RHpx", f"{RH:.2f}px")]
    rep += sorted(((f"@{key}", v) for key, v in C.items()), key=lambda kv: -len(kv[0]))
    for key, val in rep:
        css = css.replace(key, val)
    assert "@" not in css.replace("@font-face", "").replace("@property", "").replace("@keyframes", ""), [l for l in css.splitlines() if "@" in l and "@font-face" not in l and "@keyframes" not in l and "@property" not in l][:3]
    out = ["<style>" + css + "</style>", f'<div class="wk wk-{TREAT}" id="wk-root">', *els, "</div>", JS]
    (HERE / OUT).write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{OUT}（{TREAT}）：字型 {nbytes} bytes，檔案 {len(chr(10).join(out).encode()) // 1024} KB；每週 {CW:.1f}px、每人 {RH:.1f}px")
    for p in k["ps"]:
        print(f'  {p["name"]}：{p["ppl"]} 人 × {p["wks"]} 週＝{p["pw"]} 人週，{p["lw"]}→{p["tw"]}，計畫 {p["plan"]:.1f}，落後 {p["behind"]}')
    print(f'  合計 {k["total"]} 人週；整體 {k["o_lw"]}→{k["o_tw"]}；不加人延到 {k["risk"]["late"]}')


if __name__ == "__main__":
    main()
