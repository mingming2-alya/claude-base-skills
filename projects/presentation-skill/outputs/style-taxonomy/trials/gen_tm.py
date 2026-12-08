#!/usr/bin/env python3
"""產生 tm.html：終端機畫面的招牌頁（2026-12-08 照標竿做法重做，並依獨立審查意見修正）。

終端機的講究（做的時候逐條對照）：
  1. 整頁是同一張字元格：137 欄 × 31 列，每格 14×34（字 28px，行高是字的 1.2 倍），深色底。
     所有的字都落在格子上，中文字佔兩格，而且都落在偶數欄（程式會檢查）：文句裡的小數目用國字
     （一台、三倍），量出來的數字才用阿拉伯數字，數字加空白要湊成偶數格。
     唯一的例外是標題：兩倍字，寬高各佔兩格。
  2. 版面是終端機分割畫面（tmux）：左右兩欄各自上下分割，分割的高度跟著內容，所以四格不等大。
     左欄是問題（發生什麼、為什麼），右欄是解法（怎麼修、修好了嗎）。最底下一列是 tmux 的狀態列，
     當作這一頁的頁尾。框線由程式一格一格畫：橫線止於直線，接點用 ┬ ├ ┤，直線止於狀態列上方。
  3. 每一格都是「一行指令、底下是輸出、最後一列結論」。層級是：結論＞輸出＞指令。
     結論整列反白（=> 開頭），是全頁最亮的東西；指令不加粗，$ 用灰色。
  4. 輸出用命令列工具本來就有的格式：長條圖、有時間與等級的紀錄、設定修改前後對照（- 與 +，
     + 的後面用 # 註解寫這一項在修哪個原因）、有表頭的對照表（數字靠右成欄）。
  5. 三個原因、三項修改、三項驗證的順序一樣：記憶體、台數、自動重啟。
  6. 顏色意思固定：紅＝失敗與錯誤；綠＝改成的設定與通過；黃＝警告；灰＝時間、指令符號、註解、
     原本的數字；亮白粗體＝輪到的窗格名稱與關鍵數字。被拿掉的設定用暗紅，不搶改成的設定。
  7. 長條用靠下的方塊（▇）：寬是整格，高是格子的八分之七，上下兩列之間留一條縫。
  8. 動態照終端機自己的節奏：窗格一開始就在，名稱是暗的，輪到哪一格那一格的名稱變亮；
     指令是人打的（一個字一個字，游標跟著走），按下 Enter 之後輸出是機器一行一行印的；
     結論晚半拍出現，每格結束停一下再換下一格。順序 1→2→3→4；跑完就靜止。

這一頁是最精緻的做法（招牌頁＝最精緻，2026-12-08 使用者決定）。簡單版可以省的：第 2 條的分割畫面與
狀態列（改成單一視窗、一到兩行指令）、游標跟著走的打字動態。不能省的：單一字元格與偶數欄、
「指令、輸出、反白結論」的層級、命令列本來就有的輸出格式、固定的顏色意思。

字型：Noto Sans Mono CJK TC（SIL Open Font License 1.1），取用到的字做成子集包在頁面裡。

執行：python3 gen_tm.py（需要 fonttools、brotli）
"""
import html
import pathlib

from chargrid import Grid, font_uri, wide, width

HERE = pathlib.Path(__file__).parent
COLS, ROWS = 137, 31
CW, CH, LEFT, TOP = 14, 34, 1, 13          # 137×14 = 1918；31×34 = 1054，上下各留 13

TITLE = "11/28 訂位當機：事後檢討"

XL, XM, XR, XE = 6, 68, 70, 130            # 左欄起點、中間的直線、右欄起點、右緣
R_TOP = 5                                  # 最上面的框線
R_STATUS = 30                              # 狀態列

BOX = {"─": "tm-bh", "│": "tm-bv", "┬": "tm-bt", "├": "tm-bl", "┤": "tm-br",
       "▇": "tm-bar", "▏": "tm-b0", "█": "tm-cur", "␣": "tm-sp"}


