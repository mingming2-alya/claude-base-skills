#!/usr/bin/env python3
"""產生 tm.html：終端機畫面的招牌頁（2026-12-08 照標竿做法重做）。

終端機的講究（做的時候逐條對照）：
  1. 整頁是同一張字元格：128 欄 × 32 列，每格 15×33，深色底。所有的字都落在格子上，
     中文字佔兩格。標題是兩倍字（終端機本來就有的倍高倍寬行），仍然對齊格線。
  2. 版面是終端機分割畫面（tmux）的樣子：四格，每格的上框線最左邊夾著反白的名稱。
     框線與長條照現在終端機的做法，由程式一格一格畫滿，所以一定接得上。
  3. 每一格都是「一行指令、底下是輸出」：$ 提示符號、指令、輸出。每格最底下固定一列結論，
     墊一條底色（終端機的狀態列），四格的結論左右對齊。文字一律靠左、由上往下，不置中。
  4. 輸出用命令列工具本來就有的格式：長條圖、有時間與等級的紀錄、修改前後對照（- 與 +）、
     檢查清單。欄位用空白對齊。
  5. 顏色只用終端機那幾個，而且意思固定：紅＝錯誤、失敗、被拿掉的；綠＝通過、加上去的、
     提示符號；黃＝警告、待辦；灰＝時間與次要資訊；亮白＝指令與結論。
  6. 動態照終端機自己的節奏：指令是人一個字一個字打的，游標跟著走；按下 Enter 之後，
     輸出是機器一行一行印的。四格照 1→2→3→4 的順序跑；跑完就靜止，游標不留在畫面上閃。

字型：Noto Sans Mono CJK TC（SIL Open Font License 1.1），取用到的字做成子集包在頁面裡。

執行：python3 gen_tm.py（需要 fonttools、brotli）
"""
import html
import pathlib

from chargrid import Grid, font_uri, wide, width

HERE = pathlib.Path(__file__).parent
COLS, ROWS = 128, 32
CW, CH, TOP = 15, 33, 12

TITLE = "11/28 訂位當機：複盤紀錄"

X0, XM, X1 = 6, 63, 121          # 左緣、中間的分隔線、右緣
XR = XM + 2                      # 右邊兩格內容的起點
R_TOP, R_MID, R_END = 6, 18, 29  # 上框線、中框線、最後一列內容
FOOT_A, FOOT_B = 16, 28          # 上、下兩排各自的結論列（每格最底下固定一列）

BOX = {"─": "tm-bh", "│": "tm-bv", "┬": "tm-bt", "┼": "tm-bx", "▇": "tm-bar", "▏": "tm-b0", "█": "tm-cur", "␣": "tm-sp"}


