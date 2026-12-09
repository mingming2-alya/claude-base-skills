#!/usr/bin/env python3
"""產生 as.html：拆解製圖・ASCII 字元圖的招牌頁（2026-12-08 照標竿做法重做，並依獨立審查意見修正）。

字元圖的講究（做的時候逐條對照）：
  1. 整頁是同一張字元格：147 欄 × 36 列，每格 13×30（字 26px）。所有的字與線都落在格子上。
     中文字佔兩格，而且都落在偶數欄：單獨一個數字用全形（１、２），兩位數用兩個半形（12）。
     唯一的例外是標題：三倍字，寬高各佔三格，仍然對齊格線。
  2. 線只用鍵盤打得出來的字元：_ / \\ | = - # o v ( ) !。不用方框繪圖字元、不用 CSS 邊框、
     不用圖片。
  3. 實體的輪廓只用連得起來的字元（_ / \\ |）。會斷開的 - 只給引線，= 只給同一層兩台之間的連線。
  4. 立體是用斜線畫出來的：一台機器是一片薄板，上面深 3 列、正面厚 1 列（深比厚是 3 比 1）。
     每一片畫法、大小都一樣。
  5. 骨架是拆解圖：四層沿同一條直軸由上往下拉開，箭頭在軸上，表示訂位往下走；
     同一層的第二台放在右邊同一列。文字在兩側，用引線接到零件，引線都接在零件的中間那一列、
     末端用 o，文字與零件兩邊各空一格。
  6. 形狀有固定的意思：薄板＝一台機器、圓柱＝資料庫、直立的長方形＝顧客的手機；
     只畫四個角＝空位（還沒有）；上面被 # 填滿＝單點（這一層只有一台）。
  7. 強調只靠三件事：比較密的字元（#）、文字檔的記號 (!)、一個紅色。紅色只給單點那一片與那一句話。
     拿掉顏色與粗細，貼進記事本，重點還在：#、(!)、右邊的空位。
  8. 動態：圖一列一列印出來，字一個一個打，不淡入、不滑動；順序照訂位走的順序由上到下，
     每層之間停一下；全部畫完，停一拍，單點那一片才變紅、被 # 填滿；最後才畫出空位與規劃。畫完就靜止。

這一頁是最精緻的做法（招牌頁＝最精緻，2026-12-08 使用者決定）。簡單版可以省的：第 4 條的立體薄板
（改成平面的方框）與圓柱、手機的專屬形狀。不能省的：單一字元格與偶數欄、只用鍵盤字元、單一直軸的
拆解骨架與引線、空位與 # 與 (!) 的強調、逐列逐字的動態。

字型：Noto Sans Mono CJK TC（SIL Open Font License 1.1），取用到的字做成子集包在頁面裡，
半形字剛好是全形字的一半寬，測試時看到的就是使用者看到的。

執行：python3 gen_as.py（需要 fonttools、brotli）
"""
import html
import pathlib

from chargrid import Grid, font_uri, row_pts, wide, width

HERE = pathlib.Path(__file__).parent
COLS, ROWS = 147, 36
CW, CH, LEFT, TOP = 13, 30, 4, 0          # 147×13 = 1911，左右各留 4；36×30 = 1080

TITLE = "訂位系統：一筆訂位經過的四層"


def rows_of(pts):
    """把一個形狀的點照列分組（由上到下），給「一列一列印出來」用。"""
    out = {}
    for r, c, ch in pts:
        out.setdefault(r, []).append((r, c, ch))
    return [out[k] for k in sorted(out)]


