#!/usr/bin/env python3
"""產生 cs.html：顧問報告的招牌頁（2026-12-10，第一批的第一張；沒有送獨立審查，使用者自己看）。

題目：年度成果與次年規劃（虛構的「山雀科技 營運數位化辦公室」，指標是流程自動化率）。
原本的媒材是顧問公司的報告頁：一頁一張圖，圖本身就是論證。

這是第六版（第五版的方向她說對，但「版面變很亂」；這一版只整理版面，見講究 2）。前四版都是「一張底紙，上面放一張瀑布圖，旁邊一欄說明」。使用者的回覆一路是：
  第一版「小字好多，很不友善，就是內容不夠精簡」；第二版「刪過頭，加回一些」「縱軸的意思？」；
  第三版「背景跟內容沒有合在一起」「換頁還是很像一般 PPT」；
  第四版（兩張紙、橫線對齊刻度）「還不夠」「內容還沒有跟背景一起說故事的感覺，兩者像是可以拆開的」
  「整體質感不夠精緻」。換頁她說「視內容，不一定要寫死」，可以輪流用鏡頭推進去、或圖直接變形成另一種圖。
第五版把圖跟背景做成同一個東西：整頁就是那張圖。

顧問報告頁的講究（做的時候逐條對照）：
  1. 整頁是一個畫面，沒有「底」與「貼在上面的圖」之分：
     頁面的寬度是先後順序（2025 年底到 2027 年底，十欄等寬，「現在」在正中間），頁面的底邊是 0%，
     往上是流程自動化率。已經做到的是一整片實心的地，從左邊、下邊出血；
     明年要墊上去的是疊在地上面的斜線層；地上面的留白是還沒做到的部分，
     一條虛線橫過 2026 那一半，標出 2027 年底要到的高度（地要長到這裡）。
     拿掉「背景」，內容也不見了。
  2. 字站在它講的東西上，而且只走兩條線，版面才不會亂：
     留白裡只放數字（每一階的增減站在那一階的起點，同一個大小）；
     名稱、時間、準備度全部寫在地裡面同一列（同一條上緣），用一條細線從階的起點垂下來對齊。
     已經做到的兩個年底數字（31%、47%）寫在地裡面；還沒做到的 62% 留在留白裡、站在最高那一層上面。
     年度目標的虛線與說明畫在地裡面；時間軸、定義與來源在地的最底下。沒有另外的圖例、右欄、頁尾。
  3. 數字要對得起來。百分點背後是流程數（93／300 → 150／320 → 198／320），
     每一階的高度由流程數算出來，程式用 assert 檢查；橫向的位置是真的月份。
  4. 從零開始：頁面底邊就是 0%，左邊緣有刻度（20、40、60）與縱軸的名稱。
  5. 顏色只有三種語意：一個深色＝自動化率（實心是已經做到的、斜線是規劃）、紅＝減少、墨＝字；金色只用在細線與增減的數字。
     現在的用色是使用者自己給的方向（2026-12-11，原話「白 金 沙金 深邃藍紫 漸層 圓弧 細線」）：
     白紙、深邃藍紫的地、沙金底金色細斜線的規劃層、金色的細線與數字、酒紅＝減少。前一版的松石綠她說不夠高級。
  6. 小字要少：最小 19px（只有地裡面的定義與來源兩行），其餘 20px 以上；每一階最多四行短字。
  7. 質感（她點名「地的質感」）：地由上到下慢慢變深、上緣一道金色細線、往上的那一階外側的角修圓；
     地上面疊一層很淡的金色同心圓弧細線與往右上亮起來的紫光（用 screen 疊，所以只在深色的地上看得到，白的留白不受影響）。
     斜線改細改密。標題、大數字、增減的數字都用襯線體（思源宋體 700）；Archivo 只留給刻度與時間軸上的小數字。紙紋蓋在最上面。
     留白（她點名「元素之間適當的留白」）：字離它那一階的起點 22px、離地面 18px；
     地裡面那一列、時間軸、來源之間各留 30px 以上。
  8. 頁面標題寫「這一頁是什麼」（使用者的規則）：「2026 年度成果」「2027 年規劃」，
     各自站在「現在」那條線的左右；結論寫在標題下面那一行與各階的說明。
  9. 動態照時間走：地由左到右一階一階升起來，數字跟著數上去，標題下面的合計跟著累加；
     過了「現在」那條線，已經做到的地先往右鋪到底，斜線層再一層一層疊上去。慢而穩，不彈跳。
     一次只有一半是亮的（使用者的要求）：播放的前半段鏡頭對準 2026（沿時間放大 1.6 倍，2026 佔滿畫面）；
     2027 那一半在畫面右邊露出一點，蓋著一片紙色的紗。
     交棒是幾件事疊在一起、都用慢進慢出，中間不停：鏡頭往後拉成兩年的全景（2027 從右邊滑進來），
     2026 蓋上紗退到後面，47% 的地流過「現在」鋪進 2027，2027 要到的那條線跟著畫過去，右邊的紗掀開，
     2026 年底的 47% 在地流到時數上去；斜線層接著一層疊一層流上去（前一層還沒到底，下一層就開始）。
     走過的兩版：① 兩片紗各自淡入淡出、中間停 1.2 秒，她說「2026-2027 的銜接感還是不夠」；
     ② 改成等速由左往右的一道掃過，她說「我的意思是，銜接的感覺不夠動態、流暢」。
     等速的擦除看起來是機械的；要流暢得有鏡頭在動、有東西跨過那條線、而且幾個動作互相疊著。
     全部播完停一下，2026 亮回來，回到完整的一頁。
 10. 換頁用鏡頭推進去（這一頁的內容是時間，所以沿著時間推）：按「換到下一頁」，
     整個畫面沿時間放大 1.9 倍、對準 2027 年，2026 年往左滑出去，2027 的三層拉開，
     每一層多出「→ 54%」這類細節，標題接上「：三項計畫的時程」。
     做法是每個東西帶著兩頁的位置，換頁只切一個 class，位置由 CSS 補間，所以按到一半再按會從當下折回去。
     （另一種做法是圖直接變形成另一種圖，留給內容適合的頁面；使用者說兩種輪流用，不要寫死。）

這一頁是最精緻的做法（招牌頁＝最精緻）。簡單版可以省的：紙紋、地的深淺變化與亮邊、
數字跟著數上去、合計的累加、換頁時的鏡頭（改成淡入淡出）。
不能省的：整頁就是圖（寬是時間、底邊是零）、實心與斜線的區分、字站在它講的東西上、加總對得起來。

走過的彎路：
  - 第八版她說「62% 的位置我不喜歡」「2026 年很空白」。62% 當時為了讓出高度搬到右上角、跟標題同一列，
    變成一個飄在角落、跟它量的東西分開的數字。改成寫進最右邊一欄的斜線層裡，
    跟 31%、47% 同一個規則：年底的數字寫在它量的東西裡面。
    2026 那一半的留白裡原本只有標題、一行小字與一條 2027 的目標虛線。改成兩半各一個大數字
    （這一年合計多少：+16、+15，跟著動態累加），原本那一行字縮成大數字底下的說明；目標虛線拿掉。
  - 第七版她說兩件事：「比例不太協調，空白跟有內容的區塊」「有內容的區塊看起來不夠高級精緻，且為什麼長條圖的寬度不一樣」。
    寬度不一樣是因為橫軸照月份的比例（3、3、2、2、2 個月），讀的人看到的是寬窄不一的長條，沒有人會去對月份。
    第八版改成十欄等寬（橫向只表示先後，每一步一樣寬），「現在」落在頁面正中間；頁首與欄內的字用同一個內縮 40px。
    比例：把 2027 年底的 62% 搬到右上角跟標題同一列，讓出高度，地從每個百分點 9.6 像素拉高到 11.25，地與留白大約各半。
    有內容的區塊：地裡面的字分三層（時間用淺金、名稱用白、補充用淡白），欄線與刻度用淺金細線；大數字縮到放得進一欄。
    落在地裡面的縱軸刻度只留短線不寫數字（那個位置是最左邊一欄的字）。
    教訓：圖的橫軸要不要照真實比例，先看讀的人會不會去讀那個比例；不會的話，等寬比較乾淨。
  - 第六版定案後她回頭說「用色與元素還不夠精緻，整個畫面沒有那種高級的質感」。當時的問題：
    綠色太亮太飽和、增減的數字用粗黑體、斜線又粗又疏像工程圖、地是一整片平的色塊。
    先做了三套用色給她挑（THEMES 的 a、b、c），她沒有選，直接給了自己的方向（現在的 d）。
    教訓：「高級」這種詞先給看得到的選項，比用文字問有用；但也要留自己填的空間。
  - 新加的圓角 class 取名 cs-tl，跟時間軸那條線的 class 撞名，地整片變成半透明的紙色；改名 cs-rl、cs-rr。
（以下是前四版）
  - 第一版把顧問報告慣例上「該有的」全放上去（圖號、圖例、座標刻度、三列資料列、說明內文、兩行註腳），
    整頁一半以上是 17 到 20px 的小字。第二版全部拿掉，連縱軸是什麼都看不出來。
    教訓：精簡的界線是「少了它會不會看不懂」。
  - 第三版把規劃那一半墊在有陰影的白卡片上；第四版改成兩張紙、橫線對齊刻度、標題照邊界拆開。
    兩版她都說背景跟內容沒有合在一起。原因：背景再怎麼對齊，還是「另外一層」，圖拿走它還在。
    教訓：不是讓背景去配合圖，是讓圖大到變成背景。
  - 第五版把每一階的數字、名稱、時間、準備度疊成一小疊，站在各自的階上：八疊字高高低低、行數不一，
    加上三個大數字也各在不同高度，使用者說「方向是對的，但版面變很亂」。
    原因：每一疊都跟著地形走，整頁沒有任何兩樣東西對齊。
    第六版把字分成兩條線：跟著地形走的只剩數字，其餘收進地裡面同一列。
    教訓：字可以站在東西上，但全頁要留一條不動的水平線讓字對齊。
  - 時間軸若照原本的順序（範圍擴大排在知識問答後面）月份會倒退；改成照月份排，
    範圍擴大（8 月）在知識問答（10 月）前面，每一階的百分點重新由流程數算。
  - 左邊緣的刻度有的落在地裡、有的落在留白，換頁後又會變。原本想畫兩份疊在一起
    （墨色在下、紙色在上），結果紙色那一份把墨色蓋掉，留白裡的刻度就不見了。
    改成各自指定：20 永遠在地裡（紙色）、60 永遠在留白（墨色）、40 這一頁用墨色、下一頁換成紙色。
  - 長條若用 scaleY 長出來，斜線會被拉歪；用 clip-path 揭開。
  - 進場動畫每個 keyframes 只寫 from、填充用 backwards，跑完才不會蓋掉換頁的補間。
  - 截換頁途中的畫面要用 document.getAnimations() 暫停並設定 currentTime；直接等時間會截到結束的樣子。

字型：Noto Sans TC、Noto Serif TC、Archivo（都是 SIL Open Font License 1.1），取用到的字做成子集包在頁面裡。
字型檔不放進 repo，執行前先下載：
  mkdir -p /tmp/fonts/cs && cd /tmp/fonts/cs && npm pack @fontsource/archivo @fontsource/noto-sans-tc @fontsource/noto-serif-tc \
    && for f in *.tgz; do d=${f%.tgz}; mkdir -p $d && tar xzf $f -C $d; done

執行：python3 gen_cs.py（需要 fonttools、brotli）
"""
import base64
import glob
import html
import io
import math
import re
import pathlib
import urllib.parse

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).parent
FONTS = pathlib.Path("/tmp/fonts/cs")
PACE = 1.0            # 整段動態的快慢：所有時間乘上這個數

