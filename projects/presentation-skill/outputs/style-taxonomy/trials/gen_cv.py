#!/usr/bin/env python3
"""產生 cv.html：顧問報告的驗證頁，第二版（2026-12-12；沒有送獨立審查，使用者自己看）。

第一版（六塊等高的長方形排成一條 100%）她退回：「好沒新意，而且字那麼小是螞蟻看的」。
對照招牌頁（counsel-v9）差在三件事：圖沒有形狀、不會說故事；字擠在上面、最小 19px，手機上只剩 4px；下半頁空著。
她選第二版的方向「1B 2B」：
  1B 往下走的瀑布：左邊一整柱是全部（50,000 小時），右邊六類照大小一階一階往下走，
     每一階的高就是那一類占的百分比，所以整張圖是一片往右下降的階梯地形。
  2B 最小字 32px（整頁所有字，包括來源那一行）。

沿用的規則（CANDIDATES E 節與共用規則）：
  圖就是版面：地形占滿下半頁，左邊「全部」那一柱往左出血、最後一類往右出血；字仍守 72px 的邊。
  加總對得起來：assert 六類加起來 50,000、會議的四類加起來 8,000；每一階的上緣＝前面幾類剩下的百分比。
  顏色的結構：深藍紫的地是工時，亮的那一塊是這一類；金色只用在細線與數字；斜線＝規劃。
  第四版（2026-12-13，她選「1A 2A」）：留瀑布；每一階底下的暗色塊拿掉、只留台階（擦成頁面的地），分隔細線只畫到那一階的底。
  直接標註、不用圖例：第三版字跟圖同一個量級，百分比浮在每一階上方（宋體 120px 金色），地板只寫名稱（56px）；小時數拿掉。
  主體有質感、留白乾淨：每一塊都用同一張整頁底圖（由上往下變深的漸層、很淡的同心金弧、紫光、每 10% 一條細格線）
    各自位移，所以拼起來是一整片；空的地方什麼都不放。
  單位：地裡每 10% 一條細格線（第三版不再寫「每格多少小時」，百分比本身就是單位）。
  共用規則 M20：依序出現；換頁時還沒輪到的先讓路、不互相擋；換頁的每一段約 1.5 秒。
  順：只動 transform 與 opacity；動畫結束的樣子＝元素本來的樣子（只用 backwards，不用 both/forwards）。

動態：
  播放：整塊滿格淡入 → 右邊的地一階一階往下掉（每一柱一層蓋子，scaleY 多段 keyframes；金線跟著往下）
        → 每掉一階，那一類的暗色、百分比、名稱才出現。
  換到下一頁：字先淡出 → 鏡頭推近「會議」那一階（整片地跟著放大，會議那一塊撐成第二頁的整塊）
        → 交疊成第二頁 → 會議的四類照順序一階一階往下掉（每段 1.5 秒）；最後一類「整理會議記錄」是斜線（明年交給 AI）。
  再按一次倒著走回來（快一點）。到第二頁時把 .scale 的 play 拿掉，回第一頁才不會重播。

執行：python3 gen_cv.py（預覽：python3 gen_cv.py --preview，輸出到 /tmp/cv）
字型：mkdir -p /tmp/fonts/cs && cd /tmp/fonts/cs && npm pack @fontsource/archivo @fontsource/noto-sans-tc @fontsource/noto-serif-tc，再各自解開到同名資料夾。
"""
import base64, glob, html, io, pathlib, sys
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).parent
FONTS = pathlib.Path("/tmp/fonts/cs")
W, H, M = 1920, 1080, 72
Y0 = 904                       # 0% 的高度（地板的金線）
ROW1, LH = 926, 72             # 地板只留一列：名稱（第三版：字跟圖同一個量級，小時數拿掉）
PAD = 16
MIN_FONT = 28                  # 第五版：字級回到招牌頁的層級（第一到三版小字是引號錯誤，不是字級）

# ───────── 用色（第六版：深色版，金沙色的地）─────────
# 這張驗證頁要驗的就是顧問報告的「深色版」（第一版開工時她選 2B）。
# 第四版（深色、藍紫的地）她說：「好醜，原來淺色底的用字、字體、大小比較合胃口，變成深色底怎麼原來高級的顧問風格都不見了，
# 元素與背景的顏色對比也不如淺色底的」。第五版我誤改成淺色，她說要驗的就是深色。第六版她選：
#   對比做法 A：背景深邃藍紫，瀑布的地改成沙金漸層、象牙色亮邊，字用象牙白（圖最亮，一眼是主角）
#   字照淺色第五版的層級（宋體標題 72、結論 32、百分比 104、名稱 40、頁首金色小方塊＋細線），只換顏色
# 第四版用色：BG #100E22、BRIGHT #4C46A6→#29255F；第五版（淺色）：BG #FCFBF8、BRIGHT #34308A→#16133D、NUM #A07C34、INK #1B1A33。
BG = "#17143D"                    # 深邃藍紫的地
BRIGHT = ("#E6D3A6", "#B8924A")   # 沙金的地：上 → 下
DARK = (BG, BG)                   # 第四版起暗色塊拿掉：擦成背景
FLOOR = BG                        # 地板也是背景：0% 是一條象牙色細線（跟頁首那條同一個顏色）
GOLD = "#C9A961"                  # 頁首小方塊
EDGE = ("#F7EEDB", "#FFF9EC")     # 每一階上緣的亮邊
NUM = "#E2C88F"                   # 背景上的大百分比（金）
ON_T = "#1E1A4A"                  # 沙金地上的字（總數、小時）
INK = "#F4EFE4"                   # 象牙白：標題、名稱、細線
SUB = "#C2BCDB"
HATCH_BG = "#2C2866"              # 斜線＝規劃：藍紫底＋金斜線
HATCH_RGB = (226, 200, 143)
NOTE = "#E2C88F"
TEX_RGB = (110, 80, 30)           # 沙金地裡的細格線、同心弧（深一點的金褐）
LINE_RGB = (30, 26, 74)           # 每一階的分隔細線（深藍紫，半透明）
GLOW_RGB = (255, 248, 230)        # 沙金地上的柔光

