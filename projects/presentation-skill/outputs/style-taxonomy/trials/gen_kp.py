#!/usr/bin/env python3
"""產生 kp.html：日常工作款的驗證頁（2026-12-21，第六張驗證頁；不派獨立審查，使用者自己看）。

題目：資訊部 11 月 KPI 月報（虛構的「山雀科技」）。她的開工回答：部門 KPI、兩半都驗、深色底、鈷藍＋琥珀橘。
要驗的共用規則（CANDIDATES F5）：「格子的寬度、面積有意思時，單位要畫得出來；沒有意思就做成等寬。」

  第一頁（沒有意思 → 等寬）：六個指標的單位都不同（小時、天、分、%、次、人），大小不能互相比，
    所以六格一樣大；輕重靠「有沒有達標」分，不靠格子大小。每一格用自己的單位畫滿：
    8 小時是八欄、30 天是三十欄、5 分是五欄、100 件是一百點、18 次是十八塊、52 人是五十二個人。數得出來。
  第二頁（有意思 → 單位畫得出來）：點進沒達標的那一格，看時間花在哪幾類。
    寬＝每件幾小時（一小時一條直線）、高＝件數（一件一條細線），面積就是花掉的工時；七類剛好鋪滿整張方格。

照 CANDIDATES F1 逐條：
  1. 便當格就是圖：格子裡沒有另外放圓環或小圖，圖貼著格子的邊長出來。
  2. 顏色只有結構：主色＝做到的量；警示色只代表一個意思＝超過目標的那一段（兩頁同一個意思）。
  3. 深色版照顧問報告 N22：圖要比背景亮；字的層級跟淺色版一樣，不因為換底色就放大或變粗。
  4. 字跟圖同一個量級：每格只有名稱、大數字、目標；整頁最小 30px。
  5. 標題寫這一頁是什麼，結論在副標。只有第二頁那一大格有 A／B 要拍板。
  6. 動態只改 transform 與 opacity；元素本來的樣式＝完成畫面，動畫只用 backwards；數字跟著數。
  7. 換頁：其他五格先讓路 → 沒達標那一格從左上角撐開成「權限申請」（目標線、琥珀色那一段都還在）→
     其餘六類分兩批照順序長出來（每批隔 1.5 秒）→ 最後才是 A／B。按到一半再按一次會從當下折回去。

字型：Noto Sans TC、Inter（SIL OFL 1.1），只包用到的字。下載方式同 gen_wk.py 檔頭（/tmp/fonts/wk）。
執行：python3 gen_kp.py（需要 fonttools、brotli）→ python3 build.py；檢查：python3 kpcheck.py（真的 Chrome）。
"""
import glob
import html
import pathlib

import htmlcheck
from gen_wk import FONTS, face

HERE = pathlib.Path(__file__).parent

# ───────── 用色：示範，做簡報時問 ─────────
C = dict(
    BG="#090C13", SURF_A="#1A2130", SURF_B="#131926", GRID="rgba(255,255,255,.15)",
    INK="#F5F7FB", SUB="#B4BDCD", MUTE="#98A3B7",
    A1="#4169F2", A2="#2746D2", EDGE="#B9CBFF", OFF="rgba(255,255,255,.13)",
    W1="#FFBE55", W2="#F08C1E", WINK="#241402", WTXT="#FFBE55",
)

# ───────── 資料（虛構）─────────
TARGET = 4                                                     # 工單解決時間的目標（小時）
# 第二頁：名稱、每件幾小時、件數、在方格上的位置（第幾小時起、第幾列起）、第幾批出現
PER = 20                                                       # 一列＝20 件
TYPES = [
    ("權限申請", 9.0, 120, (0, 0), 0),
    ("軟體安裝", 4.0, 80, (9, 0), 1),
    ("網路連線", 4.0, 40, (9, 4), 1),
    ("帳號解鎖", 4.0, 40, (0, 6), 2),
    ("印表機", 3.5, 40, (4, 6), 2),
    ("資料救援", 3.0, 40, (7.5, 6), 2),
    ("設備借用", 2.5, 40, (10.5, 6), 2),
]
HOURS, ROWS = 13, 8
RELEASES = [4, 5, 3, 6]                                        # 四週各上線幾次


def fmt(x):
    return f"{x:g}"


