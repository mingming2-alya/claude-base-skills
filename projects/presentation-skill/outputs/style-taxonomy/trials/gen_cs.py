#!/usr/bin/env python3
"""產生 cs.html：顧問報告的招牌頁（2026-12-10，第一批的第一張；沒有送獨立審查，使用者自己看）。

題目：年度成果與次年規劃（虛構的「山雀科技 營運數位化辦公室」，指標是流程自動化率）。
原本的媒材是顧問公司的報告頁：一頁一張圖表，圖表本身就是論證。

這是第三版。第一版多了資料列、圖例、座標刻度、三段說明的內文、兩行註腳；使用者看過說
「小字好多，很不友善，就是內容不夠精簡」。第二版全部拿掉，她說「刪過頭，加回一些」，
並問「縱軸的意思？」。第三版加回三樣：縱軸的名稱與刻度、規劃三項的上線季度與準備度、
三句話各一行原因；字都在 20px 以上（見「走過的彎路」）。
第四版是她看過第三版後的兩點：「背景跟內容沒有合在一起」「這一頁跟下一頁的銜接，還是很像一般 PPT，
沒有發揮 html 的最大特色」。改法見講究 13、14。

顧問報告頁的講究（做的時候逐條對照）：
  1. 一頁一張圖，圖就是主視覺。年度成果與次年規劃接成同一座橋（瀑布圖）：
     左半是 2026 實績、右半是 2027 規劃，由左讀到右就是時間。
  2. 數字要對得起來。每一根增減加起來等於下一根總數；百分點背後有流程數
     （93／300、150／320、198／320），程式用 assert 檢查，圖與右欄用同一份資料。
  3. 長條從零開始，不截斷座標；小的增減就是薄薄一片，不放大。
  4. 顏色只有三種語意：墨色＝年底的總數、松石綠＝增加、紅＝減少。
     實績是實心、規劃是斜線（同一個顏色加斜線，不另外加顏色）。
  5. 字直接標在東西旁邊，不另外放圖例：每一根上面就是它的數字，
     括線上寫「2026 實績」「2027 規劃」，虛線旁寫「目標 45」；
     規劃三項的底下直接寫「Q1 上線」與準備度（四分圓旁邊就寫字，不用對照表）。
     縱軸要寫出它是什麼（「自動化率（%）」）並留四個刻度：少了它讀的人不知道長條的高度代表什麼。
  6. 圖上的 ①②③ 對到右欄的三句話；一句一個重點，底下一行原因，不重抄圖上的數字標籤。
  7. 小字要少。整頁最小的字是頁尾那一行（19px），其餘都在 20px 以上；
     頁尾只留一行：指標的定義、資料來源。
  8. 版面靠細線與對齊撐起來，不靠框與陰影：2px 的主線只有頁首一條與零軸一條，其餘都是 1px 細線；
     所有數字用同一套等寬數字（Archivo）。
  9. 字分三階：標題是襯線體（思源宋體 700）、數字是 Archivo 700–800、內文是黑體 400–500。
 10. 頁面標題寫「這一頁是什麼」（使用者的規則），結論放在右欄的三句話。
 11. 動態照讀圖的順序：零軸先到，長條一根一根長出來，連接線先到、長條才長，數字跟著長條數上去；
     括線上的合計跟著每一根累加（+9、+15、+19，減項到了退回 +16）；
     2026 年底那一根長到頂時，右欄的大數字同時數到 47。整段慢而穩，不彈跳。
     全部到齊後，三句話一句一句出現，圖上對應的那一欄同時亮一下。全長約 17 秒（使用者說節奏剛好）。
 12. 游標移到某一欄（或右欄的某一句），那一欄整條亮起，其餘退後。
 13. 背景跟內容是同一套東西，不是底圖上貼一張圖：
     整頁是兩張紙。左邊是已經發生的 2026（素紙、實心的墨），右邊是還沒發生的 2027
     （一條上下出血的淺色紙，上面有橫線，長條是斜線）。標題也照同一條邊界拆成兩半，
     各自站在自己那張紙上。紙上的橫線每 10 個百分點一條，對齊左邊縱軸的刻度。
     長條用 multiply 疊在紙上，紙紋蓋在最上面，所以紙的顏色、橫線、細紋都會透進長條與字裡。
     不用圓角卡片與陰影（第三版的白卡片是「浮在背景上」的主因）。
 14. 換頁不是切到另一張圖，是同一批東西搬到新的位置（按「換到下一頁」）：
     下一頁是「2027 年規劃：三項計畫的時程」，縱軸不變，橫軸換成四季。
     規劃那張紙往左鋪滿，2026 的實績往左退場，只留 2026 年底那一根滑到最左邊當起點；
     三根規劃的長條高度不變、往右拉長到年底，變成一階一階的台階；欄名與數字跟著飛到台階旁邊；
     標題的「2027 年規劃」滑到左上角，後面接上「：三項計畫的時程」；右欄兩個大數字不動，三句話換成各季。
     做法是每個東西帶著兩頁的位置，換頁只切一個 class，位置由 CSS 補間，
     所以按到一半再按一次，會從當下的位置折回去（一般簡報軟體的換頁做不到這個）。

這一頁是最精緻的做法（招牌頁＝最精緻）。簡單版可以省的：紙的細紋與橫線、換頁時的搬移（改成淡入淡出）、數字跟著數上去、
括線合計的累加、游標連動、說明出現時對應的那一欄亮一下、右欄大數字的斜線填色（改成灰色實心）。
不能省的：橋的加總對得起來、實績與規劃的區分（含兩張紙）、從零開始的座標與縱軸的名稱、圖上標記與說明的對應、資料來源。

走過的彎路：
  - 第一版照顧問報告的慣例把「該有的」都放上去：圖號與單位、四項圖例、座標刻度與格線、
    圖下三列對齊的資料列（流程數、生效時間、準備度的四分圓，共 33 格）、三段說明各兩行內文、
    大數字底下的補充、兩行註腳。每一樣都對齊、都對得起來，但加起來是一整頁 17 到 20px 的小字。
    使用者的回覆：「大致可以，但小字好多，很不友善，就是內容不夠精簡」。
    第二版全部拿掉，只留橋、括線、三個標記、兩個大數字、三句話、一行來源；
    圖拉寬（欄距 94 → 108）、拉高（每個百分點 6 → 7.5 像素），字跟著放大。
    教訓：「顧問報告該有的東西」不等於每一樣都要放；先問這一頁少了它會不會看不懂。
  - 第二版刪過頭。使用者的回覆：「刪過頭，加回一些」，並問「縱軸的意思？」。
    拿掉座標刻度後，圖上沒有任何地方說長條的高度是什麼；次年規劃只剩三個數字，沒有時間與準備到哪；
    三句話只有結論、沒有原因。第三版加回這三樣，其餘（流程數資料列、圖例、圖號、註腳、
    大數字底下的補充）維持拿掉。
    教訓：精簡的界線是「少了它會不會看不懂」，縱軸是什麼、計畫什麼時候做，屬於少了就看不懂的。
  - 第三版把規劃那一半墊在一張白色圓角卡片上（有陰影），底下是有細紋的米色紙。
    使用者說「背景跟內容沒有合在一起」（跟她對 ASCII 那一張說的同一件事）。
    原因：背景只是底色，內容是另外貼上去的一層；卡片的陰影更強調「浮著」。
    第四版讓背景自己有意義（兩張紙＝兩個年度，橫線＝縱軸的刻度），標題與圖都照它對齊。
    教訓（兩張招牌頁都被說同一句話）：背景要參與內容的結構，不能只是底色加紋理。
  - 截換頁途中的畫面時，直接等幾百毫秒再截會截到已經結束的樣子（無頭瀏覽器截圖本身就要半秒以上）；
    要用 document.getAnimations() 把補間暫停、把 currentTime 設到要看的時間再截。
  - 換頁的補間寫在 .cs-mx 這類 class 上時，會被「[data-k] 的變淡」那條規則蓋掉（它的選擇器比較重）；
    兩邊都寫成 .cs 開頭、補間那條放後面。
  - 下一頁的台階若也用 multiply，紅色的風險保留疊在綠色台階上會變成髒褐色；那一片改回一般疊法。
  - 橫向格線加回來會跟括線只差 3 個像素、兩條平行線打架；所以縱軸只留名稱、刻度數字與短刻度線。
  - 年度目標與「超出 2 個百分點」原本想在 2026 年底那一根旁邊放實心小牌，
    但那裡同時有總數、連接線、減項的標籤，擠不下；改成圖上只留一條虛線、「目標 45」與標記 ①
    （標記放在虛線的尾端），「超出」寫在右欄第一句。
  - 2027 的大數字用斜線填色，% 維持實心（小字填斜線會糊）。
  - 括線原本兩段畫在同一個高度，2026 那一段離它的長條很遠；改成各自貼著那一段最高的長條。
  - 右欄的三句話讓瀏覽器自己斷行會把「年度目標」拆開；改成自己指定在哪裡斷。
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
import math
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
READY = {3: "已核定", 2: "規格中", 1: "評估中"}     # 準備度的三種狀態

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
PX0, PITCH, GAP, BW = 150, 104, 80, 64      # 圖的左緣（左邊留給縱軸）、欄距、實績與規劃之間的空隙、長條寬
Y0, S = 856, 6.9                             # 零軸的位置、每個百分點幾個像素
YTOP = 360
YBOT = 980                                   # 圖區（含欄名與規劃的兩列）的下緣
RX, RW = 1432, 392                           # 右欄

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
    """四分圓：q 是填滿幾格（1 到 3）。"""
    a = 2 * math.pi * q / 4
    x, y = 11 + 9.2 * math.sin(a), 11 - 9.2 * math.cos(a)
    return (f'<svg class="cs-hv" viewBox="0 0 22 22"><circle cx="11" cy="11" r="9.2" fill="{CARD}" stroke="{INK}" stroke-width="1.6"/>'
            f'<path d="M11,11 L11,1.8 A9.2,9.2 0 {1 if q > 2 else 0} 1 {x:.2f},{y:.2f} Z" fill="{INK}"/></svg>')


# 下一頁（示範換頁用）：同一個縱軸，橫軸換成 2027 年的四季
QX0, QW = 320, 232
GO = [QX0 + QW * (j + 0.5) for j in range(3)]      # 三項計畫上線的位置（各季的中間）
END = QX0 + QW * 4
BAND_R = 1404                                      # 規劃那一張紙的右緣（也是右欄的分隔）


def mv(x2=None, y2=None, w2=None, md=0.0):
    """換到下一頁時要搬到哪裡：回傳 (class, style)。沒給的方向不動。"""
    cls, sty = [], []
    for key, v, c in (("x2", x2, "cs-mx"), ("y2", y2, "cs-my"), ("w2", w2, "cs-mw")):
        if v is not None:
            cls.append(c)
            sty.append(f"--{key}:{v:.1f}px")
    if md:
        sty.append(f"--md:{md:.2f}s")
    return " ".join(cls), ";".join(sty)


def build():
    cols, k = columns()
    H, svg, top = [], [], []                 # 一般的元素、線、最上層的元素
    T = {}
    px1 = PX0 + PITCH * 11 + GAP
    plan_x = PX0 + PITCH * 6 + GAP
    band1, band2 = plan_x - 8, 256

    # ── 頁首：標題分成兩半，跟底下兩張紙、圖的兩半對齊 ──
    H.append(f'<div class="cs-trk" style="left:{ML}px;top:44px"><i></i>{t5("山雀科技")}<b>{t5("營運數位化辦公室")}</b><em>{t4("2026 年度報告")}</em></div>')
    H.append(f'<h3 class="cs-ttl cs-p1" style="left:{ML}px;top:106px">{serif("2026 年度成果")}</h3>')
    H.append(f'<h3 class="cs-ttl cs-mx" style="left:{band1 + 26}px;top:106px;--x2:{ML}px">{serif("2027 年規劃")}<span class="cs-p2o">{serif("：三項計畫的時程")}</span></h3>')
    H.append(f'<p class="cs-sub cs-p1" style="left:{ML}px;top:190px">{t4("流程自動化率（%）與每一項帶來的增減")}</p>')
    H.append(f'<p class="cs-sub cs-p1f" style="left:{band1 + 26}px;top:190px">{t4("斜線是規劃，還沒發生")}</p>')
    H.append(f'<p class="cs-sub cs-p2o" style="left:{ML}px;top:190px">{t4("流程自動化率（%）在 2027 年各季的變化")}</p>')
    svg.append(f'<line class="cs-l2" x1="{ML}" y1="88" x2="{MR}" y2="88"/>')
    svg.append(f'<line class="cs-l1" x1="{ML}" y1="258" x2="{MR}" y2="258"/>')

    # ── 零軸與縱軸（兩頁共用，不動）──
    svg.append(f'<path class="cs-l2 cs-draw" pathLength="1" style="{st(d=0.2, u=0.9)}" d="M{PX0},{Y0} H{px1}"/>')
    H.append(f'<div class="cs-ax cs-fade" style="{st(left=ML, top=yv(60) - 62, d=0.3)}">{t5("自動化率（%）")}</div>')
    for v in (0, 20, 40, 60):
        H.append(f'<div class="cs-tick cs-fade" style="{st(left=PX0 - 74, top=yv(v) - 14, d=0.3)}">{n6(str(v))}</div>')
        if v:
            svg.append(f'<line class="cs-l1 cs-fade" style="{st(d=0.3)}" x1="{PX0 - 10}" y1="{yv(v):.1f}" x2="{PX0}" y2="{yv(v):.1f}"/>')

    # ── 長條 ──
    t = 1.0
    bars, seq, run = {}, {"act": [], "plan": []}, {"act": 0, "plan": 0}
    dx5 = cx(0) - cx(5)
    for i, c in enumerate(cols):
        x = cx(i) - BW / 2
        neg = c["val"] < 0 and c["kind"] == "delta"
        typ = ("tot" if c["kind"] == "total" else "neg" if neg else "pos")
        if c["grp"] == "plan":
            typ = "p" + typ
        yc = yv((c["lo"] + c["hi"]) / 2)
        j = i - 6
        # 換到下一頁時：實績那幾根退場，2026 年底移到最左邊，規劃三項往右拉長成台階，風險保留移到年底
        if i < 5:
            mb = mvv = ml = ("cs-p1", "")
        elif i == 5:
            mb, mvv, ml = mv(x2=x + dx5, md=0.05), mv(x2=cx(i) - PITCH / 2 - 10 + dx5, md=0.05), mv(x2=cx(i) - PITCH / 2 - 6 + dx5, md=0.05)
        elif i < 9:
            mb = mv(x2=GO[j], w2=END - GO[j], md=0.1 + 0.08 * j)
            mvv = mv(x2=GO[j] - 88, y2=yc - 18, md=0.1 + 0.08 * j)
            ml = mv(x2=GO[j] - 172, y2=yc - 15, md=0.1 + 0.08 * j)
        elif i == 9:
            mb = mv(x2=END - 116, w2=116, md=0.34)
            mvv = mv(x2=END - 110, y2=yv(c["hi"]) - 42, md=0.34)
            ml = mv(x2=END - 204, y2=yv(c["hi"]) - 36, md=0.34)
        else:
            mb = mvv = ml = ("", "")
        if i == 6:                           # 換到 2027：先停一下，規劃那張紙先鋪上來
            t += 0.55
            bc, bs = mv(x2=band2, w2=BAND_R - band2)
            H.insert(0, f'<div class="cs-plan cs-wipe {bc}" style="{st(left=band1, top=0, width=BAND_R - band1, height=1080, d=t, u=1.0)};{bs}"></div>')
            t += 0.6
        if c["kind"] == "delta":
            lvl = c["hi"] if neg else c["lo"]
            xa = cx(i - 1) + BW / 2
            svg.append(f'<path class="cs-conn cs-draw cs-p1" pathLength="1" style="{st(d=t, u=0.3)}" d="M{xa:.1f},{yv(lvl):.1f} H{x:.1f}"/>')
            tb, dur = t + 0.22, 0.7
            if not seq[c["grp"]]:
                T["g_" + c["grp"]] = t
            seq[c["grp"]].append(f'{(tb + 0.1) * PACE:.2f}:{0.6 * PACE:.2f}:{run[c["grp"]]}:{run[c["grp"]] + c["val"]}')
            run[c["grp"]] += c["val"]
        else:
            if i > 0:
                xa = cx(i - 1) + BW / 2
                svg.append(f'<path class="cs-conn cs-draw cs-p1" pathLength="1" style="{st(d=t, u=0.3)}" d="M{xa:.1f},{yv(c["hi"]):.1f} H{x:.1f}"/>')
            tb, dur = t + (0.22 if i else 0), 1.05
        H.append(f'<div class="cs-bar cs-b-{typ} {"cs-dn" if neg else "cs-up"} {mb[0]}" data-k="{i}" '
                 f'style="{st(left=x, top=yv(c["hi"]), width=BW, height=(c["hi"] - c["lo"]) * S, d=tb, u=dur)};{mb[1]}"></div>')
        bars[i] = (tb, dur)
        if c["kind"] == "total":
            H.append(f'<div class="cs-val cs-tv cs-fade {mvv[0]}" data-k="{i}" style="{st(left=cx(i) - PITCH / 2 - 10, top=yv(c["hi"]) - 64, width=PITCH + 20, d=tb, u=0.4)};{mvv[1]}">'
                     f'<span data-cs-n="{c["val"]}" data-cs-d="{tb * PACE:.2f}" data-cs-u="{dur * PACE:.2f}">{n8(str(c["val"]))}</span><small>{n7("%")}</small></div>')
        else:
            sign = "−" if neg else "+"
            ytxt = yv(c["lo"]) + 6 if neg else yv(c["hi"]) - 42
            H.append(f'<div class="cs-val cs-dv {"cs-neg" if neg else ""} cs-fade {mvv[0]}" data-k="{i}" style="{st(left=cx(i) - PITCH / 2, top=ytxt, width=PITCH, d=tb + 0.1, u=0.4)};{mvv[1]}">'
                     f'{n7(sign)}<span data-cs-n="{abs(c["val"])}" data-cs-d="{(tb + 0.1) * PACE:.2f}" data-cs-u="{0.6 * PACE:.2f}">{n7(str(abs(c["val"])))}</span></div>')
        lab = t7(c["label"]) if c["kind"] == "total" else t5(c["label"])
        H.append(f'<div class="cs-lab {"cs-b" if c["kind"] == "total" else ""} cs-fade {ml[0]}" data-k="{i}" style="{st(left=cx(i) - PITCH / 2 - 6, top=Y0 + 14, width=PITCH + 12, d=t, u=0.4)};{ml[1]}">{lab}</div>')
        if c["grp"] == "plan" and c["ready"] is not None:
            qc, qs = mv(x2=GO[j] - PITCH / 2, y2=Y0 + 16, md=0.1 + 0.08 * j)
            H.append(f'<div class="cs-pq cs-fade {qc}" data-k="{i}" style="{st(left=cx(i) - PITCH / 2, top=Y0 + 50, width=PITCH, d=tb + 0.25, u=0.4)};{qs}">'
                     f'<b class="cs-p1f">{n7(c["when"])}{t7(" 上線")}</b><span>{harvey(c["ready"])}{t4(READY[c["ready"]])}</span></div>')
        # 游標連動用的整欄底色與感應區（只在這一頁用）
        H.insert(0, f'<div class="cs-band cs-p1f" data-k="{i}" style="{st(left=cx(i) - PITCH / 2, top=YTOP, width=PITCH, height=YBOT - YTOP - 8)}"></div>')
        top.append(f'<div class="cs-hit" data-k="{i}" style="{st(left=cx(i) - PITCH / 2, top=YTOP, width=PITCH, height=YBOT - YTOP - 8)}"></div>')
        t = tb + (dur if c["kind"] == "total" else 0.6)

        if i == 5:
            T["v26"] = bars[5]
            yt = yv(TARGET26)
            H.append(f'<div class="cs-tgt cs-wipe cs-p1" style="{st(left=cx(5) - BW / 2 - 12, top=yt - 1, width=BW + 12 + 36, d=t, u=0.6)}"></div>')
            H.append(f'<div class="cs-tgt cs-in cs-wipe cs-p1" style="{st(left=cx(5) - BW / 2, top=yt - 1, width=BW, d=t + 0.08, u=0.35)}"></div>')
            H.append(f'<div class="cs-tgl cs-fade cs-p1" style="{st(left=cx(5) + BW / 2 + 10, top=yt + 18, d=t + 0.4, u=0.4)}">{t5("目標")}<b>{n7(str(TARGET26))}</b></div>')
            T["tgt"] = t
            t += 0.8
    T["v27"] = bars[10]
    T["end27"] = t
    t += 0.7

    # ── 兩段的括線與合計（合計跟著每一根累加）；2027 那一段換頁時跟著拉寬 ──
    for (a, b, name, total, key) in ((1, 4, "2026 實績", k["v26"] - k["v25"], "act"), (6, 9, "2027 規劃", k["v27"] - k["v26"], "plan")):
        xa, xb, tb = cx(a) - BW / 2, cx(b) + BW / 2, T["g_" + key] - 0.1
        assert run[key] == total
        by = yv(max(c["hi"] for c in cols[a:b + 1])) - 66      # 這一段最高的長條，再讓出數字與標記的高度
        mc, ms = ("cs-p1", "") if key == "act" else mv(x2=GO[0], w2=END - GO[0], md=0.1)
        H.append(f'<div class="cs-brk cs-wipe {mc}" style="{st(left=xa, top=by, width=xb - xa, d=tb, u=0.7)};{ms}"></div>')
        H.append(f'<div class="cs-brl cs-fade {mc}" style="{st(left=xa, top=by - 62, width=xb - xa, d=tb + 0.2, u=0.5)};{ms}"><span>{t5(name)}</span>'
                 f'<b>{n8("+")}<span data-cs-seq="{"|".join(seq[key])}">{n8(str(total))}</span></b><span>{t5("個百分點")}</span></div>')

    # ── 右欄：兩個大數字（兩頁共用，不動）──
    d26, u26 = T["v26"]
    d27, u27 = T["v27"]
    H.append(f'<div class="cs-big cs-fade" style="{st(left=RX, top=290, d=d26, u=0.4)}"><span class="cs-bl">{t5("2026 年底實績")}</span>'
             f'<span class="cs-bn"><span data-cs-n="{k["v26"]}" data-cs-d="{d26 * PACE:.2f}" data-cs-u="{u26 * PACE:.2f}">{n8(str(k["v26"]))}</span><small>{n8("%")}</small></span></div>')
    H.append(f'<div class="cs-big cs-pl cs-fade" style="{st(left=RX + 208, top=290, d=d27, u=0.4)}"><span class="cs-bl">{t5("2027 年底目標")}</span>'
             f'<span class="cs-bn"><span data-cs-n="{k["v27"]}" data-cs-d="{d27 * PACE:.2f}" data-cs-u="{u27 * PACE:.2f}">{n8(str(k["v27"]))}</span><small>{n8("%")}</small></span></div>')
    svg.append(f'<line class="cs-l1" x1="{RX}" y1="482" x2="{MR}" y2="482"/>')

    # ── 右欄：三句話，對到圖上的 ①②③（每句一個重點，底下一行原因）──
    notes = [
        (5, (cx(5) + BW / 2 + 54, yv(TARGET26)), ("2026 超出年度目標", f"{k['v26'] - TARGET26} 個百分點"), f"三項上線合計帶來 {k['act_up']} 個百分點"),
        (4, (cx(4), yv(cols[4]["hi"]) - 30), ("唯一的減項：", f"年中新納入 {SCOPE} 項流程"), f"流程總數由 {k['total0']} 增為 {k['total1']} 項"),
        (9, (cx(9), yv(cols[9]["hi"]) - 30), ("2027 目標已先保留", f"{k['hold']} 個百分點的風險"), f"三項計畫合計是 {k['plan_up']} 個百分點"),
    ]
    ny = 514
    for j, (col, (mx, my), head, why) in enumerate(notes):
        tn = t + j * 1.15
        H.append(f'<div class="cs-mk cs-pop cs-p1" data-k="{col}" style="{st(left=mx - 15, top=my - 15, d=tn, u=0.45)}">{n7(str(j + 1))}</div>')
        H.append(f'<div class="cs-note cs-fade cs-p1f" data-k="{col}" data-note style="{st(left=RX, top=ny, width=RW, d=tn + 0.1, u=0.6)}">'
                 f'<i class="cs-mk">{n7(str(j + 1))}</i><h4>{t7(head[0])}<br>{t7(head[1])}</h4><p>{t4(why)}</p></div>')
        H.insert(0, f'<div class="cs-band cs-pulse" style="{st(left=cx(col) - PITCH / 2, top=YTOP, width=PITCH, height=YBOT - YTOP - 8, d=tn, u=1.5)}"></div>')
        # 下一頁的三句話：同一個位置，換成三項計畫各在哪一季上線
        c = cols[6 + j]
        why2 = f"{c['lo']}% → {c['hi']}%" + (f"，保留 {k['hold']} 後是 {k['v27']}%" if j == 2 else "")
        if j == 0:
            why2 = "自動化率 " + why2
        H.append(f'<div class="cs-mk cs-p2o" style="{st(left=GO[j] - 15, top=yv(c["hi"]) - 15)}">{n7(str(j + 1))}</div>')
        H.append(f'<div class="cs-note cs-p2o" style="{st(left=RX, top=ny, width=RW)}">'
                 f'<i class="cs-mk">{n7(str(j + 1))}</i><h4>{t7(c["when"] + " " + c["label"] + "上線")}</h4><p>{t4(why2)}</p></div>')
        ny += 152
    t += 1.15 * 2 + 1.0

    # ── 下一頁才有的：四季的欄名與分隔線、頭尾兩條連接線 ──
    for q in range(5):
        xq = QX0 + QW * q
        svg.append(f'<line class="cs-l1 cs-p2o" x1="{xq}" y1="{yv(60):.1f}" x2="{xq}" y2="{Y0 + 44}"/>')
        if q < 4:
            H.append(f'<div class="cs-lab cs-b cs-p2o" style="{st(left=xq, top=Y0 + 14, width=QW)}">{n7("Q" + str(q + 1))}</div>')
    svg.append(f'<path class="cs-conn cs-p2o" d="M{cx(0) + BW / 2:.1f},{yv(k["v26"]):.1f} H{GO[0]:.1f}"/>')
    svg.append(f'<path class="cs-conn cs-p2o" d="M{END:.1f},{yv(k["v27"]):.1f} H{cx(10) - BW / 2:.1f}"/>')

    # ── 頁尾：定義、來源、頁碼（只留一行）──
    svg.append(f'<line class="cs-l1" x1="{ML}" y1="1000" x2="{MR}" y2="1000"/>')
    H.append(f'<div class="cs-ft" style="left:{ML}px;top:1012px">{t4("自動化率＝已自動化的流程數 ÷ 流程總數。資料來源：營運數位化辦公室流程盤點，2026 年 11 月。內容為虛構示範。")}</div>')
    H.append(f'<div class="cs-pg" style="right:{1920 - MR}px;top:1012px">{n6("12")}</div>')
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
.cs-grain{opacity:.55;mix-blend-mode:multiply;pointer-events:none}
.cs-l1{stroke:@LINE;stroke-width:1;fill:none}
.cs-l2{stroke:@INK;stroke-width:2;fill:none}
.cs-conn{stroke:@INK;stroke-width:1;stroke-opacity:.55;fill:none}
.cs-brk{height:10px;border:1.2px solid @INK;border-bottom:0}
.cs b,.cs em,.cs i{font-style:normal}
.cs-trk{font-size:20px;font-weight:500;letter-spacing:.08em;color:@SUB;white-space:nowrap;display:flex;align-items:center}
.cs-trk i{width:10px;height:10px;background:@ACC;margin-right:14px}
.cs-trk b{font-weight:500;margin-left:18px;color:@INK}
.cs-trk em{margin-left:18px;padding-left:18px;border-left:1px solid @LINE;font-weight:400}
.cs-ttl{font-family:"CsSerif","Noto Serif TC","Songti TC",serif;font-weight:700;font-size:64px;line-height:76px;letter-spacing:.02em;white-space:nowrap}
.cs-sub{font-size:28px;line-height:40px;color:@SUB;white-space:nowrap}
.cs-ax{font-size:20px;font-weight:500;line-height:28px;color:@SUB;white-space:nowrap}
.cs-tick{width:56px;text-align:right;font:600 20px/28px "CsNum";color:@MUTE;font-variant-numeric:tabular-nums}
/* 規劃那一張紙：上下出血的一條，橫線對齊縱軸的刻度（每 10 個百分點一條）*/
.cs-plan{background:repeating-linear-gradient(to bottom,@RULE 0 1px,transparent 1px @RSTEPpx) 0 @RTOPpx/100% @RHpx no-repeat,@CARD;border-left:1px solid @LINE;border-right:1px solid @LINE}
.cs-bar{clip-path:inset(0 0 0 0);mix-blend-mode:multiply}
.cs-b-tot{background:@INK}
.cs-b-pos{background:@ACC}
.cs-b-neg{background:@RED}
.cs-b-ppos{background:@H_ACC;box-shadow:inset 0 0 0 1.5px @ACC}
.cs-b-pneg{background:@H_RED;box-shadow:inset 0 0 0 1.5px @RED;mix-blend-mode:normal}
.cs-b-ptot{background:@H_INK;box-shadow:inset 0 0 0 1.5px @INK}
.cs-val{text-align:center;font-family:"CsNum";font-variant-numeric:tabular-nums;white-space:nowrap}
.cs-tv{font-weight:800;font-size:52px;line-height:58px;letter-spacing:-.01em}
.cs-tv small{font-weight:700;font-size:26px;margin-left:2px}
.cs-dv{font-weight:700;font-size:31px;line-height:36px;color:@ACC}
.cs-dv.cs-neg{color:@RED}
.cs-lab{text-align:center;font-size:22px;font-weight:500;line-height:30px;white-space:nowrap}
.cs-lab.cs-b{font-weight:700}
.cs-pq{text-align:center;white-space:nowrap}
.cs-pq b{display:block;font:700 22px/30px "CsNum","CsSans";color:@INK}
.cs-pq span{display:block;font-size:20px;line-height:30px;color:@SUB}
.cs-hv{width:19px;height:19px;vertical-align:-3px;margin-right:6px}
.cs-tgt{height:2px;background:repeating-linear-gradient(90deg,@INK 0 7px,transparent 7px 12px)}
.cs-tgt.cs-in{background:repeating-linear-gradient(90deg,@PAPER 0 7px,transparent 7px 12px)}
.cs-tgl{font-size:20px;font-weight:500;line-height:26px;color:@SUB;white-space:nowrap}
.cs-tgl b{font:700 21px/26px "CsNum";margin-left:6px;color:@INK}
.cs-brl{display:flex;justify-content:center;align-items:baseline;gap:14px;font-size:22px;font-weight:500;color:@SUB;white-space:nowrap;line-height:52px}
.cs-brl b{font:800 46px/52px "CsNum";color:@ACC;font-variant-numeric:tabular-nums;letter-spacing:-.01em}
.cs-big{display:flex;flex-direction:column;width:192px}
.cs-bl{font-size:22px;font-weight:500;line-height:30px;color:@SUB;white-space:nowrap}
.cs-bn{font:800 112px/112px "CsNum";letter-spacing:-.03em;font-variant-numeric:tabular-nums;margin-top:12px;white-space:nowrap}
.cs-bn small{font-size:44px;letter-spacing:0;margin-left:5px}
.cs-pl .cs-bn>span{color:transparent;background:@H_BIG;-webkit-background-clip:text;background-clip:text;-webkit-text-stroke:2px @INK;paint-order:stroke fill}
.cs-mk{width:30px;height:30px;border-radius:50%;background:@INK;color:@PAPER;font:700 17px/30px "CsNum";text-align:center;box-shadow:0 0 0 3px @PAPER}
.cs-note{padding-left:48px}
.cs-note .cs-mk{position:absolute;left:0;top:5px;display:block;box-shadow:none}
.cs-note h4{margin:0;font-size:28px;font-weight:700;line-height:40px;white-space:nowrap}
.cs-note p{margin:6px 0 0;font-size:22px;line-height:32px;color:@SUB;white-space:nowrap}
.cs-ft{font-size:19px;line-height:28px;color:@SUB;white-space:nowrap}
.cs-pg{font:600 19px/28px "CsNum";color:@SUB}
.cs-band{background:@ACC;opacity:0;transition:opacity .25s}
.cs-hit{cursor:default}
/* 游標連動：這一欄亮，其餘退後 */
.cs [data-k]{transition:opacity .25s}
.cs.cs-focus [data-k]:not(.cs-hot):not(.cs-hit):not(.cs-band){opacity:.28}
.cs.cs-focus .cs-band.cs-hot{opacity:.07}
/* 換頁：同一批東西搬到新的位置（不是切換畫面），所以按到一半再按一次會從當下的位置折回去 */
.cs .cs-mx,.cs .cs-my,.cs .cs-mw{transition:left 1.15s cubic-bezier(.7,0,.2,1) var(--md,0s),top 1.15s cubic-bezier(.7,0,.2,1) var(--md,0s),width 1.15s cubic-bezier(.7,0,.2,1) var(--md,0s),opacity .25s}
.cs.cs-p2 .cs-mx{left:var(--x2)!important}
.cs.cs-p2 .cs-my{top:var(--y2)!important}
.cs.cs-p2 .cs-mw{width:var(--w2)!important}
.cs .cs-p1{transition:opacity .45s,transform .7s cubic-bezier(.5,0,.2,1)}
.cs.cs-p2 .cs-p1{opacity:0!important;transform:translateX(-56px);pointer-events:none}
.cs .cs-p1f{transition:opacity .4s}
.cs.cs-p2 .cs-p1f{opacity:0!important;pointer-events:none}
.cs .cs-p2o{opacity:0;transition:opacity .3s;pointer-events:none}
.cs.cs-p2 .cs-p2o{opacity:1;transition:opacity .6s .8s}
.cs.cs-p2 .cs-hit{pointer-events:none}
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
    if (root.classList.contains('cs-p2')) k = null;
    root.querySelectorAll('.cs-hot').forEach(function(e){ e.classList.remove('cs-hot'); });
    if (k == null) { root.classList.remove('cs-focus'); return; }
    root.classList.add('cs-focus');
    root.querySelectorAll('[data-k="' + k + '"]').forEach(function(e){ e.classList.add('cs-hot'); });
  }
  root.querySelectorAll('.cs-hit,[data-note]').forEach(function(e){
    e.addEventListener('pointerenter', function(){ hot(e.dataset.k); });
    e.addEventListener('pointerleave', function(){ hot(null); });
  });
  /* 換頁：只切一個 class，位置由 CSS 補間；按鈕在這個片段的外面，所以掛在 document 上 */
  function page(p2){
    hot(null);
    root.classList.toggle('cs-p2', p2);
    var b = document.getElementById('cs-next'); if (b) b.textContent = p2 ? '回到這一頁' : '換到下一頁';
  }
  document.addEventListener('click', function(e){ if (e.target && e.target.id === 'cs-next') page(!root.classList.contains('cs-p2')); });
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
    new MutationObserver(function(){ if (sc.classList.contains('play')) { page(false); run(); } }).observe(sc, {attributes:true, attributeFilter:['class']});
  }
})();
</script>
"""