def slab(r, x0, n, arrow=None):
    """一台機器（5 列）：上面深 3 列、正面厚 1 列的薄板。x0 是正面最左邊那一欄，
    n 是後緣的底線數，整片寬 n + 4。arrow 是後緣讓給箭頭的那一欄。"""
    top = [(r, x0 + 3 + i, "_") for i in range(n) if x0 + 3 + i != arrow]
    return (top
            + [(r + 1, x0 + 2, "/"), (r + 1, x0 + 2 + n, "/"), (r + 1, x0 + 3 + n, "|")]
            + [(r + 2, x0 + 1, "/"), (r + 2, x0 + 1 + n, "/"), (r + 2, x0 + 3 + n, "/")]
            + row_pts(r + 3, x0, "/" + "_" * (n - 1) + "/") + [(r + 3, x0 + 2 + n, "/")]
            + row_pts(r + 4, x0, "|" + "_" * (n - 1) + "|/"))


def slab_fill(r, x0, n):
    """薄板上面的兩列（照斜度錯開一格），給 # 填滿用。"""
    return ([(r + 1, c, "#") for c in range(x0 + 3, x0 + 2 + n)]
            + [(r + 2, c, "#") for c in range(x0 + 2, x0 + 1 + n)])


def slot(r, x0, n):
    """空位：同一片薄板，只畫四個角。"""
    return (row_pts(r, x0 + 3, "__") + row_pts(r, x0 + 1 + n, "__")
            + [(r + 1, x0 + 2, "/"), (r + 1, x0 + 2 + n, "/")]
            + row_pts(r + 3, x0, "/_") + row_pts(r + 3, x0 + n - 1, "_/")
            + row_pts(r + 4, x0, "|_") + row_pts(r + 4, x0 + n - 1, "_|"))


def drum(r, x0, w, arrow=None):
    """資料庫（5 列）：圓柱，柱身 2 列。"""
    top = [(r, c, "_") for c in range(x0 + 2, x0 + w - 2) if c != arrow]
    return (top
            + [(r + 1, x0 + 1, "/"), (r + 1, x0 + w - 2, "\\")]
            + row_pts(r + 2, x0, "|\\" + "_" * (w - 4) + "/|")
            + [(r + 3, x0, "|"), (r + 3, x0 + w - 1, "|")]
            + row_pts(r + 4, x0 + 1, "\\" + "_" * (w - 4) + "/"))