def story():
    cells = set()
    for name, h, n, (x, y), _ in TYPES:
        for i in range(int(h * 2)):
            for r in range(n // PER):
                c = (int(x * 2) + i, y + r)
                assert c not in cells, name
                cells.add(c)
    assert len(cells) == HOURS * 2 * ROWS                      # 剛好鋪滿、不重疊
    N = sum(t[2] for t in TYPES)
    total = sum(t[1] * t[2] for t in TYPES)
    avg = total / N
    assert avg == 5.2, avg
    over = [t for t in TYPES if t[1] > TARGET]
    assert [t[0] for t in over] == ["權限申請"]
    big = over[0]
    share_n, share_h = big[2] / N, big[1] * big[2] / total
    assert share_n == 0.3 and 0.5 < share_h < 0.55, (share_n, share_h)
    a = (total - big[2] * (big[1] - 4)) / N                    # A：每件 9 → 4 小時
    b = (total - big[2] * (big[1] - 7)) / N                    # B：每件 9 → 7 小時
    assert round(a, 1) == 3.7 and round(b, 1) == 4.6, (a, b)
    assert sum(RELEASES) == 18
    return dict(avg=avg, a=round(a, 1), b=round(b, 1))


# ───────── 版面 ─────────
ML, MR, GT, GB = 72, 1848, 226, 954
G1, G2 = 18, 14
CW, CH = (MR - ML - 2 * G1) / 3, (GB - GT - G1) / 2
UX, UY = (MR - ML + G2) / HOURS, (GB - GT + G2) / ROWS

# 時間（秒）
T0, STEP = 0.55, 0.95                                          # 播放：第一格開始、每格隔多久
TURN = 0.45                                                    # 換頁：其他格讓路之後才撐開
MORPH = 0.95
BATCH = [0, TURN + MORPH + 0.35, TURN + MORPH + 1.85]          # 第二、三批


class Reg:
    def __init__(self):
        self.used = {}

    def __call__(self, fam, w, s):
        self.used.setdefault((fam, w), set()).update(s)
        return html.escape(s)


reg = Reg()
s5 = lambda s: reg("sans", 500, s)
s7 = lambda s: reg("sans", 700, s)
n6 = lambda s: reg("num", 600, s)


def box(x, y, w, h):
    return f"left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px"


def wipe(inner, cls="", style=""):
    """由左往右揭開：外層往右、內層往左，只動 transform，裡面的東西不變形。"""
    return f'<div class="kp-w {cls}" style="{style}"><div class="kp-wi">{inner}</div><i class="kp-e"></i></div>'


def vlines(n, pitch, off=0):
    return "".join(f'<i class="kp-v" style="left:{pitch * k - off:.1f}px"></i>' for k in range(1, n))


def ruler(js, pitch):
    """欄的刻度數字：每一欄右下角寫「到這裡是幾」。"""
    return "".join(f'<i class="kp-rn" style="right:{CW - pitch * j + 15:.1f}px">{n6(str(j))}</i>' for j in js)


MAN = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="kp-man" viewBox="0 0 16 50">'
       '<circle cx="8" cy="5.5" r="5"/><path d="M8 12.5c-4.4 0-7 2.3-7 6.4v10.2c0 1.6 2.3 1.6 2.6 0L4 21v26.5c0 2 3.2 2 3.4 0L8 33l.6 14.5c.2 2 3.4 2 3.4 0V21l.4 8.1c.3 1.6 2.6 1.6 2.6 0V18.900c0-4.100-2.600-6.400-7-6.400z"/></symbol></svg>')


def two(one, n, lit):
    """先鋪一層淡的（總共有幾個），再把做到的一個一個蓋上去。"""
    return "".join(one(k, " off") for k in range(n)) + "".join(one(k, "") for k in range(n) if lit(k))