def build():
    g = Grid(COLS, ROWS)
    TYPE, LINE, ENTER, AFTER, REST = 0.05, 0.30, 0.30, 0.55, 1.2

    def segs(r, c, parts, t):
        """同一列一次印出來（機器印的）。parts 是 (從這一格起算的位置, 文字, 樣式)。"""
        for off, s, cls in parts:
            g.put(r, c + off, s, cls, t)
        return t + LINE

    def rjust(end, s):
        """讓文字的右緣落在 end 這一格之前。"""
        return end - width(s)

    def command(r, c, cmd, t):
        """提示符號，然後一個字一個字打指令，游標跟著走。回傳按下 Enter 之後的時間。"""
        g.put(r, c, "$", "tm-d", t)
        x = c + 2
        stops = [(x, t)]
        t += 0.35
        for ch in cmd:
            if ch != " ":
                g.put(r, x, ch, "", t)
            x += 2 if wide(ch) else 1
            stops.append((x, t))
            t += TYPE
        t += ENTER
        for i, (cx, ct) in enumerate(stops):
            end = stops[i + 1][1] if i + 1 < len(stops) else t
            g.put(r, cx, "█", "", ct, layer="cur", off=end)
        return t

    def conclude(r, c, w, txt, t):
        """結論列：整列反白，=> 開頭。"""
        t += AFTER
        used = set()
        x = c + 1
        for ch in "=> " + txt:
            if ch != " ":
                g.put(r, x, ch, "tm-inv tm-b", t)
                used.update(range(x, x + (2 if wide(ch) else 1)))
            x += 2 if wide(ch) else 1
        assert x <= c + w, f"結論太長：{txt}"
        for cc in range(c, c + w):
            if cc not in used:
                g.put(r, cc, "␣", "tm-inv", t)
        return t

    names = {}

    def pane_border(r, c0, c1, name):
        """一格的上框線，名稱夾在最左邊，跟底下的內容對齊；名稱後面空一格才接線。"""
        nx = c0 if c0 == XL else c0 + 1
        skip = set(range(c0, nx + width(name) + 1))
        for c in range(c0, c1 + 1):
            if c not in skip:
                g.cells.append((r, c, "─", "", 0.2, None))
        names[name] = (r, nx)

    def activate(name, t):
        """輪到這一格：名稱從暗變亮。"""
        r, nx = names[name]
        g.put(r, nx, name, "tm-d tm-b", 0.2, layer="o", off=t)
        g.put(r, nx, name, "tm-hi tm-b", t)

    # 版面：左欄 1、2，右欄 3、4；兩欄各自的分割高度跟著內容
    P1, P2 = R_TOP + 2, R_TOP + 16           # 左欄兩格的指令列
    P3, P4 = R_TOP + 2, R_TOP + 15           # 右欄兩格的指令列
    WL, WR = XM - 1 - XL, XE - XR + 1        # 兩欄的內容寬度
    pane_border(R_TOP, XL, XM - 1, "1 發生什麼")
    pane_border(R_TOP, XM + 1, XE, "3 怎麼修")
    pane_border(P2 - 2, XL, XM - 1, "2 為什麼")
    pane_border(P4 - 2, XM + 1, XE, "4 修好了嗎")
    for r in range(R_TOP, R_STATUS):
        ch = "┬" if r == R_TOP else "┤" if r == P2 - 2 else "├" if r == P4 - 2 else "│"
        g.cells.append((r, XM, ch, "", 0.2, None))

    t = 1.0

    # ── 1 發生什麼：每 10 分鐘失敗幾筆 ──
    r, c = P1, XL
    activate("1 發生什麼", t)
    t = command(r, c, "incident show 11/28", t + 0.3)
    t = segs(r + 1, c, [(0, "時間", "tm-d"), (8, "每 10 分鐘失敗的訂位（筆）", "tm-d")], t)
    for i, (hh, n) in enumerate([("19:50", 0), ("20:00", 240), ("20:10", 300), ("20:20", 300), ("20:30", 300), ("20:40", 120), ("20:50", 0)]):
        if n == 0:
            t = segs(r + 2 + i, c, [(0, hh, "tm-d"), (8, "▏", "tm-r"), (10, "0", "")], t)
        else:
            k = n // 10
            t = segs(r + 2 + i, c, [(0, hh, "tm-d"), (8, "▇" * k, "tm-r"), (8 + k + 1, str(n), "")], t)
    t = conclude(r + 10, c, WL, "停了 42 分鐘，1,260 筆訂位全部失敗", t)

    # ── 2 為什麼：當時的紀錄 ──
    r, c = P2, XL
    t += REST
    activate("2 為什麼", t)
    t = command(r, c, "incident log 11/28", t + 0.3)
    logs = [
        ("20:00", "資訊", "tm-d", "開放訂位，流量三倍"),
        ("20:01", "警告", "tm-y", "記憶體用到 95%"),
        ("20:02", "錯誤", "tm-r", "記憶體用完，程式停止"),
        ("20:02", "錯誤", "tm-r", "沒有別台可以接（只有一台）"),
        ("20:44", "資訊", "tm-d", "人工重啟，恢復"),
    ]
    for i, (hh, lv, lc, msg) in enumerate(logs):
        t = segs(r + 1 + i, c, [(0, hh, "tm-d"), (8, lv, lc + " tm-b"), (14, msg, "")], t)
    t = conclude(r + 7, c, WL, "記憶體不夠、只有一台、不會自己重啟", t)

    # ── 3 怎麼修：設定改了什麼，各自在修哪個原因 ──
    r, c = P3, XR
    t += REST
    activate("3 怎麼修", t)
    t = command(r, c, "incident fix 11/28", t + 0.3)
    t = segs(r + 1, c, [(0, "- 原本的設定", "tm-d"), (16, "+ 改成", "tm-d")], t)
    fixes = [("記憶體上限: 4G", "記憶體上限: 8G", "流量三倍也裝得下"),
             ("台數: 1", "台數: 2", "一台停了，另一台接"),
             ("自動重啟: 關", "自動重啟: 開", "不用等人來重啟")]
    for i, (old, new, why) in enumerate(fixes):
        t = segs(r + 2 + 2 * i, c, [(0, "-", "tm-r2"), (2, old, "tm-r2")], t)
        t = segs(r + 3 + 2 * i, c, [(0, "+", "tm-g tm-b"), (2, new, "tm-g"), (24, "#", "tm-d"), (26, why, "tm-d")], t)
    t = conclude(r + 9, c, WR, "三項修改，12/02 上線", t)

    # ── 4 修好了嗎：同樣的狀況再來一次，原本與現在 ──
    r, c = P4, XR
    t += REST
    activate("4 修好了嗎", t)
    t = command(r, c, "incident verify 11/28", t + 0.3)
    C_WAS, C_NOW, C_OK = 38, 50, 54
    t = segs(r + 1, c, [(0, "再來一次", "tm-d"), (12, "看什麼", "tm-d"), (rjust(C_WAS, "原本"), "原本", "tm-d"), (rjust(C_NOW, "現在"), "現在", "tm-d")], t)
    checks = [("三倍流量", "記憶體用量", "100%", "61%"),
              ("停一台", "失敗的訂位", "1,260 筆", "0 筆"),
              ("程式停止", "多久恢復", "42 分鐘", "8 秒")]
    for i, (what, metric, was, now) in enumerate(checks):
        t = segs(r + 2 + i, c, [(0, what, ""), (12, metric, ""), (rjust(C_WAS, was), was, "tm-d"),
                                (rjust(C_NOW, now), now, "tm-hi tm-b"), (C_OK, "通過", "tm-g tm-b")], t)
    t = conclude(r + 6, c, WR, "三項都通過；每月演練一次，12/15 開始", t)

    # 狀態列（頁尾）：這一頁屬於哪裡、資料是哪一段時間
    g.put(R_STATUS, 1, "[訂位系統]", "", 0.2)
    g.put(R_STATUS, 12, "事後檢討", "", 0.2)
    tail = "11/28 20:02-20:44"
    g.put(R_STATUS, COLS - 1 - len(tail), tail, "tm-d", 0.2)
    return g, t


