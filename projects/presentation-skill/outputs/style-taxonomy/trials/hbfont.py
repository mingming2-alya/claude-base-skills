"""手繪（黑板粉筆）招牌頁用的字型工具：芫荽 Iansui 的分塊字型。

@fontsource/iansui 把字型切成上百塊（每塊一個 unicode-range）。這裡只挑頁面用到的字所在的那幾塊，
把 woff2 原檔包進頁面（瀏覽器照 unicode-range 自己挑），不需要 fonttools／brotli。
量字寬與在 PIL 裡畫預覽時，用同一塊的 woff 自己解成 sfnt（woff 只是每個表各自 zlib 壓縮）。
字型檔不放進 repo，執行前先下載：
  mkdir -p /tmp/fonts/iansui && cd /tmp/fonts/iansui && npm pack @fontsource/iansui && tar xzf fontsource-iansui-*.tgz
"""
import base64
import pathlib
import re
import struct
import zlib

from PIL import ImageFont

PKG = pathlib.Path("/tmp/fonts/iansui/package")
CACHE = pathlib.Path("/tmp/fonts/iansui/sfnt")


def _ranges(s):
    out = []
    for part in s.split(","):
        part = part.strip().replace("U+", "").replace("u+", "")
        if "-" in part:
            a, b = part.split("-")
            out.append((int(a, 16), int(b, 16)))
        else:
            out.append((int(part, 16), int(part, 16)))
    return out


def _chunks():
    css = (PKG / "index.css").read_text()
    out = []
    for m in re.finditer(r"@font-face\s*{(.*?)}", css, re.S):
        body = m.group(1)
        f = re.search(r"url\(\./files/([^)]+\.woff2)\)", body).group(1)
        ur = re.search(r"unicode-range:\s*([^;]+);", body).group(1)
        out.append((f, ur.strip(), _ranges(ur)))
    return out


CHUNKS = _chunks()


def chunk_of(ch):
    c = ord(ch)
    for f, ur, rs in CHUNKS:
        for a, b in rs:
            if a <= c <= b:
                return f, ur
    return None, None


def woff_to_sfnt(data):
    (sig, flavor, length, num, _, total, *_rest) = struct.unpack(">4s4sLHHL", data[:20]) + (0,)
    assert sig == b"wOFF"
    entries = []
    for i in range(num):
        tag, off, clen, olen, ck = struct.unpack(">4sLLLL", data[44 + 20 * i: 64 + 20 * i])
        raw = data[off: off + clen]
        if clen < olen:
            raw = zlib.decompress(raw)
        entries.append((tag, ck, raw))
    es = 1
    while (1 << (es + 1)) <= num:
        es += 1
    sr = (1 << es) * 16
    head = struct.pack(">4sHHHH", flavor, num, sr, es, num * 16 - sr)
    off = 12 + 16 * num
    recs, body = b"", b""
    for tag, ck, raw in sorted(entries):
        recs += struct.pack(">4sLLL", tag, ck, off + len(body), len(raw))
        body += raw + b"\0" * ((4 - len(raw) % 4) % 4)
    return head + recs + body


_fonts = {}


def pil_font(chunk_woff2, size):
    key = (chunk_woff2, size)
    if key not in _fonts:
        CACHE.mkdir(parents=True, exist_ok=True)
        ttf = CACHE / chunk_woff2.replace(".woff2", ".ttf")
        if not ttf.exists():
            ttf.write_bytes(woff_to_sfnt((PKG / "files" / chunk_woff2.replace(".woff2", ".woff")).read_bytes()))
        _fonts[key] = ImageFont.truetype(str(ttf), size)
    return _fonts[key]


def char_font(ch, size):
    f, _ = chunk_of(ch)
    if f is None:
        raise KeyError(f"芫荽沒有這個字：{ch!r}")
    return pil_font(f, size)


def width(text, size, track=0.0):
    """字串的寬（px）：逐字加總字寬，加上字距。"""
    w = 0.0
    for ch in text:
        w += char_font(ch, size).getlength(ch) + track
    return w - (track if text else 0)


def metrics(size):
    f = char_font("的", size)
    return f.getmetrics()      # (ascent, descent)


def face_css(text, family="HbChalk"):
    """頁面用到的字所在的分塊，包成 @font-face（woff2 原檔、各自的 unicode-range）。"""
    need = {}
    for ch in set(text):
        if ch.isspace():
            continue
        f, ur = chunk_of(ch)
        if f is None:
            raise KeyError(f"芫荽沒有這個字：{ch!r}")
        need[f] = ur
    rules = []
    for f, ur in sorted(need.items()):
        b = base64.b64encode((PKG / "files" / f).read_bytes()).decode()
        rules.append('@font-face{font-family:"%s";font-weight:400;font-display:block;src:url(data:font/woff2;base64,%s) format("woff2");unicode-range:%s}'
                     % (family, b, ur))
    return "\n".join(rules), len(need)