def marks(kind, i):
    """每個指標用自己的單位畫滿格子；回傳 (底層、亮的那一層)。"""
    t = T0 + STEP * i
    pad = 28
    if kind == "hour":                                         # 一欄一小時；4 以內主色、超過的那一段警示色
        p = CW / 8
        lit = (wipe("", "kp-a", f"left:0;width:{p * TARGET:.1f}px;--d:{t:.2f}s;--u:.7s")
               + f'<div class="kp-clip" style="left:{p * TARGET:.1f}px;width:{p * (5.2 - TARGET):.1f}px">'
               + wipe(f'<i class="kp-rn k" style="right:{p * 0.2 + 15:.1f}px">{n6("5")}</i>', "kp-warn", f"left:0;width:100%;--d:{t + 0.7:.2f}s;--u:.45s") + "</div>")
        return ruler((5,), p) + lit + vlines(8, p) + ruler((1, 2, 3, 4, 6, 7, 8), p)
    if kind == "score":                                        # 一欄一分
        p = CW / 5
        return wipe("", "kp-a", f"left:0;width:{p * 4.6:.1f}px;--d:{t:.2f}s;--u:.8s") + vlines(5, p) + ruler(range(1, 6), p)
    if kind == "day":                                          # 一欄一天，第 21 天當機
        p = (CW - 2 * pad + 6) / 30
        return two(lambda d, o: f'<i class="kp-day{o}" style="{box(pad + p * d, CH - pad - 128, p - 6, 128)};--d:{t + 0.026 * d:.2f}s"></i>', 30, lambda d: d != 20)
    if kind == "dot":                                          # 一點＝一百件裡的一件，由左往右一欄五點
        p = (CW - 2 * pad + 6) / 20
        y0 = CH - pad - 5 * p + 6
        return two(lambda k, o: f'<i class="kp-dot{o}" style="{box(pad + p * (k // 5), y0 + p * (k % 5), p - 6, p - 6)};--d:{t + 0.018 * k:.2f}s"></i>', 100, lambda k: k < 42)
    if kind == "rel":                                          # 一塊＝上線一次，一疊＝一週，從底邊往上疊
        g, bh = 12, 17
        p = (CW - 2 * pad + g) / 4
        out, k = [], 0
        for wk, n in enumerate(RELEASES):
            for j in range(n):
                out.append(f'<i class="kp-rel" style="{box(pad + p * wk, CH - pad - bh - j * (bh + 5), p - g, bh)};--d:{t + 0.045 * k:.2f}s"></i>')
                k += 1
        return "".join(out)
    if kind == "man":                                          # 一個人形＝一個人
        p = (CW - 2 * pad + 4) / 26
        h = 59
        return two(lambda k, o: f'<svg class="kp-man{o}" style="{box(pad + p * (k % 26), CH - pad - 2 * h - 10 + k // 26 * (h + 10), p - 4, h)};--d:{t + 0.018 * k:.2f}s"><use href="#kp-man"/></svg>', 52, lambda k: k < 47)
    raise ValueError(kind)


KPIS = [                                                       # 名稱、數字、單位、目標、怎麼畫
    ("工單解決時間", "5.2", "小時", "目標 4", "hour"),
    ("系統正常運作", "29", "天", "目標 28", "day"),
    ("使用者滿意度", "4.6", "分", "目標 4.5", "score"),
    ("自助解決比例", "42", "%", "目標 40", "dot"),
    ("系統上線", "18", "次", "目標 16", "rel"),
    ("資安訓練完成", "47", "人", "目標 45", "man"),
]