def phone(r, x0, w):
    """顧客的手機（5 列）：直立的長方形，下面一顆按鍵。"""
    return ([(r, c, "_") for c in range(x0 + 1, x0 + w - 1)]
            + [(r + i, x0, "|") for i in (1, 2, 3)] + [(r + i, x0 + w - 1, "|") for i in (1, 2, 3)]
            + [(r + 3, x0 + w // 2, "o")]
            + row_pts(r + 4, x0, "|" + "_" * (w - 2) + "|"))


def build():
    g = Grid(COLS, ROWS)
    N = 26                        # 薄板後緣的底線數；整片寬 N + 4 = 30
    SW = N + 4
    XA, XB = 36, 72               # 軸上那一台、右邊第二台的正面左緣
    AX = XA + 14                  # 軸（箭頭）所在的欄
    LX = 10                       # 左邊文字的起點
    NX = XB + SW + 12             # 右邊文字的起點
    RA, RB, RC, RD = 7, 14, 21, 28
    ROW, T = 0.10, 0.055          # 圖每印一列、字每打一個的秒數
    PAUSE = 0.5                   # 每層之間停一下
    LN = "as-b"                   # 畫圖的線用粗體；引線、連線、說明用細體

    def draw(pts, cls, t, layer="n", off=None):
        """一列一列印出來。"""
        for row in rows_of(pts):
            g.trace(row, cls, t, 0.0, layer=layer, off=[off] * len(row) if off is not None else None)
            t += ROW
        return t

    def lead_left(r, name, x_part, t):
        """左邊的引線：從零件的左緣往左拉到名稱。兩邊各空一格，零件那一端用 o。"""
        x1 = LX + width(name) + 1
        pts = [(r, x_part - 2, "o")] + [(r, c, "-") for c in range(x_part - 3, x1 - 1, -1)]
        return g.trace(pts, "", t, 0.012)

    def lead_right(r, x_part, t):
        """右邊的引線：從零件的右緣往右拉到說明。"""
        pts = [(r, x_part + 2, "o")] + [(r, c, "-") for c in range(x_part + 3, NX - 1)]
        return g.trace(pts, "", t, 0.012)

    def label(r, name, role, count, t):
        t = g.put(r, LX, name, "as-b", t + 0.05, T)
        t = g.put(r + 1, LX, role, "", t + 0.1, T)
        if count:
            t = g.put(r + 2, LX, count, "", t + 0.1, T)
        return t

    def axis(r_from, r_to, t):
        """軸上的箭頭：從上一層的底往下，箭頭嵌在下一層的後緣裡。"""
        pts = [(r, AX, "|") for r in range(r_from, r_to)] + [(r_to, AX, "v")]
        return g.trace(pts, LN, t, 0.09)

    t = 0.3 + len(TITLE) * 0.06 + 0.5

    # 第一層：手機 App（顧客的，不在我們的機房裡）
    PW = 9
    PX = AX - PW // 2
    t = draw(phone(RA, PX, PW), LN, t)
    t = lead_left(RA + 2, "手機 App", PX, t + 0.05)
    t = label(RA + 2, "手機 App", "顧客下單", None, t)

    # 第二層：API 閘道，２台
    t = axis(RA + 5, RB, t + PAUSE)
    t = draw(slab(RB, XA, N, arrow=AX), LN, t + 0.05)
    t = lead_left(RB + 2, "API 閘道", XA + 1, t + 0.05)
    t = label(RB + 2, "API 閘道", "驗證與限流", "共２台", t)
    t = g.put(RB + 3, XA + N + 4, "=====", "", t + 0.15, 0.03)
    t = draw(slab(RB, XB, N), LN, t + 0.05)
    t = lead_right(RB + 2, XB + N + 3, t + 0.05)
    t = g.put(RB + 2, NX, "另１台：停１台照常", "", t + 0.05, T)

    # 第三層：訂位服務，只有１台。先照一般的畫（舊層），之後變紅。
    t = axis(RB + 5, RC, t + PAUSE)
    t3 = t + 0.05
    body = slab(RC, XA, N, arrow=AX)
    t = t3 + 5 * ROW
    t = lead_left(RC + 2, "訂位服務", XA + 1, t + 0.05)
    t = g.put(RC + 2, LX, "訂位服務", "as-b", t + 0.05, T)
    t = g.put(RC + 3, LX, "排座位", "", t + 0.1, T)
    WARN = "只有１台，一停全停"
    t_warn = t + 0.1
    t = t_warn + len(WARN) * T

    # 第四層：資料庫，２台（主、備）
    t = axis(RC + 5, RD, t + PAUSE)
    t = draw(drum(RD, XA, SW, arrow=AX), LN, t + 0.05)
    t = g.put(RD + 3, XA + SW // 2 - 1, "主", "as-b", t, 0.0)
    t = lead_left(RD + 2, "資料庫", XA, t + 0.05)
    t = label(RD + 2, "資料庫", "存訂位", "共２台", t)
    t = g.put(RD + 3, XA + SW + 1, "====", "", t + 0.15, 0.03)
    t = draw(drum(RD, XB, SW), LN, t + 0.05)
    t = g.put(RD + 3, XB + SW // 2 - 1, "備", "as-b", t, 0.0)
    t = lead_right(RD + 2, XB + SW - 1, t + 0.05)
    t = g.put(RD + 2, NX, "備機：主機停就接手", "", t + 0.05, T)

    # 重點：停一拍，單點那一片變紅、上面被 # 填滿；那一句話變紅，前面加 (!)
    th = t + 1.0
    for i, row in enumerate(rows_of(body)):
        g.trace(row, LN, t3 + i * ROW, 0.0, layer="o", off=[th + i * ROW] * len(row))
        g.trace(row, "as-r as-b", th + i * ROW, 0.0)
    t = th + 5 * ROW
    t = g.trace(slab_fill(RC, XA, N), "as-r as-b", t + 0.1, 0.022)
    g.put(RC + 4, LX, WARN, "", t_warn, T, layer="o", off=t + 0.15)
    g.put(RC + 4, LX, WARN, "as-r as-b", t + 0.15, 0.0)
    t = g.put(RC + 4, LX - 4, "(!)", "as-r as-b", t + 0.15, 0.0) + 0.3

    # 規劃：右邊的空位，12 月補上
    t = draw(slot(RC, XB, N), "", t + 0.7)
    t = lead_right(RC + 2, XB + N + 3, t + 0.05)
    t = g.put(RC + 2, NX, "空位：12月補第２台", "", t + 0.05, T)
    return g, t


CSS = """
/* 拆解製圖・ASCII 字元圖：整頁是一張 147×36 的字元格，每格 13×30。內容為虛構。由 gen_as.py 產生。 */
@font-face{font-family:"AsMono";font-weight:400;src:url(%(f400)s) format("woff2")}
@font-face{font-family:"AsMono";font-weight:700;src:url(%(f700)s) format("woff2")}
.as{position:absolute;inset:0;background:#F5F2E8;color:#1C1B19;font:400 26px/30px "AsMono",monospace;overflow:hidden}
.as i{position:absolute;width:13px;height:30px;font-style:normal;text-align:center;white-space:pre}
.as i.as-w{width:26px}
.as i.as-b{font-weight:700}
.as i.as-r{color:#B4281F}
.as i.as-o{visibility:hidden}
.as i.as-t{width:78px;height:90px;font:700 78px/90px "AsMono",monospace}
@keyframes as-on{from{visibility:hidden}to{visibility:visible}}
@keyframes as-off{from{visibility:visible}to{visibility:hidden}}
.play .as i{animation:as-on .01s var(--d) both}
.play .as i.as-o{animation:as-on .01s var(--d) both,as-off .01s var(--x) forwards}
"""


def main():
    g, total = build()
    # 中文字都要落在偶數欄（講究 1）
    odd = [(r, c, ch) for r, c, ch, *_ in g.cells if wide(ch) and c % 2]
    assert not odd, f"中文字落在奇數欄：{odd[:5]}"
    chars_r = set(" ") | {c[2] for c in g.cells if "as-b" not in c[3].split()}
    chars_b = set(" ") | {c[2] for c in g.cells if "as-b" in c[3].split()} | set(TITLE)
    f400, n400 = font_uri(400, "".join(sorted(chars_r)))
    f700, n700 = font_uri(700, "".join(sorted(chars_b)))

    out = ["<style>" + CSS % {"f400": f400, "f700": f700} + "</style>", '<div class="as">']
    # 標題：三倍字，寬高各佔三格，從第 2 列、第 10 欄開始
    c = 10
    for i, ch in enumerate(TITLE):
        out.append(f'<i class="as-t" style="left:{LEFT + c * CW}px;top:{TOP + 2 * CH}px;--d:{0.3 + i * 0.06:.2f}s">{html.escape(ch)}</i>')
        c += 6
    for r, c, ch, cls, t_on, t_off in sorted(g.cells, key=lambda x: (x[0], x[1], x[4])):
        k = cls.split()
        if wide(ch):
            k.append("as-w")
        st = f"left:{LEFT + c * CW}px;top:{TOP + r * CH}px;--d:{t_on:.2f}s"
        if t_off is not None:
            k.append("as-o")
            st += f";--x:{t_off:.2f}s"
        ca = f' class="{" ".join(k)}"' if k else ""
        out.append(f'<i{ca} style="{st}">{html.escape(ch)}</i>')
    out.append("</div>")
    (HERE / "as.html").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"as.html：{len(g.cells)} 個字，動態 {total:.1f} 秒，字型 {n400 + n700} bytes")
    print(g.text())


if __name__ == "__main__":
    main()