# ───────── 資料（虛構）─────────
CATS = [("寫程式", 17000), ("測試", 11000), ("會議", 8000), ("文件", 6000), ("除錯", 5000), ("部署", 3000)]
SUBS = [("例行週會", 3200), ("跨部門對齊", 2400), ("臨時討論", 1600), ("會議記錄", 800)]
TOTAL = sum(h for _, h in CATS)
ZI = 2                         # 往下鑽的那一類（會議）
assert TOTAL == 50000 and sum(h for _, h in SUBS) == CATS[ZI][1]


def pcts(items, tot):
    ps = [h * 100 / tot for _, h in items]
    assert all(abs(p - round(p)) < 1e-9 for p in ps) and round(sum(ps)) == 100
    return [round(p) for p in ps]


def levels(ps):
    """每一階的上緣與下緣（前面剩下的百分比）。"""
    out, lv = [], 100
    for p in ps:
        out.append((lv, lv - p))
        lv -= p
    assert lv == 0
    return out


TOT_W = 474                    # 「全部」那一柱：x 0–474（往左出血；474＋六柱×241＝1920）


class Scene:
    def __init__(self, key, y100, items, tot, colw, unit):
        self.key, self.y100, self.items, self.tot, self.unit = key, y100, items, tot, unit
        self.ps = pcts(items, tot)
        self.lv = levels(self.ps)
        self.cols = []
        for i, ((name, hrs), p, (a, b)) in enumerate(zip(items, self.ps, self.lv)):
            x = TOT_W + i * colw
            w = (W - x) if i == len(items) - 1 else colw      # 最後一類往右出血
            self.cols.append(dict(i=i, name=name, hrs=hrs, p=p, a=a, b=b, x=x, w=w))

    def Y(self, p):
        return Y0 - p * (Y0 - self.y100) / 100


S1 = Scene("1", 430, CATS, TOTAL, 241, 5000)
S2 = Scene("2", 430, SUBS, CATS[ZI][1], 361.5, 800)
assert abs(S1.cols[-1]["x"] + 241 - W) < 1 and abs(S2.cols[-1]["x"] + 361.5 - W) < 1   # 最後一柱剛好碰到右緣

# ───────── 時間（秒）─────────
FADE = .7
# 播放
PT = (0.0, 0.3, 0.4)                       # 標題、結論那一行、來源
PB_IN = (0.7, 0.8)                         # 整塊滿格淡入
PT_TOT = 1.4                               # 全部那一柱的字
P_S0, P_SS, P_DROP = 2.2, 1.2, 0.8         # 第 j 階在 P_S0 + P_SS*j 秒往下掉
# 換到下一頁
G_OUT = (0.0, 0.5)                         # 第一頁的字
G_EDGE = (0.5, 0.4)                        # 第一頁的金線（推近前先收起來）
G_ZOOM = (0.8, 1.6)                        # 鏡頭推近會議
G_IN2 = (2.0, 0.6)                         # 第二頁整塊淡入（蓋在推近完的會議上）
G_OFF1 = (2.6, 0.2)                        # 第二頁到齊後，第一頁的地收掉
G_TTL = 2.2                                # 第二頁標題
G_TOT = 2.6                                # 第二頁「全部」那一柱的字
G_S0, G_SS, G_DROP = 3.2, 1.5, 0.9         # 第二頁第 j 階
# 回到上一頁（倒著走、快一點）
B_OUT2 = (0.0, 0.5)
B_IN1 = (0.3, 0.5)
B_ZOOM = (0.8, 1.6)
B_TTL = (0.7, 0.6)
B_EDGE = (2.2, 0.4)
B_LAB = (2.4, 0.6)
EASE = (.65, 0, .35, 1)
EASE_IN = (.2, .7, .2, 1)

# ───────── 字型 ─────────
FILES = {
    ("sans", 400): ("CvSans", "fontsource-noto-sans-tc-*/package/files/noto-sans-tc-*-400-normal.woff2"),
    ("sans", 500): ("CvSans", "fontsource-noto-sans-tc-*/package/files/noto-sans-tc-*-500-normal.woff2"),
    ("serif", 700): ("CvSerif", "fontsource-noto-serif-tc-*/package/files/noto-serif-tc-*-700-normal.woff2"),
    ("num", 600): ("CvNum", "fontsource-archivo-*/package/files/archivo-latin-600-normal.woff2"),
}
# 字型名用單引號：這些字串會放進 style="…" 裡，用雙引號會把屬性提早結束，
# 瀏覽器就丟掉字級、字型、顏色（第一到三版她在手機上看到的螞蟻字就是這個）。
FAMCSS = {"sans": "'CvSans','Noto Sans TC','PingFang TC',sans-serif",
          "serif": "'CvSerif','Noto Serif TC','Songti TC',serif",
          "num": "'CvNum','Archivo',sans-serif"}

# ───────── 元素 ─────────
# 每個元素帶兩頁的狀態：t1/t2＝(tx, ty, sx, sy)，o1/o2＝不透明度；換頁只切一個 class，CSS 補間。
# kf1＝播放的 keyframes（.play 時跑，第一頁）；kf2＝到第二頁時跑的 keyframes（只動 transform）。
# keyframes 的每一格：(秒, (tx,ty,sx,sy), 不透明度, 緩動)；最後一格必須等於元素本來的樣子。
EL = []
ID0 = (0, 0, 1, 1)
GONE = (0, 0, 1, 0)


def el(kind, x, y, w, h, **kw):
    e = dict(kind=kind, x=x, y=y, w=w, h=h, t1=ID0, t2=ID0, o1=1, o2=1,
             d1t=0, u1t=.6, d1o=0, u1o=.6, d2t=0, u2t=.6, d2o=0, u2o=.6,
             origin="tl", kf1=None, kf2=None, tex=None, z=0)
    e.update(kw)
    EL.append(e)
    return e


def text(x, y, runs, lh, align="left", z=8, **kw):
    """一行字。runs＝[(字, 字族, 粗細, 大小, 顏色)]；align=right 時 x 是右緣。"""
    return el("text", x, y, 0, lh, runs=runs, align=align, z=z, **kw)


def fmt(h):
    return f"{h:,}"


