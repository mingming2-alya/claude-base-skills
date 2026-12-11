#!/usr/bin/env python3
"""產生 ap.html：Apple 發表款的招牌頁（2026-12-11，第一批的第三張；不派獨立審查，使用者自己看）。

題目：內部 AI 工具上線發表 → 她選的題材是「多項儀器測試工作流自動化、自動執行」。
虛構的「山雀科技 驗證實驗室」發表「測試 Agent」：一句話交代，它自己指揮 6 台儀器跑完一套電源驗證、出報告。
她用表單定的（2026-12-11）：配色晨光暖色（金 → 琥珀 → 珊瑚）、深色舞台、主視覺是「螢幕＋繞圈的邊緣光」。
原本的媒材是產品發表會的主題演講：暗場、一個發光的主角、一句話、左右對稱的細線標註。

Apple 發表款的講究（做的時候逐條對照）：
  1. 光就是 Agent 在做事（背景跟內容拆不開）：螢幕邊緣那道光從正上方出發、繞螢幕一圈＝這次驗證從開始跑到結束。
     光走到哪，螢幕裡的時間軸就走到哪（播放頭、計時、每台儀器的進度一起動）；舞台沒有別的光源，
     整個舞台是被這道光照亮的：光頭在哪裡，舞台那一塊就亮一點；跑完時整圈亮起、地面光變亮。
  2. 一頁一個主視覺：一片深色玻璃螢幕，置中偏下；螢幕裡是 Agent 正在跑的畫面，不是裝飾的截圖。
     主標題是產品名「測試 Agent」，頁面上最大的字；結論放在主標題下面那一行，關鍵字用暖色漸層。
  3. 單位畫得出來：螢幕裡 6 列＝6 台儀器（每列一個儀器圖示）；每列一條時間軌（同一把 0–4.5 小時的尺），
     亮起來的那一段＝那台儀器什麼時候在跑，看得出好幾台同時在跑（溫箱、電錶、示波器重疊）。
     右邊的括號有 6 個刻度，對到 6 列；「312 點」是 6 列的點數加總（程式檢查）。
  4. 左右對稱的細線標註，每個標註兩層字（大數字＋短標籤）；線指到它量的那個東西：
     「1 句話」→ 輸入列、「2 項」→ 兩列不合格的標記、「4.5 小時」→ 計時、「312 點」→ 點數那一欄。
  5. 顏色的結構（色碼是示範，做簡報時問）：舞台近黑、字白、說明灰；Agent 的光是一組相鄰的暖色（跨度 ≤ 90°）；
     不合格用一個更飽和的紅，而且用形狀（實心圓裡一個驚嘆號）分開，不只靠顏色。光不墊在字後面。
  6. 字：中文思源黑體，數字與英文 Geist（600／700，字距收緊）。字一律 20px 以上（來源一行 19px）。
  7. 質感：玻璃有細的邊、上緣一道反光、斜的微光；邊緣光三層（實線、近的光暈、遠的光暈）；
     舞台加極淡的顆粒，避免大面積漸層出現色帶。
 7b. 要順（第二版，她看了第一版說「視覺上有點卡頓，不絲滑」）：動態只准改 transform 與 opacity，不准每格重畫像素。
     - 光暈不在瀏覽器裡即時模糊：產生頁面時用 PIL 先算好（glow_img，WebP），瀏覽器只貼圖。
     - 繞圈的光：整圈先畫好，切成五塊（上右、右、下、左、上左），光走到哪一塊就把那一塊「揭開」到光頭的位置；
       揭開用外框 scaleX／scaleY、裡面反向縮放，兩層都是合成層。下一頁的趨勢線也這樣畫（往右只會往前走）。
     - 每格不改根元素的自訂屬性（會讓整頁重算樣式）；直接改要動的那幾個元素。字有變才改。
     - 會變亮變暗的大片光（環境光、地面光、玻璃底部的暖光）各自成層（will-change: opacity），否則每格整片重畫。
       跑動的數字（計時、點數）播放時各自成層，不連帶重畫整個螢幕畫面。
     - 換頁：舞台分三層（後面的光、螢幕、前面的字），一載入就各自成層；報告頁自己一層、用原尺寸畫好，
       平常縮在螢幕的位置，換頁時跟鏡頭同一條曲線放大。鏡頭到位後，被蓋住或推出畫面的兩層不再合成。
     - 鏡頭的曲線改成起步快、尾巴長（cubic-bezier(.5,0,.15,1)，1.4 秒）；原本前 0.45 秒幾乎不動，按下去像頓了一下。
     量法：/tmp 的 playwright 腳本每格記 requestAnimationFrame 的間隔，CPU 降速 4 倍再量一次；用 Chrome 的追蹤看時間花在哪
     （這個環境沒有顯示卡，最後剩下的是合成，那部分在有顯示卡的電腦上交給顯示卡）。
  8. 動態從容慢板（Apple 的彈簧感，不回彈；約 13 秒）：眉標 → 主標題由遮罩裡升起 → 結論 → 螢幕從下方升起 →
     指令一個字一個字打出來 → 光繞一圈（約 7 秒；時間軸、計時、點數一起跑，不合格出現時左邊的「項」跟著數）→
     整圈亮起、地面光變亮、「完成」與「報告已產生」出來、右上的「4.5 小時」最後出現。
  9. 換頁是「鏡頭推進螢幕」：整個舞台放大 1.875 倍，螢幕剛好鋪滿畫面；螢幕裡的工作畫面淡出、同時報告淡入
     （報告就放在螢幕裡，跟著鏡頭一起動，不留空拍）；邊緣光變成這一頁的外框。下一頁是那份報告：
     一條光的趨勢線（12V 漣波隨溫度升高），超出規格的那一段補成紅色，直接標三個數字，沒有格線與圖例。
     按到一半再按一次會從當下折回去（用 transition 做）。
 10. 標題寫這一頁是什麼：這一頁「測試 Agent」（產品名）、下一頁「TQ-7 EVT 電源驗證報告」。

自己看三輪改掉的（第一版之後）：
  - 按「播放動態」時，完成畫面的東西會從亮淡出（像殘影）：重來時先關掉補間一格（.ap-snap）再藏。
  - 螢幕升起後空了兩秒多（指令、列都還沒出來），整段往前收：指令 1.85 秒、列 2.8 秒、光 3.3 秒出發。
  - 時間軸的刻度與計時比列早出現，改成跟列一起出來。
  - 跑完那一下的光太白（亮度 1.9 倍），改 1.4 倍。
  - 換頁後，標註的細線與括號留在畫面邊緣：換頁時淡掉。玻璃上的斜反光放大後太搶：換頁時減到四分之一。
  - 下一頁的「68 mV・60°C」壓在紅線上：改放在端點右邊。
  - 每列的點數都寫「點」很囉唆：拿掉，「312 點」的括號已經說了單位。螢幕下方太空：列高 54 → 58。
  - 右上「4.5 小時」的點貼著計時的最後一個字：線收短。

這一頁是最精緻的做法（招牌頁＝最精緻）。簡單版可以省的：光頭照亮舞台、播放頭、打字、點數與計時跟著跑、
三層光暈（改一層）、顆粒、換頁的鏡頭（改成淡入淡出）。
不能省的：一頁一個發光主角、產品名最大、左右兩層字的細線標註、光＝進度、6 列＝6 台、數字加總對得起來。

字型：Noto Sans TC、Geist（都是 SIL Open Font License 1.1），取用到的字做成子集包在頁面裡。
字型檔不放進 repo，執行前先下載：
  mkdir -p /tmp/fonts/ap && cd /tmp/fonts/ap && npm pack @fontsource/geist-sans @fontsource/noto-sans-tc \
    && for f in *.tgz; do d=${f%.tgz}; mkdir -p $d && tar xzf $f -C $d; done
執行：python3 gen_ap.py（需要 fonttools、brotli）。
"""
import base64
import glob
import html
import io
import json
import math
import pathlib
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).parent
FONTS = pathlib.Path("/tmp/fonts/ap")

# ───────── 用色：結構固定，色碼是示範（做簡報時問）─────────
C = dict(
    STAGE="#0A0A0C", INK="#F5F5F7", GRAY="#A1A1A6", DIM="#6E6E73", HAIR="rgba(255,255,255,.22)",
    L0="#FFE6AE", L1="#F7C863", L2="#F3A346", L3="#EC7B57",          # Agent 的光：淡金 → 金 → 琥珀 → 珊瑚
    BAD="#FF4D6A",                                                    # 不合格
)

