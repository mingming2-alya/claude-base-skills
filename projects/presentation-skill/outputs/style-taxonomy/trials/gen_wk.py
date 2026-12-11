#!/usr/bin/env python3
"""產生 wk.html：日常工作款的招牌頁（2026-12-11，第一批的第二張；不派獨立審查，使用者自己看）。

題目：每週專案進度總覽（虛構的「山雀科技 數位專案室」W50 週會，六個專案）。
原本的媒材是部門週會的進度儀表板（便當格）：一格一個專案，主管三秒看懂誰照進度、誰要拍板。

這一張一開始就照顧問報告學到的做（STATUS 的交接）：圖大到變成背景、字站在它講的東西上，
不從「底紙上放一張圖加一欄說明」開始。日常工作款與顧問報告同屬「中規中矩」，兩張要拉得開：
顧問報告是一整片地、襯線體、紫金、鏡頭慢慢推；這一張是一格一格的進度條、黑體配等寬數字、綠與陶磚紅、俐落快停。

日常工作款的講究（做的時候逐條對照）：
  1. 便當格本身就是圖，不是貼在底上的卡片：
     每一格是一個專案，格子的面積＝這個專案的人天（程式用 assert 檢查面積成比例）；
     整格就是一條進度條，深綠由左往右填到完成度。拿掉資料，格子的大小與填色都不見了。
  2. 字站在它講的東西上，而且跟著填色反白：
     每格的字畫兩份（墨色在白底、白色在綠底），綠底那一份照完成度裁切，所以進度的前緣走過哪個字，那個字就反白。
     完成度的大數字站在前緣（前緣夠寬就靠在前緣裡面，不夠寬就站在前緣右邊）；本週推進的量寫在數字底下。
  3. 一週一定要看得出「這週動了多少」：上週做到的是深綠，本週多做的是一段亮綠，前緣一道細亮邊。
     頁首那條細線就是整體的進度條（加權平均），整體的數字也站在它的前緣。
  4. 「照不照進度」不是貼標籤，是畫出來的：每格一條點線＝今天該到的進度（照起訖日期線性算）。
     前緣在點線右邊就是照進度；在左邊，中間那一段補上陶磚紅的斜線，寫落後幾個百分點、約幾人天。
     點線在下一頁會跟「今天」那條線對成一直線（因為是照日期算的），這是數字對得起來的證據。
  5. 顏色只有兩個語意：綠＝進度（深綠已完成、亮綠本週），陶磚紅＝要介入。其餘是冷灰的底、暖白的格、墨色的字。
     不用彩虹色的狀態徽章；「照進度」不另外標，沒有紅就是照進度。
  6. 每格最多兩層字：專案名＋下一個里程碑；數字一組（完成度＋本週）。要拍板的那一格多一個決策區（A 建議／B 替代，各一行）。
     字一律 20px 以上（來源一行 19px）。
  7. 質感：冷灰的底有很淡的左上高光；格子是暖白、1px 細邊、很淡的層次陰影、圓角 20px；
     深綠由上到下微微變深；每格底邊有一排很淡的刻度（每 10%）；數字用 Archivo 等寬數字，字用思源黑體。
     不疊玻璃、不加霓虹、不用重陰影。元素之間的距離固定：字離格邊 28px，數字離前緣 22px。
  8. 頁面標題寫「這一頁是什麼」（使用者的規則）：「W50 專案進度總覽」；結論寫在標題下面那一行（帶數字）。
  9. 動態俐落快停（這個風格的動態個性）：格子依閱讀順序落下 → 所有格子一起填到上週 → 本週那一段「啪」地補上、數字跟著數、
     頁首整體一起前進 → 點線落下、落後的那一段補上紅斜線 → 其他格退到後面，只亮要拍板的那一格，A、B 一行一行出來 → 全部亮回來。
     不彈跳、不過衝；幾個動作互相疊著（後一格還沒填完，下一格已經開始），用快出慢停的曲線，不用等速。
 10. 換頁用「圖直接變形成另一種圖」（顧問報告用了鏡頭推進，這一張換另一種）：
     按「換到下一頁」，六個格子各自縮成一條橫條、排成甘特圖（長度＝起訖日期），填色跟著過去；
     每格那條點線移到「今天」的位置，六條連成一直線；落後的那一條後面多一段紅虛線框＝不加人的話會延到哪天。
     做法是格子帶著兩頁的位置與大小，換頁只切一個 class，由 CSS 補間，所以按到一半再按會從當下折回去。

這一頁是最精緻的做法（招牌頁＝最精緻）。簡單版可以省的：字的反白（改成字都放在填色外面）、刻度、亮邊與漸層、
數字跟著數、聚焦時其他格退後、換頁的變形（改成淡入淡出）。
不能省的：格子面積＝人天、整格就是進度條、上週與本週分開、今天該到的點線與落後的紅斜線、加總對得起來。

走過的彎路（第一版自己看的三輪）：
  - 一開始用深綠填色、字反白（現在的 WK_THEME=d）。結構對，但深綠佔了頁面一半以上，像儀表板、很重；
    風格檔寫的是「≥75% 亮面留白」。改成淡綠的填色、字從墨色變成深綠（WK_THEME=p，現在的預設），
    本週那一段亮綠反而成了最顯眼的東西，正好是週會要看的。深綠那套留著，給使用者對照。
  - 點線原本從格子頂畫到底，穿過專案名與「本週 +6」。改成只畫在名稱與數字之間，頂上加一個小三角；下一頁才拉滿。
  - 大數字原本靠在本週的前緣，亮綠那一段剛好墊在數字底下。改成靠在上週的前緣，亮綠夾在數字與前緣之間。
  - 已經結束的專案（報表自動化）點線落在格子最右邊，看起來像一個雜點；結束的專案不畫點線。
  - 頁首整體的數字原本跟著前緣走，填色時會從標題下面那一行的字上壓過去。改成數字固定在最後的位置，進度條往它長過去。
  - 下一頁「100%」被「今天」那條線穿過；做完的那條改寫在長條裡面的右邊。
  - 換頁時標題先淡出、0.75 秒後才淡入，中間頁首空著；淡入提前到 0.4 秒。

字型：Noto Sans TC、Archivo（都是 SIL Open Font License 1.1），取用到的字做成子集包在頁面裡。
字型檔不放進 repo，執行前先下載：
  mkdir -p /tmp/fonts/wk && cd /tmp/fonts/wk && npm pack @fontsource/archivo @fontsource/noto-sans-tc \
    && for f in *.tgz; do d=${f%.tgz}; mkdir -p $d && tar xzf $f -C $d; done

執行：python3 gen_wk.py（需要 fonttools、brotli）
"""
import base64
import datetime as dt
import glob
import html
import io
import math
import pathlib
import urllib.parse

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).parent
FONTS = pathlib.Path("/tmp/fonts/wk")
PACE = 1.0