# 用色（2026-12-11 使用者說第六版「用色與元素還不夠精緻，沒有高級的質感」，先做三套給她挑；CS_THEME 選哪一套）
#   a 墨綠配黃銅：象牙紙、深而不豔的墨綠地、黃銅細線
#   b 深色石板配金：深色底、金色的地、象牙色的字
#   c 墨黑配黃銅：象牙紙、墨黑的地、黃銅細線
#   d 白、金、沙金、深邃藍紫（她看過 a、b、c 後自己寫的：「白 金 沙金 深邃藍紫 漸層 圓弧 細線」；現在的預設）
THEMES = {
    "d": dict(GOLDL="#DCC088", PAPER="#FCFBF8", INK="#1B1A33", SUB="#55546B", MUTE="#8A899B", LINE="#E4DFD3", ACC="#2C2874", ACC_D="#121033",
              ACC_T="#F6EEDD", RED="#A0445A", RED_T="#F6E4E6", GOLD="#B8944F", NUM="#A07C34", HATCH="#CDAE6E"),
    "a": dict(GOLDL="#D9C08A", PAPER="#F3EFE6", INK="#1A1C1A", SUB="#4A4B45", MUTE="#7A776C", LINE="#CFC8B8", ACC="#1F4A3D", ACC_D="#12302A",
              ACC_T="#E4E5D8", RED="#8E3B2C", RED_T="#ECDDD3", GOLD="#A8843E", NUM="#1F4A3D", HATCH="#1F4A3D"),
    "b": dict(GOLDL="#12161C", PAPER="#12161C", INK="#EDE7DA", SUB="#B9B2A3", MUTE="#8C8676", LINE="#2C323B", ACC="#BFA26A", ACC_D="#8F7440",
              ACC_T="#1B2028", RED="#D0705A", RED_T="#2A1F1E", GOLD="#E7D3A1", NUM="#D9BF87", HATCH="#BFA26A"),
    "c": dict(GOLDL="#D9C08A", PAPER="#F5F3EE", INK="#141517", SUB="#4B4D52", MUTE="#7C7E84", LINE="#CFCCC4", ACC="#191B1F", ACC_D="#0B0C0E",
              ACC_T="#E8E6E0", RED="#9A3F2E", RED_T="#EEDFD8", GOLD="#A8843E", NUM="#141517", HATCH="#191B1F"),
}
import os
THEME = os.environ.get("CS_THEME", "d")
TH = THEMES[THEME]
PAPER, INK, SUB, MUTE, LINE = TH["PAPER"], TH["INK"], TH["SUB"], TH["MUTE"], TH["LINE"]
ACC, ACC_D, ACC_T, RED, RED_T, GOLD, NUMC, HATCH = TH["ACC"], TH["ACC_D"], TH["ACC_T"], TH["RED"], TH["RED_T"], TH["GOLD"], TH["NUM"], TH["HATCH"]