# ───────── 資料（虛構）─────────
# 儀器、做什麼、開始（小時）、結束（小時）、量測點數、不合格幾項、圖示
ROWS = [
    ("電源供應器", "上電、量啟動電流", 0.00, 0.20, 24, 0, "psu"),
    ("電子負載", "負載 0 → 100% 掃描", 0.20, 1.10, 101, 1, "load"),
    ("示波器", "漣波與暫態", 0.20, 4.40, 64, 1, "scope"),
    ("溫箱", "−10 → 60°C 循環", 1.10, 4.40, 48, 0, "temp"),
    ("數位電錶", "7 個電壓軌", 1.10, 4.40, 60, 0, "dmm"),
    ("頻譜分析儀", "傳導雜訊預掃", 4.40, 4 + 32 / 60 + 10 / 3600, 15, 0, "spec"),
]
TOTAL = ROWS[-1][3]
assert sum(r[4] for r in ROWS) == 312
assert sum(r[5] for r in ROWS) == 2
assert 4.5 <= TOTAL < 4.6                        # 標註寫「4.5 小時」，計時寫 4:32:10


def ripple(t):
    """下一頁：12V 漣波（mV）隨溫度（°C）。"""
    return 28 + 0.00816 * (t + 10) ** 2


T_CROSS = -10 + (22 / 0.00816) ** 0.5
assert 41 < T_CROSS < 43 and round(ripple(60)) == 68 and round(ripple(-10)) == 28

# ───────── 版面（1920×1080）─────────
DX, DY, DW, DH, BZ = 440, 360, 1040, 592, 8       # 螢幕（含 8px 邊框）
GX, GY, GW, GH = DX + BZ, DY + BZ, DW - 2 * BZ, DH - 2 * BZ   # 玻璃：1024×576，剛好 16:9
S2 = 1920 / GW                                     # 換頁時鏡頭放大的倍率（玻璃鋪滿畫面）
assert abs(GH * S2 - 1080) < 0.01
PAD = 40
ROW0, RH = 116, 58                                 # 玻璃裡第一列的上緣、列高
TRK0, TRK1 = 452, 852                              # 時間軌的左右（玻璃座標）
PXH = (TRK1 - TRK0) / TOTAL                        # 一小時幾像素
PTS_R = GW - PAD                                   # 點數那一欄的右緣
row_cy = lambda i: GY + ROW0 + RH * i + RH / 2     # 第 i 列的中心（畫面座標）


class Reg:
    def __init__(self):
        self.used = {}

    def __call__(self, fam, w, s):
        self.used.setdefault((fam, w), set()).update(s)
        return html.escape(s)


reg = Reg()
LAT = re.compile(r"[A-Za-z0-9:.%+\-]")


def mx(s, w):
    """中英混排：英數字給 Geist，其餘給思源黑體。"""
    for ch in s:
        reg("num" if LAT.match(ch) else "sans", w if LAT.match(ch) else {600: 700, 700: 700}.get(w, w), ch)
    return html.escape(s)


t4 = lambda s: reg("sans", 400, s)
t5 = lambda s: reg("sans", 500, s)
t7 = lambda s: reg("sans", 700, s)
n6 = lambda s: reg("num", 600, s)
n7 = lambda s: reg("num", 700, s)

ICON = {
    "psu": '<rect x="2.5" y="5" width="19" height="14" rx="2.5"/><rect x="5.5" y="8" width="7" height="4" rx="1"/><circle cx="16.5" cy="15" r="1.4"/><circle cx="16.5" cy="9.5" r="1.4"/><path d="M6 15.5h6"/>',
    "load": '<rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="M5.5 12h2.5l1.5-3.2 3 6.4 1.5-3.2h4.5"/>',
    "scope": '<rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="M5.5 12c1.4-4.2 2.8-4.2 4.2 0s2.8 4.2 4.2 0 2.8-4.2 4.2 0"/>',
    "temp": '<path d="M12 2.8a2.3 2.3 0 0 1 2.3 2.3v9.1a4.3 4.3 0 1 1-4.6 0V5.1A2.3 2.3 0 0 1 12 2.8z"/><path d="M12 9v8"/>',
    "dmm": '<rect x="5" y="2.5" width="14" height="19" rx="3"/><rect x="8" y="5.5" width="8" height="4.5" rx="1"/><circle cx="12" cy="15.5" r="2.6"/>',
    "spec": '<rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="M6.5 16v-2.5M9.5 16v-5M12 16V9M14.5 16v-4M17.5 16v-2"/>',
}
SPARK = '<path d="M12 1.5c.7 5.6 3.9 8.8 9.5 9.5-5.6.7-8.8 3.9-9.5 9.5-.7-5.6-3.9-8.8-9.5-9.5 5.6-.7 8.8-3.9 9.5-9.5z" fill="url(#ap-warm)"/>'


