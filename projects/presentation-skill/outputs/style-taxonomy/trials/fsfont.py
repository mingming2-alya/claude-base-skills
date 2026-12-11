"""fontsource 分塊字型的共用工具（Apple 驗證頁起用；手繪頁的 hbfont.py 是同一個做法的單一字型版）。

fontsource 把中文字型切成上百塊、每塊一個 unicode-range。這裡只挑頁面用到的字所在的那幾塊，把 woff2 原檔包進頁面
（瀏覽器照 unicode-range 自己挑），不需要 fonttools／brotli。量字寬、在 PIL 裡畫預覽時，用同一塊的 woff 解成 sfnt。
字型檔不放進 repo，執行前先下載（例）：
  mkdir -p /tmp/fonts/ap && cd /tmp/fonts/ap && npm pack @fontsource/geist-sans @fontsource/noto-sans-tc \
    && for f in *.tgz; do d=${f%.tgz}; mkdir -p $d && tar xzf $f -C $d; done
"""
import base64
import glob
import pathlib
import re
import struct
import zlib

from PIL import ImageFont


def _ranges(s):
    out = []
    for part in s.split(","):
        part = part.strip().replace("U+", "").replace("u+", "")
        if not part:
            continue
        a, _, b = part.partition("-")
        out.append((int(a, 16), int(b or a, 16)))
    return out


def woff_to_sfnt(data):
    sig, flavor, length, num = struct.unpack(">4s4sLH", data[:14])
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


class Family:
    """一個 fontsource 套件裡的一個字族。cover：這個字族負責哪些字（None＝看分塊的 unicode-range）。"""

    def __init__(self, name, pkg_glob, cover=None, cache="/tmp/fonts/sfnt"):
        hits = sorted(glob.glob(pkg_glob))
        assert hits, f"找不到字型套件：{pkg_glob}（下載方式見 fsfont.py 檔頭）"
        self.name, self.pkg, self.cover = name, pathlib.Path(hits[-1]), cover
        self.cache = pathlib.Path(cache)
        self.chunks = {}          # weight -> [(woff2 檔名, unicode-range 字串, ranges)]
        self.used = {}            # weight -> set(字)
        self._pil = {}

    def _load(self, w):
        if w not in self.chunks:
            css = (self.pkg / f"{w}.css").read_text()
            out = []
            for m in re.finditer(r"@font-face\s*{(.*?)}", css, re.S):
                body = m.group(1)
                if "font-style: italic" in body:
                    continue
                f = re.search(r"url\(\./files/([^)]+\.woff2)\)", body).group(1)
                ur = re.search(r"unicode-range:\s*([^;]+);", body)
                ur = ur.group(1).strip() if ur else (self.cover or "U+0000-00FF")
                out.append((f, ur, _ranges(ur)))
            self.chunks[w] = out
        return self.chunks[w]

    def covers(self, ch):
        c = ord(ch)
        if self.cover is not None:
            return any(a <= c <= b for a, b in _ranges(self.cover))
        return self.chunk_of(ch, 400) is not None

    def chunk_of(self, ch, w):
        c = ord(ch)
        for f, ur, rs in self._load(w):
            if any(a <= c <= b for a, b in rs):
                return f, ur
        return None

    def use(self, text, w):
        self.used.setdefault(w, set()).update(ch for ch in text if not ch.isspace())

    def pil(self, ch, w, size):
        hit = self.chunk_of(ch, w)
        assert hit, f"{self.name} {w} 沒有這個字：{ch!r}"
        key = (hit[0], size)
        if key not in self._pil:
            self.cache.mkdir(parents=True, exist_ok=True)
            ttf = self.cache / hit[0].replace(".woff2", ".ttf")
            if not ttf.exists():
                ttf.write_bytes(woff_to_sfnt((self.pkg / "files" / hit[0].replace(".woff2", ".woff")).read_bytes()))
            self._pil[key] = ImageFont.truetype(str(ttf), size)
        return self._pil[key]

    def face_css(self):
        rules, nbytes = [], 0
        for w, chars in sorted(self.used.items()):
            need = {}
            for ch in chars:
                if self.cover is not None and not self.covers(ch):
                    continue
                hit = self.chunk_of(ch, w)
                assert hit, f"{self.name} {w} 沒有這個字：{ch!r}"
                need[hit[0]] = self.cover or hit[1]
            for f, ur in sorted(need.items()):
                raw = (self.pkg / "files" / f).read_bytes()
                nbytes += len(raw)
                rules.append('@font-face{font-family:"%s";font-weight:%s;font-display:block;src:url(data:font/woff2;base64,%s) format("woff2");unicode-range:%s}'
                             % (self.name, w, base64.b64encode(raw).decode(), ur))
        return "\n".join(rules), nbytes
