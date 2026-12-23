"""Make deck.html a real single file: subset + embed fonts, inline local images referenced from CSS.

Used by assemble.py. Nothing here silently swaps a font: whatever could not be embedded comes back
in `missing` with the reason, and assemble.py reports it and exits non-zero.

Font lookup order for every `@fonts family=...` request:
  1. a family the deck already declares in its own @font-face (deck.css) is left to the author
  2. npm: @fontsource/<family>, cached in ~/.cache/deck-architect/fonts (DECK_FONT_CACHE overrides)
  3. Google Fonts css2, for families npm does not carry or machines without npm
"""
import base64
import hashlib
import io
import json
import mimetypes
import os
import re
import shutil
import subprocess
import tarfile
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(os.environ.get("DECK_FONT_CACHE") or Path.home() / ".cache" / "deck-architect" / "fonts")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
FONT_EXTS = (".woff2", ".woff", ".ttf", ".otf")
# Digits, Latin letters and common marks are always kept: counters and live controls write new text at runtime.
ALWAYS = {chr(c) for c in range(0x20, 0x7F)} | set("，。、；：？！…—–−×÷±→←↑↓·「」『』（）％℃°")

FACE_RE = re.compile(r"@font-face\s*\{(.*?)\}", re.S)
FAMILY_RE = re.compile(r"font-family\s*:\s*(['\"]?)([^;'\"}]+)\1", re.I)
REMOTE_FONT_IMPORT_RE = re.compile(r"@import\s+(?:url\()?\s*['\"]?https?://fonts\.(?:googleapis|gstatic)\.com[^;]*;", re.I)
REMOTE_FONT_LINK_RE = re.compile(r"<link\b[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>", re.I)


# ----------------------------------------------------------------------------- font requests
def parse_specs(specs):
    """['family=Noto+Sans+TC:wght@400;700', ...] -> {family: {(style, weight), ...}}"""
    out = {}
    for spec in specs:
        name, _, axes = spec.removeprefix("family=").partition(":")
        fam = urllib.parse.unquote_plus(name).strip()
        want = out.setdefault(fam, set())
        tags, _, tuples = axes.partition("@")
        tags = [t.strip() for t in tags.split(",")] if tuples else []
        for tup in tuples.split(";") if tuples else []:
            vals = dict(zip(tags, tup.split(",")))
            style = "italic" if vals.get("ital") == "1" else "normal"
            w = vals.get("wght", "400")
            if ".." in w:       # variable range: keep the static steps inside it
                lo, hi = (int(float(x)) for x in w.split(".."))
                want |= {(style, x) for x in range(100, 1000, 100) if lo <= x <= hi}
            else:
                want.add((style, int(float(w))))
        if not want:
            want.add(("normal", 400))
    return out


def own_families(css):
    """Families the deck embeds or ships by itself through @font-face."""
    return {m2.group(2).strip().lower() for m in FACE_RE.finditer(css) if (m2 := FAMILY_RE.search(m.group(1)))}


def _ranges(face):
    m = re.search(r"unicode-range\s*:\s*([^;}]+)", face, re.I)
    if not m:
        return None
    out = []
    for part in m.group(1).split(","):
        a, _, b = part.strip()[2:].partition("-")
        if "?" in a:
            a, b = a.replace("?", "0"), a.replace("?", "F")
        out.append((int(a, 16), int(b or a, 16)))
    return out


def _covered(chars, ranges):
    return set(chars) if ranges is None else {c for c in chars if any(lo <= ord(c) <= hi for lo, hi in ranges)}


# ----------------------------------------------------------------------------- where font files come from
def _npm_package(family):
    slug = re.sub(r"[^a-z0-9]+", "-", family.lower()).strip("-")
    dest = CACHE / "npm" / slug
    if (dest / "package" / "package.json").is_file():
        return dest / "package"
    npm = shutil.which("npm")     # npm.cmd on Windows: must be called by its full path
    if not npm:
        raise RuntimeError("這台機器沒有 npm")
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([npm, "pack", f"@fontsource/{slug}", "--silent", "--pack-destination", tmp],
                           capture_output=True, text=True, timeout=300, cwd=tmp)
        tgz = next(Path(tmp).glob("*.tgz"), None)
        if r.returncode or tgz is None:
            raise RuntimeError(f"npm 上抓不到 @fontsource/{slug}")
        part = dest.with_name(f"{slug}.part{os.getpid()}")
        part.mkdir(parents=True, exist_ok=True)
        with tarfile.open(tgz) as tf:
            keep = [m for m in tf.getmembers() if m.isfile() and (
                m.name.endswith(".woff2") or re.fullmatch(r"package/(\d{3}(-italic)?\.css|package\.json|LICENSE)", m.name))]
            tf.extractall(part, members=keep, filter="data")
        shutil.rmtree(dest, ignore_errors=True)
        part.rename(dest)
    return dest / "package"