# ───────── 用色（日常工作款・淺色工作底）─────────
CANVAS, CARD, EDGE = "#E7ECF1", "#FCFBF9", "#D9DFE8"
INK, SUB, MUTE = "#161A21", "#3F4652", "#58606E"
import os
# 填色兩套（WK_THEME 選）：d 深綠、字反白；p 淡綠、字從墨色變成深綠（亮面留白多，符合風格檔「≥75% 亮面」）
THEMES = {
    "d": dict(OK="#12704F", OK_D="#0A5440", OK_B="#23996A", OK_B2="#1A8A5D", OK_E="#A8EFCD", FTX="#FFFFFF", FSUB="#BDEFD8", FPL=".8"),
    "p": dict(OK="#E0F0E7", OK_D="#CCE6D8", OK_B="#5FC195", OK_B2="#47AE80", OK_E="#0E6B4F", FTX="#0A4E39", FSUB="#0E6B4F", FPL=".6"),
}
THEME = os.environ.get("WK_THEME", "p")
TH = THEMES[THEME]
OK, OK_D, OK_B, OK_B2, OK_E = TH["OK"], TH["OK_D"], TH["OK_B"], TH["OK_B2"], TH["OK_E"]
OK_T = "#0E6B4F"                              # 白底上的綠字
RISK, RISK_T, RISK_BG, RISK_LN = "#C03C1E", "#A63016", "#FFF5EE", "#EFC7B4"

# ───────── 資料（虛構）─────────
TODAY = dt.date(2026, 12, 11)
D = lambda s: dt.date.fromisoformat(s)
# 代號、名稱、人天、上週完成%、本週完成%、開始、結束、下一個里程碑
PROJ = [
    ("sch", "排程系統升級", 160, 38, 41, "2026-08-31", "2027-03-12", "12/18 整合測試"),
    ("kb", "客服知識庫", 120, 70, 78, "2026-09-14", "2027-01-15", "12/22 試營運"),
    ("ocr", "單據辨識二期", 90, 52, 58, "2026-10-05", "2027-02-05", "1/6 第二批供應商"),
    ("rpt", "報表自動化", 60, 92, 100, "2026-09-21", "2026-12-08", "12/8 已上線"),
    ("sign", "行動簽核", 50, 28, 36, "2026-11-02", "2027-02-26", "1/12 兩個據點試點"),
    ("poc", "異常預警 POC", 40, 15, 28, "2026-11-23", "2027-01-29", "1/8 展示"),
]
TOL = 2                                       # 落後 2 個百分點以內算照進度


def story():
    ps = []
    for key, name, pd, lw, tw, s, e, nxt in PROJ:
        s, e = D(s), D(e)
        plan = min(1.0, (TODAY - s).days / (e - s).days) * 100
        ps.append(dict(key=key, name=name, pd=pd, lw=lw, tw=tw, s=s, e=e, nxt=nxt, plan=plan,
                       behind=round(plan) - tw if tw < round(plan) - TOL else 0))
    total = sum(p["pd"] for p in ps)
    o_lw = round(sum(p["pd"] * p["lw"] for p in ps) / total)
    o_tw = round(sum(p["pd"] * p["tw"] for p in ps) / total)
    risk = [p for p in ps if p["behind"]]
    assert len(risk) == 1 and risk[0]["key"] == "sch", [p["key"] for p in risk]
    r = risk[0]
    r["behind_pd"] = round(r["behind"] / 100 * r["pd"])
    # 不加人的話：剩下的照原本計畫的速度做，延到哪天（取那一週的星期五）
    rate = 100 / (r["e"] - r["s"]).days
    late = TODAY + dt.timedelta(days=math.ceil((100 - r["tw"]) / rate))
    late += dt.timedelta(days=(4 - late.weekday()) % 7)
    r["late"] = late
    assert late == dt.date(2027, 4, 9), late
    return dict(ps=ps, total=total, o_lw=o_lw, o_tw=o_tw, risk=r)