CSS = """
/* 終端機畫面：整頁是一張 137×31 的字元格，每格 14×34，tmux 分割成四格加一條狀態列。內容為虛構。由 gen_tm.py 產生。 */
@font-face{font-family:"TmMono";font-weight:400;src:url(%(f400)s) format("woff2")}
@font-face{font-family:"TmMono";font-weight:700;src:url(%(f700)s) format("woff2")}
.tm{position:absolute;inset:0;background:#0F1317;color:#CBD3DA;font:400 28px/34px "TmMono",monospace;overflow:hidden;--ln:#738392}
.tm i{position:absolute;width:14px;height:34px;font-style:normal;text-align:center;white-space:pre}
.tm i.tm-w{width:28px}
.tm i.tm-b{font-weight:700}
.tm i.tm-hi{color:#FFFFFF}
.tm i.tm-d{color:#8492A0}
.tm i.tm-r{color:#FF6F66}
.tm i.tm-r2{color:#B4605C}
.tm i.tm-g{color:#5FD08C}
.tm i.tm-y{color:#F1C24B}
.tm i.tm-o{visibility:hidden}
.tm i.tm-t{color:#FFFFFF;width:28px;height:68px;font:700 56px/68px "TmMono",monospace}
.tm i.tm-t.tm-w{width:56px}
.tm i.tm-bh{background:linear-gradient(var(--ln),var(--ln)) 0 16px/100%% 2px no-repeat}
.tm i.tm-bv{background:linear-gradient(var(--ln),var(--ln)) 6px 0/2px 100%% no-repeat}
.tm i.tm-bt{background:linear-gradient(var(--ln),var(--ln)) 0 16px/100%% 2px no-repeat,linear-gradient(var(--ln),var(--ln)) 6px 16px/2px 18px no-repeat}
.tm i.tm-bl{background:linear-gradient(var(--ln),var(--ln)) 6px 0/2px 100%% no-repeat,linear-gradient(var(--ln),var(--ln)) 6px 16px/8px 2px no-repeat}
.tm i.tm-br{background:linear-gradient(var(--ln),var(--ln)) 6px 0/2px 100%% no-repeat,linear-gradient(var(--ln),var(--ln)) 0 16px/8px 2px no-repeat}
.tm i.tm-bar{width:15px;background:linear-gradient(currentColor,currentColor) 0 100%%/100%% 30px no-repeat}
.tm i.tm-b0{background:linear-gradient(currentColor,currentColor) 0 100%%/3px 30px no-repeat}
.tm i.tm-cur{background:linear-gradient(#CBD3DA,#CBD3DA) 0 100%%/100%% 30px no-repeat}
.tm i.tm-inv{width:15px;background:#D5DCE2;color:#0F1317}
.tm i.tm-inv.tm-w{width:29px}
.tm .tm-status{position:absolute;left:0;top:%(sy)spx;width:1920px;height:34px;background:#1D262E}
@keyframes tm-on{from{visibility:hidden}to{visibility:visible}}
@keyframes tm-off{from{visibility:visible}to{visibility:hidden}}
.play .tm i{animation:tm-on .01s var(--d) both}
.play .tm i.tm-o{animation:tm-on .01s var(--d) both,tm-off .01s var(--x) forwards}
"""