# ───────── 資料（虛構）─────────
TOTAL0, AUTO0 = 300, 93                      # 2025 年底：流程總數、已自動化
# 2026 年發生的事，照月份排：名稱、幾月、多自動化幾項、流程總數多幾項、第三行的字
ACT = [("單據辨識", 3, 27, 0, ""), ("自動排程", 6, 18, 0, ""),
       ("範圍擴大", 8, 0, 20, "多 20 項流程"), ("知識問答", 10, 12, 0, "")]
PLAN = [("據點複製", 1, 22, 3), ("異常預警", 2, 19, 2), ("報表生成", 3, 13, 1)]   # 名稱、第幾季、流程數、準備度
HOLD = 6                                     # 2027 先保留、可能延後的流程數
TARGET26 = 45
READY = {3: "已核定", 2: "規格中", 1: "評估中"}

pct = lambda a, b: round(a / b * 100)


def story():
    auto, total = AUTO0, TOTAL0
    v = v25 = pct(auto, total)
    acts = []
    for name, month, da, dt, note in ACT:
        auto, total = auto + da, total + dt
        nv = pct(auto, total)
        acts.append(dict(name=name, month=month, lo=v, hi=nv, d=nv - v, note=note))
        v = nv
    v26 = v
    plans = []
    for name, q, da, ready in PLAN:
        d = pct(da, total)
        plans.append(dict(name=name, q=q, lo=v, hi=v + d, d=d, ready=ready))
        v, auto = v + d, auto + da
    hold = pct(HOLD, total)
    v27 = pct(auto - HOLD, total)
    assert v - hold == v27, (v, hold, v27)   # 一階一階加起來，要等於用流程數算出來的比率
    return dict(v25=v25, v26=v26, v27=v27, top=v, hold=hold, acts=acts, plans=plans,
                up26=v26 - v25, up27=v27 - v26)


# ───────── 版面：寬是時間、底邊是零 ─────────
ML, MR = 40, 1880                            # 頁首的左右邊界：跟每一欄裡的字同一個內縮（PAD）
S = 11.25                                    # 每個百分點幾個像素（地佔頁面的一半上下，跟留白比較平衡）
COLW = 192                                   # 十欄等寬：2026 五欄、2027 五欄
X = lambda c: COLW * c                       # c：第幾欄的左緣（橫向是先後順序，每一步一樣寬；不是按月份的比例）
Y = lambda v: 1080 - v * S
NOW = X(5)                                   # 「現在」：2026 年底，在頁面正中間
Z0 = 1.45                                    # 播放的前半段：鏡頭對準 2026，沿時間放大幾倍
ZOOM, ZX = 2.0, 0                           # 下一頁：沿時間放大幾倍、「現在」移到哪裡
X2 = lambda x: (x - NOW) * ZOOM + ZX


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


def mv(x2=None, w2=None, md=0.0):
    """換到下一頁時要搬到哪裡：回傳 (class, style)。"""
    cls, sty = [], []
    for key, v, c in (("x2", x2, "cs-mx"), ("w2", w2, "cs-mw")):
        if v is not None:
            cls.append(c)
            sty.append(f"--{key}:{v:.1f}px")
    if md:
        sty.append(f"--md:{md:.2f}s")
    return " ".join(cls), ";".join(sty)


def cam(x, w=None):
    """鏡頭沿時間推進去之後，世界座標 x（與寬 w）在畫面上的位置。"""
    return mv(x2=X2(x), w2=None if w is None else w * ZOOM)