# ───────── 版面 ─────────
ML, MR = 96, 1824
CT, CB, G = 272, 1004, 14                    # 便當格的上下緣、格與格的間距
ROWS = [["sch", "kb"], ["ocr", "rpt", "sign", "poc"]]


def bento(ps):
    """兩列：每一列同高、格寬照人天分；兩列的高照各列的人天分。解出每人天幾平方像素，讓面積剛好成比例。"""
    by = {p["key"]: p for p in ps}
    W, H = MR - ML, CB - CT
    # h_i * (W - (n_i - 1) G) = k * sum_i；h_A + h_B + G = H
    sums = [sum(by[k]["pd"] for k in row) for row in ROWS]
    widths = [W - (len(row) - 1) * G for row in ROWS]
    k = (H - G * (len(ROWS) - 1)) / sum(s / w for s, w in zip(sums, widths))
    y = CT
    for row, s, w in zip(ROWS, sums, widths):
        h = k * s / w
        x = ML
        for key in row:
            p = by[key]
            cw = w * p["pd"] / s
            p.update(x=x, y=y, w=cw, h=h)
            assert abs(cw * h - k * p["pd"]) < 1, key
            x += cw + G
        y += h + G
    return k


# 下一頁：甘特圖
AX0, AX1 = D("2026-08-17"), D("2027-04-30")
PX = (MR - ML) / (AX1 - AX0).days
XD = lambda d: ML + (d - AX0).days * PX
LANE0, LANE_P, LANE_H = 318, 106, 64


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
t8 = lambda s: reg("sans", 800, s)
n6 = lambda s: reg("num", 600, s)
n7 = lambda s: reg("num", 700, s)
n8 = lambda s: reg("num", 800, s)


def tw(var, *segs):
    """動態：var 是 CSS 變數名或 text；segs 是 (開始秒, 長度秒, 起, 迄, 曲線)。"""
    return f'data-wk-tw="{var}~' + "|".join(f"{d * PACE:.2f}:{u * PACE:.2f}:{a}:{b}:{e}" for d, u, a, b, e in segs) + '"'


def numw(n, fs):
    """估大數字的寬度（Archivo 800 等寬數字約 0.6em，% 是 0.42em 的字）。"""
    return len(str(n)) * 0.6 * fs + 0.42 * fs * 0.66 + 6