def fade_kf(d, dy=12, dur=FADE):
    """播放時的淡入（等 d 秒後，往上浮 dy、淡入）。"""
    return [(0, (0, dy, 1, 1), 0, EASE_IN), (d, (0, dy, 1, 1), 0, EASE_IN), (d + dur, ID0, 1, EASE_IN)]


def zoom_tf(x, y):
    """鏡頭推近：把第一頁「會議」那一階對到第二頁的整塊（x 0–1920、y S2.y100–Y0）。原點在左上。"""
    c = S1.cols[ZI]
    sx = W / c["w"]
    sy = (Y0 - S2.y100) / (S1.Y(c["b"]) - S1.Y(c["a"]))
    return ((x - c["x"]) * sx - x, S2.y100 + (y - S1.Y(c["a"])) * sy - y, sx, sy)


def scene_terrain(sc):
    """一頁的地形：全部那一柱、每一類的亮塊、暗的剩下、蓋子、金線、分隔線。回傳每一階往下掉的時間。"""
    one = sc is S1
    tb, td = "b" + sc.key, "d" + sc.key
    Y = sc.Y
    if one:
        steps = [P_S0 + P_SS * j for j in range(len(sc.cols) - 1)]
        drop = P_DROP
        blk = [(0, ID0, 0, EASE_IN), (PB_IN[0], ID0, 0, EASE_IN), (sum(PB_IN), ID0, 1, EASE)]

        def scn(x, y, **kw):   # 第一頁的地：去程推近、推近完收掉；回程先淡入再拉遠
            d = dict(t2=zoom_tf(x, y), o2=0, d2o=G_OFF1[0], u2o=G_OFF1[1], d2t=G_ZOOM[0], u2t=G_ZOOM[1],
                     d1o=B_IN1[0], u1o=B_IN1[1], d1t=B_ZOOM[0], u1t=B_ZOOM[1])
            d.update(kw)
            return d
        edge_kw = dict(o2=0, d2o=G_EDGE[0], u2o=G_EDGE[1], d1o=B_EDGE[0], u1o=B_EDGE[1])
    else:
        steps = [G_S0 + G_SS * j for j in range(len(sc.cols) - 1)]
        drop = G_DROP
        blk = None

        def scn(x, y, **kw):   # 第二頁的地：去程淡入，回程淡出
            d = dict(o1=0, d2o=G_IN2[0], u2o=G_IN2[1], d1o=B_OUT2[0], u1o=B_OUT2[1])
            d.update(kw)
            return d
        edge_kw = {}

    y100 = Y(100)
    # 全部那一柱
    el("solid", 0, y100, TOT_W, Y0 - y100, tex=tb, z=1, kf1=blk, **scn(0, y100))
    el("edge", 0, y100, TOT_W, 2, z=5, kf1=blk, **scn(0, y100, **edge_kw))
    el("line", TOT_W, y100, 1, Y0 - y100, z=4, kf1=blk, **scn(TOT_W, y100))

    for c in sc.cols:
        i, x, w = c["i"], c["x"], c["w"]
        ytop, ybot = Y(c["a"]), Y(c["b"])
        # 這一類的亮塊（連同底下；暗的剩下另外蓋上去）
        el("solid", x, ytop, w, Y0 - ytop, tex=tb, z=1, kf1=blk, **scn(x, ytop))
        # 擦掉底下（第四版：原本是暗色塊，她選拿掉只留台階）：第 i 階掉下去之後才擦
        if i < len(sc.cols) - 1:
            t = steps[i] + .5
            if one:
                el("solid", x, ybot, w, Y0 - ybot, tex=td, z=2,
                   kf1=[(0, ID0, 0, EASE_IN), (t, ID0, 0, EASE_IN), (t + .5, ID0, 1, EASE)], **scn(x, ybot))
            else:
                el("solid", x, ybot, w, Y0 - ybot, tex=td, z=2, o1=0, d2o=t, u2o=.5, d1o=B_OUT2[0], u1o=B_OUT2[1])
        if i == 0:
            el("edge", x, ytop, w, 2, z=5, kf1=blk, **scn(x, ytop, **edge_kw))
            continue
        # 蓋子：這一柱的上緣從 100% 一階一階降到自己的高度（原點在下緣，只縮高）；金線跟著往下
        hc = ytop - y100
        keys = [(0, ID0, 0 if one else 1, EASE_IN)]
        ekeys = [(0, (0, -hc, 1, 1), 0 if one else 1, EASE_IN)]
        if one:
            keys += [(PB_IN[0], ID0, 0, EASE_IN), (sum(PB_IN), ID0, 1, EASE)]
            ekeys += [(PB_IN[0], (0, -hc, 1, 1), 0, EASE_IN), (sum(PB_IN), (0, -hc, 1, 1), 1, EASE)]
        for j in range(i):
            s0 = (ytop - Y(sc.lv[j][0])) / hc
            s1 = (ytop - Y(sc.lv[j][1])) / hc
            keys += [(steps[j], (0, 0, 1, s0), 1, EASE), (steps[j] + drop, (0, 0, 1, s1), 1, EASE)]
            ekeys += [(steps[j], (0, -hc * s0, 1, 1), 1, EASE), (steps[j] + drop, (0, -hc * s1, 1, 1), 1, EASE)]
        keys[-1] = (keys[-1][0], GONE, 1, EASE)
        ekeys[-1] = (ekeys[-1][0], ID0, 1, EASE)
        lt = steps[i - 1] + .6
        if one:
            el("solid", x, y100, w, hc, tex=tb, z=3, origin="bl", t1=GONE, t2=GONE, kf1=keys,
               o2=0, d2o=0, u2o=.01, d1o=0, u1o=.01)
            el("edge", x, ytop, w, 2, z=5, kf1=ekeys, **scn(x, ytop, **edge_kw))
            el("line", x, ytop, 1, ybot - ytop, z=4,
               kf1=[(0, ID0, 0, EASE_IN), (lt, ID0, 0, EASE_IN), (lt + .5, ID0, 1, EASE)], **scn(x, ytop))
        else:
            el("solid", x, y100, w, hc, tex=tb, z=3, origin="bl", t1=GONE, t2=GONE, kf2=keys,
               o1=0, d2o=G_IN2[0], u2o=G_IN2[1], d1o=B_OUT2[0], u1o=B_OUT2[1])
            el("edge", x, ytop, w, 2, z=5, kf2=ekeys, **scn(x, ytop))
            el("line", x, ytop, 1, ybot - ytop, z=4, o1=0, d2o=lt, u2o=.5, d1o=B_OUT2[0], u1o=B_OUT2[1])
    return steps