def main():
    g, total = build()
    text_cells = [c for c in g.cells if c[2] not in BOX]
    odd = [(r, c, ch) for r, c, ch, *_ in text_cells if wide(ch) and c % 2]
    assert not odd, f"中文字落在奇數欄：{odd[:8]}"
    chars_r = set(" ") | {c[2] for c in text_cells if "tm-b" not in c[3].split()}
    chars_b = set(" ") | {c[2] for c in text_cells if "tm-b" in c[3].split()} | set(TITLE)
    f400, n400 = font_uri(400, "".join(sorted(chars_r)))
    f700, n700 = font_uri(700, "".join(sorted(chars_b)))

    css = CSS % {"f400": f400, "f700": f700, "sy": TOP + R_STATUS * CH}
    out = ["<style>" + css + "</style>", '<div class="tm">', '<div class="tm-status"></div>']
    # 標題：兩倍字，從第 1 列、左欄起點開始；一開始就在
    c = XL
    for ch in TITLE:
        w = 4 if wide(ch) else 2
        if ch != " ":
            k = "tm-t tm-w" if wide(ch) else "tm-t"
            out.append(f'<i class="{k}" style="left:{LEFT + c * CW}px;top:{TOP + 1 * CH}px;--d:0.20s">{html.escape(ch)}</i>')
        c += w
    for r, c, ch, cls, t_on, t_off in sorted(g.cells, key=lambda x: (x[0], x[1], x[4])):
        k = cls.split()
        body = html.escape(ch)
        if ch in BOX:
            k.append(BOX[ch])
            body = ""
        elif wide(ch):
            k.append("tm-w")
        st = f"left:{LEFT + c * CW}px;top:{TOP + r * CH}px;--d:{t_on:.2f}s"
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