def harvey(q):
    """四分圓（畫在地裡面，所以用紙色）：q 是填滿幾格（1 到 3）。"""
    a = 2 * math.pi * q / 4
    x, y = 11 + 9.2 * math.sin(a), 11 - 9.2 * math.cos(a)
    return (f'<svg class="cs-hv" viewBox="0 0 22 22"><circle cx="11" cy="11" r="9.2" fill="none" stroke="{PAPER}" stroke-width="1.6"/>'
            f'<path d="M11,11 L11,1.8 A9.2,9.2 0 {1 if q > 2 else 0} 1 {x:.2f},{y:.2f} Z" fill="{PAPER}"/></svg>')


def num(n, d, u, f=n7):
    """會跟著數上去的數字。"""
    return f'<span data-cs-n="{n}" data-cs-d="{d * PACE:.2f}" data-cs-u="{u * PACE:.2f}">{f(str(n))}</span>'


PAD = 40                                     # 字離它那一階的起點多遠
HERO = 228                                   # 兩個大數字的上緣
ROW, AXIS = 846, 984                         # 地裡面那一列字的上緣、時間軸的位置


def build():
    k = story()
    ground, over, sky, front = [], [], [], []   # 地、寫在地裡面的紙色字、留白裡的字、蓋在兩片紗上面的東西
    seq26, seq27 = [], []
    serif("0123456789")                      # 數字會一路數上去，0 到 9 都要包進字型

    def step(x0, level, base, d, when, name, extra, t, p2x, md=0.0, p2more=""):
        """一階：留白裡只放增減的數字（站在這一階的起點），名稱與時間寫在地裡面同一列，中間一條細線對齊。"""
        c, s = mv(x2=p2x + PAD, md=md)
        neg = d < 0
        sky.append(f'<div class="cs-d {"cs-neg" if neg else ""} cs-fade {c}" style="{st(left=x0 + PAD, bottom=level * S + 18, d=t + 0.15, u=0.5)};{s}">'
                   f'{serif("−" if neg else "+")}{num(abs(d), t + 0.1, 0.6, serif)}{p2more}</div>')
        over.append(f'<div class="cs-en cs-fade {c}" style="{st(left=x0 + PAD, top=ROW, d=t + 0.25, u=0.5)};{s}">'
                    f'<i>{t5(when)}</i><b>{t5(name)}</b>{f"<span>{extra}</span>" if extra else ""}</div>')
        c, s = mv(x2=p2x, md=md)
        over.append(f'<div class="cs-dl cs-fade {c}" style="{st(left=x0, top=Y(base), height=AXIS - Y(base), d=t + 0.2, u=0.5)};{s}"></div>')

    # ── 頁首：標題站在「現在」那條線的左右 ──
    sky.append(f'<div class="cs-trk" style="left:{ML}px;top:44px"><i></i>{t5("山雀科技")}<b>{t5("營運數位化辦公室")}</b><em>{t4("2026 年度報告")}</em></div>')
    sky.append(f'<div class="cs-rule" style="left:{ML}px;top:87px;width:{MR - ML}px"></div>')
    sky.append(f'<h3 class="cs-ttl cs-p1" style="left:{ML}px;top:106px">{serif("2026 年度成果")}</h3>')
    sky.append(f'<h3 class="cs-ttl cs-mx" style="left:{NOW + PAD}px;top:106px;--x0:{NOW * Z0 + PAD:.0f}px;--x2:{ML}px">{serif("2027 年規劃")}<span class="cs-p2o">{serif("：三項計畫的時程")}</span></h3>')

    # ── 左邊緣的刻度：20 永遠在地裡（紙色）、60 永遠在留白（墨色）、40 這一頁在留白、下一頁在地裡 ──
    # 落在地裡面的刻度只留一小段線、不寫數字（那個位置是最左邊一欄的字）；落在留白的才寫數字
    for v, cls in ((20, "cs-wht"), (40, "cs-ink cs-p1f"), (40, "cs-wht cs-p2o"), (60, "cs-ink")):
        label = "" if "cs-wht" in cls else n6(str(v))
        (over if "cs-wht" in cls else sky).append(f'<div class="cs-rt {cls} cs-fade" style="{st(left=0, top=Y(v) - 14, d=0.3)}"><i></i>{label}</div>')
    sky.append(f'<div class="cs-ax cs-fade" style="{st(left=22, top=Y(60) + 16, d=0.3)}">{t5("自動化率（%）")}</div>')

    # ── 2026：實心的地，照月份一階一階升起來 ──
    t = 0.6
    xs = [X(i) for i in range(len(k["acts"]) + 2)]
    lv = [k["v25"]] + [a["hi"] for a in k["acts"]]
    for i, level in enumerate(lv):
        x0, x1 = xs[i], xs[i + 1]
        c, s = mv(x2=X2(x0), w2=(x1 - x0) * ZOOM + 1)
        dur = 1.0 if i == 0 else 0.7
        rd = ("cs-rl" if i and level > lv[i - 1] else "") + (" cs-rr" if i + 1 < len(lv) and lv[i + 1] < level else "")   # 外凸的角才修圓
        ground.append(f'<div class="cs-gr cs-up {rd} {c}" style="{st(left=x0, top=Y(level), width=x1 - x0 + 1, height=level * S, d=t, u=dur)};{s}"></div>')
        if i == 0:
            c, s = cam(ML)
            over.append(f'<div class="cs-ms cs-s cs-fade {c}" style="{st(left=ML, top=Y(level) + 28, d=t + 0.3, u=0.5)};{s}"><span class="cs-msl">{t5("2025 年底")}</span>'
                        f'<span class="cs-msn">{num(level, t, dur, serif)}<small>{serif("%")}</small></span></div>')
            t += 1.2
            continue
        a = k["acts"][i - 1]
        seq26.append(f'{(t + 0.1) * PACE:.2f}:{0.6 * PACE:.2f}:{a["lo"] - k["v25"]}:{a["hi"] - k["v25"]}')
        step(x0, level, min(a["lo"], a["hi"]), a["d"], f'{a["month"]} 月' + ("起" if a["d"] < 0 else "上線"), a["name"], t4(a["note"]) if a["note"] else "", t, X2(x0))
        t += 0.85

    # ── 交棒：2026 收尾 → 鏡頭往後拉、地流進 2027 → 2027 接手 ──
    # 先收尾：年度目標畫在地裡面，「現在」那條線落下來
    c, s = mv(x2=X2(X(4)), w2=COLW * ZOOM)
    over.append(f'<div class="cs-tgt cs-wipe cs-p1 {c}" style="{st(left=X(4), top=Y(TARGET26) - 1, width=COLW, d=t, u=0.6)};{s};--x0:{X(4) * Z0:.1f}px;--w0:{COLW * Z0:.1f}px"></div>')
    over.append(f'<div class="cs-tgl cs-fade cs-p1 cs-mr" style="{st(right=1920 - NOW + 24, top=Y(min(a["hi"] for a in k["acts"])) + 22, d=t + 0.2, u=0.5)};--r0:{1920 - NOW * Z0 + 24:.1f}px">{t5("年度目標 " + str(TARGET26) + "，超出 " + str(k["v26"] - TARGET26) + " 個百分點")}</div>')
    c, s = mv(x2=ZX)
    sky.append(f'<div class="cs-now cs-down {c}" style="{st(left=NOW, top=88, height=Y(k["v26"]) - 88, d=t + 0.3, u=0.6)};{s}"></div>')
    # 交棒從 ts 開始，幾件事疊在一起、都用慢進慢出：鏡頭從 2026 往後拉成兩年的全景（由 JS 在 ts 切掉 cs-p0），
    # 2026 蓋上紗退到後面，47% 的地流過「現在」鋪進 2027，2027 要到的那條線跟著畫過去，右邊的紗掀開。
    ts = t + 1.0
    over.append(f'<div class="cs-now cs-wht cs-fade {c}" style="{st(left=NOW, top=Y(k["v26"]), height=k["v26"] * S, d=ts + 0.5, u=0.4)};{s}"></div>')
    c, s = mv(x2=ZX, w2=1920 - ZX)
    ground.append(f'<div class="cs-gr cs-wipe cs-flow {c}" style="{st(left=NOW, top=Y(k["v26"]), width=1920 - NOW, height=k["v26"] * S, d=ts + 0.2, u=1.5)};{s}"></div>')
    # 2026 年底的 47% 寫在「現在」右邊的地裡面：地一流過來它就出現，是 2026 交給 2027 的那一棒
    c, s = mv(x2=ZX + PAD)
    over.append(f'<div class="cs-ms cs-fade {c}" style="{st(left=NOW + PAD, top=Y(k["v26"]) + 28, d=ts + 0.3, u=0.5)};{s}"><span class="cs-msl">{t5("2026 年底")}</span>'
                f'<span class="cs-msn">{num(k["v26"], ts + 0.3, 0.9, serif)}<small>{serif("%")}</small></span></div>')
    t27 = ts + 0.6
    t = ts + 1.5
    for j, pl in enumerate(k["plans"]):
        x0 = X(5 + pl["q"])
        c, s = mv(x2=X2(x0), w2=1920 - X2(x0), md=0.04 * j)
        ground.append(f'<div class="cs-ly cs-rl cs-wipe cs-flow {c}" style="{st(left=x0, top=Y(pl["hi"]), width=1920 - x0, height=pl["d"] * S + (2 if j else 0), d=t, u=1.1)};{s}"></div>')   # 多 2px 蓋掉下面那一層的上緣線，三層看起來是一整塊
        seq27.append(f'{(t + 0.1) * PACE:.2f}:{0.6 * PACE:.2f}:{pl["lo"] - k["v26"]}:{pl["hi"] - k["v26"]}')
        step(x0, pl["hi"], k["v26"], pl["d"], f'Q{pl["q"]} 上線', pl["name"], harvey(pl["ready"]) + t4(READY[pl["ready"]]), t, X2(x0), 0.04 * j,
             f'<i class="cs-p2o">{t5("→ " + str(pl["hi"]) + "%")}</i>')
        t += 0.6
    # 先保留的那一片（紅色斜線）與 2027 年底的大數字（目標還不是地，所以留在留白裡）
    x0 = X(9)
    c, s = mv(x2=X2(x0), w2=1920 - X2(x0), md=0.12)
    ground.append(f'<div class="cs-ly cs-hold cs-wipe cs-flow {c}" style="{st(left=x0, top=Y(k["top"]), width=1920 - x0, height=k["hold"] * S, d=t, u=0.6)};{s}"></div>')
    seq27.append(f'{(t + 0.1) * PACE:.2f}:{0.6 * PACE:.2f}:{k["top"] - k["v26"]}:{k["up27"]}')
    step(x0, k["top"], k["v26"], -k["hold"], "年底", "風險保留", t4("給延後的項目"), t, X2(x0), 0.12)
    c, s = mv(x2=X2(x0) + PAD, md=0.12)
    sky.append(f'<div class="cs-ms cs-ink cs-fade {c}" style="{st(left=x0 + PAD, top=Y(k["v27"]) + 12, d=t + 0.1, u=0.5)};{s}"><span class="cs-msl">{t5("2027 目標")}</span>'
               f'<span class="cs-msn">{num(k["v27"], t, 1.0, serif)}<small>{serif("%")}</small></span></div>')
    t += 1.4

    # ── 標題下面：這一年合計多少，做成大數字（跟著每一階累加）；兩半各一個，底下一行說明實心與斜線 ──
    sky.append(f'<div class="cs-hero cs-p1" style="left:{ML}px;top:{HERO}px"><b>{serif("+")}<span data-cs-seq="{"|".join(seq26)}">{serif(str(k["up26"]))}</span><small>{t5("個百分點")}</small></b>'
               f'<span>{t4("實心是已經做到的")}</span></div>')
    sky.append(f'<div class="cs-hero cs-mx cs-fade" style="left:{NOW + PAD}px;top:{HERO}px;--x0:{NOW * Z0 + PAD:.0f}px;--x2:{ML}px;{st(d=t27, u=0.6)}"><b>{serif("+")}<span data-cs-seq="{"|".join(seq27)}">{serif(str(k["up27"]))}</span><small>{t5("個百分點")}</small></b>'
               f'<span>{t4("斜線是明年要墊上去的")}</span></div>')

    # ── 地的最底下：時間軸、定義與來源（一行）、頁碼 ──
    over.append(f'<div class="cs-tl" style="left:0;top:{AXIS}px;width:1920px"></div>')
    for m in range(1, 10):
        c, s = cam(X(m))
        fade = ("cs-fade", f";{st(d=ts + 0.5)}") if m >= 5 else ("", "")      # 2027 那一半的刻度等地鋪過來才出現
        over.append(f'<div class="cs-tk {fade[0]} {c}" style="{st(left=X(m), top=AXIS - 8)};{s}{fade[1]}"></div>')
    for yr, m in (("2026", 2.5), ("2027", 7.5)):
        c, s = mv(x2=X2(X(m)) - 60)
        fade = ("cs-fade", f";{st(d=ts + 0.6)}") if m >= 5 else ("", "")
        over.append(f'<div class="cs-yr cs-p1f {fade[0]} {c}" style="{st(left=X(m) - 60, top=AXIS + 12, width=120)};{s}{fade[1]}">{n6(yr)}</div>')
    for q in range(4):
        over.append(f'<div class="cs-yr cs-p2o" style="{st(left=X2(X(6.5 + q)) - 80, top=AXIS + 12, width=160)}">{n6("2027 Q" + str(q + 1))}</div>')
    over.append(f'<div class="cs-in" style="left:{ML}px;top:1038px">{t4("自動化率＝已自動化的流程數 ÷ 流程總數。資料來源：營運數位化辦公室流程盤點，2026 年 11 月。內容為虛構示範。")}</div>')
    over.append(f'<div class="cs-in" style="right:{1920 - MR}px;top:1036px">{n6("12")}</div>')
    # ── 兩片紗：播放時 2026 先亮，交棒時退到後面，換 2027 亮；全部播完 2026 亮回來 ──
    veil = [f'<div class="cs-veil cs-vl cs-mw" style="left:0;top:89px;width:{NOW}px;height:991px;--w0:{NOW * Z0:.0f}px;--w2:{NOW}px"></div>',
            f'<div class="cs-veil cs-vr cs-mx" style="left:{NOW}px;top:89px;width:{1920 - NOW}px;height:991px;--x0:{NOW * Z0:.0f}px;--x2:{ZX}px"></div>']
    arcs = ['<div class="cs-arcs"></div>'] if THEME == "d" else []
    return [add_p0(e) for e in ground + arcs + over + sky + veil + front], t, ts