def num_runs(p):
    return [(str(p), "serif", 700, 104, NUM), ("%", "serif", 700, 52, NUM)]


def build_elements():
    EL.clear()
    # 地板：0% 那條金線以下，兩頁共用、不動（推近時放大的地被它蓋住）
    el("floor", 0, Y0, W, H - Y0, z=7, kf1=[(0, ID0, 0, EASE_IN), (PB_IN[0], ID0, 0, EASE_IN), (sum(PB_IN), ID0, 1, EASE)])

    # 標題、結論那一行、來源
    out1 = dict(o2=0, d2o=G_OUT[0], u2o=G_OUT[1], d1o=B_TTL[0], u1o=B_TTL[1])
    in2 = lambda d: dict(t1=(0, 16, 1, 1), o1=0, d2t=d, u2t=.8, d2o=d, u2o=.8,
                         d1t=B_OUT2[0], u1t=B_OUT2[1], d1o=B_OUT2[0], u1o=B_OUT2[1])
    # 頁首（照招牌頁）：金色小方塊＋單位＋報告名，底下一條深色細線
    text(M, 72, [("■ ", "sans", 500, 28, GOLD), ("研發部　工時填報", "sans", 500, 28, INK),
                 ("　｜　2026 年度報告（示範）", "sans", 400, 28, SUB)], 40, kf1=fade_kf(PT[2]))
    el("rule", M, 128, W - 2 * M, 2, z=7, kf1=fade_kf(PT[2], dy=0))
    # 頁首底下墊一塊紙：推近時放大的地從這裡底下穿過，不壓到頁首（深色版看不出來，淺色版會）
    el("paper", 0, 0, W, 144, z=6)
    text(M, 156, [("今年研發工時花在哪幾類", "serif", 700, 72, INK)], 88, kf1=fade_kf(PT[0]), **out1)
    text(M, 252, [("寫程式只占三分之一，會議和文件加起來 28%", "sans", 400, 32, SUB)], 44, kf1=fade_kf(PT[1]), **out1)
    text(M, 156, [(f"{CATS[ZI][0]}時間花在哪幾類", "serif", 700, 72, INK)], 88, **in2(G_TTL))
    text(M, 252, [("例行週會占四成，會議記錄明年先交給 AI", "sans", 400, 32, SUB)], 44, **in2(G_TTL + .3))

    for sc in (S1, S2):
        one = sc is S1
        steps = scene_terrain(sc)
        Y = sc.Y

        def lab(d, cell):
            if one:
                return dict(kf1=fade_kf(d), o2=0, d2o=G_OUT[0], u2o=G_OUT[1], d1o=B_LAB[0], u1o=B_LAB[1], cell=cell)
            return dict(t1=(0, 12, 1, 1), o1=0, d2t=d, u2t=FADE, d2o=d, u2o=FADE,
                        d1t=B_OUT2[0], u1t=B_OUT2[1], d1o=B_OUT2[0], u1o=B_OUT2[1], cell=cell)

        # 全部那一柱：裡面寫總時數，地板寫「全部」與一格多少
        tcell = (0, TOT_W)
        dt = PT_TOT if one else G_TOT
        y100 = Y(100)
        text(M, y100 + 36, [(fmt(sc.tot), "serif", 700, 104, ON_T)], 116, **lab(dt, tcell))
        text(M, y100 + 156, [("小時", "sans", 500, 32, ON_T)], 44, **lab(dt, tcell))
        text(M, ROW1, [("全部" if one else CATS[ZI][0], "sans", 500, 40, INK)], LH, **lab(dt, tcell))
        # 每一類：百分比浮在台階上方，名稱和小時在地板
        n = len(sc.cols)
        for c in sc.cols:
            i, x = c["i"], c["x"]
            d = (steps[i] + .6) if i < n - 1 else (steps[-1] + 1.2)
            cell = (x, min(c["w"], W - M + PAD - x))
            ny = Y(c["a"]) - 8 - 112
            text(x + PAD, ny, num_runs(c["p"]), 112, **lab(d, cell))
            text(x + PAD, ROW1, [(c["name"], "sans", 500, 40, INK)], LH, **lab(d, cell))
            if not one and i == n - 1:      # 斜線＝明年交給 AI 的規劃
                el("hatch", x, Y(c["a"]), c["w"], Y0 - Y(c["a"]), z=2, o1=0, d2o=d - .2, u2o=.6, d1o=B_OUT2[0], u1o=B_OUT2[1])
                text(x + PAD, ny - 44 - 16, [("明年交給 AI", "sans", 500, 32, NOTE)], 44, **lab(d + .3, cell))


# ───────── 底圖（亮的地、暗的地；HTML 與預覽共用同一組參數）─────────
def tex_params(key):
    sc = S1 if key[1] == "1" else S2
    bright = key[0] == "b"
    # 第四版：她選「暗色塊拿掉、只留台階」→ d 底圖改成頁面的地（平的 BG），蓋上去等於把那一階底下擦掉
    return dict(sc=sc, cols=BRIGHT if bright else (BG, BG), glow=.20 if bright else 0,
                arc=.085 if bright else 0, hair=.16 if bright else 0,
                glow_c=(1380, 700, 760), arc_c=(900, 1180, 44))


def hair_ys(sc):
    return [sc.Y(10 * k) for k in range(1, 10)]