def build():
    B, Dv, F = [], [], []   # 舞台後面的光、螢幕、舞台前面的字與標註（換頁時三層一起推，但分開合成）
    # ── 舞台的光 ──
    F.append('<i class="ap-hd"></i>')
    B.append('<i class="ap-amb"></i><i class="ap-floor"></i><i class="ap-spill"></i>'
             f'<i class="ap-refl" style="left:{DX + 60}px;top:{DY + DH + 22}px;width:{DW - 120}px"></i>')
    # ── 眉標、主標題、結論 ──
    F.append(f'<div class="ap-kick ap-tl" data-at="0.15">{t5("山雀科技 驗證實驗室・2026 年 12 月上線")}</div>')
    F.append(f'<h3 class="ap-ttl ap-tl" data-at="0.3"><span>{t7("測試 ")}<b>{n7("Agent")}</b></span></h3>')
    F.append(f'<p class="ap-sub ap-tl" data-at="0.85">{mx("一句話交代，6 台儀器", 500)}<em>{t7("自己跑完整套驗證")}</em></p>')

    # ── 螢幕 ──
    rows = []
    for i, (name, what, s, e, pts, bad, ic) in enumerate(ROWS):
        y = ROW0 + RH * i
        rows.append(
            f'<div class="ap-row" data-i="{i}" style="top:{y}px;--at:{2.8 + 0.07 * i:.2f}s">'
            f'<span class="ap-st"><svg viewBox="0 0 24 24" class="s-pend"><circle cx="12" cy="12" r="8"/></svg>'
            f'<svg viewBox="0 0 24 24" class="s-run"><circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 8 8"/></svg>'
            f'<svg viewBox="0 0 24 24" class="s-ok"><path d="M6.5 12.5l3.6 3.6 7.4-8"/></svg>'
            f'<svg viewBox="0 0 24 24" class="s-bad"><circle cx="12" cy="12" r="10"/><path d="M12 6.8v6.4M12 16.6v.4"/></svg></span>'
            f'<svg class="ap-ic" viewBox="0 0 24 24">{ICON[ic]}</svg>'
            f'<span class="ap-nm">{t7(name)}<small>{mx(what, 400)}</small></span>'
            f'<span class="ap-trk"><i class="ap-seg" style="left:{s * PXH:.1f}px;width:{(e - s) * PXH:.1f}px"><i class="ap-sf"></i></i></span>'
            f'<span class="ap-pts"><b>{n6(str(pts))}</b></span></div>')
    n6("0123456789")
    axis = "".join(f'<span style="left:{TRK0 + h * PXH:.1f}px">{n6(str(h))}{t4(" 小時") if h == 4 else ""}</span>' for h in range(5))
    glass = (
        f'<div class="ap-glass"><i class="ap-gg"></i><div class="ap-scr">'
        f'<div class="ap-in"><svg viewBox="0 0 24 24" class="ap-spark">{SPARK}</svg>'
        f'<span class="ap-typed">{mx("跑 TQ-7 主機板的 EVT 電源驗證，跑完出報告", 500)}</span><i class="ap-caret"></i></div>'
        f'<div class="ap-clock"><span class="ap-chip">{t7("完成")}</span><b class="ap-time">{n6("4:32:10")}</b></div>'
        + "".join(rows) +
        f'<i class="ap-cur" style="top:{ROW0 - 6}px;height:{RH * len(ROWS) + 12}px"></i>'
        f'<div class="ap-axis" style="top:{ROW0 + RH * len(ROWS) + 10}px">{axis}</div>'
        f'<div class="ap-rpt">{t7("報告已產生")}<svg viewBox="0 0 24 24"><path d="M9 5.5l6.5 6.5L9 18.5"/></svg></div>'
        f'</div></div>')
    Dv.append(f'<div class="ap-dev" style="left:{DX}px;top:{DY}px;width:{DW}px;height:{DH}px">{glass}{ring()}</div>')

    # ── 左右的細線標註 ──
    ly1, ly2 = GY + 59, (row_cy(1) + row_cy(2)) / 2
    co = [
        ("l1", "l", ly1, "1", "句話", "交代整套驗證"),
        ("l2", "l", ly2, "2", "項", "超出規格，附波形"),
        ("r1", "r", ly1, "4.5", "小時", "原本要 3 個工作天"),
        ("r2", "r", ly2, "312", "點", "自動量測、對照規格"),
    ]
    for key, side, y, num, unit, lab in co:
        pos = f"right:{1920 - 356}px" if side == "l" else "left:1564px"
        F.append(f'<div class="ap-co ap-co-{side}" id="ap-{key}" style="{pos};top:{y - 52:.0f}px">'
                 f'<div class="ap-cn"><b data-final="{num}">{n6(num)}</b><span>{t7(unit)}</span></div><div class="ap-cl">{t5(lab)}</div></div>')
    x_in = GX + PAD - 6
    x_bad = GX + PAD - 10
    x_pts = GX + PTS_R + 18
    y0b, y1b = row_cy(0) - 18, row_cy(len(ROWS) - 1) + 18
    ticks = "".join(f'<path class="ap-ln" pathLength="1" d="M{x_pts} {row_cy(i):.1f}h-7"/>' for i in range(len(ROWS)))
    F.append(
        '<svg class="ap-lines" viewBox="0 0 1920 1080">'
        f'<g data-for="l1"><path class="ap-ln" pathLength="1" d="M372 {ly1:.1f}H{x_in}"/><circle cx="{x_in}" cy="{ly1:.1f}" r="3.5"/></g>'
        f'<g data-for="l2"><path class="ap-ln" pathLength="1" d="M372 {ly2:.1f}H{x_bad}"/>'
        f'<path class="ap-ln ap-lb" pathLength="1" d="M{x_bad + 7} {row_cy(1) - 14:.1f}h-7V{row_cy(2) + 14:.1f}h7"/></g>'
        f'<g data-for="r1"><path class="ap-ln" pathLength="1" d="M1548 {ly1:.1f}H{GX + PTS_R + 22}"/><circle cx="{GX + PTS_R + 22}" cy="{ly1:.1f}" r="3.5"/></g>'
        f'<g data-for="r2"><path class="ap-ln" pathLength="1" d="M1548 {ly2:.1f}H{x_pts}"/>'
        f'<path class="ap-ln" pathLength="1" d="M{x_pts} {y0b:.1f}V{y1b:.1f}"/>{ticks}</g>'
        '</svg>')
    F.append(f'<div class="ap-src ap-tl" data-at="0.6">{t4("內容為虛構示範")}</div>')
    return B, Dv, F