def add_p0(el):
    """補上「鏡頭對準 2026」時的位置（--x0、--w0）：從這一頁的位置與下一頁的位置反推它在時間軸上的 x。"""
    m2, ml = re.search(r"--x2:(-?[\d.]+)px", el), re.search(r'(?<![-\w])left:(-?[\d.]+)px', el)
    if "--x0" in el or not (m2 and ml):
        return el
    left, x2 = float(ml[1]), float(m2[1])
    x = (x2 - left + ZOOM * NOW - ZX) / (ZOOM - 1)          # X2(x) + 偏移 = x2、x + 偏移 = left，解出 x
    add = f"--x0:{x * Z0 + (left - x):.1f}px"
    mw = re.search(r'(?<![-\w])width:([\d.]+)px', el)
    if "--w2" in el and "--w0" not in el and mw:
        w = float(mw[1])
        add += f";--w0:{(w - 1) * Z0 + 1 if 'class="cs-gr cs-up' in el else w:.1f}px"   # 2026 的每一階跟著放寬，其餘（延伸到右邊緣的）不用
    return el.replace("--x2:", add + ";--x2:", 1)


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


def hatch(color, bg, w=1.0, n=6):
    """斜線的小磚（n 像素見方，線寬 w）：線細、間距密，才不會像工程圖的剖面線。"""
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{n}" height="{n}"><rect width="{n}" height="{n}" fill="{bg}"/>'
         f'<path d="M{-n / 4},{n / 4} L{n / 4},{-n / 4} M-1,{n + 1} L{n + 1},-1 M{n * 3 / 4},{n * 5 / 4} L{n * 5 / 4},{n * 3 / 4}" stroke="{color}" stroke-width="{w}"/></svg>')
    return "url(\"data:image/svg+xml," + urllib.parse.quote(s) + "\")"