def build():
    k = story()
    ps = k["ps"]
    bento(ps)
    order = [key for row in ROWS for key in row]
    p2order = [p["key"] for p in sorted(ps, key=lambda p: p["s"])]
    els, back = [], []
    serif_digits = "0123456789"
    n8(serif_digits), n7(serif_digits)

    # 時間點
    T_IN, T_FILL, T_WEEK, T_PLAN, T_FOCUS, T_BACK = 0.45, 1.2, 2.55, 3.35, 4.5, 7.6
    idx = {key: i for i, key in enumerate(order)}

    for p in ps:
        i, j = idx[p["key"]], p2order.index(p["key"])
        x2, w2 = XD(p["s"]), XD(p["e"]) - XD(p["s"])
        y2 = LANE0 + j * LANE_P
        big = p["w"] > 500
        fs = 96 if big else 76
        nwid = numw(p["tw"], fs)
        inside = p["lw"] / 100 * p["w"] >= nwid + 60
        risk = p is k["risk"]
        tfill, tweek = T_FILL + 0.07 * i, T_WEEK + 0.06 * i
        segs = [(tfill, 1.05, 0, p["lw"], "o3"), (tweek, 0.55, p["lw"], p["tw"], "o4")]
        style = (f"left:{p['x']:.1f}px;top:{p['y']:.1f}px;width:{p['w']:.1f}px;height:{p['h']:.1f}px;"
                 f"--f:{p['tw']};--lw:{p['lw']};--pl:{p['plan']:.2f};--nm:{nwid + 28:.0f}px;--plb:{fs * 0.92 + 30 + 38 + 22:.0f}px;"
                 f"--x2:{x2:.1f}px;--y2:{y2:.1f}px;--w2:{w2:.1f}px;--md:{0.05 * j:.2f}s;--di:{T_IN + 0.1 * i:.2f}s")
        cls = "wk-card" + (" wk-risk" if risk else " wk-dim")

        def content(layer):
            """一格的字：墨色那一份與白色那一份一模一樣，只差顏色。"""
            c = []
            c.append(f'<div class="wk-nm">{t7(p["name"])}</div>')
            done = p["tw"] >= 100
            c.append(f'<div class="wk-sb wk-p1">{t5(("✓ " if done else "→ ") + p["nxt"])}</div>')
            nb = "in" if inside else "out"
            c.append(f'<div class="wk-nb {nb} wk-p1" style="--fs:{fs}px">'
                     f'<span class="wk-n"><span {tw("text", *segs)}>{n8(str(p["tw"]))}</span><small>{n7("%")}</small></span>'
                     f'<span class="wk-wk wk-late" style="--d:{tweek + 0.25:.2f}s">{t5("本週")}<b>{n7("+" + str(p["tw"] - p["lw"]))}</b></span></div>')
            if risk:
                gx = p["plan"] / 100 * p["w"]
                c.append(f'<div class="wk-dc wk-p1" style="left:{gx + 40:.0f}px">'
                         f'<span class="wk-pill wk-late" style="--d:{T_FOCUS + 0.2:.2f}s">{t7("要拍板")}</span>'
                         f'<span class="wk-op wk-late" style="--d:{T_FOCUS + 0.5:.2f}s"><b>{n7("A")}</b>{t5("加派 2 人，3/12 如期上線")}<em>{t7("建議")}</em></span>'
                         f'<span class="wk-op wk-late" style="--d:{T_FOCUS + 0.8:.2f}s"><b>{n7("B")}</b>{t5("人力不變，延到 " + f"{k['risk']['late'].month}/{k['risk']['late'].day}")}</span></div>')
            return "".join(c)

        inner = []
        # 墨色那一份：白底、刻度、點線、落後的紅斜線、字
        gap = ""
        if risk:
            gap = (f'<div class="wk-gap wk-late" style="--d:{T_PLAN + 0.35:.2f}s"></div>'
                   f'<div class="wk-gl wk-p1 wk-late" style="--d:{T_PLAN + 0.55:.2f}s"><b>{t7("落後 " + str(p["behind"]))}</b>'
                   f'<span>{t5("約 " + str(p["behind_pd"]) + " 人天")}</span></div>')
        pl = "" if p["plan"] >= 100 else f'<i class="wk-pl wk-late" style="--d:{T_PLAN + 0.05 * i:.2f}s"></i>'   # 已經結束的專案沒有「今天該到哪」
        inner.append(f'<div class="wk-base"><i class="wk-tk wk-p1"></i>{gap}{pl}{content("base")}</div>')
        # 白色那一份：深綠、本週的亮綠、前緣，照 --f 裁切
        inner.append(f'<div class="wk-fill"><i class="wk-bd"></i><i class="wk-tk wk-p1"></i>{pl}'
                     f'{content("fill")}<i class="wk-fe"></i></div>')
        els.append(f'<div class="{cls}" style="{style}" {tw("--f", *segs)}>{"".join(inner)}</div>')

        # 下一頁：長條後面的完成度（與不加人的那一段）
        if risk:
            xl = XD(k["risk"]["late"])
            back.append(f'<div class="wk-ext wk-p2o" style="left:{x2 + w2 + 8:.1f}px;top:{y2:.1f}px;width:{xl - x2 - w2 - 8:.1f}px;height:{LANE_H}px">'
                        f'<span>{t5("不加人：延到 " + f"{k['risk']['late'].month}/{k['risk']['late'].day}")}</span></div>')
            lx = xl + 16
        else:
            lx = x2 + w2 + 16
        inn = p["tw"] >= 100                       # 做完的那條：數字寫在長條裡面的右邊，不要被「今天」那條線穿過
        if inn:
            lx = x2 + w2 - 18
        els.append(f'<div class="wk-p2n wk-p2o{" wk-p2in" if inn else ""}" style="left:{lx:.1f}px;top:{y2 + 16:.1f}px">{n7(str(p["tw"]))}<small>{n7("%")}</small></div>')

    # ── 頁首 ──
    els.append(f'<div class="wk-nav wk-fade" style="left:{ML}px;top:40px;--d:0s"><span class="on">{t7("專案進度")}</span><span>{t5("待決事項")}</span><span>{t5("下週重點")}</span></div>')
    els.append(f'<div class="wk-wkp wk-fade" style="right:{1920 - MR}px;top:40px;--d:0s">{t5("山雀科技 數位專案室")}<b>{n7("W50")}{t5("・")}{n6("12/7–12/11")}</b></div>')
    els.append(f'<h3 class="wk-ttl wk-fade wk-p1" style="left:{ML}px;top:104px;--d:.1s">{t8("W50 專案進度總覽")}</h3>')
    els.append(f'<h3 class="wk-ttl wk-p2o" style="left:{ML}px;top:104px">{t8("W50 各專案時程")}</h3>')
    r = k["risk"]
    sub1 = f'{len(ps)} 個專案、{k["total"]} 人天：{len(ps) - 1} 個照進度，{r["name"]}落後 {r["behind"]} 個百分點，要拍板'
    sub2 = f'點線是今天該到的進度：{r["name"]}還差 {r["behind"]} 個百分點，不加人要延到 {r["late"].month}/{r["late"].day}'
    els.append(f'<p class="wk-sub wk-fade wk-p1" style="left:{ML}px;top:190px;--d:.25s">{t4(sub1)}</p>')
    els.append(f'<p class="wk-sub wk-p2o" style="left:{ML}px;top:190px">{t4(sub2)}</p>')

    # ── 頁首的整體進度條：線就是條，數字站在前緣 ──
    W = MR - ML
    osegs = [(T_FILL, 1.1, 0, k["o_lw"], "o3"), (T_WEEK, 0.55, k["o_lw"], k["o_tw"], "o4")]
    els.append(f'<div class="wk-ob" style="left:{ML}px;top:246px;width:{W}px;--f:{k["o_tw"]};--fx:{k["o_tw"]};--lw:{k["o_lw"]}" {tw("--f", *osegs)}>'
               f'<i class="wk-obt wk-fade" style="--d:.3s"></i><i class="wk-obd"></i><i class="wk-obw"></i><i class="wk-obf"></i>'
               f'<div class="wk-on"><span class="wk-onn">{n8("")}<span {tw("text", *osegs)}>{n8(str(k["o_tw"]))}</span><small>{n7("%")}</small></span>'
               f'<span class="wk-onl">{t5("整體完成")}<b class="wk-late" style="--d:{T_WEEK + 0.3:.2f}s">{t5("本週 ")}{n7("+" + str(k["o_tw"] - k["o_lw"]))}</b></span></div></div>')

    # ── 下一頁：月份、格線、今天（畫在長條後面，所以穿過長條時看到的是每條自己的點線）──
    m = dt.date(2026, 9, 1)
    while m <= AX1:
        x = XD(m)
        back.append(f'<div class="wk-mg wk-p2o" style="left:{x:.1f}px;top:{LANE0 - 18}px;height:{LANE_P * 5 + LANE_H + 36}px"></div>')
        lab = f"{m.month} 月" if m.month != 1 else "2027 年 1 月"
        back.append(f'<div class="wk-ml wk-p2o" style="left:{x + 10:.1f}px;top:{LANE0 - 50}px">{t5(lab)}</div>')
        m = dt.date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    xt = XD(TODAY)
    back.append(f'<div class="wk-td wk-p2o" style="left:{xt - 1:.1f}px;top:{LANE0 - 30}px;height:{LANE_P * 5 + LANE_H + 56}px"></div>')
    back.append(f'<div class="wk-tdl wk-p2o" style="left:{xt:.1f}px;top:{LANE0 + LANE_P * 5 + LANE_H + 30}px">{t7("今天 ")}{n7("12/11")}</div>')

    # ── 頁尾：怎麼讀（一行）、來源、頁碼 ──
    key1 = (f'<span><i class="k-box"></i>{t5("格子大小＝人天")}</span><span><i class="k-ok"></i>{t5("已完成")}</span>'
            f'<span><i class="k-wk"></i>{t5("本週做的")}</span><span><i class="k-pl"></i>{t5("今天該到的進度")}</span>'
            f'<span><i class="k-gap"></i>{t5("落後")}</span>')
    key2 = (f'<span><i class="k-bar"></i>{t5("長條＝起訖日期")}</span><span><i class="k-ok"></i>{t5("已完成")}</span>'
            f'<span><i class="k-wk"></i>{t5("本週做的")}</span><span><i class="k-pl"></i>{t5("今天該到的進度")}</span>'
            f'<span><i class="k-ext"></i>{t5("不加人的話")}</span>')
    els.append(f'<div class="wk-key wk-fade wk-p1" style="left:{ML}px;top:1030px;--d:.5s">{key1}</div>')
    els.append(f'<div class="wk-key wk-p2o" style="left:{ML}px;top:1030px">{key2}</div>')
    els.append(f'<div class="wk-src wk-fade" style="right:{1920 - MR + 52}px;top:1031px;--d:.5s">{t4("資料來源：專案管理系統，2026-12-11 更新。內容為虛構示範。")}</div>')
    els.append(f'<div class="wk-src wk-fade" style="right:{1920 - MR}px;top:1031px;--d:.5s">{n6("5")}</div>')

    end = T_BACK + 0.6
    return back + els, k, end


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
        "sans": ("WkSans", lambda w: sorted(glob.glob(str(FONTS / f"fontsource-noto-sans-tc-*/package/files/noto-sans-tc-*-{w}-normal.woff2")))),
        "num": ("WkNum", lambda w: sorted(glob.glob(str(FONTS / f"fontsource-archivo-*/package/files/archivo-latin*-{w}-normal.woff2")))),
    }
    for (fam, w), chars in sorted(reg.used.items()):
        name, files = src[fam]
        fs = files(w)
        assert fs, f"沒有字型檔：{fam} {w}（下載方式見檔頭）"
        out, n = face(name, w, fs, chars)
        faces += out
        total += n
    return "\n".join(faces), total