def tex_css(key):
    P = tex_params(key)
    sc = P["sc"]
    gr = f"rgba({TEX_RGB[0]},{TEX_RGB[1]},{TEX_RGB[2]},"
    stops = ["transparent 0px"]
    for y in sorted(hair_ys(sc)):
        stops += [f"transparent {y:.1f}px", f"{gr}{P['hair']}) {y:.1f}px", f"{gr}{P['hair']}) {y + 1:.1f}px", f"transparent {y + 1:.1f}px"]
    hair = f"linear-gradient(180deg,{','.join(stops)})"
    ax, ay, ap = P["arc_c"]
    arcs = f"repeating-radial-gradient(circle at {ax}px {ay}px,{gr}{P['arc']}) 0px,{gr}{P['arc']}) 1.5px,transparent 1.5px,transparent {ap}px)"
    gx, gy, gR = P["glow_c"]
    g = f"rgba({GLOW_RGB[0]},{GLOW_RGB[1]},{GLOW_RGB[2]},"
    glow = f"radial-gradient(circle {gR}px at {gx}px {gy}px,{g}{P['glow']}) 0px,{g}0) {gR}px)"
    base = f"linear-gradient(180deg,{P['cols'][0]} {sc.y100}px,{P['cols'][1]} {Y0}px)"
    return f".cv-{key}{{background-image:{hair},{arcs},{glow},{base}}}"


_TEX = {}


def rgb(hx):
    hx = hx.lstrip("#")
    return tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))


def tex_img(key):
    if key in _TEX:
        return _TEX[key]
    import numpy as np
    from PIL import Image
    P = tex_params(key)
    sc = P["sc"]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip((yy - sc.y100) / (Y0 - sc.y100), 0, 1)[..., None]
    a, b = np.array(rgb(P["cols"][0]), np.float32), np.array(rgb(P["cols"][1]), np.float32)
    img = a * (1 - t) + b * t
    gx, gy, gR = P["glow_c"]
    ga = (P["glow"] * np.clip(1 - np.hypot(xx - gx, yy - gy) / gR, 0, 1))[..., None]
    img = img * (1 - ga) + np.array(GLOW_RGB, np.float32) * ga
    ax, ay, ap = P["arc_c"]
    d = np.hypot(xx - ax, yy - ay) % ap
    aa = (P["arc"] * np.clip(1.5 - d, 0, 1))[..., None]
    gold = np.array(TEX_RGB, np.float32)
    img = img * (1 - aa) + gold * aa
    for y in hair_ys(sc):
        r = int(y)
        img[r:r + 1] = img[r:r + 1] * (1 - P["hair"]) + gold * P["hair"]
    _TEX[key] = Image.fromarray(np.clip(img + .5, 0, 255).astype("uint8"), "RGB")
    return _TEX[key]


# ───────── 量字（同一組字型檔，預覽和檢查共用）─────────
_TTF = {}


def chars_by_face():
    need = {}
    for e in EL:
        if e["kind"] == "text":
            for t, fam, wt, *_ in e["runs"]:
                need.setdefault((fam, wt), set()).update(t)
    return need


def ttf_chunks(fam, wt, chars):
    """把需要的字從 fontsource 分塊裡挑出來，存成 TTF（給 PIL）並回傳 woff2 的 @font-face。"""
    key = (fam, wt)
    if key in _TTF:
        return _TTF[key]
    name, pat = FILES[key]
    files = sorted(glob.glob(str(FONTS / pat)))
    need = set(chars) - {" "}
    faces, cmap = [], {}
    out = pathlib.Path("/tmp/cv/fonts")
    out.mkdir(parents=True, exist_ok=True)
    for n, f in enumerate(files):
        if not need:
            break
        have = {c for c in need if ord(c) in TTFont(f).getBestCmap()}
        if not have:
            continue
        for flavor in ("woff2", None):
            opt = subset.Options()
            opt.flavor = flavor
            opt.layout_features = ["kern", "tnum", "palt"]
            opt.name_IDs = [0, 1, 2, 13, 14]
            font = TTFont(f)
            sub = subset.Subsetter(opt)
            sub.populate(text="".join(sorted(have)) + " ")
            sub.subset(font)
            font.flavor = flavor
            if flavor:
                buf = io.BytesIO()
                font.save(buf)
                rng = ",".join(f"U+{ord(c):04X}" for c in sorted(have | {" "}))
                faces.append(f'@font-face{{font-family:"{name}";font-weight:{wt};font-display:block;'
                             f'src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format("woff2");unicode-range:{rng}}}')
            else:
                p = out / f"{fam}-{wt}-{n}.ttf"
                font.save(str(p))
                for c in have | {" "}:
                    cmap.setdefault(c, str(p))
        need -= have
    assert not need, f"{fam} {wt} 找不到：{need}"
    _TTF[key] = (faces, cmap)
    return _TTF[key]


_PF = {}


def pfont(path, size):
    from PIL import ImageFont
    k = (path, size)
    if k not in _PF:
        _PF[k] = ImageFont.truetype(path, size)
    return _PF[k]


def run_w(t, fam, wt, size):
    cmap = _TTF[(fam, wt)][1]
    return sum(pfont(cmap[c], size).getlength(c) for c in t)


def line_w(e):
    return sum(run_w(t, f, w, s) for t, f, w, s, _ in e["runs"])


def text_box(e, tx=0, ty=0):
    w = line_w(e)
    x = e["x"] - w if e["align"] == "right" else e["x"]
    return (x + tx, e["y"] + ty, x + w + tx, e["y"] + e["h"] + ty)


# ───────── HTML ─────────
def css_tf(t):
    if t == ID0:
        return "none"
    return css_tf_full(t)


def css_tf_full(t):
    tx, ty, sx, sy = t
    return f"translate({tx:.2f}px,{ty:.2f}px) scale({sx:.5f},{sy:.5f})"


KF_CSS = []


def keyframes(keys, which):
    name = f"cvk{len(KF_CSS)}"
    dur = keys[-1][0]
    parts = []
    for n, (t, tf, op, ez) in enumerate(keys):
        pc = 0 if n == 0 else t / dur * 100
        body = f"transform:{css_tf_full(tf)}"
        if which == 1:
            body += f";opacity:{op:g}"
        parts.append(f"{pc:.3f}%{{{body};animation-timing-function:cubic-bezier({','.join(map(str, ez))})}}")
    KF_CSS.append(f"@keyframes {name}{{{''.join(parts)}}}")
    return name, dur