def hatch_old(color, bg, w=1.5):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="8" height="8"><rect width="8" height="8" fill="{bg}"/>'
         f'<path d="M-2,2 L2,-2 M-1,9 L9,-1 M6,10 L10,6" stroke="{color}" stroke-width="{w}"/></svg>')
    return "url(\"data:image/svg+xml," + urllib.parse.quote(s) + "\")"


CSS = """
/* 顧問報告：整頁就是那張圖。寬是時間，底邊是 0%，實心是已經做到的，斜線是規劃。內容為虛構。由 gen_cs.py 產生。 */
@FACES
.cs{position:absolute;inset:0;background:@PAPER;color:@INK;font-family:"CsSans","Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;font-weight:400;overflow:hidden;line-height:1.3}
.cs *{box-sizing:border-box}
.cs>div,.cs>h3,.cs>p{position:absolute;margin:0}
.cs>svg{position:absolute;inset:0;width:1920px;height:1080px}
.cs-grain{opacity:.38;mix-blend-mode:multiply;pointer-events:none;will-change:transform}   /* 自己一層：底下在動時紙紋不用重算 */
.cs b,.cs em,.cs i{font-style:normal}
.cs-trk{font-size:20px;font-weight:500;letter-spacing:.08em;color:@SUB;white-space:nowrap;display:flex;align-items:center}
.cs-trk i{width:9px;height:9px;background:@GOLD;margin-right:14px}
.cs-trk b{font-weight:500;margin-left:18px;color:@INK}
.cs-trk em{margin-left:18px;padding-left:18px;border-left:1px solid @LINE;font-weight:400}
.cs-rule{height:1.5px;background:@INK}
.cs-ttl{font-family:"CsSerif","Noto Serif TC","Songti TC",serif;font-weight:700;font-size:64px;line-height:76px;letter-spacing:.02em;white-space:nowrap}
.cs-hero{display:flex;flex-direction:column;white-space:nowrap}
.cs-hero b{font:700 112px/1.02 "CsSerif";color:@NUM;letter-spacing:-.01em}
.cs-hero b small{font:500 28px/1 "CsSans";color:@INK;letter-spacing:0;margin-left:16px}
.cs-hero>span{font-size:22px;line-height:30px;color:@SUB;margin-top:6px}
/* 地：實心是已經做到的，由上到下慢慢變深，上緣一道亮邊 */
.cs-gr{background:linear-gradient(to bottom,@ACC,@ACC_D) bottom/100% 700px no-repeat,@ACC;box-shadow:inset 0 1.5px 0 @GOLD}
.cs-rl{border-top-left-radius:18px}
.cs-rr{border-top-right-radius:18px}
.cs-arcs{inset:0;pointer-events:none;mix-blend-mode:screen;background:
  repeating-radial-gradient(circle at 1180px 2380px,transparent 0 47px,rgba(222,190,122,.18) 47px 48.2px),
  radial-gradient(1200px 700px at 1700px 620px,rgba(140,96,220,.34),transparent 70%),
  radial-gradient(900px 600px at 200px 1000px,rgba(70,90,210,.22),transparent 70%)}
/* 斜線層：明年要墊上去的 */
.cs-ly{background:@H_ACC;border-top:1.5px solid @GOLD;border-left:1px solid @HATCH}
.cs-ly.cs-hold{background:@H_RED;border-color:@RED}
.cs-up,.cs-wipe,.cs-down{clip-path:inset(0 0 0 0)}
/* 左邊緣的刻度 */
.cs-rt{display:flex;align-items:center;gap:8px;font:600 20px/28px "CsNum";font-variant-numeric:tabular-nums}
.cs-rt i{width:14px;height:2px;background:currentColor}
.cs-rt.cs-ink{color:@MUTE}
.cs-rt.cs-wht{color:@GOLDL;height:28px}
.cs-wht{color:@PAPER}
.cs-ax{font-size:20px;font-weight:500;line-height:28px;color:@SUB;white-space:nowrap}
/* 每一階：留白裡只有增減的數字；名稱與時間寫在地裡面同一列；一條細線把兩者對起來 */
.cs-d{font:700 38px/42px "CsSerif";color:@NUM;white-space:nowrap}
.cs-d.cs-neg{color:@RED}
.cs-d i{font:500 24px/42px "CsSans";color:@SUB;margin-left:12px}
.cs-en{display:flex;flex-direction:column;color:@PAPER;white-space:nowrap}
.cs-en i{font-size:20px;line-height:28px;color:@GOLDL;letter-spacing:.04em}
.cs-en b{font-size:22px;font-weight:500;line-height:32px}
.cs-en span{font-size:20px;line-height:28px;opacity:.72}
.cs-dl{width:1px;background:linear-gradient(to bottom,@GOLDL,transparent);opacity:.38}
.cs-hv{width:18px;height:18px;vertical-align:-3px;margin-right:7px}
/* 年底的大數字 */
.cs-ms{display:flex;flex-direction:column;white-space:nowrap}
.cs-ms{color:@PAPER}
.cs-ms.cs-ink{color:@INK}
.cs-msl{font-size:22px;font-weight:500;line-height:30px;color:@GOLDL}
.cs-ms.cs-ink .cs-msl{color:@SUB}
.cs-ms.cs-end{align-items:flex-end}
.cs-msn{font-family:"CsSerif","Noto Serif TC",serif;font-weight:700;font-size:80px;line-height:1.08;letter-spacing:-.01em;font-variant-numeric:tabular-nums}
.cs-msn small{font-size:.4em;margin-left:4px}

/* 現在那條線、年度目標 */
.cs-now{width:1px;background:@INK}
.cs-now.cs-wht{background:@PAPER;opacity:.4}
.cs-goal{height:2px;background:repeating-linear-gradient(90deg,@GOLD 0 2px,transparent 2px 9px)}
.cs-tgt{height:2px;background:repeating-linear-gradient(90deg,@PAPER 0 7px,transparent 7px 12px)}
.cs-tgl{font-size:20px;font-weight:500;line-height:28px;color:@PAPER;white-space:nowrap}
/* 寫在地裡面的字與時間軸 */
/* 紗：紙色的半透明一片，蓋住的那一半就退到後面 */
.cs-veil{background:@PAPER;opacity:0;pointer-events:none}
.cs.cs-p2 .cs-veil{display:none}
.cs-in{font-size:19px;line-height:28px;color:@PAPER;opacity:.72;white-space:nowrap}
.cs-tl{height:1px;background:@GOLDL;opacity:.45}
.cs-tk{width:1px;height:9px;background:@GOLDL;opacity:.9}
.cs-yr{text-align:center;font:600 20px/24px "CsNum";letter-spacing:.18em;color:@GOLDL}
/* 換頁：鏡頭沿時間推進去。同一批東西搬到新的位置，所以按到一半再按一次會從當下的位置折回去 */
.cs .cs-mx,.cs .cs-mw,.cs .cs-mr{transition:left 1.4s cubic-bezier(.65,0,.2,1) var(--md,0s),width 1.4s cubic-bezier(.65,0,.2,1) var(--md,0s),right 1.4s cubic-bezier(.65,0,.2,1)}
.cs.cs-p2 .cs-mx{left:var(--x2)!important}
.cs.cs-p2 .cs-mw{width:var(--w2)!important}
/* 播放的前半段：鏡頭對準 2026（沿時間放大）。交棒時切掉這個 class，同一批東西滑回兩年的全景 */
.cs.cs-p0 .cs-mx{left:var(--x0)!important}
.cs.cs-p0 .cs-mw{width:var(--w0)!important}
.cs.cs-p0 .cs-mr{right:var(--r0)!important}
.cs.cs-snap *{transition:none!important}
.cs .cs-p1{transition:opacity .45s,transform .7s cubic-bezier(.5,0,.2,1)}
.cs.cs-p2 .cs-p1{opacity:0!important;transform:translateX(-56px);pointer-events:none}
.cs .cs-p1f{transition:opacity .4s}
.cs.cs-p2 .cs-p1f{opacity:0!important}
.cs .cs-p2o{opacity:0;transition:opacity .3s}
.cs.cs-p2 .cs-p2o{opacity:1;transition:opacity .6s .8s}
/* 動態：只在按下播放時跑；每個 keyframes 只寫起點，跑完就交還給平常的樣式 */
@keyframes cs-fade{from{opacity:0;transform:translateY(7px)}}
@keyframes cs-up{from{clip-path:inset(100% 0 0 0)}}
@keyframes cs-wipe{from{clip-path:inset(0 100% 0 0)}}
@keyframes cs-down{from{clip-path:inset(0 0 100% 0)}}
.play .cs-fade{animation:cs-fade var(--u,.5s) cubic-bezier(.22,1,.36,1) var(--d) backwards}
.play .cs-up{animation:cs-up var(--u) cubic-bezier(.22,1,.36,1) var(--d) backwards}
.play .cs-wipe{animation:cs-wipe var(--u) cubic-bezier(.3,.6,.2,1) var(--d) backwards}
.play .cs-down{animation:cs-down var(--u) cubic-bezier(.3,.6,.2,1) var(--d) backwards}
.play .cs-wipe.cs-flow{animation-timing-function:cubic-bezier(.6,0,.2,1)}
@keyframes cs-vin{from{opacity:0}to{opacity:.62}}
@keyframes cs-vout{from{opacity:.62}to{opacity:0}}
@VEIL
"""