def _npm_faces(family, style, weight):
    pkg = _npm_package(family)
    css = pkg / f"{weight}{'-italic' if style == 'italic' else ''}.css"
    if not css.is_file():
        return None
    faces = []
    for m in FACE_RE.finditer(css.read_text(encoding="utf-8")):
        u = re.search(r"url\(\./files/([^)]+\.woff2)\)", m.group(1))
        if u:
            faces.append((_ranges(m.group(1)), pkg / "files" / u.group(1)))
    return faces


def _get(url):
    key = CACHE / "web" / hashlib.sha256(url.encode()).hexdigest()
    if key.is_file():
        return key
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as r:
        data = r.read()
    key.parent.mkdir(parents=True, exist_ok=True)
    key.write_bytes(data)
    return key


def _google_faces(family, style, weight):
    axis = f"ital,wght@1,{weight}" if style == "italic" else f"wght@{weight}"
    css = _get(f"https://fonts.googleapis.com/css2?family={urllib.parse.quote_plus(family)}:{axis}").read_text(encoding="utf-8")
    return [(_ranges(m.group(1)), u.group(1)) for m in FACE_RE.finditer(css)
            if (u := re.search(r"url\((https://[^)]+)\)", m.group(1)))]


def _faces(family, style, weight):
    """-> (source name, [(ranges, path or url)]); raises RuntimeError with a readable reason."""
    why = []
    try:
        faces = _npm_faces(family, style, weight)
        if faces:
            return "npm", faces
        why.append(f"npm 套件裡沒有 {weight} 這個字重")
    except (RuntimeError, OSError, subprocess.SubprocessError, tarfile.TarError) as e:
        why.append(str(e))
    try:
        faces = _google_faces(family, style, weight)
        if faces:
            return "google", faces
        why.append("Google Fonts 沒有回傳字型")
    except (OSError, ValueError) as e:
        why.append(f"Google Fonts 連不上（{e}）")
    raise RuntimeError("；".join(why))


# ----------------------------------------------------------------------------- subsetting
def subset_file(path, chars):
    """Return (woff2 bytes, chars really in the font)."""
    from fontTools import subset
    from fontTools.ttLib import TTFont
    font = TTFont(path)
    have = {c for c in chars if ord(c) in (font.getBestCmap() or {})}
    if not have:
        return b"", have
    o = subset.Options()
    o.flavor = "woff2"
    o.layout_features = ["*"]      # shell.css uses halt / tnum / lnum
    o.name_IDs = [0, 13, 14]       # keep copyright and licence
    o.notdef_outline = True
    s = subset.Subsetter(o)
    s.populate(unicodes=[ord(c) for c in have])
    s.subset(font)
    font.flavor = "woff2"
    buf = io.BytesIO()
    font.save(buf)
    return buf.getvalue(), have


def _uri(data, mime):
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def embed_fonts(specs, text, skip=()):
    """-> dict(css, embedded=[(family, weights, kb, source)], missing=[(family, weight, reason)], no_glyph=set)"""
    res = {"css": "", "embedded": [], "missing": [], "no_glyph": set()}
    want = {f: w for f, w in parse_specs(specs).items() if f.lower() not in skip}
    if not want:
        return res
    try:
        import brotli  # noqa: F401
        import fontTools  # noqa: F401
    except ImportError:
        for fam, ws in want.items():
            for _, w in sorted(ws):
                res["missing"].append((fam, w, "缺少裁切字型的工具，請執行 pip install fonttools brotli"))
        return res

    chars = ALWAYS | {c for c in text if ord(c) > 0x7E and c.isprintable() and not 0xFE00 <= ord(c) <= 0xFE0F}
    covered, css = set(), []
    for fam, ws in want.items():
        done, size, src = [], 0, ""
        for style, weight in sorted(ws, key=lambda x: (x[0] != "normal", x[1])):
            try:
                src, faces = _faces(fam, style, weight)
                left, out = set(chars), []
                for ranges, ref in faces:
                    hit = _covered(left, ranges)
                    if not hit:
                        continue
                    data, have = subset_file(ref if isinstance(ref, Path) else _get(ref), hit)
                    if not have:
                        continue
                    left -= have
                    size += len(data)
                    rng = ",".join(f"U+{ord(c):X}" for c in sorted(have))
                    out.append(f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};font-display:block;"
                               f"src:url({_uri(data, 'font/woff2')}) format('woff2');unicode-range:{rng}}}")
                if not out:
                    raise RuntimeError("字型裡沒有這份簡報用到的字")
            except Exception as e:  # noqa: BLE001  every failure must be reported, never swallowed
                res["missing"].append((fam, weight, str(e) or type(e).__name__))
                continue
            covered |= chars - left
            css += out
            done.append(f"{weight}{' 斜體' if style == 'italic' else ''}")
        if done:
            res["embedded"].append((fam, done, size / 1024, src))
    if css:
        res["no_glyph"] = {c for c in chars - covered - ALWAYS}
        names = "、".join(f for f, *_ in res["embedded"])
        res["css"] = f"/* 內嵌字型（只留用到的字）：{names}。授權見各字型，多為 SIL OFL 1.1 */\n" + "\n".join(css)
    return res


