"""字元格的共用工具：gen_as.py（ASCII 字元圖）與 gen_tm.py（終端機畫面）都用。

整頁是一張等寬字元格。每個字記下位置、樣式、出現的時間（--d）與消失的時間（--x，舊層才有）；
同一層不許兩個字疊在同一格，寫出格子外也會報錯。
"""
import base64
import io
import pathlib
import unicodedata

from fontTools import subset
from fontTools.ttLib import TTCollection

FONT_DIR = pathlib.Path("/usr/share/fonts/opentype/noto")
FACE = "Noto Sans Mono CJK TC"      # SIL Open Font License 1.1


def wide(ch):
    return unicodedata.east_asian_width(ch) in ("W", "F")


def width(s):
    return sum(2 if wide(c) else 1 for c in s)


class Grid:
    def __init__(self, cols, rows):
        self.cols, self.rows = cols, rows
        self.cells = []            # (row, col, ch, cls, t_on, t_off)
        self.used = {}

    def _claim(self, layer, r, c, ch):
        for k in range(2 if wide(ch) else 1):
            key = (layer, r, c + k)
            assert key not in self.used, f"疊字：列 {r} 欄 {c + k} 已有 {self.used[key]!r}，又要放 {ch!r}"
            assert 0 <= r < self.rows and 0 <= c + k < self.cols, f"出格：{r},{c + k} {ch!r}"
            self.used[key] = ch

    def put(self, r, c, s, cls="", t=0.0, dt=0.0, layer="n", off=None):
        """從 (r, c) 往右寫一串字；空白只佔位置。回傳寫完的時間。"""
        for ch in s:
            if ch != " ":
                self._claim(layer, r, c, ch)
                self.cells.append((r, c, ch, cls, t, off))
                t += dt
            c += 2 if wide(ch) else 1
        return t

    def trace(self, pts, cls="", t=0.0, dt=0.0, layer="n", off=None):
        """照給定的順序一個字一個字畫。pts 是 (r, c, ch)；off 可以是對應的時間清單。"""
        for i, (r, c, ch) in enumerate(pts):
            if ch == " ":
                continue
            self._claim(layer, r, c, ch)
            self.cells.append((r, c, ch, cls, t, off[i] if off else None))
            t += dt
        return t

    def text(self):
        """純文字版，核對每一列用（只含最後留在畫面上的字）。"""
        txt = [[" "] * self.cols for _ in range(self.rows)]
        for r, c, ch, cls, t_on, t_off in self.cells:
            if t_off is None:
                txt[r][c] = ch
                if wide(ch):
                    txt[r][c + 1] = ""
        return "\n".join("".join(row).rstrip() for row in txt)


def row_pts(r, c, s):
    out = []
    for ch in s:
        out.append((r, c, ch))
        c += 2 if wide(ch) else 1
    return out


def font_uri(weight, chars):
    """把用到的字做成子集，回傳 data URI 與位元組數。"""
    name = "Bold" if weight == 700 else "Regular"
    col = TTCollection(str(FONT_DIR / f"NotoSansCJK-{name}.ttc"))
    face = next(f for f in col.fonts if f["name"].getDebugName(1) == FACE)
    opt = subset.Options()
    opt.flavor = "woff2"
    opt.layout_features = []
    opt.name_IDs = [0, 1, 2, 13, 14]
    sub = subset.Subsetter(opt)
    sub.populate(text=chars)
    sub.subset(face)
    buf = io.BytesIO()
    face.flavor = "woff2"
    face.save(buf)
    return "data:font/woff2;base64," + base64.b64encode(buf.getvalue()).decode(), len(buf.getvalue())