def main():
    H, svg, top, total = build()
    faces, nbytes = font_faces()
    css = CSS
    for key, val in (("@FACES", faces), ("@PAPER", PAPER), ("@CARD", CARD), ("@INK", INK), ("@SUB", SUB), ("@MUTE", MUTE),
                     ("@LINE", LINE), ("@HAIR", HAIR), ("@RULE", "#E7E2D7"), ("@RSTEP", f"{10 * S:.0f}"), ("@RTOP", f"{yv(60):.0f}"), ("@RH", f"{60 * S + 1:.0f}"), ("@H_ACC", hatch(ACC, ACC_T)), ("@H_RED", hatch(RED, RED_T)),
                     ("@H_INK", hatch(INK, INK_T, 1.3)), ("@H_BIG", hatch(INK, PAPER, 1.1)), ("@ACC", ACC), ("@RED", RED)):
        css = css.replace(key, val)
    out = ["<style>" + css + "</style>", '<div class="cs" id="cs-root">',
           *[h for h in H if 'class="cs-plan' in h or 'class="cs-band' in h],
           '<svg viewBox="0 0 1920 1080" aria-hidden="true">', *svg, "</svg>",
           *[h for h in H if not ('class="cs-plan' in h or 'class="cs-band' in h)], *top, GRAIN, "</div>", JS]
    (HERE / "cs.html").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"cs.html：動態 {total * PACE:.1f} 秒，字型 {nbytes} bytes，檔案 {len(chr(10).join(out).encode()) // 1024} KB")


if __name__ == "__main__":
    main()