# ----------------------------------------------------------------------------- local files referenced from CSS / markup
CSS_URL_RE = re.compile(r"/\*.*?\*/|url\(\s*(['\"]?)([^'\")]+)\1\s*\)", re.S)
STYLE_ATTR_RE = re.compile(r"(\bstyle=)(\"[^\"]*\"|'[^']*')", re.I)
SVG_IMAGE_RE = re.compile(r"(<image\b[^>]*?\b(?:xlink:)?href=[\"'])([^\"']+)([\"'])", re.I)
REMOTE = ("data:", "http:", "https:", "//", "#", "blob:", "about:")
TOKEN_RE = re.compile(r"\x00A(\d+)\x00")


class LocalFiles:
    """Collects url(...) files, embeds each one once. A file used twice becomes one CSS variable."""

    def __init__(self, base_dir):
        self.base = Path(base_dir)
        self.files, self.missing = [], []

    def _find(self, ref, extra, where):
        clean = urllib.parse.unquote(ref.split("?")[0].split("#")[0])
        for b in (self.base, *extra):
            p = (Path(b) / clean).resolve()
            if p.is_file():
                return p
        if (where, ref) not in self.missing:
            self.missing.append((where, ref))
        return None

    def css(self, text, where, *extra):
        def repl(m):
            ref = (m.group(2) or "").strip()
            if not ref or ref.lower().startswith(REMOTE) or "var(" in ref:
                return m.group(0)
            p = self._find(ref, extra, where)
            if p is None:
                return m.group(0)
            if p not in self.files:
                self.files.append(p)
            return f"\x00A{self.files.index(p)}\x00"
        return CSS_URL_RE.sub(repl, text)

    def markup(self, text, where, *extra):
        text = STYLE_ATTR_RE.sub(lambda m: m.group(1) + self.css(m.group(2), where, *extra) if "url(" in m.group(2) else m.group(0), text)

        def svg(m):
            if m.group(2).lower().startswith(REMOTE):
                return m.group(0)
            p = self._find(m.group(2), extra, where)
            return m.group(0) if p is None else m.group(1) + _uri(p.read_bytes(), mimetypes.guess_type(p.name)[0] or "image/png") + m.group(3)
        return SVG_IMAGE_RE.sub(svg, text)

    def finish(self, parts, chars):
        """Replace tokens in every part. Returns (parts, css with shared variables, embedded KB)."""
        uses = {}
        for part in parts:
            for m in TOKEN_RE.finditer(part):
                uses[int(m.group(1))] = uses.get(int(m.group(1)), 0) + 1
        value, shared, kb = {}, [], 0
        for i in uses:
            p = self.files[i]
            if p.suffix.lower() in FONT_EXTS:
                data, _ = subset_file(p, ALWAYS | set(chars))
                value[i] = f"url({_uri(data, 'font/woff2')})"
            else:
                data = p.read_bytes()
                value[i] = f"url({_uri(data, mimetypes.guess_type(p.name)[0] or 'image/png')})"
                if uses[i] > 1:
                    shared.append(f"--deck-img-{i}:{value[i]}")
                    value[i] = f"var(--deck-img-{i})"
            kb += len(data) / 1024
        parts = [TOKEN_RE.sub(lambda m: value[int(m.group(1))], part) for part in parts]
        return parts, (":root{" + ";".join(shared) + "}" if shared else ""), kb


EXTERNAL_RE = re.compile(r"(?:<(?:link|script|img|iframe)\b[^>]*?(?:href|src)=[\"']|url\(\s*['\"]?)(https?://[^\"')\s]+)", re.I)


def external_refs(html_text):
    """Anything the finished file would still fetch from the network (links people click do not count)."""
    return sorted(set(EXTERNAL_RE.findall(html_text)))