def el_html(e):
    st = [f"left:{e['x']:.1f}px", f"top:{e['y']:.1f}px", f"z-index:{e['z']}"]
    if e["kind"] != "text":
        st += [f"width:{e['w']:.1f}px", f"height:{e['h']:.1f}px"]
    full = css_tf_full if (e["kf1"] or e["kf2"]) else css_tf
    v = {"--t1": full(e["t1"]), "--t2": full(e["t2"]), "--o1": e["o1"], "--o2": e["o2"]}
    for k in ("d1t", "u1t", "d1o", "u1o", "d2t", "u2t", "d2o", "u2o"):
        v["--" + k] = f"{e[k]:.2f}s"
    if e["origin"] == "bl":
        st.append("transform-origin:0 100%")
    cls = [f"cv-{e['kind']}", "cv-t"]
    if e["tex"]:
        cls.append(f"cv-{e['tex']}")
        st.append(f"background-position:{-e['x']:.1f}px {-e['y']:.1f}px")
    for which in (1, 2):
        keys = e[f"kf{which}"]
        if keys:
            name, dur = keyframes(keys, which)
            cls.append(f"cv-k{which}")
            v["--kn"], v["--kd"] = name, f"{dur:.2f}s"
    st += [f"{k}:{val}" for k, val in v.items()]
    inner = ""
    if e["kind"] == "text":
        if e["align"] == "right":
            st[0] = f"left:{e['x'] - 1200:.1f}px"
            st.append("width:1200px;text-align:right")
        st.append(f"line-height:{e['h']}px")
        inner = "".join(f'<span style="font-family:{FAMCSS[f]};font-weight:{w};font-size:{s}px;color:{c}">{html.escape(t)}</span>'
                        for t, f, w, s, c in e["runs"])
    return f'<div class="{" ".join(cls)}" style="{";".join(st)}">{inner}</div>'


def grain_png():
    from PIL import Image
    import random
    rnd = random.Random(7)
    im = Image.new("LA", (160, 160))
    px = im.load()
    for y in range(160):
        for x in range(160):
            v = rnd.random()
            px[x, y] = (255 if v > .5 else 0, int(abs(v - .5) * 22))
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


CSS = """
.cv{position:absolute;inset:0;background:@BG;overflow:hidden;color:@INK;font-family:"CvSans","Noto Sans TC",sans-serif}
.cv>div{position:absolute}
.cv-text{white-space:nowrap}
.cv-text span{font-variant-numeric:tabular-nums}
.cv-solid{background-size:1920px 1080px;background-repeat:no-repeat}
.cv-edge{background:linear-gradient(90deg,@E0,@E1 60%,@E0)}
.cv-line{background:rgba(@LINE,.32)}
.cv-floor{background:@FLOOR;border-top:2px solid @INK;box-sizing:border-box}
.cv-hatch{background:repeating-linear-gradient(135deg,rgba(@HRGB,.6) 0 1.5px,transparent 1.5px 11px),@HBG}
.cv-rule{background:@INK}
.cv-paper{background:@BG}
.cv-grain{position:absolute;inset:0;z-index:9;pointer-events:none;background-image:url(data:image/png;base64,@GRAIN);background-size:160px 160px}
.cv-t{transform:var(--t1);opacity:var(--o1);transition-property:transform,opacity;transition-timing-function:cubic-bezier(@EASE);transition-duration:var(--u1t),var(--u1o);transition-delay:var(--d1t),var(--d1o)}
.cv.cv-on2 .cv-t{transform:var(--t2);opacity:var(--o2);transition-duration:var(--u2t),var(--u2o);transition-delay:var(--d2t),var(--d2o)}
.cv.cv-nt .cv-t{transition:none}
.play .cv:not(.cv-on2) .cv-k1,.cv.cv-on2 .cv-k2{animation-name:var(--kn);animation-duration:var(--kd);animation-delay:0s;animation-iteration-count:1;animation-fill-mode:backwards}
"""

JS = """
<script>
(function () {
  var root = document.getElementById('cv-root');
  var sc = root.closest('.scale');
  function label(n) {
    var b = document.getElementById('cv-next');
    if (b) b.textContent = n ? '回到上一頁' : '換到下一頁';
  }
  function set(n) {
    // 到第二頁時把播放的 class 拿掉，回第一頁才不會重播一次
    if (n && sc) sc.classList.remove('play');
    root.classList.toggle('cv-on2', n);
    label(n);
  }
  document.addEventListener('click', function (e) {
    if (e.target && e.target.id === 'cv-next') set(!root.classList.contains('cv-on2'));
  });
  if (sc && window.MutationObserver) new MutationObserver(function () {
    if (sc.classList.contains('play') && root.classList.contains('cv-on2')) {
      root.classList.add('cv-nt'); root.classList.remove('cv-on2'); void root.offsetWidth; root.classList.remove('cv-nt');
      label(false);
    }
  }).observe(sc, { attributes: true, attributeFilter: ['class'] });
})();
</script>
"""


def build_html():
    KF_CSS.clear()
    faces = []
    for (fam, wt), cs in chars_by_face().items():
        faces += ttf_chunks(fam, wt, cs)[0]
    css = CSS
    for k, v in (("@BG", BG), ("@INK", INK), ("@GOLD", GOLD), ("@FLOOR", FLOOR), ("@HBG", HATCH_BG), ("@E0", EDGE[0]), ("@E1", EDGE[1]), ("@LINE", ",".join(map(str, LINE_RGB))), ("@HRGB", ",".join(map(str, HATCH_RGB))),
                 ("@GRAIN", grain_png()), ("@EASE", ",".join(map(str, EASE)))):
        css = css.replace(k, v)
    css += "".join(tex_css(k) for k in ("b1", "d1", "b2", "d2"))
    body = "\n".join(el_html(e) for e in sorted(EL, key=lambda e: e["z"]))
    return (f'<style>{"".join(faces)}{css}{"".join(KF_CSS)}</style>\n<div class="cv" id="cv-root">\n{body}\n'
            f'<div class="cv-grain"></div>\n</div>\n{JS}')


# ───────── 狀態（預覽與檢查共用）─────────
def bez(p, c):
    x1, y1, x2, y2 = c
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(40):
        t = (lo + hi) / 2
        x = 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t * t * x2 + t ** 3
        lo, hi = (t, hi) if x < p else (lo, t)
    t = (lo + hi) / 2
    return 3 * (1 - t) ** 2 * t * y1 + 3 * (1 - t) * t * t * y2 + t ** 3