def glow_img(sw, sd, alpha=1.0):
    """把光圈的光暈先算成一張圖（WebP，含透明）：瀏覽器只要貼圖，不用每次放大或重畫時再算高斯模糊。
    跟 SVG 的做法一樣：圓角矩形描邊（寬 sw，以路徑為中心）→ 高斯模糊（標準差 sd）→ 乘上沿對角線的暖色漸層。"""
    m, r = 90, 30
    W, H = DW + 2 * m, DH + 2 * m
    ss = 2
    mask = Image.new("L", (W * ss, H * ss), 0)
    h = sw / 2
    ImageDraw.Draw(mask).rounded_rectangle([(m - h) * ss, (m - h) * ss, (m + DW + h) * ss, (m + DH + h) * ss],
                                           radius=(r + h) * ss, outline=255, width=round(sw * ss))
    mask = mask.resize((W, H), Image.LANCZOS)
    if sd:
        mask = mask.filter(ImageFilter.GaussianBlur(sd))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip(((xx - m) * DW + (yy - m) * DH) / (DW ** 2 + DH ** 2), 0, 1)
    stops = [(0, C["L0"]), (.35, C["L1"]), (.7, C["L2"]), (1, C["L3"])]
    rgb = np.zeros((H, W, 3), np.float32)
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        a = np.array([int(c0[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
        b = np.array([int(c1[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
        k = ((t - t0) / (t1 - t0))[..., None]
        sel = ((t >= t0) & (t <= t1))[..., None]
        rgb = np.where(sel, a + (b - a) * np.clip(k, 0, 1), rgb)
    al = np.asarray(mask, np.float32)[..., None] * alpha
    img = Image.fromarray(np.concatenate([rgb, al], 2).clip(0, 255).astype(np.uint8), "RGBA")
    buf = io.BytesIO()
    img.save(buf, "WEBP", quality=82, alpha_quality=70, method=6)
    return "url(data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode() + ")", len(buf.getvalue())


def ring():
    """螢幕邊緣的光：從正上方出發、順時針繞一圈。三層：遠的光暈、近的光暈、實線；光頭另外畫。"""
    m, r = 90, 30
    x0, y0, x1, y1 = m, m, m + DW, m + DH
    cx = m + DW / 2
    d = (f"M{cx} {y0}H{x1 - r}A{r} {r} 0 0 1 {x1} {y0 + r}V{y1 - r}A{r} {r} 0 0 1 {x1 - r} {y1}"
         f"H{x0 + r}A{r} {r} 0 0 1 {x0} {y1 - r}V{y0 + r}A{r} {r} 0 0 1 {x0 + r} {y0}H{cx}")
    W, H = DW + 2 * m, DH + 2 * m
    grad = (f'<linearGradient id="ap-rg" gradientUnits="userSpaceOnUse" x1="{m}" y1="{m}" x2="{m + DW}" y2="{m + DH}">'
            f'<stop offset="0" stop-color="{C["L0"]}"/><stop offset=".35" stop-color="{C["L1"]}"/>'
            f'<stop offset=".7" stop-color="{C["L2"]}"/><stop offset="1" stop-color="{C["L3"]}"/></linearGradient>')
    blur = lambda i, s: (f'<filter id="ap-b{i}" filterUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
                         f'<feGaussianBlur stdDeviation="{s}"/></filter>')
    halo = lambda cls: f'<i class="ap-halo {cls}" style="left:{-m}px;top:{-m}px;width:{W}px;height:{H}px"></i>'
    # 繞圈的光：完整的一圈只畫一次（近的光暈＋實線），切成五塊，光走到哪一塊就把那一塊揭開到光頭的位置。
    # 揭開用「外框縮放、裡面反向縮放」：兩層都是合成層，每格只改 transform，不重畫像素。
    # 五塊剛好鋪滿整張光圈圖、互不重疊：上右、右、下、左、上左（跟光走的順序一樣）。
    a, arc, sv, sh = DW / 2 - r, math.pi * r / 2, DH - 2 * r, DW - 2 * r
    cum = [0, a + arc, a + arc + sv, a + arc + sv + arc + sh + arc, a + arc + sv + arc + sh + arc + sv]
    tot = cum[-1] + arc + a
    regs = [  # 範圍（光圈圖座標）、沿哪個軸揭開、方向、這一塊在路徑上的起訖
        ((cx, 0, W - cx, y0 + r), "x", 1, cum[0], cum[1]),
        ((cx, y0 + r, W - cx, sv), "y", 1, cum[1], cum[2]),
        ((0, y1 - r, W, H - (y1 - r)), "x", -1, cum[2], cum[3]),
        ((0, y0 + r, cx, sv), "y", -1, cum[3], cum[4]),
        ((0, 0, cx, y0 + r), "x", 1, cum[4], tot),
    ]
    segs = []
    for i, ((rx, ry, rw, rh), ax, dr, l0, l1) in enumerate(regs):
        g = grad.replace('id="ap-rg"', f'id="ap-rg-s{i}"')
        org = ("0 0" if dr > 0 else ("100% 0" if ax == "x" else "0 100%"))
        segs.append(
            f'<div class="ap-sg" data-ax="{ax}" data-dr="{dr}" data-l0="{l0 / tot:.5f}" data-l1="{l1 / tot:.5f}" data-o="{(rx if ax == "x" else ry):.1f}" data-n="{(rw if ax == "x" else rh):.1f}"'
            f' style="left:{rx - m:.1f}px;top:{ry - m:.1f}px;width:{rw:.1f}px;height:{rh:.1f}px;transform-origin:{org}">'
            f'<div class="ap-sgi" style="transform-origin:{org}"><i style="left:{-rx:.1f}px;top:{-ry:.1f}px;width:{W}px;height:{H}px"></i>'
            f'<svg viewBox="{rx:.1f} {ry:.1f} {rw:.1f} {rh:.1f}"><defs>{g}</defs>'
            f'<path d="{d}" fill="none" stroke="url(#ap-rg-s{i})" stroke-width="2.6"/></svg></div></div>')
    assert abs(tot - (2 * (DW + DH) - 8 * r + 2 * math.pi * r)) < 0.01
    return (halo("h1") + halo("h2") + "".join(segs) +
            f'<svg class="ap-ring" viewBox="0 0 {W} {H}" style="left:{-m}px;top:{-m}px;width:{W}px;height:{H}px" data-m="{m}">'
            f'<defs><linearGradient id="ap-warm" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{C["L0"]}"/><stop offset=".5" stop-color="{C["L2"]}"/><stop offset="1" stop-color="{C["L3"]}"/></linearGradient></defs>'
            f'<path class="r-line" d="{d}"/></svg>')


def report():
    """下一頁：TQ-7 EVT 電源驗證報告。畫在 1920×1080 的座標裡，縮小放進玻璃，鏡頭推進後剛好原尺寸。"""
    cx0, cx1, cy0, cy1 = 300, 1620, 360, 880       # 圖的範圍：橫軸 −10 → 60°C，縱軸 0 → 80 mV
    X = lambda t: cx0 + (t + 10) / 70 * (cx1 - cx0)
    Y = lambda v: cy1 - v / 80 * (cy1 - cy0)
    pts = [(t / 2, ripple(t / 2)) for t in range(-20, 121)]
    line = "M" + " L".join(f"{X(t):.1f} {Y(v):.1f}" for t, v in pts)
    over = [(t, v) for t, v in pts if t >= T_CROSS] + [(60, ripple(60))]
    over_d = (f"M{X(T_CROSS):.1f} {Y(50):.1f} " + " ".join(f"L{X(t):.1f} {Y(v):.1f}" for t, v in over)
              + f" L{X(60):.1f} {Y(50):.1f}Z")
    over_line = f"M{X(T_CROSS):.1f} {Y(50):.1f} " + " ".join(f"L{X(t):.1f} {Y(v):.1f}" for t, v in over)
    ys, ye = Y(50), Y(ripple(60))
    defs = (f'<defs><linearGradient id="ap-tg" gradientUnits="userSpaceOnUse" x1="{cx0}" y1="0" x2="{cx1}" y2="0">'
            f'<stop offset="0" stop-color="{C["L0"]}"/><stop offset=".55" stop-color="{C["L1"]}"/><stop offset="1" stop-color="{C["L2"]}"/></linearGradient>'
            f'<linearGradient id="ap-og" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["BAD"]}" stop-opacity=".55"/><stop offset="1" stop-color="{C["BAD"]}" stop-opacity=".06"/></linearGradient></defs>')

    defs2 = (f'<defs><linearGradient id="ap-og" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["BAD"]}" stop-opacity=".55"/>'
             f'<stop offset="1" stop-color="{C["BAD"]}" stop-opacity=".06"/></linearGradient></defs>')
    defs = defs.replace(defs[defs.index('<linearGradient id="ap-og"'):defs.index('</defs>')], '')

    def reveal(cls, x, y, w, h, paths):
        """由左往右揭開（外框縮放、裡面反向縮放，每格只改 transform，不重畫整張圖）。趨勢線往右只會往前走，揭開就等於畫線。"""
        return (f'<div class="ap-rv {cls}" style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px">'
                f'<svg class="ap-rvi" viewBox="{x:.1f} {y:.1f} {w:.1f} {h:.1f}">{paths}</svg></div>')
    svg = (f'<svg class="ap-ch" viewBox="0 0 1920 1080">{defs}'
           f'<path class="ap-base" d="M{cx0} {cy1}H{cx1}"/>'
           f'<path class="ap-spec" d="M{cx0} {ys:.1f}H{cx1}"/></svg>'
           f'<svg class="ap-ovs" viewBox="{X(T_CROSS):.1f} {ye:.1f} {X(60) - X(T_CROSS):.1f} {ys - ye:.1f}" style="left:{X(T_CROSS):.1f}px;top:{ye:.1f}px;width:{X(60) - X(T_CROSS):.1f}px;height:{ys - ye:.1f}px">{defs2}<path class="ap-over" d="{over_d}"/></svg>'
           + reveal("rv1", cx0 - 14, ye - 24, cx1 - cx0 + 28, Y(ripple(-10)) - ye + 48,
                    f'<path class="ap-tr ap-trg2" d="{line}"/><path class="ap-tr ap-trg" d="{line}"/><path class="ap-tr" d="{line}"/>')
           + reveal("rv2", X(T_CROSS) - 4, ye - 12, X(60) - X(T_CROSS) + 16, ys - ye + 24, f'<path class="ap-trb" d="{over_line}"/>')
           + f'<i class="ap-dt" style="left:{X(T_CROSS):.1f}px;top:{ys:.1f}px"></i><i class="ap-dt ap-dtb" style="left:{X(60):.1f}px;top:{ye:.1f}px"></i>')
    lab = []
    lab.append(f'<div class="ap-r-ttl">{mx("TQ-7 EVT 電源驗證報告", 700)}</div>')
    lab.append(f'<div class="ap-r-sub">{mx("312 個量測點，", 500)}<em>{mx("2 項超出規格", 700)}</em></div>')
    lab.append(f'<div class="ap-r-k" style="left:{cx0}px;top:{cy0 - 18}px">{mx("12V 漣波（mV），溫度循環 −10 → 60°C", 500)}</div>')
    lab.append(f'<div class="ap-r-spec" style="left:{cx0}px;top:{ys - 40:.0f}px">{t5("規格 ")}<b>{n6("50")}</b></div>')
    lab.append(f'<div class="ap-r-x" style="left:{X(T_CROSS):.0f}px;top:{ys + 18:.0f}px">{mx("42°C 起超出", 500)}</div>')
    lab.append(f'<div class="ap-r-end" style="left:{X(60) + 30:.0f}px;top:{ye - 50:.0f}px"><b>{n6("68")}</b><span>{mx("mV・60°C", 500)}</span></div>')
    lab.append(f'<div class="ap-r-v" style="left:{X(-10) + 4:.0f}px;top:{Y(ripple(-10)) - 52:.0f}px">{mx("28 mV・−10°C", 500)}</div>')
    for t, a in ((-10, "left"), (25, "center"), (60, "right")):
        tr = {"left": "0", "center": "-50%", "right": "-100%"}[a]
        lab.append(f'<div class="ap-r-t" style="left:{X(t):.0f}px;top:{cy1 + 16}px;transform:translateX({tr})">{mx(f"{t}°C".replace("-", "−"), 500)}</div>')
    lab.append(f'<div class="ap-r-b">{t5("另一項：5V 負載暫態 ")}<b>{mx("−6.2%", 600)}</b>{mx("（規格 −5%）", 500)}</div>')
    return f'<div class="ap-rep"><div class="ap-rep-in">{svg}{"".join(lab)}</div></div>'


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
        opt.layout_features = ["kern", "tnum", "palt", "ss01"]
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
        "sans": ("ApSans", lambda w: sorted(glob.glob(str(FONTS / f"fontsource-noto-sans-tc-*/package/files/noto-sans-tc-*-{w}-normal.woff2")))),
        "num": ("ApNum", lambda w: sorted(glob.glob(str(FONTS / f"fontsource-geist-sans-*/package/files/geist-sans-latin-{w}-normal.woff2")))),
    }
    for (fam, w), chars in sorted(reg.used.items()):
        name, files = src[fam]
        fs = files(w)
        assert fs, f"沒有字型檔：{fam} {w}（下載方式見檔頭）"
        out, n = face(name, w, fs, chars)
        faces += out
        total += n
    return "\n".join(faces), total


CSS = """
/* Apple 發表款：深色舞台、一片玻璃螢幕，邊緣的光繞一圈＝測試 Agent 跑完一次驗證。內容為虛構。由 gen_ap.py 產生。 */
@FACES
.ap{position:absolute;inset:0;overflow:hidden;background:@STAGE;color:@INK;font-family:"ApNum","ApSans","Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;line-height:1.3;
  --spring:cubic-bezier(.22,1,.36,1)}
.ap *{box-sizing:border-box}
.ap b,.ap em,.ap i,.ap small{font-style:normal}
.ap i{display:block}
.ap-grain{position:absolute;inset:0;z-index:5;pointer-events:none;opacity:.035;background-image:@NOISE}
.ap-cam{position:absolute;inset:0;transform-origin:0 0;transition:transform 1.4s cubic-bezier(.5,0,.15,1)}
.ap-cam>*{position:absolute;margin:0}
/* 順：會動的東西各自一層，變動時只重畫自己（不連帶重畫底下的漸層）；換頁時前後兩層暫時升成獨立圖層，只有螢幕那一層照放大後的解析度重畫 */
.ap-cam{pointer-events:none}.ap-cam *{pointer-events:auto}
/* 舞台三層一載入就各自成層（先畫好），換頁時不用臨時建層重畫；視窗大小改了就拆掉重建一次，免得字糊 */
.ap-layered .ap-cam{will-change:transform}
.ap-turning .ap-scr{will-change:transform,opacity}
.ap-scr{will-change:opacity}
.ap-sf{will-change:transform}
.ap-amb,.ap-floor,.ap-refl,.ap-gg{will-change:opacity}
.ap-pts b{display:inline-block}
.ap-running .ap-time,.ap-running .ap-pts b,.ap-running .ap-cn b{will-change:transform}
/* 舞台的光：只有螢幕這一個光源 */
.ap-amb{left:160px;top:180px;width:1600px;height:980px;border-radius:50%;
  background:radial-gradient(closest-side,rgba(243,163,70,.20),rgba(236,123,87,.07) 55%,transparent)}
.ap-floor{left:260px;top:930px;width:1400px;height:300px;border-radius:50%;
  background:radial-gradient(closest-side,rgba(243,163,70,.30),rgba(236,123,87,.10) 50%,transparent)}
.ap-refl{height:4px;border-radius:2px;background:linear-gradient(90deg,transparent,@L2 25%,@L3 75%,transparent);filter:blur(5px);opacity:.35}
.ap-spill{left:-450px;top:-450px;width:900px;height:900px;border-radius:50%;
  background:radial-gradient(closest-side,rgba(255,214,140,.24),transparent);opacity:0;will-change:transform,opacity}
.ap-hd{left:-22px;top:-22px;width:44px;height:44px;border-radius:50%;opacity:0;will-change:transform,opacity;
  background:radial-gradient(closest-side,#FFF8E8 0 18%,rgba(255,230,174,.85) 26%,rgba(247,200,99,.35) 55%,transparent);transition:opacity .4s}
.ap-running .ap-hd{opacity:1}
/* 眉標、主標題、結論：置中 */
.ap-kick,.ap-ttl,.ap-sub{left:0;right:0;text-align:center;white-space:nowrap}
.ap-kick{top:62px;font-size:22px;line-height:30px;font-weight:500;color:@GRAY;letter-spacing:.04em}
.ap-ttl{top:104px;font-size:132px;line-height:146px;font-weight:700;letter-spacing:0;overflow:hidden;padding-bottom:4px}
.ap-ttl span{display:inline-block}
.ap-ttl b{font-family:"ApNum";font-weight:700;letter-spacing:-.03em}
.ap-sub{top:266px;font-size:40px;line-height:54px;font-weight:500;color:@INK}
.ap-sub span{font-family:"ApNum";font-weight:600}
.ap-sub em{font-weight:700;margin-left:.3em;background:linear-gradient(90deg,@L1,@L2 55%,@L3);-webkit-background-clip:text;background-clip:text;color:transparent}
.ap-src{right:96px;bottom:34px;font-size:19px;line-height:26px;color:@DIM}
/* 螢幕：深色玻璃 */
.ap-dev{border-radius:30px;background:linear-gradient(180deg,#0E0D0F,#050506);
  box-shadow:0 0 0 1px rgba(255,255,255,.07),0 60px 120px -40px rgba(0,0,0,.95)}
.ap-glass{position:absolute;left:8px;top:8px;width:1024px;height:576px;border-radius:23px;overflow:hidden;
  background:radial-gradient(1200px 420px at 50% -10%,rgba(255,255,255,.055),transparent 60%),linear-gradient(180deg,#141316,#0C0B0D 70%,#0A090B);
  box-shadow:inset 0 0 0 1px rgba(255,255,255,.06),inset 0 1px 0 rgba(255,255,255,.12)}
.ap-glass::after{content:"";position:absolute;inset:0;pointer-events:none;border-radius:inherit;
  background:linear-gradient(112deg,transparent 52%,rgba(255,255,255,.03) 60%,rgba(255,255,255,.022) 70%,transparent 78%)}
.ap-gg{position:absolute;inset:0;pointer-events:none;background:radial-gradient(900px 260px at 50% 108%,rgba(243,163,70,.10),transparent 70%)}
.ap-glass::after{transition:opacity .8s}
.ap.ap-p2 .ap-glass::after{opacity:.25}
.ap-scr{position:absolute;inset:0;transition:opacity .5s ease .25s,transform 1.4s cubic-bezier(.5,0,.15,1)}
.ap-scr>*{position:absolute}
/* 輸入列與計時 */
.ap-in{left:40px;top:30px;width:700px;height:58px;border-radius:16px;display:flex;align-items:center;gap:14px;padding:0 20px;
  background:rgba(255,255,255,.045);box-shadow:inset 0 0 0 1px rgba(255,255,255,.08)}
.ap-spark{width:24px;height:24px;flex:none}
.ap-typed{font-size:22px;line-height:30px;font-weight:500;white-space:nowrap}
.ap-typed span{font-family:"ApNum";font-weight:600}
.ap-caret{width:2px;height:26px;background:@L1;margin-left:-10px;opacity:0}
.ap-typing .ap-caret{opacity:1;animation:ap-blink 1s steps(1) infinite}
@keyframes ap-blink{50%{opacity:0}}
.ap-clock{right:40px;top:30px;height:58px;display:flex;align-items:center;gap:16px}
.ap-chip{font-size:20px;line-height:28px;font-weight:700;padding:2px 14px;border-radius:999px;color:#1A1205;background:linear-gradient(90deg,@L1,@L2);transition:opacity .5s,transform .6s var(--spring)}
.ap-time{font:600 36px/1 "ApNum";letter-spacing:-.02em;font-variant-numeric:tabular-nums}
/* 每一列：狀態、儀器、名稱、時間軌、點數 */
.ap-row{left:0;width:1024px;height:58px;transition:opacity .6s ease}
.ap-row>*{position:absolute;top:50%;transform:translateY(-50%)}
.ap-st{left:40px;width:24px;height:24px}
.ap-st svg{position:absolute;inset:0;width:24px;height:24px;fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;opacity:0;transition:opacity .25s}
.s-pend{stroke:rgba(255,255,255,.22)}
.s-run{stroke:rgba(255,255,255,.14)}
.s-run path{stroke:@L1}
.s-ok{stroke:@INK;stroke-width:2!important}
.s-bad circle{fill:@BAD;stroke:none}
.s-bad path{stroke:#fff;stroke-width:2.4}
.ap-row.pend .s-pend,.ap-row.run .s-run,.ap-row.ok .s-ok,.ap-row.bad .s-bad{opacity:1}
.ap-row.run .s-run{animation:ap-spin .9s linear infinite}
@keyframes ap-spin{to{transform:rotate(360deg)}}
.ap-ic{left:82px;width:28px;height:28px;fill:none;stroke:@INK;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;opacity:.85}
.ap-nm{left:126px;font-size:22px;line-height:30px;font-weight:700;white-space:nowrap;transition:opacity .3s}
.ap-nm small{font-size:20px;font-weight:400;color:@GRAY;margin-left:12px}
.ap-nm small span{font-family:"ApNum";font-weight:400}
.ap-row.pend .ap-nm,.ap-row.pend .ap-ic{opacity:.45}
.ap-trk{left:452px;width:400px;height:2px;background:rgba(255,255,255,.07);border-radius:1px}
.ap-seg{position:absolute;top:-3px;height:8px;border-radius:4px;background:rgba(255,255,255,.07)}
.ap-sf{position:absolute;left:0;top:0;bottom:0;width:100%;transform-origin:0 50%;border-radius:4px;background:linear-gradient(90deg,@L1,@L2);
  box-shadow:0 0 12px rgba(243,163,70,.45)}
.ap-row.bad .ap-sf::after{content:"";position:absolute;right:-1px;top:-5px;width:3px;height:18px;border-radius:2px;background:@BAD;box-shadow:0 0 10px rgba(255,77,106,.6)}
.ap-pts{right:40px;font-size:20px;line-height:28px;color:@GRAY;white-space:nowrap}
.ap-pts b{font:600 24px/28px "ApNum";color:@INK;font-variant-numeric:tabular-nums;letter-spacing:-.01em}
.ap-cur{left:452px;will-change:transform;width:1.5px;background:linear-gradient(180deg,transparent,rgba(255,230,174,.8) 12%,rgba(255,230,174,.8) 88%,transparent);opacity:0;transition:opacity .4s}
.ap-running .ap-cur{opacity:1}
.ap-axis{left:0;width:1024px;height:28px}
.ap-axis span{position:absolute;top:0;transform:translateX(-50%);font-size:20px;line-height:28px;color:@DIM;white-space:nowrap}
.ap-axis span:last-child{transform:translateX(-14px)}
.ap-axis span>span{position:static;transform:none;font-family:"ApNum";font-weight:600}
.ap-axis span:first-child{transform:none}
.ap-rpt{left:40px;top:512px;height:46px;display:flex;align-items:center;gap:6px;padding:0 14px 0 22px;border-radius:999px;font-size:22px;line-height:30px;font-weight:700;
  color:@L1;background:rgba(247,200,99,.08);box-shadow:inset 0 0 0 1px rgba(247,200,99,.28);transition:opacity .6s,transform .8s var(--spring)}
.ap-rpt svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
/* 邊緣的光 */
.ap-ring{position:absolute;overflow:visible;pointer-events:none;transition:opacity 1.2s}
/* 光暈是一整圈、模糊只算一次（之後只改透明度）；繞圈的是沒有濾鏡的描邊，每格只改 dasharray */
.ap-halo{position:absolute;pointer-events:none;will-change:opacity}
.h1{opacity:.32}
.h2{opacity:.55}
.ap-sg{position:absolute;overflow:hidden;will-change:transform}
.ap-sgi{position:absolute;left:0;top:0;width:100%;height:100%;overflow:hidden;will-change:transform}
.ap-sgi>i{position:absolute;background:@GNEAR center/100% 100% no-repeat}
.ap-sgi>svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.h1{background:@GFAR center/100% 100% no-repeat}
.h2{background:@GMID center/100% 100% no-repeat}
.ap-ring path{fill:none;stroke:none}
.ap-bloom .h2{animation:ap-bloom 1.6s ease-out}
@keyframes ap-bloom{25%{opacity:1}}
/* 細線標註 */
.ap-co{display:flex;flex-direction:column;white-space:nowrap;transition:opacity .7s ease,transform .9s var(--spring)}
.ap-co-l{align-items:flex-end;text-align:right}
.ap-cn{display:flex;align-items:baseline;gap:8px}
.ap-cn b{font:600 76px/1 "ApNum";letter-spacing:-.035em;font-variant-numeric:tabular-nums}
.ap-cn span{font-size:28px;line-height:1;font-weight:700}
.ap-cl{margin-top:14px;font-size:22px;line-height:30px;font-weight:500;color:@GRAY}
.ap-lines{left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none}
.ap-lines .ap-ln{fill:none;stroke:@HAIR;stroke-width:1.5;stroke-dasharray:1 1;stroke-dashoffset:0;transition:stroke-dashoffset .8s cubic-bezier(.4,0,.2,1)}
.ap-lines .ap-lb{stroke:@BAD;stroke-width:2;opacity:.85}
.ap-lines circle{fill:@INK;transition:opacity .4s .6s}
/* 播放中：還沒輪到的先藏起來（JS 依時間加上 .on）；重來時先關掉補間，免得從完成畫面淡出 */
.ap-snap,.ap-snap *{transition:none!important}
.ap-run:not(.ap-rows) .ap-axis,.ap-run:not(.ap-rows) .ap-clock{opacity:0}
.ap-axis,.ap-clock{transition:opacity .6s}
.ap-run .ap-tl:not(.on){opacity:0;transform:translateY(14px)}
.ap-tl{transition:opacity .8s ease,transform 1s var(--spring)}
.ap-run .ap-ttl:not(.on){opacity:1;transform:none}
.ap-ttl span{transition:transform 1.2s var(--spring)}
.ap-run .ap-ttl:not(.on) span{transform:translateY(105%)}
.ap-dev{transition:opacity 1.2s ease,transform 1.6s var(--spring)}
.ap-run .ap-dev:not(.on){opacity:0;transform:translateY(110px) scale(.965)}
.ap-run .ap-row:not(.on){opacity:0}
.ap-run .ap-co:not(.on){opacity:0;transform:translateY(12px)}
.ap-run .ap-lines g:not(.on) .ap-ln{stroke-dashoffset:1}
.ap-run .ap-lines g:not(.on) circle{opacity:0;transition:opacity .1s}
.ap-run:not(.ap-fin) .ap-chip,.ap-run:not(.ap-fin) .ap-rpt{opacity:0;transform:translateY(8px)}
.ap-run .ap-in:not(.on){opacity:0}
.ap-in{transition:opacity .6s}
/* 換頁：鏡頭推進螢幕，玻璃鋪滿畫面；螢幕裡的工作畫面淡出、報告淡入（都跟著鏡頭動）*/
.ap.ap-p2 .ap-cam{transform:translate(@CAMX,@CAMY) scale(@S2)}
.ap.ap-p2 .ap-scr{opacity:0;transform:scale(1.04);transition:opacity .45s ease .2s,transform 1.4s cubic-bezier(.5,0,.15,1)}
.ap.ap-p2 .ap-sg{opacity:0;transition:opacity .9s}
.ap-sg{transition:opacity 1.2s}
/* 鏡頭到位後，被螢幕蓋住或推出畫面的舞台前後兩層不再合成；外框改成報告頁自己的一道細金邊 */
.ap-cam{transition:transform 1.4s cubic-bezier(.5,0,.15,1),visibility 0s}
.ap.ap-p2 .ap-cam-b,.ap.ap-p2 .ap-cam-f{visibility:hidden;transition:transform 1.4s cubic-bezier(.5,0,.15,1),visibility 0s 1.4s}
.ap-rep::before{content:"";position:absolute;inset:0;border-radius:43px;pointer-events:none;box-shadow:inset 0 0 0 1px rgba(247,200,99,.32),inset 0 0 30px rgba(243,163,70,.16)}
.ap.ap-p2 .ap-halo,.ap.ap-p2 .ap-spill,.ap.ap-p2 .ap-hd{opacity:0!important;transition:opacity .35s}
.ap-halo{transition:opacity .6s}
.ap.ap-p2 .ap-co,.ap.ap-p2 .ap-lines{opacity:0;transition:opacity .4s}
.ap-lines{transition:opacity .6s .4s}
/* 報告頁：自己一層、用原尺寸畫好；平常縮在螢幕的位置（看不見），換頁時跟鏡頭同一條曲線一起放大到全畫面 */
.ap-rep{position:absolute;left:0;top:0;width:1920px;height:1080px;opacity:0;pointer-events:none;transform-origin:0 0;transform:translate(@GXpx,@GYpx) scale(@IS2);
  transition:opacity .45s ease,transform 1.4s cubic-bezier(.5,0,.15,1)}
.ap.ap-p2 .ap-rep{opacity:1;transform:none;transition:opacity .7s ease .45s,transform 1.4s cubic-bezier(.5,0,.15,1)}
.ap-rep-in{position:absolute;left:0;top:0;width:1920px;height:1080px}

.ap-rep-in>div{position:absolute;white-space:nowrap}
.ap-ch{position:absolute;inset:0;width:1920px;height:1080px;overflow:visible}
.ap-base{stroke:rgba(255,255,255,.14);stroke-width:1.5}
.ap-spec{stroke:rgba(255,255,255,.5);stroke-width:1.5;stroke-dasharray:6 8}
.ap-over{fill:url(#ap-og)}
.ap-ovs{position:absolute;overflow:visible;opacity:0;transition:opacity .4s}
.ap.ap-p2 .ap-ovs{opacity:1;transition:opacity .8s ease 2.65s}
.ap-rv{position:absolute;overflow:hidden;transform-origin:0 0;visibility:hidden}
.ap-rvi{position:absolute;left:0;top:0;width:100%;height:100%;overflow:visible;transform-origin:0 0}
.ap-drawing .ap-rv,.ap-drawing .ap-rvi{will-change:transform}
.ap-tr{fill:none;stroke:url(#ap-tg);stroke-width:4;stroke-linecap:round;stroke-linejoin:round}
.ap-trg{stroke-width:9;opacity:.28}
.ap-trg2{stroke-width:18;opacity:.1}
.ap-trb{fill:none;stroke:@BAD;stroke-width:4.5;stroke-linecap:round;stroke-linejoin:round}
.ap-rep-in>i.ap-dt{position:absolute;width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%;background:#0E0D10;box-shadow:inset 0 0 0 3px @INK;opacity:0;transition:opacity .3s}
.ap-rep-in>i.ap-dtb{width:16px;height:16px;margin:-8px 0 0 -8px;background:@BAD;box-shadow:inset 0 0 0 3px #fff}
.ap.ap-p2 .ap-dt{opacity:1;transition:opacity .4s ease 2.25s}
.ap.ap-p2 .ap-dtb{transition-delay:2.95s}
.ap-r-ttl{left:0;right:0;top:92px;text-align:center;font-size:84px;line-height:100px;font-weight:700}
.ap-r-ttl span{font-family:"ApNum";font-weight:700;letter-spacing:-.02em}
.ap-r-sub{left:0;right:0;top:206px;text-align:center;font-size:40px;line-height:54px;font-weight:500}
.ap-r-sub span{font-family:"ApNum";font-weight:600}
.ap-r-sub em{font-weight:700;background:linear-gradient(90deg,#FF7A8E,@BAD);-webkit-background-clip:text;background-clip:text;color:transparent}
.ap-r-sub em span{font-weight:700}
.ap-r-k,.ap-r-t,.ap-r-v,.ap-r-x{font-size:22px;line-height:30px;color:@GRAY}
.ap-r-spec{font-size:22px;line-height:30px;color:@INK;opacity:.8}
.ap-r-spec b{font:600 24px/30px "ApNum"}
.ap-r-x{transform:translateX(-50%);color:@INK}
.ap-r-end{display:flex;flex-direction:column;align-items:flex-start}
.ap-r-end b{font:600 88px/1 "ApNum";letter-spacing:-.035em;color:@BAD}
.ap-r-end span{font-size:24px;line-height:32px;color:@INK;margin-top:6px}
.ap-r-b{left:0;right:0;top:984px;text-align:center;font-size:26px;line-height:34px;color:@GRAY}
.ap-r-b b{color:#FF7A8E;font-weight:600}
.ap-r-b b span{font-weight:600}
.ap-r-end,.ap-r-x,.ap-r-spec,.ap-r-v{opacity:0;transition:opacity .4s}
.ap.ap-p2 .ap-r-v{opacity:1;transition:opacity .6s ease 1.35s}
.ap.ap-p2 .ap-r-spec{opacity:.8;transition:opacity .6s ease .95s}
.ap.ap-p2 .ap-r-x{opacity:1;transition:opacity .6s ease 2.3s}
.ap.ap-p2 .ap-r-end{opacity:1;transition:opacity .7s ease 3s}
"""

JS = """
<script>
(function(){
  var root = document.getElementById('ap-root'); if (!root) return;
  var D = @DATA;
  var q = function(s){ return root.querySelector(s); }, qa = function(s){ return [].slice.call(root.querySelectorAll(s)); };
  var path = q('.r-line'), L = path.getTotalLength(), M = +q('.ap-ring').dataset.m;
  var sgs = qa('.ap-sg').map(function(e){ var d = e.dataset; return {e:e, i:e.firstChild, ax:d.ax, dr:+d.dr, l0:+d.l0, l1:+d.l1, o:+d.o, n:+d.n}; }), h1 = q('.h1'), h2 = q('.h2'), hd = q('.ap-hd'), spill = q('.ap-spill');
  var amb = q('.ap-amb'), floor = q('.ap-floor'), refl = q('.ap-refl'), gg = q('.ap-gg'), cur = q('.ap-cur');
  var rows = qa('.ap-row'), typed = q('.ap-typed'), full = typed.textContent;
  var sfs = rows.map(function(r){ return r.querySelector('.ap-sf'); }), pts = rows.map(function(r){ return r.querySelector('.ap-pts b'); });
  var timeEl = q('.ap-time'), l2 = q('#ap-l2 b'), r2 = q('#ap-r2 b');
  var memo = {};
  function txt(k, el, v){ if (memo[k] !== v) { memo[k] = v; el.textContent = v; } }
  function hms(h){ var s = Math.round(h * 3600); return Math.floor(s / 3600) + ':' + ('0' + Math.floor(s / 60) % 60).slice(-2) + ':' + ('0' + s % 60).slice(-2); }
  function on(sel){ qa(sel).forEach(function(e){ e.classList.add('on'); }); }
  /* p：這次驗證跑了幾成（0–1）。光、播放頭、每列進度、計時、點數都由它決定。
     每格只改位移、透明度、描邊長度與字（字有變才改）；不改根元素的自訂屬性，免得整頁重算樣式。 */
  function render(p, live){
    var T = p * D.total, sum = 0, bad = 0, end = p >= 1;
    var pt = path.getPointAtLength(p * L);
    sgs.forEach(function(g){
      var k = end || p >= g.l1 ? 1 : (p <= g.l0 ? 0 : Math.max(0, Math.min(1, (g.dr > 0 ? pt[g.ax] + 14 - g.o : g.o + g.n - pt[g.ax] + 14) / g.n)));
      var S = g.ax === 'x' ? 'scaleX(' : 'scaleY(';
      if (k >= 1) { g.e.style.transform = ''; g.i.style.transform = ''; g.e.style.visibility = ''; }
      else if (k <= 0.002) g.e.style.visibility = 'hidden';
      else { g.e.style.visibility = ''; g.e.style.transform = S + k.toFixed(4) + ')'; g.i.style.transform = S + (1 / k).toFixed(4) + ')'; }
    });
    h1.style.opacity = end ? '' : (.32 * Math.pow(p, 1.5)).toFixed(3);
    h2.style.opacity = end ? '' : (.55 * Math.pow(p, 2.5)).toFixed(3);
    amb.style.opacity = end ? '' : (.25 + .75 * p).toFixed(3);
    floor.style.opacity = end ? '' : (.3 + .7 * p).toFixed(3);
    refl.style.opacity = end ? '' : (.35 * p).toFixed(3);
    gg.style.opacity = end ? '' : p.toFixed(3);
    cur.style.transform = 'translateX(' + (T * D.pxh).toFixed(1) + 'px)';
    rows.forEach(function(r, i){
      var g = D.rows[i], f = Math.max(0, Math.min(1, (T - g.s) / (g.e - g.s)));
      sfs[i].style.transform = f >= 1 ? '' : 'scaleX(' + f.toFixed(4) + ')';
      var st = T < g.s ? 'pend' : (f < 1 ? 'run' : (g.bad ? 'bad' : 'ok'));
      if (r.dataset.st !== st) { r.classList.remove('pend', 'run', 'ok', 'bad'); r.classList.add(st); r.dataset.st = st; }
      var n = Math.round(g.pts * f); sum += n; txt('p' + i, pts[i], n);
      if (st === 'bad') bad += g.bad;
    });
    txt('t', timeEl, hms(T));
    txt('r2', r2, sum);
    txt('l2', l2, Math.max(bad, 1));
    if (live && bad) root.querySelector('#ap-l2').classList.add('on'), root.querySelector('[data-for="l2"]').classList.add('on');
    var tr = 'translate3d(' + (D.dx - M + pt.x).toFixed(1) + 'px,' + (D.dy - M + pt.y).toFixed(1) + 'px,0)';
    hd.style.transform = tr; spill.style.transform = tr;
  }
  var cd = q('.ap-cam-d'), tt = 0;
  cd.addEventListener('transitionend', function(e){ if (e.target === cd) root.classList.remove('ap-turning'); });
  var rv = qa('.ap-rv').map(function(e){ return {e:e, i:e.firstChild}; }), draf = 0, dto = [];
  function reveal(g, k){
    if (k <= 0.002) { g.e.style.visibility = ''; g.e.style.transform = ''; g.i.style.transform = ''; return; }
    g.e.style.visibility = 'visible';
    if (k >= 1) { g.e.style.transform = ''; g.i.style.transform = ''; return; }
    g.e.style.transform = 'scaleX(' + k.toFixed(4) + ')'; g.i.style.transform = 'scaleX(' + (1 / k).toFixed(4) + ')';
  }
  function draw(go){
    cancelAnimationFrame(draf); dto.forEach(clearTimeout); dto = [];
    if (!go) { dto.push(setTimeout(function(){ rv.forEach(function(g){ reveal(g, 0); }); root.classList.remove('ap-drawing'); }, 450)); return; }
    rv.forEach(function(g){ reveal(g, 0); });
    if (window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches) { rv.forEach(function(g){ reveal(g, 1); }); return; }
    var io = function(x){ return x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2; };
    dto.push(setTimeout(function(){ root.classList.add('ap-drawing'); }, 1150));   /* 鏡頭快停時才升圖層，點陣照放大後的解析度 */
    var t0 = performance.now();
    (function tick(now){
      var t = (now - t0) / 1000;
      reveal(rv[0], io(Math.max(0, Math.min(1, (t - 1.25) / 1.3))));   /* 先夾在 0–1 再套曲線（負數平方會變正） */
      reveal(rv[1], Math.max(0, Math.min(1, 1 - Math.pow(1 - Math.max(0, (t - 2.55) / .45), 3))));
      if (t < 3.05) draf = requestAnimationFrame(tick); else root.classList.remove('ap-drawing');
    })(t0);
  }
  function page(p2){
    if (root.classList.contains('ap-p2') !== p2) draw(p2);
    if (root.classList.contains('ap-p2') !== p2) { root.classList.add('ap-turning'); clearTimeout(tt); tt = setTimeout(function(){ root.classList.remove('ap-turning'); }, 1800); }
    root.classList.toggle('ap-p2', p2);
    var b = document.getElementById('ap-next'); if (b) b.textContent = p2 ? '回到這一頁' : '換到下一頁';
  }
  document.addEventListener('click', function(e){ if (e.target && e.target.id === 'ap-next') page(!root.classList.contains('ap-p2')); });
  var raf = 0;
  function finish(){
    cancelAnimationFrame(raf);
    root.classList.remove('ap-rows', 'ap-run', 'ap-running', 'ap-typing', 'ap-fin', 'ap-bloom');
    spill.style.opacity = 0;
    typed.textContent = full; render(1, false);
  }
  function play(){
    cancelAnimationFrame(raf);
    if (window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches) { finish(); return; }
    page(false);
    qa('.on').forEach(function(e){ e.classList.remove('on'); });
    root.classList.remove('ap-fin', 'ap-bloom', 'ap-running');
    root.classList.add('ap-snap', 'ap-run');
    root.classList.remove('ap-rows');
    typed.textContent = ''; render(0, true);
    void root.offsetWidth; root.classList.remove('ap-snap');
    var t0 = performance.now(), fired = {};
    var ev = [
      [0.15, function(){ on('.ap-kick'); }], [0.3, function(){ on('.ap-ttl'); }], [0.6, function(){ on('.ap-src'); }],
      [0.85, function(){ on('.ap-sub'); }], [1.0, function(){ on('.ap-dev'); }],
      [1.85, function(){ on('.ap-in'); root.classList.add('ap-typing'); }],
      [2.8, function(){ root.classList.add('ap-rows'); rows.forEach(function(r, i){ setTimeout(function(){ r.classList.add('on'); }, i * 70); }); }],
      [2.9, function(){ root.classList.remove('ap-typing'); on('#ap-l1'); on('[data-for="l1"]'); }],
      [D.run0, function(){ root.classList.add('ap-running'); on('#ap-r2'); on('[data-for="r2"]'); }],
      [D.run1, function(){ root.classList.remove('ap-running'); root.classList.add('ap-fin', 'ap-bloom'); }],
      [D.run1 + 0.9, function(){ on('#ap-r1'); on('[data-for="r1"]'); }],
      [D.run1 + 2.6, function(){ finish(); }]
    ];
    (function tick(now){
      var t = (now - t0) / 1000;
      ev.forEach(function(e, i){ if (t >= e[0] && !fired[i]) { fired[i] = 1; e[1](); } });
      if (fired[ev.length - 1]) return;
      if (t >= 2.0 && t < 2.9) typed.textContent = full.slice(0, Math.ceil((t - 2.0) / 0.8 * full.length));
      if (t >= 2.9 && typed.textContent !== full) typed.textContent = full;
      if (t >= D.run0) {
        var x = Math.min(1, (t - D.run0) / (D.run1 - D.run0));
        var p = x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;      /* 慢進慢出 */
        p = .15 * x + .85 * p;
        render(p, true);
        spill.style.opacity = x < 1 ? Math.min(1, x * 8, (1 - x) * 8).toFixed(3) : 0;
      }
      raf = requestAnimationFrame(tick);
    })(t0);
  }
  render(1, false);
  root.classList.add('ap-layered');
  var rz = 0;
  window.addEventListener('resize', function(){ root.classList.remove('ap-layered'); clearTimeout(rz); rz = setTimeout(function(){ root.classList.add('ap-layered'); }, 300); });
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


def main():
    els = build()
    faces, nbytes = font_faces()
    data = dict(total=TOTAL, run0=3.3, run1=10.4, dx=DX, dy=DY, pxh=PXH,
                rows=[dict(s=s, e=e, pts=pts, bad=bad) for _, _, s, e, pts, bad, _ in ROWS])
    js = JS.replace("@DATA", json.dumps(data))
    css = CSS
    gfar, n1 = glow_img(46, 30)
    gmid, n2 = glow_img(22, 12)
    gnear, n3 = glow_img(9, 7, .85)
    print(f"光暈圖：{(n1 + n2 + n3) // 1024} KB")
    rep = [("@GFAR", gfar), ("@GMID", gmid), ("@GNEAR", gnear), ("@FACES", faces), ("@NOISE", NOISE), ("@PXHpx", f"{PXH:.4f}px"),
           ("@CAMX", f"{-GX * S2:.2f}px"), ("@GXpx", f"{GX}px"), ("@GYpx", f"{GY}px"), ("@IS2", f"{1 / S2:.6f}"), ("@CAMY", f"{-GY * S2:.2f}px"), ("@S2", f"{S2:.6f}")]
    rep += sorted(((f"@{k}", v) for k, v in C.items()), key=lambda kv: -len(kv[0]))
    for k, v in rep:
        css = css.replace(k, v)
    left = [l for l in css.splitlines() if re.search(r"@(?!font-face|keyframes)", l)]
    assert not left, left[:3]
    B, Dv, F = els
    out = ["<style>" + css + "</style>", '<div class="ap" id="ap-root">',
           '<div class="ap-cam ap-cam-b">', *B, '</div><div class="ap-cam ap-cam-d">', *Dv, '</div>', report(), '<div class="ap-cam ap-cam-f">', *F, '</div>',
           '<i class="ap-grain"></i></div>', js]
    (HERE / "ap.html").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"ap.html：字型 {nbytes} bytes，檔案 {len(chr(10).join(out).encode()) // 1024} KB；一小時 {PXH:.1f}px；鏡頭 {S2:.3f} 倍；超出規格從 {T_CROSS:.1f}°C")


if __name__ == "__main__":
    main()