def build():
    g = Grid(COLS, ROWS)
    TYPE, LINE = 0.07, 0.14

    def segs(r, c, parts, t):
        """同一列一次印出來（機器印的），parts 是 (文字, 樣式)。"""
        for s, cls in parts:
            g.put(r, c, s, cls, t)
            c += width(s)
        return t + LINE

    def command(r, c, cmd, t):
        """提示符號，然後一個字一個字打指令，游標跟著走。回傳按下 Enter 的時間。"""
        g.put(r, c, "$", "tm-g tm-b", t)
        x = c + 2
        t0 = t
        t += 0.45
        stops = [(x, t0)]
        for ch in cmd:
            if ch != " ":
                g.put(r, x, ch, "tm-hi tm-b", t)
            x += 2 if wide(ch) else 1
            stops.append((x, t))
            t += TYPE
        t += 0.3
        for i, (cx, ct) in enumerate(stops):
            end = stops[i + 1][1] if i + 1 < len(stops) else t
            g.put(r, cx, "█", "", ct, layer="cur", off=end)
        return t

    def foot(r, c, lab, txt, cls, t):
        """每格最底下的結論列：整列墊一條底色（終端機的狀態列），標籤灰、結論粗。"""
        t += 0.15
        end = (XM - 2) if c == X0 else X1
        used = set()
        x = c + 1
        for s, k in ((lab, "tm-d tm-band"), ("  ", ""), (txt, cls + " tm-b tm-band")):
            for ch in s:
                if ch != " ":
                    g.put(r, x, ch, k, t)
                    used.update(range(x, x + (2 if wide(ch) else 1)))
                x += 2 if wide(ch) else 1
        for cc in range(c, end + 1):
            if cc not in used:
                g.put(r, cc, "␣", "tm-band", t)
        return t + LINE

    def border_title(r, c, s, t):
        """這一格的名稱：反白的標籤，夾在上框線的最左邊。"""
        return g.put(r, c, "␣" + s.replace(" ", "␣") + "␣", "tm-inv tm-b", t)

    # 框線：一開始就在（分割畫面）
    tb = 0.5
    for r in (R_TOP, R_MID):
        for c in range(X0, X1 + 1):
            ch = ("┬" if r == R_TOP else "┼") if c == XM else "─"
            g.cells.append((r, c, ch, "", tb, None))
    for r in range(R_TOP + 1, R_END + 1):
        if r != R_MID:
            g.cells.append((r, XM, "│", "", tb, None))
    # 上框線夾名稱：名稱那幾格把框線蓋掉
    titles = [(R_TOP, X0, "1 發生什麼"), (R_TOP, XR, "2 為什麼"), (R_MID, X0, "3 怎麼修"), (R_MID, XR, "4 結果")]
    for r, c, s in titles:
        gap = set(range(c, c + width(s) + 3))
        g.cells = [x for x in g.cells if not (x[0] == r and x[1] in gap)]

    t = 1.1

    # ── 1 發生什麼：每 10 分鐘失敗幾筆 ──
    r, c = R_TOP + 2, X0
    border_title(*titles[0], t)
    t = command(r, c, "incident show 1128", t + 0.2)
    t = segs(r + 1, c, [("時間   每 15 分鐘失敗的訂位（筆）", "tm-d")], t)
    for i, (hh, n) in enumerate([("19:45", 0), ("20:00", 405), ("20:15", 480), ("20:30", 375)]):
        rr = r + 2 + i
        if n == 0:
            t = segs(rr, c, [(hh, "tm-d"), ("  ", ""), ("▏", "tm-r"), (" 0", "")], t)
        else:
            t = segs(rr, c, [(hh, "tm-d"), ("  ", ""), ("▇" * (n // 15), "tm-r"), (f" {n}", "")], t)
    t = foot(FOOT_A, c, "合計", "停了 42 分鐘，訂位失敗 1,260 筆", "tm-r", t)

    # ── 2 為什麼：當時的紀錄 ──
    r, c = R_TOP + 2, XR
    t += 0.7
    border_title(*titles[1], t)
    t = command(r, c, "incident log 1128", t + 0.2)
    logs = [
        ("20:01", "警告", "tm-y", "訂位服務", "記憶體用到 95%"),
        ("20:02", "錯誤", "tm-r", "訂位服務", "記憶體用完，程式停止"),
        ("20:02", "錯誤", "tm-r", "API 閘道", "沒有別台可以轉（共 1 台）"),
        ("20:44", "資訊", "tm-d", "訂位服務", "人工重啟，恢復"),
    ]
    for i, (hh, lv, lc, src, msg) in enumerate(logs):
        t = segs(r + 1 + i, c, [(hh, "tm-d"), ("  ", ""), (lv, lc + " tm-b"), ("  ", ""), (src, ""), ("  ", ""), (msg, "")], t)
    t = foot(FOOT_A, c, "根因", "訂位服務只有 1 台，停了沒有別台接手", "tm-hi", t)

    # ── 3 怎麼修：設定改了什麼 ──
    r, c = R_MID + 2, X0
    t += 0.7
    border_title(*titles[2], t)
    t = command(r, c, "git diff 訂位服務.yaml", t + 0.2)
    for i, (sign, txt) in enumerate([("-", "台數: 1"), ("+", "台數: 2"), ("-", "記憶體上限: 4G"), ("+", "記憶體上限: 8G"), ("-", "自動重啟: 關"), ("+", "自動重啟: 開")]):
        cls = "tm-r" if sign == "-" else "tm-g"
        t = segs(r + 1 + i, c, [(sign, cls + " tm-b"), ("  ", ""), (txt, cls)], t)
    t = foot(FOOT_B, c, "修改", "3 項，12/02 上線", "tm-hi", t)

    # ── 4 結果：修完再驗一次 ──
    r, c = R_MID + 2, XR
    t += 0.7
    border_title(*titles[3], t)
    t = command(r, c, "incident verify 1128", t + 0.2)
    checks = [
        ("通過", "tm-g", "停 1 台演練", "訂位失敗 0 筆", "原本 1,260 筆"),
        ("通過", "tm-g", "3 倍流量壓測", "記憶體最高 61%", "原本用完"),
        ("通過", "tm-g", "自動重啟", "8 秒恢復", "原本 42 分鐘"),
        ("待辦", "tm-y", "每月演練一次", "12/15 開始", ""),
    ]
    for i, (st, sc, name, res, was) in enumerate(checks):
        t = segs(r + 1 + i, c, [(st, sc + " tm-b"), ("  ", ""), (name + " " * (14 - width(name)), ""),
                                (res + " " * (16 - width(res)), ""), (was, "tm-d")], t)
    t = foot(FOOT_B, c, "結果", "3 項通過，1 項待辦", "tm-hi", t)
    return g, t


CSS = """
/* 終端機畫面：整頁是一張 128×32 的字元格，每格 15×33，分割成四格。內容為虛構。由 gen_tm.py 產生。 */
@font-face{font-family:"TmMono";font-weight:400;src:url(%(f400)s) format("woff2")}
@font-face{font-family:"TmMono";font-weight:700;src:url(%(f700)s) format("woff2")}
.tm{position:absolute;inset:0;background:#0F1317;color:#CBD3DA;font:400 30px/33px "TmMono",monospace;overflow:hidden;--ln:#4A5763}
.tm i{position:absolute;width:15px;height:33px;font-style:normal;text-align:center;white-space:pre}
.tm i.tm-w{width:30px}
.tm i.tm-b{font-weight:700}
.tm i.tm-hi{color:#FFFFFF}
.tm i.tm-d{color:#8492A0}
.tm i.tm-r{color:#FF6F66}
.tm i.tm-g{color:#5FD08C}
.tm i.tm-y{color:#F1C24B}
.tm i.tm-o{visibility:hidden}
.tm i.tm-t{color:#FFFFFF;width:30px;height:66px;font:700 60px/66px "TmMono",monospace}
.tm i.tm-t.tm-w{width:60px}
.tm i.tm-bh{background:linear-gradient(var(--ln),var(--ln)) 0 50%%/100%% 2px no-repeat}
.tm i.tm-bv{background:linear-gradient(var(--ln),var(--ln)) 50%% 0/2px 100%% no-repeat}
.tm i.tm-bt{background:linear-gradient(var(--ln),var(--ln)) 0 50%%/100%% 2px no-repeat,linear-gradient(var(--ln),var(--ln)) 50%% 100%%/2px 50%% no-repeat}
.tm i.tm-bx{background:linear-gradient(var(--ln),var(--ln)) 0 50%%/100%% 2px no-repeat,linear-gradient(var(--ln),var(--ln)) 50%% 0/2px 100%% no-repeat}
.tm i.tm-bar{width:16px;background:linear-gradient(currentColor,currentColor) 0 50%%/100%% 24px no-repeat}
.tm i.tm-inv{width:16px;background:#CBD3DA;color:#0F1317}
.tm i.tm-inv.tm-w{width:31px}
.tm i.tm-band{width:16px;background:#1D262E}
.tm i.tm-band.tm-w{width:31px}
.tm i.tm-b0{background:linear-gradient(currentColor,currentColor) 0 50%%/3px 24px no-repeat}
.tm i.tm-cur{background:linear-gradient(#CBD3DA,#CBD3DA) 0 50%%/100%% 30px no-repeat}
@keyframes tm-on{from{visibility:hidden}to{visibility:visible}}
@keyframes tm-off{from{visibility:visible}to{visibility:hidden}}
.play .tm i{animation:tm-on .01s var(--d) both}
.play .tm i.tm-o{animation:tm-on .01s var(--d) both,tm-off .01s var(--x) forwards}
"""


def main():
    g, total = build()
    text_cells = [c for c in g.cells if c[2] not in BOX]
    chars_r = set(" ") | {c[2] for c in text_cells if "tm-b" not in c[3].split()}
    chars_b = set(" ") | {c[2] for c in text_cells if "tm-b" in c[3].split()} | set(TITLE)
    f400, n400 = font_uri(400, "".join(sorted(chars_r)))
    f700, n700 = font_uri(700, "".join(sorted(chars_b)))

    out = ["<style>" + CSS % {"f400": f400, "f700": f700} + "</style>", '<div class="tm">']
    # 標題：兩倍字，從第 2 列、第 6 欄開始；一出現就在（視窗的標題）
    c = X0
    for ch in TITLE:
        w = 4 if wide(ch) else 2
        if ch != " ":
            k = "tm-t tm-w" if wide(ch) else "tm-t"
            out.append(f'<i class="{k}" style="left:{c * CW}px;top:{TOP + 2 * CH}px;--d:0.20s">{html.escape(ch)}</i>')
        c += w
    for r, c, ch, cls, t_on, t_off in sorted(g.cells, key=lambda x: (x[0], x[1], x[4])):
        k = cls.split()
        body = html.escape(ch)
        if ch in BOX:
            k.append(BOX[ch])
            body = ""
        elif wide(ch):
            k.append("tm-w")
        st = f"left:{c * CW}px;top:{TOP + r * CH}px;--d:{t_on:.2f}s"
        if t_off is not None:
            k.append("tm-o")
            st += f";--x:{t_off:.2f}s"
        ca = f' class="{" ".join(k)}"' if k else ""
        out.append(f'<i{ca} style="{st}">{body}</i>')
    out.append("</div>")
    (HERE / "tm.html").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"tm.html：{len(g.cells)} 個字，動態 {total:.1f} 秒，字型 {n400 + n700} bytes")
    print(g.text())


if __name__ == "__main__":
    main()