def kf_eval(keys, t):
    if t <= keys[0][0]:
        return keys[0][1], keys[0][2]
    if t >= keys[-1][0]:
        return keys[-1][1], keys[-1][2]
    for n in range(len(keys) - 1):
        a, b = keys[n], keys[n + 1]
        if a[0] <= t < b[0]:
            p = bez((t - a[0]) / (b[0] - a[0]), a[3])
            return tuple(a[1][k] + (b[1][k] - a[1][k]) * p for k in range(4)), a[2] + (b[2] - a[2]) * p
    return keys[-1][1], keys[-1][2]


def state(e, mode, t=0):
    """mode：p1／p2（靜態）、play（播放第 t 秒）、go（往第二頁第 t 秒）、back（回第一頁第 t 秒）。"""
    if mode == "p1":
        return e["t1"], e["o1"]
    if mode == "p2":
        return e["t2"], e["o2"]
    if mode == "play":
        return kf_eval(e["kf1"], t) if e["kf1"] else (e["t1"], e["o1"])
    if mode == "go":
        a, b, dt, ut, do, uo, oa, ob = e["t1"], e["t2"], e["d2t"], e["u2t"], e["d2o"], e["u2o"], e["o1"], e["o2"]
    else:
        a, b, dt, ut, do, uo, oa, ob = e["t2"], e["t1"], e["d1t"], e["u1t"], e["d1o"], e["u1o"], e["o2"], e["o1"]
    pt = bez((t - dt) / ut, EASE) if ut else float(t >= dt)
    po = bez((t - do) / uo, EASE) if uo else float(t >= do)
    tf = tuple(a[k] + (b[k] - a[k]) * pt for k in range(4))
    if mode == "go" and e["kf2"]:
        tf = kf_eval(e["kf2"], t)[0]
    return tf, oa + (ob - oa) * po


def rect(e, tf):
    tx, ty, sx, sy = tf
    x, y, w, h = e["x"] + tx, e["y"] + ty, e["w"] * sx, e["h"] * sy
    if e["origin"] == "bl":
        y += e["h"] * (1 - sy)
    return x, y, w, h


# ───────── 預覽（PIL 合成；不是瀏覽器）─────────
def mixc(a, b, t):
    return tuple(round(a[k] * (1 - t) + b[k] * t) for k in range(3))


def render(mode="p1", t=0, texts=True):
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (W, H), rgb(BG) + (255,))

    def paste(piece, x, y, alpha):
        piece = piece.convert("RGBA")
        im.paste(piece, (round(x), round(y)), Image.new("L", piece.size, max(0, min(255, int(round(alpha))))))

    for e in sorted(EL, key=lambda e: e["z"]):
        if e["kind"] == "text" and not texts:
            continue
        tf, op = state(e, mode, t)
        if op <= .01:
            continue
        x, y, w, h = rect(e, tf)
        if e["kind"] != "text" and (w < .5 or h < .5 or x > W or y > H or x + w < 0 or y + h < 0):
            continue
        k = e["kind"]
        a = 255 * min(1, op)
        if k == "solid":
            src = tex_img(e["tex"])
            ex0, ey0 = max(0.0, e["x"]), max(0.0, e["y"])
            ex1, ey1 = min(W, e["x"] + e["w"]), min(H, e["y"] + e["h"])
            fx, fy = w / e["w"], h / e["h"]
            px0, py0 = x + (ex0 - e["x"]) * fx, y + (ey0 - e["y"]) * fy
            px1, py1 = x + (ex1 - e["x"]) * fx, y + (ey1 - e["y"]) * fy
            vx0, vy0, vx1, vy1 = max(0, px0), max(0, py0), min(W, px1), min(H, py1)
            if vx1 - vx0 < .5 or vy1 - vy0 < .5:
                continue
            box = (ex0 + (vx0 - px0) / fx, ey0 + (vy0 - py0) / fy, ex0 + (vx1 - px0) / fx, ey0 + (vy1 - py0) / fy)
            piece = src.resize((max(1, round(vx1 - vx0)), max(1, round(vy1 - vy0))), Image.BILINEAR, box=box)
            paste(piece, vx0, vy0, a)
        elif k == "edge":
            paste(Image.new("RGB", (max(1, round(w)), max(1, round(h))), rgb(EDGE[0])), x, y, a)
        elif k == "paper":
            paste(Image.new("RGB", (round(w), round(h)), rgb(BG)), x, y, a)
        elif k == "rule":
            paste(Image.new("RGB", (max(1, round(w)), max(1, round(h))), rgb(INK)), x, y, a)
        elif k == "line":
            paste(Image.new("RGB", (max(1, round(w)), max(1, round(h))), LINE_RGB), x, y, .32 * a)
        elif k == "floor":
            paste(Image.new("RGB", (round(w), round(h)), rgb(FLOOR)), x, y, a)
            paste(Image.new("RGB", (round(w), 2), rgb(INK)), x, y, a)
        elif k == "hatch":
            pw, ph = round(w), round(h)
            piece = Image.new("RGB", (pw, ph), rgb(HATCH_BG))
            d = ImageDraw.Draw(piece)
            lc = mixc(rgb(HATCH_BG), HATCH_RGB, .6)
            for s in range(-ph, pw + ph, 11):
                d.line((s, ph, s + ph, 0), fill=lc, width=2)
            paste(piece, x, y, a)
        elif k == "text":
            bx = text_box(e, tf[0], tf[1])
            ox, oy = int(bx[0]) - 10, int(bx[1]) - 20
            ov = Image.new("RGBA", (int(bx[2] - bx[0]) + 40, int(e["h"]) + 60), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            cx = bx[0] - ox
            big = max(r[3] for r in e["runs"])
            base = bx[1] - oy + e["h"] / 2 + big * .35
            for tx_, fam, wt, size, col in e["runs"]:
                cmap = _TTF[(fam, wt)][1]
                for ch in tx_:
                    f = pfont(cmap[ch], size)
                    if ch != " ":
                        d.text((cx, base), ch, font=f, anchor="ls", fill=rgb(col) + (int(a),))
                    cx += f.getlength(ch)
            sx0, sy0 = max(0, -ox), max(0, -oy)
            im.alpha_composite(ov, (max(0, ox), max(0, oy)), (sx0, sy0, min(ov.width, W - ox), min(ov.height, H - oy)))
    return im.convert("RGB")


# ───────── 檢查 ─────────
def lum(c):
    r, g, b = (v / 255 for v in c)
    f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + .05) / (lb + .05)