GRAIN = ('<svg class="cs-grain" viewBox="0 0 1920 1080" aria-hidden="true"><filter id="cs-gr" x="0" y="0" width="100%" height="100%">'
         '<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7"/>'
         '<feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.42  0 0 0 0 0.36  0 0 0 -0.9 0.62"/></filter>'
         '<rect width="1920" height="1080" filter="url(#cs-gr)"/></svg>')

JS = """
<script>
(function(){
  var root = document.getElementById('cs-root'); if (!root) return;
  /* 換頁：只切一個 class，位置由 CSS 補間；按鈕在這個片段的外面，所以掛在 document 上 */
  var cam = 0;
  function page(p2){
    clearTimeout(cam); root.classList.remove('cs-p0');
    root.classList.toggle('cs-p2', p2);
    var b = document.getElementById('cs-next'); if (b) b.textContent = p2 ? '回到這一頁' : '換到下一頁';
  }
  document.addEventListener('click', function(e){ if (e.target && e.target.id === 'cs-next') page(!root.classList.contains('cs-p2')); });
  /* 數字跟著地面數上去；合計分段累加 */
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
  /* 播放：鏡頭先對準 2026（瞬間切過去），到交棒的時間再滑回全景 */
  function play(){
    page(false);
    if (!(window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches)) {
      root.classList.add('cs-snap', 'cs-p0'); void root.offsetWidth; root.classList.remove('cs-snap');
      cam = setTimeout(function(){ root.classList.remove('cs-p0'); }, +root.dataset.hand);
    }
    run();
  }
  var sc = root.closest('.scale');
  if (sc && window.MutationObserver) {
    new MutationObserver(function(){ if (sc.classList.contains('play')) { play(); } }).observe(sc, {attributes:true, attributeFilter:['class']});
  }
})();
</script>
"""