def build():
    k = story()
    els = [MAN]
    fade = lambda cls, st, body, tag="div": f'<{tag} class="{cls}" style="{st}">{body}</{tag}>'

    # ── 標題 ──
    els.append(fade("kp-ttl kp-1", f"left:{ML}px;top:58px;--f:0s;--r:.35s;--d:0s", s7("資訊部 11 月 KPI 月報"), "h3"))
    els.append(fade("kp-sub kp-1", f"left:{ML}px;top:144px;--f:0s;--r:.45s;--d:.1s", s5("六項裡五項達標，只有工單解決時間超過目標"), "p"))
    els.append(fade("kp-ttl kp-2", f"left:{ML}px;top:58px;--f:.6s;--r:0s", s7("工單解決時間花在哪幾類"), "h3"))
    els.append(fade("kp-sub kp-2", f"left:{ML}px;top:144px;--f:.75s;--r:0s", s5("權限申請只占三成件數，卻花掉一半以上的時間"), "p"))
    els.append(fade("kp-src", f"left:{ML}px;top:974px", s5("資料來源：山雀科技資訊部，2026 年 11 月（虛構示範）")))

    # ── 第一頁：六格等寬 ──
    big_h = 6 * UY - G2
    zoom = (TARGET * UX - G2 / 2) / (CW / 8 * TARGET)          # 前 4 小時在兩頁剛好對齊，換頁時目標線不會跳
    for i, (name, num, unit, goal, kind) in enumerate(KPIS):
        x, y = ML + (i % 3) * (CW + G1), GT + (i // 3) * (CH + G1)
        t = T0 + STEP * i
        first = i == 0
        out = (0, 0) if first else ((90, 0) if i < 3 else (0, 90))
        order = {2: 0, 1: 1, 5: 0, 4: 1, 3: 2}.get(i, 0)
        body = (f'<div class="kp-nm" style="--d:{0.12 + 0.05 * i:.2f}s">{s7(name)}</div>'
                f'<div class="kp-nb" style="--d:{t:.2f}s"><b data-kp-n="{num}" data-kp-d="{t:.2f}">{n6(num)}</b><small>{(n6 if unit == "%" else s7)(unit)}</small></div>')
        gx = CW / 8 * 5.2 + 22 if first else 0
        if first:
            body += (f'<div class="kp-go" style="left:{gx:.0f}px;--d:{t + 0.7:.2f}s">{s5(goal)}</div>'
                     f'<div class="kp-ov" style="left:{gx:.0f}px;--d:{t + 1.1:.2f}s">{s7("超過 1.2")}</div>')
        else:
            body += f'<div class="kp-go r" style="right:{CW - CW * 4.6 / 5 + 24 if kind == "score" else 28:.0f}px;--d:{t + 0.5:.2f}s">{s5(goal)}</div>'
        art = f'<div class="kp-s"></div><div class="kp-art">{marks(kind, i)}</div>'
        if first:
            els.append(f'<div class="kp-c kp-k" style="{box(x, y, CW, CH)}"><div class="kp-kz" style="--sx:{zoom:.4f};--sy:{big_h / CH:.4f}">{art}</div><div class="kp-tx">{body}</div></div>')
        else:
            els.append(f'<div class="kp-c kp-o" style="{box(x, y, CW, CH)};--ox:{out[0]}px;--oy:{out[1]}px;--f:{0.06 * order:.2f}s;--r:{1.0 + 0.07 * i:.2f}s"><div class="kp-dim">{art}<div class="kp-tx">{body}</div></div></div>')

    # ── 第二頁：寬＝每件幾小時、高＝件數，七類鋪滿 ──
    seq = {0: 0, 1: 0, 2: 0}
    for name, h, n, (hx, ry), batch in TYPES:
        x, y, w, hh = ML + hx * UX, GT + ry * UY, h * UX - G2, n / PER * UY - G2
        ln = lambda a, b, off: "".join(f'<i class="kp-v" style="left:{UX * j - G2 / 2 - off:.1f}px"></i>' for j in range(a, b))
        lines = ln(1, int(h) + (h % 1 > 0), 0)
        tick = f'<i class="kp-tk" style="--p:{hh / n:.4f}px"></i>'      # 一件一條細線
        if batch == 0:
            tx = TARGET * UX - G2 / 2
            els.append(f'<div class="kp-b kp-b0" style="{box(x, y, w, hh)};--sx:{1 / zoom:.4f};--sy:{CH / hh:.4f};--sw:{CW / 8 * 1.2 * zoom / (w - tx):.4f}">'
                       f'<div class="kp-z" style="left:0;width:{tx:.1f}px">{tick}{ln(1, 4, 0)}</div>'
                       f'<div class="kp-z kp-zw" style="left:{tx:.1f}px;right:0">{tick}{ln(5, 9, tx)}</div></div>')
            tt = TURN + MORPH
            els.append(f'<div class="kp-b0t" style="{box(x, y, w, hh)}">'
                       f'<div class="kp-2 kp-bn" style="left:36px;top:26px;--f:{tt - 0.1:.2f}s;--r:0s">{s7(name)}</div>'
                       f'<div class="kp-2 kp-bh" style="left:30px;top:92px;--f:{tt:.2f}s;--r:0s"><b>{n6(fmt(h))}</b><small>{s7("小時")}</small></div>'
                       f'<div class="kp-2 kp-bc" style="left:36px;bottom:28px;--f:{tt + 0.1:.2f}s;--r:0s">{n6(str(n))}<small>{s7("件")}</small></div>'
                       f'<div class="kp-2 kp-lim" style="right:{w - tx + 16:.1f}px;bottom:28px;--f:{tt + 0.2:.2f}s;--r:0s">{s7("目標 4")}</div>')
            td = BATCH[2] + 1.35
            for q, (tag, a, b) in enumerate([("A", "三關簽核併成一關", f"平均降到 {k['a']} 小時，達標"), ("B", "維持三關，加一人代簽", f"平均降到 {k['b']} 小時，仍超過")]):
                rec = f'<em>{s7("建議")}</em>' if q == 0 else ""
                els.append(f'<div class="kp-2 kp-op" style="left:{tx + 40:.1f}px;top:{170 + 158 * q}px;--f:{td + 0.35 + 0.45 * q:.2f}s;--r:0s"><b>{n6(tag)}</b><div><p>{s7(a)}{rec}</p><span>{s5(b)}</span></div></div>')
            els.append(f'<div class="kp-2 kp-dc" style="left:{tx + 40:.1f}px;top:30px;--f:{td:.2f}s;--r:0s">{s7("要拍板：權限怎麼簽")}</div></div>')
        else:
            d = BATCH[batch] + 0.16 * seq[batch]
            seq[batch] += 1
            short = hh < 250
            els.append(f'<div class="kp-b{" kp-sh" if short else ""}" style="{box(x, y, w, hh)};--f:{d:.2f}s;--r:{0.04 * seq[batch]:.2f}s">'
                       + wipe(tick + lines, "kp-a", "left:0;width:100%")
                       + f'<div class="kp-tx kp-bt"><div class="kp-n2">{s7(name)}</div><div class="kp-h2"><b>{n6(fmt(h))}</b><small>{s7("小時")}</small></div>'
                         f'<div class="kp-c2">{n6(str(n))}<small>{s7("件")}</small></div></div></div>')
    return els


CSS = """
/* 日常工作款・驗證頁：部門 KPI 月報（深色）。第一頁等寬、第二頁面積有意思。內容為虛構。由 gen_kp.py 產生。 */
@FACES
.kp{position:absolute;inset:0;overflow:hidden;color:@INK;font-family:"KpSans","Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;font-weight:500;line-height:1.3;
  background:radial-gradient(1500px 620px at 24% -12%,#1B2640,transparent 70%),@BG;--ez:cubic-bezier(.45,0,.12,1);--out:cubic-bezier(.16,1,.3,1)}
.kp *{box-sizing:border-box;margin:0}
.kp i,.kp em{font-style:normal}
.kp>div,.kp>h3,.kp>p,.kp i,.kp-s,.kp-art,.kp-tx,.kp-w,.kp-wi,.kp-z,.kp-tx>div,.kp-b0t>div,.kp-man{position:absolute;display:block}
.kp b,.kp small{font-weight:inherit}
.kp-ttl{font-size:64px;line-height:80px;font-weight:700;letter-spacing:.005em;white-space:nowrap}
.kp-sub{font-size:36px;line-height:50px;color:@SUB;white-space:nowrap}
.kp-src{font-size:30px;line-height:40px;color:@MUTE;white-space:nowrap}
/* 面：一層很淡的漸層＋上緣一條光，不用粗邊 */
.kp-s{inset:0;border-radius:20px;background:linear-gradient(180deg,@SURF_A,@SURF_B)}
.kp-c{border-radius:20px}
.kp-art{inset:0;border-radius:20px;overflow:hidden}
.kp-art::after,.kp-b::after{content:"";position:absolute;inset:0;border-radius:inherit;box-shadow:inset 0 1px 0 rgba(255,255,255,.22),inset 0 0 0 1px rgba(255,255,255,.07);pointer-events:none}
.kp-tx{inset:0}
.kp-v{top:0;bottom:0;width:1.5px;background:@GRID}
/* 由左往右揭開 */
.kp-w,.kp-clip{top:0;bottom:0;overflow:hidden}
.kp-clip{position:absolute}
.kp-wi{inset:0;overflow:hidden}
.kp-a>.kp-wi{background:linear-gradient(90deg,transparent 55%,rgba(150,178,255,.16)),linear-gradient(180deg,@A1,@A2)}
.kp-b .kp-a>.kp-wi{background:linear-gradient(180deg,@A1,@A2)}
.kp-warn>.kp-wi{background:linear-gradient(180deg,@W1,@W2)}
.kp-e{top:0;bottom:0;right:0;width:3px;background:@EDGE}
.kp-warn .kp-e{background:#FFE7BF}
.kp-b .kp-e{opacity:0}
/* 第一頁每一格的字 */
.kp-nm{left:28px;top:22px;font-size:40px;line-height:52px;font-weight:700;white-space:nowrap}
.kp-nb{left:26px;top:80px;display:flex!important;align-items:baseline;white-space:nowrap}
.kp-nb b{font:600 106px/112px "KpNum";letter-spacing:-.045em;font-variant-numeric:tabular-nums}
.kp-nb small{font-size:38px;line-height:50px;font-weight:700;margin-left:10px}
.kp-go{font-size:34px;line-height:44px;top:133px;white-space:nowrap;color:#fff}
.kp-ov{font-size:34px;line-height:44px;top:180px;font-weight:700;color:@WTXT;white-space:nowrap}
/* 各指標自己的單位 */
.kp-day{border-radius:4px;background:linear-gradient(180deg,#6288FF,#3C62EC)}
.kp-day.off{background:@OFF}
.kp-rn{bottom:16px;font:600 32px/40px "KpNum";color:rgba(255,255,255,.62)}
.kp-rn.k{color:@WINK}
.kp-dot{border-radius:4px;background:#5B80FF}
.kp-dot.off,.kp-day.off{animation:none!important}
.kp-dot.off{background:@OFF}
.kp-rel{border-radius:5px;background:linear-gradient(180deg,#6288FF,#3C62EC)}
.kp-man{fill:#6C8EFF;overflow:visible}
.kp-man.off{fill:rgba(255,255,255,.17);animation:none!important}
/* 第二頁 */
.kp-b{border-radius:16px;overflow:hidden}
.kp-z{top:0;bottom:0;background:linear-gradient(180deg,@A1,@A2)}
.kp-zw{background:linear-gradient(180deg,@W1,@W2)}
.kp-tk{inset:0;opacity:.10;background:repeating-linear-gradient(180deg,transparent 0 calc(var(--p) - 1.2px),#fff calc(var(--p) - 1.2px) var(--p))}
.kp-b .kp-v{background:rgba(255,255,255,.27)}
.kp-bn{font-size:52px;line-height:68px;font-weight:700;white-space:nowrap}
.kp-bh{display:flex!important;align-items:baseline;white-space:nowrap}
.kp-bh b{font:600 208px/200px "KpNum";letter-spacing:-.05em}
.kp-bh small{font-size:64px;font-weight:700;margin-left:18px}
.kp-bc{font:600 72px/76px "KpNum";letter-spacing:-.03em;white-space:nowrap}
.kp-bc small{font:700 40px/50px "KpSans";margin-left:10px;letter-spacing:0}
.kp-lim{font-size:36px;line-height:50px;font-weight:700;white-space:nowrap}
.kp-dc{font-size:52px;line-height:68px;font-weight:700;color:@WINK;white-space:nowrap}
.kp-op{display:flex!important;gap:22px;color:@WINK;white-space:nowrap}
.kp-op>b{font:600 40px/60px "KpNum";width:60px;height:60px;border-radius:50%;text-align:center;background:@WINK;color:@W1;flex:none}
.kp-op p{font-size:44px;line-height:60px;font-weight:700}
.kp-op em{display:inline-block;vertical-align:5px;font-size:30px;line-height:44px;padding:0 14px;border-radius:10px;margin-left:16px;background:@WINK;color:@W1}
.kp-op span{font-size:36px;line-height:50px}
.kp-n2{left:26px;top:16px;font-size:40px;line-height:54px;font-weight:700;white-space:nowrap}
.kp-h2{left:24px;top:76px;display:flex!important;align-items:baseline;white-space:nowrap}
.kp-h2 b{font:600 112px/112px "KpNum";letter-spacing:-.045em}
.kp-h2 small{font-size:40px;font-weight:700;margin-left:8px}
.kp-c2{left:26px;bottom:20px;font:600 44px/52px "KpNum";letter-spacing:-.02em;white-space:nowrap}
.kp-c2 small{font:700 32px/44px "KpSans";margin-left:6px;letter-spacing:0}
.kp-sh .kp-h2{top:72px}
.kp-sh .kp-h2 b{font-size:84px;line-height:84px}
.kp-sh .kp-h2 small{font-size:34px}
.kp-sh .kp-c2{left:auto;right:24px;bottom:auto;top:18px}

/* ── 換頁：只切一個 class（kp-nx），--f 是去程的等待、--r 是回程的等待 ── */
.kp-1{transition:opacity .35s,transform .45s}
.kp-2{transition:opacity .22s,transform .3s;opacity:0;transform:translateY(14px)}
.kp-o{transition:opacity .4s,transform .5s}
.kp-k>.kp-tx{transition:opacity .25s;--r:1.1s}
.kp-kz{position:absolute;inset:0;transform-origin:0 0;transition:transform @MORPHs,opacity .3s;--r:.3s}
.kp-b0{transform-origin:0 0;transform:scale(var(--sx),var(--sy));opacity:0;transition:transform @MORPHs,opacity .3s}
.kp-b>.kp-w{transform:translateX(-101%);transition:transform .32s}
.kp-b>.kp-w>.kp-wi{transform:translateX(101%);transition:transform .32s}
.kp-bt{opacity:0;transition:opacity .15s}
.kp-b:not(.kp-b0)::after{opacity:0;transition:opacity .2s}
.kp-zw{transform-origin:0 0;transform:scaleX(var(--sw));transition:transform @MORPHs}
.kp-b0::after{opacity:0;transition:opacity .15s}
.kp-1,.kp-2,.kp-o,.kp-k>.kp-tx,.kp-kz,.kp-b0,.kp-zw,.kp-b>.kp-w,.kp-b>.kp-w>.kp-wi,.kp-bt,.kp-b:not(.kp-b0)::after{transition-delay:var(--r,0s);transition-timing-function:var(--ez)}
.kp-zw{transition-delay:.3s}
.kp-bt{transition-delay:0s;transition-duration:.1s}
.kp-kz{transition-delay:.3s,.6s}
.kp-b0{transition-delay:.3s,1.25s;transition-duration:@MORPHs,.15s}
.kp-nx .kp-1{opacity:0;transition-delay:var(--f)}
.kp-nx .kp-2{opacity:1;transform:none;transition-duration:.45s,.6s;transition-delay:var(--f)}
.kp-nx .kp-o{opacity:0;transform:translate(var(--ox),var(--oy));transition-delay:var(--f)}
.kp-nx .kp-k>.kp-tx{opacity:0;transition-delay:.1s}
.kp-nx .kp-kz{transform:scale(var(--sx),var(--sy));opacity:0;transition-delay:@TURNs,calc(@TURNs + .3s)}
.kp-nx .kp-b0{transform:none;opacity:1;transition-delay:@TURNs,calc(@TURNs - .15s)}
.kp-nx .kp-zw{transform:none;transition-delay:@TURNs}
.kp-nx .kp-b0::after{opacity:1;transition-delay:calc(@TURNs + @MORPHs)}
.kp-nx .kp-b>.kp-w,.kp-nx .kp-b>.kp-w>.kp-wi{transform:none;transition-duration:.9s;transition-delay:var(--f)}
.kp-nx .kp-bt{opacity:1;transition-duration:.4s;transition-delay:calc(var(--f) + .5s)}
.kp-nx .kp-b:not(.kp-b0)::after{opacity:1;transition-delay:calc(var(--f) + .6s)}
.kp-cut,.kp-cut *,.kp-cut *::after{transition:none!important}

/* ── 播放：只用 backwards，本來的樣式就是完成畫面 ── */
@keyframes kp-up{from{opacity:0;transform:translateY(18px)}}
@keyframes kp-in{from{opacity:0}}
@keyframes kp-wo{from{transform:translateX(-101%)}}
@keyframes kp-wn{from{transform:translateX(101%)}}
@keyframes kp-day{from{opacity:0;transform:translateY(40px)}}
@keyframes kp-pop{from{opacity:0;transform:scale(.2)}}
@keyframes kp-drop{from{opacity:0;transform:translateY(-46px)}}
@keyframes kp-dim{0%,100%{opacity:1}18%,78%{opacity:.26}}
.play .kp-ttl.kp-1,.play .kp-sub.kp-1{animation:kp-up .5s var(--out) var(--d) backwards}
.play .kp-s{animation:kp-in .5s ease-out backwards}
.play .kp-nm{animation:kp-in .4s ease-out var(--d) backwards}
.play .kp-nb,.play .kp-go,.play .kp-ov{animation:kp-in .3s ease-out var(--d) backwards}
.play .kp-art .kp-w{animation:kp-wo var(--u) var(--ez) var(--d) backwards}
.play .kp-art .kp-w>.kp-wi{animation:kp-wn var(--u) var(--ez) var(--d) backwards}
.play .kp-day{animation:kp-day .4s var(--out) var(--d) backwards}
.play .kp-dot,.play .kp-man{animation:kp-pop .3s var(--out) var(--d) backwards;transform-box:fill-box;transform-origin:center}
.play .kp-rel{animation:kp-drop .32s var(--out) var(--d) backwards}
.play .kp-dim{animation:kp-dim 2.4s ease-in-out @FOCUSs backwards}
"""

JS = """
(function(){
  var root = document.getElementById('kp-root');
  var raf = 0;
  function scale(){ return root.closest('.scale'); }
  function settle(){ cancelAnimationFrame(raf); root.querySelectorAll('[data-kp-n]').forEach(function(b){ b.textContent = b.dataset.kpN; }); }
  function count(){
    var bs = [].slice.call(root.querySelectorAll('[data-kp-n]')).map(function(b){
      return {b:b, n:parseFloat(b.dataset.kpN), d:parseFloat(b.dataset.kpD), f:(b.dataset.kpN.split('.')[1] || '').length, last:''};
    });
    var t0 = performance.now();
    (function step(now){
      var t = (now - t0) / 1000, busy = false;
      bs.forEach(function(o){
        var p = Math.min(1, Math.max(0, (t - o.d) / 0.95));
        if (p < 1) busy = true;
        var s = (o.n * (1 - Math.pow(1 - p, 3))).toFixed(o.f);
        if (s !== o.last) { o.b.textContent = o.last = s; }
      });
      if (busy) raf = requestAnimationFrame(step); else settle();
    })(t0);
  }
  document.addEventListener('click', function(e){
    var id = e.target && e.target.id;
    if (id === 'kp-next') {
      var sc = scale(); if (sc) sc.classList.remove('play');
      settle();
      root.classList.toggle('kp-nx');
    } else if (id === 'play-kp') {
      root.classList.add('kp-cut'); root.classList.remove('kp-nx'); void root.offsetWidth; root.classList.remove('kp-cut');
      settle();
      if (!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) count();
    }
  });
})();
"""


def faces():
    src = {"sans": ("KpSans", "fontsource-noto-sans-tc-*/package/files/noto-sans-tc-*-{}-normal.woff2"),
           "num": ("KpNum", "fontsource-inter-*/package/files/inter-latin-{}-normal.woff2")}
    n6("0123456789.")
    out = []
    for (fam, w), chars in sorted(reg.used.items()):
        name, pat = src[fam]
        files = sorted(glob.glob(str(FONTS / pat.format(w))))
        assert files, f"沒有字型檔：{fam} {w}（下載方式見 gen_wk.py 檔頭）"
        out += face(name, w, files, chars)[0]
    return "\n".join(out)


def main():
    els = build()
    css = CSS.replace("@FACES", faces())
    css = css.replace("@FOCUS", f"{T0 + STEP * len(KPIS) + 0.35:.2f}").replace("@MORPH", str(MORPH)).replace("@TURN", str(TURN))
    for key in sorted(C, key=len, reverse=True):
        css = css.replace("@" + key, C[key])
    assert " both" not in css and "forwards" not in css
    out = f'<style>{css}</style>\n<div class="kp" id="kp-root">\n' + "\n".join(els) + f"\n</div>\n<script>{JS}</script>\n"
    htmlcheck.check(out)
    (HERE / "kp.html").write_text(out, encoding="utf-8")
    print("kp.html", len(out) // 1024, "KB")


if __name__ == "__main__":
    main()