def checks(h):
    import numpy as np
    rep = []
    texts = [e for e in EL if e["kind"] == "text"]
    for page, mode in ((1, "p1"), (2, "p2")):
        bgimg = np.asarray(render(mode, texts=False)).astype(np.float32)
        vis = [e for e in texts if state(e, mode)[1] == 1]
        boxes = [(text_box(e), e) for e in vis]
        for (b, e) in boxes:
            assert b[0] >= M - .5 and b[2] <= W - M + .5 and b[1] >= M - 6 and b[3] <= H - M, ("超出 72px 的邊", page, e["runs"][0][0], b)
            x0, wd = e["cell"] if "cell" in e else (None, None)
            if x0 is not None:
                assert b[0] >= x0 + PAD - .5 or x0 < M + 1, ("離塊左緣太近", e["runs"][0][0])
                assert b[2] <= x0 + wd - PAD + .5, ("字超出那一塊", page, e["runs"][0][0], round(b[2] - (x0 + wd - PAD), 1))
            # 字底下最亮的那些點（95 百分位）當背景算對比
            reg = bgimg[int(b[1]):int(b[3]), int(b[0]):int(b[2])].reshape(-1, 3)
            reg = reg[:: max(1, len(reg) // 3000)]
            lums = np.array([lum(c) for c in reg])
            worst = tuple(reg[int(np.argsort(lums)[int(len(lums) * .95) - 1])])
            for t, f, w, s, c in e["runs"]:
                assert s >= MIN_FONT, ("字太小", t, s)
                if t.strip() == "■":      # 頁首的金色小方塊是裝飾，不是字
                    continue
                cr = contrast(rgb(c), worst)
                assert cr >= (3 if s >= 24 and w >= 700 else 4.5), (t, round(cr, 2))
                rep.append((t[:8], round(cr, 2)))
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, b = boxes[i][0], boxes[j][0]
                ov = a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
                assert not ov, ("字重疊", page, boxes[i][1]["runs"][0][0], boxes[j][1]["runs"][0][0])
    assert " both" not in h and "forwards" not in h
    # keyframes 最後一格＝元素本來的樣子
    for e in EL:
        if e["kf1"]:
            assert max(abs(a - b) for a, b in zip(e["kf1"][-1][1], e["t1"])) < 1e-6, ("kf1 結尾", e["kind"])
            assert abs(e["kf1"][-1][2] - e["o1"]) < 1e-6, ("kf1 結尾不透明度", e["kind"])
        if e["kf2"]:
            assert max(abs(a - b) for a, b in zip(e["kf2"][-1][1], e["t2"])) < 1e-6, ("kf2 結尾", e["kind"])
    # 依序出現：換頁後每一階隔 1.5 秒
    assert G_SS >= 1.5
    # 播放、去程、回程每 0.05 秒量一次：看得到的字不互相擋
    for mode, T in (("play", 10.0), ("go", 9.0), ("back", 3.5)):
        for n in range(int(T / .05) + 1):
            t = n * .05
            vb = []
            for e in texts:
                tf, op = state(e, mode, t)
                if op > .05:
                    vb.append((text_box(e, tf[0], tf[1]), e))
            for i in range(len(vb)):
                for j in range(i + 1, len(vb)):
                    a, b = vb[i][0], vb[j][0]
                    ov = a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
                    assert not ov, ("動態中字互相擋", mode, round(t, 2), vb[i][1]["runs"][0][0], vb[j][1]["runs"][0][0])
    return rep


def preview():
    from PIL import Image, ImageDraw
    out = pathlib.Path("/tmp/cv")
    out.mkdir(exist_ok=True)
    s1, s2 = render("p1"), render("p2")
    for s, n in ((s1, "static"), (s2, "page2")):
        s.save(out / f"{n}.png")
        s.save(out / f"{n}.jpg", quality=90)
    # 手機寬度（390 寬，iPhone 直拿時簡報框大約這麼寬）
    ph = [s.resize((390, 219), Image.LANCZOS) for s in (s1, s2)]
    duo = Image.new("RGB", (390, 219 * 2 + 12), "#FFFFFF")
    duo.paste(ph[0], (0, 0))
    duo.paste(ph[1], (0, 231))
    duo.save(out / "phone-both.png")
    duo.resize((780, duo.height * 2), Image.LANCZOS).save(out / "phone-both-x2.png")
    lab = pfont(_TTF[("sans", 500)][1]["會"], 26)

    def sheet(frames, name, cols=2):
        sw, sh = 960, 540
        rows = (len(frames) + cols - 1) // cols
        sht = Image.new("RGB", (sw * cols + 10 * (cols + 1), (sh + 50) * rows + 10), "#FFFFFF")
        d = ImageDraw.Draw(sht)
        for n, (t, f) in enumerate(frames):
            cx, cy = 10 + (n % cols) * (sw + 10), 10 + (n // cols) * (sh + 50)
            sht.paste(f.resize((sw, sh), Image.LANCZOS), (cx, cy + 40))
            d.text((cx, cy + 4), f"{t:.1f}s", font=lab, fill="#222222")
        sht.save(out / name, quality=86)

    sheet([(t, render("play", t)) for t in (1.2, 2.6, 3.2, 4.8, 6.2, 9.0)], "play.jpg")
    sheet([(t, render("go", t)) for t in (0.6, 1.4, 1.9, 2.4, 3.6, 5.0, 6.6, 8.2)], "turn.jpg")
    sheet([(t, render("back", t)) for t in (0.5, 1.2, 1.8, 3.0)], "back.jpg")
    print("preview →", out)


def main():
    build_elements()
    h = build_html()
    rep = checks(h)
    from htmlcheck import check
    check(h, need_font_size_on=("span",))  # 讀回檢查：屬性有沒有被引號弄壞、每個字都有字級
    (HERE / "cv.html").write_text(h, encoding="utf-8")
    print(f"cv.html {len(h) // 1024} KB；元素 {len(EL)}；對比（最低）{min(r[1] for r in rep)}")
    if "--preview" in sys.argv:
        preview()


if __name__ == "__main__":
    main()