def main():
    els, total, ts = build()
    faces, nbytes = font_faces()
    # 兩片紗：左邊那片在交棒時淡進來、全部播完停 0.8 秒再淡掉；右邊那片在交棒時淡掉。
    # 共用規則（2026-12-11）：只用 backwards，播完那一格＝本來的樣子（.cs-veil 本來就是 opacity:0）。
    # 左邊那片原本是兩段動畫（淡進 both、淡出 forwards）靠 both 停在 .62；改成一段動畫，停留寫在關鍵影格裡。
    t_in, d_in = ts * PACE, 1.3 * PACE
    t_out, d_out = (total + 0.8) * PACE, 1.2 * PACE
    span = t_out + d_out - t_in
    p1, p2 = 100 * d_in / span, 100 * (t_out - t_in) / span
    veil = (f"@keyframes cs-vlr{{0%{{opacity:0;animation-timing-function:cubic-bezier(.5,0,.2,1)}}{p1:.3f}%{{opacity:.62;animation-timing-function:linear}}"
            f"{p2:.3f}%{{opacity:.62;animation-timing-function:ease}}100%{{opacity:0}}}}\n"
            f".play .cs-vl{{animation:cs-vlr {span:.2f}s linear {t_in:.2f}s backwards}}\n"
            f".play .cs-vr{{animation:cs-vout {1.1 * PACE:.2f}s ease {(ts + 0.3) * PACE:.2f}s backwards}}")
    css = CSS.replace("@VEIL", veil)
    for key, val in (("@FACES", faces), ("@PAPER", PAPER), ("@INK", INK), ("@SUB", SUB), ("@MUTE", MUTE), ("@LINE", LINE),
                     ("@H_ACC", hatch(HATCH, ACC_T)), ("@H_RED", hatch(RED, RED_T)), ("@ACC_D", ACC_D), ("@ACC", ACC), ("@RED", RED),
                     ("@GOLDL", TH["GOLDL"]), ("@GOLD", GOLD), ("@NUM", NUMC), ("@HATCH", HATCH)):
        css = css.replace(key, val)
    out = ["<style>" + css + "</style>", f'<div class="cs" id="cs-root" data-hand="{ts * PACE * 1000:.0f}">', *els, GRAIN, "</div>", JS]
    (HERE / "cs.html").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"cs.html：交棒在 {ts * PACE:.1f} 秒，動態 {total * PACE:.1f} 秒，字型 {nbytes} bytes，檔案 {len(chr(10).join(out).encode()) // 1024} KB")


if __name__ == "__main__":
    main()