def hatch(color, bg, w=1.2, n=7):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{n}" height="{n}"><rect width="{n}" height="{n}" fill="{bg}"/>'
         f'<path d="M{-n / 4},{n / 4} L{n / 4},{-n / 4} M-1,{n + 1} L{n + 1},-1 M{n * 3 / 4},{n * 5 / 4} L{n * 5 / 4},{n * 3 / 4}" stroke="{color}" stroke-width="{w}"/></svg>')
    return "url(\"data:image/svg+xml," + urllib.parse.quote(s) + "\")"


CSS = """
/* 日常工作款：便當格就是圖。格子面積＝人天，整格是進度條，字跟著填色反白。內容為虛構。由 gen_wk.py 產生。 */
@FACES
.wk{position:absolute;inset:0;color:@INK;font-family:"WkSans","Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;font-weight:400;line-height:1.3;overflow:hidden;
  background:radial-gradient(1500px 900px at 0 0,rgba(255,255,255,.78),transparent 62%),radial-gradient(1300px 800px at 100% 100%,rgba(205,214,226,.55),transparent 64%),@CANVAS;
  --ez:cubic-bezier(.45,0,.12,1)}
.wk *{box-sizing:border-box}
.wk>div,.wk>h3,.wk>p{position:absolute;margin:0}
.wk b,.wk em,.wk i,.wk small{font-style:normal}
/* 頁首 */
.wk-nav{display:flex;gap:4px;padding:4px;border-radius:999px;background:rgba(255,255,255,.62);box-shadow:0 0 0 1px @EDGE}
.wk-nav span{font-size:20px;line-height:28px;padding:6px 18px;border-radius:999px;color:@MUTE}
.wk-nav span.on{background:@INK;color:#fff;font-weight:700}
.wk-wkp{display:flex;align-items:center;gap:16px;font-size:20px;line-height:28px;color:@MUTE;white-space:nowrap}
.wk-wkp b{font-weight:500;color:@INK;padding:6px 18px;border-radius:999px;background:rgba(255,255,255,.62);box-shadow:0 0 0 1px @EDGE;font-family:"WkNum","WkSans";font-weight:700;letter-spacing:.02em}
.wk-ttl{font-size:60px;line-height:72px;font-weight:800;letter-spacing:0;white-space:nowrap}
.wk-sub{font-size:26px;line-height:36px;color:@SUB;white-space:nowrap}
/* 頁首的整體進度條 */
.wk-ob{height:4px}
.wk-ob>i{position:absolute;top:0;height:4px;border-radius:2px}
.wk-obt{left:0;right:0;background:#CDD5DF}
.wk-obd{left:0;width:calc(min(var(--f),var(--lw)) * 1%);background:@OK_T}
.wk-obw{left:calc(var(--lw) * 1%);width:calc(max(0,var(--f) - var(--lw)) * 1%);background:@OK_B}
.wk-obf{left:calc(var(--f) * 1% - 1px);width:2px;top:-8px!important;height:20px!important;background:@INK;border-radius:1px}
.wk-on{position:absolute;left:calc(var(--fx) * 1% + 18px);bottom:14px;display:flex;align-items:flex-end;gap:14px;white-space:nowrap}
.wk-onn{font:800 64px/.9 "WkNum";letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.wk-onn small{font-size:.42em;font-weight:700;margin-left:3px}
.wk-onl{display:flex;flex-direction:column;font-size:20px;line-height:26px;color:@MUTE;padding-bottom:1px}
.wk-onl b{font-weight:500;color:@OK_T}
.wk-onl b span{font-family:"WkNum";font-weight:700}
/* 格子：兩份一模一樣的內容疊在一起，綠的那一份照完成度裁切 */
.wk-card{border-radius:20px;transition:left .9s var(--ez) var(--md),top .9s var(--ez) var(--md),width .9s var(--ez) var(--md),height .9s var(--ez) var(--md),border-radius .9s var(--ez) var(--md)}
.wk-base,.wk-fill{position:absolute;inset:0;border-radius:inherit;overflow:hidden}
.wk-base{background:@CARD;box-shadow:0 0 0 1px @EDGE,0 1px 2px rgba(22,26,33,.05),0 16px 34px -22px rgba(22,26,33,.32)}
.wk-risk .wk-base{box-shadow:0 0 0 1.5px @RISK_LN,0 1px 2px rgba(22,26,33,.05),0 16px 34px -22px rgba(22,26,33,.32)}
.wk-fill{background:linear-gradient(180deg,@OK,@OK_D);color:@FTX;clip-path:inset(0 calc((100 - var(--f)) * 1%) 0 0)}
.wk-fill::before{content:"";position:absolute;inset:0;background:radial-gradient(700px 260px at 0 0,rgba(255,255,255,.09),transparent 70%)}
.wk-card i{position:absolute;display:block}
.wk-bd{top:0;bottom:0;left:calc(var(--lw) * 1%);width:calc(max(0,var(--f) - var(--lw)) * 1%);background:linear-gradient(180deg,@OK_B,@OK_B2)}
.wk-fe{top:0;bottom:0;left:calc(var(--f) * 1% - 2px);width:2px;background:@OK_E;opacity:.9}
.wk-tk{left:0;right:0;bottom:0;height:9px;background:repeating-linear-gradient(90deg,transparent 0 calc(10% - 1px),currentColor calc(10% - 1px) 10%);opacity:.16}
.wk-fill .wk-tk{opacity:.24}
.wk-pl{top:112px;bottom:var(--plb);left:calc(var(--pl) * 1% - 1px);width:0;border-left:2px dotted currentColor;opacity:.5;transition:top .9s var(--ez) var(--md),bottom .9s var(--ez) var(--md)}\n.wk-pl::before{content:"";position:absolute;left:-6px;top:-9px;border:5px solid transparent;border-top:7px solid currentColor}\n.wk.wk-p2 .wk-pl{top:0;bottom:0}\n.wk.wk-p2 .wk-pl::before{opacity:0}
.wk-fill .wk-pl{opacity:@FPL}
.wk-gap{top:0;bottom:0;left:calc(var(--f) * 1%);width:calc(max(0,var(--pl) - var(--f)) * 1%);background:@H_RISK}
.wk-gl{left:calc((var(--f) + var(--pl)) / 2 * 1%);top:50%;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;padding:10px 14px;border-radius:14px;background:@RISK_BG;box-shadow:0 0 0 1px @RISK_LN;white-space:nowrap}
.wk-gl b{font-size:24px;line-height:30px;font-weight:700;color:@RISK_T}
.wk-gl span{font-size:20px;line-height:26px;color:@RISK_T}
.wk-fill .wk-gl{visibility:hidden}
.wk-base>div,.wk-fill>div{position:absolute}
.wk-nm{left:28px;top:26px;font-size:28px;line-height:36px;font-weight:700;white-space:nowrap;transition:left .9s var(--ez) var(--md),top .9s var(--ez) var(--md),font-size .9s var(--ez) var(--md),line-height .9s var(--ez) var(--md)}
.wk-sb{left:28px;top:68px;font-size:20px;line-height:28px;font-weight:500;white-space:nowrap;opacity:.7}
.wk-fill .wk-sb{opacity:.82}
.wk-nb{bottom:30px;display:flex;flex-direction:column;white-space:nowrap}
.wk-nb.in{left:max(calc(min(var(--f),var(--lw)) * 1% - 20px),var(--nm));transform:translateX(-100%);align-items:flex-end}
.wk-nb.out{left:calc(var(--f) * 1% + 22px);align-items:flex-start}
.wk-n{font:800 var(--fs)/.92 "WkNum";letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.wk-n small{font-size:.42em;font-weight:700;margin-left:4px}
.wk-wk{font-size:20px;line-height:28px;font-weight:500;margin-top:10px;color:@OK_T}
.wk-wk b{font-family:"WkNum";font-weight:700;margin-left:6px}
.wk-fill .wk-wk{color:@FSUB}
/* 要拍板 */
.wk-dc{bottom:30px;display:flex;flex-direction:column;align-items:flex-start;gap:10px;white-space:nowrap;color:@INK}
.wk-pill{font-size:20px;line-height:28px;font-weight:700;color:@RISK_T;background:@RISK_BG;box-shadow:0 0 0 1px @RISK_LN;border-radius:999px;padding:2px 14px;margin-bottom:4px}
.wk-op{display:flex;align-items:center;font-size:22px;line-height:32px;font-weight:500}
.wk-op b{width:32px;height:32px;border-radius:50%;box-shadow:0 0 0 1.5px currentColor;display:inline-flex;align-items:center;justify-content:center;font-family:"WkNum";font-size:18px;font-weight:700;margin-right:12px}
.wk-op em{font-size:20px;line-height:26px;font-weight:700;color:@OK_T;box-shadow:0 0 0 1px currentColor;border-radius:8px;padding:0 8px;margin-left:12px}
.wk-fill .wk-dc{visibility:hidden}
/* 頁尾 */
.wk-key{display:flex;gap:30px;font-size:20px;line-height:28px;color:@MUTE;white-space:nowrap}
.wk-key span{display:flex;align-items:center;gap:9px}
.wk-key i{display:block;width:22px;height:14px;border-radius:4px}
.k-box{box-shadow:inset 0 0 0 1.5px @MUTE}
.k-bar{height:10px!important;border-radius:5px!important;box-shadow:inset 0 0 0 1.5px @MUTE}
.k-ok{background:linear-gradient(180deg,@OK,@OK_D);box-shadow:inset 0 0 0 1px rgba(14,107,79,.25)}
.k-wk{background:@OK_B}
.k-pl{width:0!important;height:20px!important;border-radius:0!important;border-left:2px dotted @INK;opacity:.6;margin:0 10px}
.k-gap{background:@H_RISK;box-shadow:inset 0 0 0 1px @RISK_LN}
.k-ext{box-shadow:inset 0 0 0 1.5px @RISK;background:transparent;border:1.5px dashed @RISK;box-shadow:none}
.wk-src{font-size:19px;line-height:28px;color:@MUTE;white-space:nowrap}
/* 下一頁才有的：月份、格線、今天、不加人的那一段、長條後面的數字 */
.wk-mg{width:1px;background:@EDGE}
.wk-ml{font-size:20px;line-height:28px;color:@MUTE;white-space:nowrap}
.wk-td{width:2px;background:repeating-linear-gradient(180deg,@INK 0 2px,transparent 2px 6px);opacity:.55}
.wk-tdl{transform:translateX(-50%);font-size:20px;line-height:28px;font-weight:700;white-space:nowrap}
.wk-tdl span:last-child{font-family:"WkNum"}
.wk-ext{border:2px dashed @RISK;border-radius:16px;background:rgba(255,245,238,.6);display:flex;align-items:center;padding-left:18px}
.wk-ext span{font-size:20px;line-height:28px;font-weight:500;color:@RISK_T;white-space:nowrap}
.wk-p2n{font:700 30px/32px "WkNum";font-variant-numeric:tabular-nums;white-space:nowrap}
.wk-p2n small{font-size:.6em;margin-left:2px}
.wk-p2n.wk-p2in{transform:translateX(-100%);color:@FTX;z-index:1}
/* 換頁：格子縮成長條（位置與大小由 CSS 補間，按到一半再按會從當下折回去）*/
.wk.wk-p2 .wk-card{left:var(--x2)!important;top:var(--y2)!important;width:var(--w2)!important;height:64px!important;border-radius:16px}
.wk.wk-p2 .wk-nm{left:20px;top:16px;font-size:22px;line-height:32px}
.wk .wk-p1{transition:opacity .3s}
.wk.wk-p2 .wk-p1{opacity:0!important;pointer-events:none}
.wk .wk-p2o{opacity:0;transition:opacity .25s;pointer-events:none}
.wk.wk-p2 .wk-p2o{opacity:1;transition:opacity .45s .4s}
.wk.wk-p2 .wk-p2n,.wk.wk-p2 .wk-ext,.wk.wk-p2 .wk-td,.wk.wk-p2 .wk-tdl{transition:opacity .45s .8s}
.wk.wk-p2 .wk-td,.wk.wk-p2 .wk-mg{opacity:.55}
.wk.wk-p2 .wk-mg{opacity:1}
/* 動態：俐落快停。每個 keyframes 只寫起點，跑完交還給平常的樣式 */
@keyframes wk-fade{from{opacity:0;transform:translateY(8px)}}
@keyframes wk-in{from{opacity:0;transform:translateY(16px)}}
@keyframes wk-late{from{opacity:0}}
@keyframes wk-wipe{from{clip-path:inset(0 100% 0 0)}}
@keyframes wk-drop{from{clip-path:inset(0 0 100% 0)}}
@keyframes wk-dim{0%,100%{opacity:1;filter:none}12%,88%{opacity:.4;filter:saturate(.15)}}
.play .wk-fade{animation:wk-fade .5s cubic-bezier(.2,.8,.2,1) var(--d) backwards}
.play .wk-card{animation:wk-in .5s cubic-bezier(.2,.8,.2,1) var(--di) backwards}
.play .wk-card.wk-dim{animation:wk-in .5s cubic-bezier(.2,.8,.2,1) var(--di) backwards,wk-dim @DIMs ease @FOCUSs}
.play .wk-late{animation:wk-late .35s ease-out var(--d) backwards}
.play .wk-pl.wk-late{animation:wk-drop .45s cubic-bezier(.2,.8,.2,1) var(--d) backwards}
.play .wk-gap.wk-late{animation:wk-wipe .5s cubic-bezier(.2,.8,.2,1) var(--d) backwards}
.play .wk-obt.wk-fade{animation:wk-wipe .7s cubic-bezier(.2,.8,.2,1) var(--d) backwards}
"""

