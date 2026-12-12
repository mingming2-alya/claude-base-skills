"""ASCII 驗證頁（gen_ak.py）用的字型工具：Noto Sans TC 的分塊字型（@fontsource/noto-sans-tc）。

跟 hbfont.py 一樣的做法：只挑頁面用到的字所在的那幾塊，把 woff2 原檔包進頁面（瀏覽器照 unicode-range 自己挑），
不需要 fonttools／brotli。PIL 預覽用同一塊的 woff 自己解成 sfnt。
字型檔不放進 repo，執行前先下載：
  mkdir -p /tmp/fonts/ap && cd /tmp/fonts/ap && npm pack @fontsource/noto-sans-tc && tar xzf fontsource-noto-sans-tc-*.tgz && mv package fontsource-noto-sans-tc-5.3.2/package
（目錄名照實際版本號；PKG 指到解開後的 package）
"""
import base64
import glob
import pathlib
import re

from PIL import ImageFont

from hbfont import _ranges, woff_to_sfnt

PKG = pathlib.Path(sorted(glob.glob("/tmp/fonts/ap/fontsource-noto-sans-tc-*/package"))[-1])
CACHE = pathlib.Path("/tmp/fonts/ap/sfnt")


def _chunks(weight):
    css = (PKG / f"{weight}.css").read_text()
    out = []
    for m in re.finditer(r"@font-face\s*{(.*?)}", css, re.S):
        body = m.group(1)
        f = re.search(r"url\(\./files/([^)]+\.woff2)\)", body).group(1)
        ur = re.search(r"unicode-range:\s*([^;]+);", body).group(1)
        out.append((f, ur.strip(), _ranges(ur)))
    return out


_CH = {}


def chunk_of(ch, weight):
    if weight not in _CH:
        _CH[weight] = _chunks(weight)
    c = ord(ch)
    for f, ur, rs in _CH[weight]:
        for a, b in rs:
            if a <= c <= b:
                return f, ur
    raise KeyError(f"Noto Sans TC {weight} 沒有這個字：{ch!r}")


_fonts = {}


def pil_font(ch, weight, size):
    f, _ = chunk_of(ch, weight)
    key = (f, size)
    if key not in _fonts:
        CACHE.mkdir(parents=True, exist_ok=True)
        ttf = CACHE / f.replace(".woff2", ".ttf")
        if not ttf.exists():
            ttf.write_bytes(woff_to_sfnt((PKG / "files" / f.replace(".woff2", ".woff")).read_bytes()))
        _fonts[key] = ImageFont.truetype(str(ttf), size)
    return _fonts[key]


def width(text, weight, size):
    return sum(pil_font(ch, weight, size).getlength(ch) for ch in text if ch != " ") + text.count(" ") * size * 0.26


def face_css(used, family="AkSans"):
    """used：{weight: 用到的字}。回傳 @font-face 規則與包進去的總位元組。"""
    rules, total = [], 0
    for weight, text in sorted(used.items()):
        need = {}
        for ch in set(text):
            if ch.isspace():
                continue
            f, ur = chunk_of(ch, weight)
            need[f] = ur
        for f, ur in sorted(need.items()):
            raw = (PKG / "files" / f).read_bytes()
            total += len(raw)
            rules.append('@font-face{font-family:"%s";font-weight:%d;font-display:block;src:url(data:font/woff2;base64,%s) format("woff2");unicode-range:%s}'
                         % (family, weight, base64.b64encode(raw).decode(), ur))
    return "\n".join(rules), total