JS = """
<script>
(function(){
  var root = document.getElementById('wk-root'); if (!root) return;
  /* 換頁：只切一個 class，位置與大小由 CSS 補間；按鈕在這個片段的外面，所以掛在 document 上 */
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
    els, k, end = build()
    faces, nbytes = font_faces()
    css = CSS
    for key, val in (("@FACES", faces), ("@CANVAS", CANVAS), ("@CARD", CARD), ("@EDGE", EDGE), ("@INK", INK), ("@SUB", SUB), ("@MUTE", MUTE),
                     ("@OK_D", OK_D), ("@OK_B2", OK_B2), ("@OK_B", OK_B), ("@OK_E", OK_E), ("@OK_T", OK_T), ("@OK_B2", OK_B2), ("@FTX", TH["FTX"]), ("@FSUB", TH["FSUB"]), ("@FPL", TH["FPL"]), ("@OK", OK),
                     ("@H_RISK", hatch(RISK, RISK_BG)), ("@RISK_T", RISK_T), ("@RISK_BG", RISK_BG), ("@RISK_LN", RISK_LN), ("@RISK", RISK),
                     ("@DIMs", f"{3.1 * PACE:.2f}s"), ("@FOCUSs", f"{4.5 * PACE:.2f}s")):
        css = css.replace(key, val)
    out = ["<style>" + css + "</style>", '<div class="wk" id="wk-root">', *els, "</div>", JS]
    (HERE / "wk.html").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wk.html：動態 {end * PACE:.1f} 秒，字型 {nbytes} bytes，檔案 {len(chr(10).join(out).encode()) // 1024} KB")
    for p in k["ps"]:
        print(f'  {p["name"]}：{p["lw"]}→{p["tw"]}，計畫 {p["plan"]:.1f}，格子 {p["w"]:.0f}×{p["h"]:.0f}，落後 {p["behind"]}')
    print(f'  整體 {k["o_lw"]}→{k["o_tw"]}；不加人延到 {k["risk"]["late"]}')


if __name__ == "__main__":
    main()
