#!/usr/bin/env python3
"""Assemble a deck-architect v4 playable HTML deck or Gate 2 comparison sheet.

Usage:
  python3 assemble.py path/to/storyboard.yaml [--out deck.html] [--force] [--write-upgrade-list]
  python3 assemble.py path/to/storyboard.yaml --only 1,2        # sample pages only -> deck-samples.html
  python3 assemble.py --sheet path/to/samples_dir [--out sheet.html] [--title "風格樣張"]

Hybrid Thin-Shell + High-Freedom Canvas model:
  - Any slide with a custom HTML fragment (explicit `file:` in storyboard or auto-matched
    in `slides/<id>.html` / `slides/<NN>-*.html`) is embedded as a free-canvas slide (.slide.canvas).
  - Slides without a custom fragment (e.g., deterministic business components `status-table`,
    `pillars`, automatic `toc` pages, or quick-mode slides) are rendered by built-in components.
  - Replaceable `.asset-slot[data-slot="..."]` elements automatically swap in upgraded AI images
    or photos placed under `assets/<slot>.{png,jpg,jpeg,webp,svg}` (with optional `-dark`/`-light` suffix).
  - `<defs>` SVG IDs are automatically prefixed per slide to prevent cross-slide clipPath/filter collisions.
  - Fonts are subset to the characters used and embedded; local images in CSS url() are embedded too (embed.py).
    A font that cannot be embedded is reported as [ERROR] and the exit code is 1; it is never swapped silently.
"""
import sys
sys.dont_write_bytecode = True
if sys.platform == "win32":  # Windows (cp950) garbles Chinese output when it is piped to an agent
    for _s in (sys.stdout, sys.stderr):
        getattr(_s, "reconfigure", lambda **_: None)(encoding="utf-8", errors="replace")
import argparse
import base64
import html
import json
import mimetypes
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL_ROOT = HERE.parent
ASSETS_DIR = SKILL_ROOT / "assets"
sys.path.insert(0, str(HERE))

from deck_model import (  # noqa: E402
    AXES, EMPH_RE, FX_EFFECTS, StoryboardError, default_presenter_tools,
    listed_chapters, load, main_slides, toc_mode,
)
from embed import (  # noqa: E402
    LocalFiles, REMOTE_FONT_IMPORT_RE, REMOTE_FONT_LINK_RE, embed_fonts, external_refs, own_families,
)
from lint import lint  # noqa: E402

FONT_PRECONNECT = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
)

DEFAULT_FONTS = [
    "family=Noto+Sans+TC:wght@400;500;700;900",
    "family=Archivo:wght@700;900",
]

ASSET_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".svg")


# ----------------------------------------------------------------------------- text helpers
def esc(s):
    return html.escape(str(s if s is not None else ""))


def rich(s):
    out = esc(s)
    out = EMPH_RE.sub(lambda m: f'<mark class="em">{m.group(1)}</mark>', out)
    return out.replace("\n", "<br>")


PHRASE_SPLIT = re.compile(r'(<mark class="em">.*?</mark>|<br>)')
PHRASE_END = re.compile(r'(?<=[，、；：。！？,;!?])\s*')


def display(s):
    """rich() for large display text: break after punctuation rather than mid-word."""
    phrases, cur = [], ""
    for piece in PHRASE_SPLIT.split(rich(s)):
        if not piece:
            continue
        if piece == "<br>":
            phrases.append(cur)
            phrases.append("<br>")
            cur = ""
        elif piece.startswith("<mark"):
            cur += piece
        else:
            parts = PHRASE_END.split(piece)
            for i, part in enumerate(parts):
                cur += part
                if i < len(parts) - 1:
                    phrases.append(cur)
                    cur = ""
    phrases.append(cur)
    phrases = [x for x in phrases if x]
    if len([x for x in phrases if x != "<br>"]) < 2:
        return "".join(phrases)
    return "".join(x if x == "<br>" else f'<span class="ph">{x}</span>' for x in phrases)


CELL_NUM_RE = re.compile(r"^[-+−]?[\d][\d.,]*\s*[^\d\s]{0,3}$")
NUM_RE = re.compile(r"^(?P<pre>[^\d]*?)(?P<num>[\d][\d.,]*)(?P<post>.*)$")


def number_html(value):
    raw = str(value if value is not None else "")
    em = raw.startswith("==") and raw.endswith("==") and len(raw) > 4
    inner = raw[2:-2] if em else raw
    pair = re.match(
        r"^\s*([\d][\d.,]*)\s*([^\d\s→>-]*)\s*(?:→|->)\s*(?:==)?([\d][\d.,]*)(?:==)?\s*(.*)$",
        raw if not em else inner,
    )
    if pair:
        a, ua, b, ub = pair.groups()
        unit = lambda u: f'<span class="unit">{esc(u.strip())}</span>' if u.strip() else ""  # noqa: E731
        return (
            f'<span class="pair"><span class="num was">{esc(a)}</span>{unit(ua)}'
            f'<span class="arrow">→</span><mark class="em"><span class="num">{esc(b)}</span>{unit(ub)}</mark></span>'
        )
    m = NUM_RE.match(inner)
    if not m or EMPH_RE.search(inner):
        return rich(raw)
    post = m.group("post").strip()
    out = esc(m.group("pre")) + f'<span class="num">{esc(m.group("num"))}</span>' + (
        f'<span class="unit">{esc(post)}</span>' if post else ""
    )
    return f'<mark class="em">{out}</mark>' if em else out


def font_specs(*texts):
    """Every `family=...` request found in @fonts comments and Google Fonts links."""
    fams = []
    for txt in texts:
        for pat in (r"@fonts\s+([^\n*<>]+)", r'fonts\.googleapis\.com/css2\?([^"\'>)\s]+)'):
            for m in re.finditer(pat, txt or ""):
                for part in html.unescape(m.group(1)).strip().split("&"):
                    part = part.strip()
                    if part.startswith("family=") and part not in fams:
                        fams.append(part)
    return fams


def font_link(specs):
    return FONT_PRECONNECT + f'<link href="https://fonts.googleapis.com/css2?{"&".join(specs)}&display=swap" rel="stylesheet">'


def build_fonts(sources, text, mode="embed"):
    """-> (head html, css, report). mode: embed (default) | link (needs the network, only when asked for)."""
    joined = "\n".join(x for x in sources if x)
    own = own_families(joined)
    specs = font_specs(joined) or ([] if own else list(DEFAULT_FONTS))
    if mode == "link":
        specs = [x for x in specs if x.removeprefix("family=").split(":")[0].replace("+", " ").lower() not in own]
        return (font_link(specs) if specs else ""), "", {"mode": "link", "embedded": [], "missing": [], "no_glyph": set()}
    rep = embed_fonts(specs, text, skip=own)
    rep["mode"] = "embed"
    lost = {f for f, _, _ in rep["missing"]}
    # Whatever failed keeps its web link as a stopgap; it is still reported as an error.
    link = font_link([x for x in specs if x.removeprefix("family=").split(":")[0].replace("+", " ") in lost]) if lost else ""
    return link, rep["css"], rep


def report_fonts(rep, where=""):
    """Print what happened to the fonts. Returns True when nothing is missing."""
    if rep["mode"] == "link":
        print(f"[WARN]  {where}字型用外連（--fonts link）：沒有網路或連不上字型站的地方會換成別的字。")
        return True
    for fam, weights, kb, src in rep["embedded"]:
        print(f"字型：{fam}（{'、'.join(weights)}）已內嵌 {kb:.0f} KB，來源 {src}")
    if rep["no_glyph"]:
        print(f"[WARN]  {where}這些字在選用的字型裡都沒有，會用系統字體顯示：{''.join(sorted(rep['no_glyph']))[:60]}")
    for fam, w, why in rep["missing"]:
        print(f"[ERROR] {where}字型沒有包進檔案：{fam} {w}。{why}。"
              "處理方式：換一個抓得到的字型，或把字型檔放進 fonts/ 並在 deck.css 用 @font-face 指過去；使用者同意外連時才用 --fonts link。")
    return not rep["missing"]


# ----------------------------------------------------------------------------- motion & expansion
def motion_for(structure):
    axis = structure.get("axis", "time")
    override = structure.get("motion")
    if override in ("horizontal", "vertical", "zoom-in", "zoom-out"):
        return override
    m = AXES.get(axis, ("neutral", "horizontal"))[1]
    if m == "zoom":
        d = str(structure.get("direction", ""))
        first = re.split(r"→|->|到", d)[0] if d else ""
        return "zoom-out" if re.search(r"小|近|局部|細|個人|我", first) else "zoom-in"
    return m


def toc_shape(motion):
    return {"horizontal": "row", "vertical": "column"}.get(motion, "rings")


def expand(data):
    all_chapters = data["chapters"]
    listed = listed_chapters(data)
    ids = [c["id"] for c in listed]
    unlisted_ids = {c["id"] for c in all_chapters if isinstance(c, dict) and c.get("unlisted")}
    mode = toc_mode(data)
    use_toc = mode == "per-chapter"
    flow = main_slides(data)
    per_ch = {cid: [] for cid in ids}
    for s in flow:
        if (
            s.get("type", "content") == "content"
            and not s.get("unlisted")
            and s.get("chapter") in per_ch
            and s.get("layout") not in ("pillars", "status-table")
        ):
            per_ch[s["chapter"]].append(s)

    no_tabs_ids = {c["id"] for c in all_chapters if isinstance(c, dict) and c.get("tabs") is False}
    out, started, agenda_done = [], set(), mode != "agenda"
    for s in flow:
        t = s.get("type", "content")
        if not agenda_done and t != "cover":
            out.append({"kind": "toc", "chi": -1, "src": None})
            agenda_done = True
        if t == "content" and s.get("layout") == "pillars":
            out.append({"kind": "overview", "chi": -1, "src": s})
        elif t == "content" and s.get("layout") == "status-table":
            out.append({"kind": "status", "chi": -1, "src": s})
        elif t == "content":
            cid = s.get("chapter")
            is_unlisted = bool(s.get("unlisted") or (cid in unlisted_ids))
            if is_unlisted:
                out.append({"kind": "content", "chi": -1, "src": s, "tab": 0, "tabs": 1, "unlisted": True})
            else:
                chi = ids.index(cid) if cid in ids else -1
                if use_toc and cid in ids and cid not in started:
                    out.append({"kind": "toc", "chi": chi, "src": None})
                started.add(cid)
                siblings = per_ch.get(cid, [])
                if cid in no_tabs_ids:
                    out.append({"kind": "content", "chi": chi, "src": s, "tab": 0, "tabs": 1})
                else:
                    tab_idx = siblings.index(s) if s in siblings else 0
                    out.append({"kind": "content", "chi": chi, "src": s, "tab": tab_idx, "tabs": len(siblings)})
        else:
            rec = {"kind": t, "chi": -1, "src": s}
            if s.get("unlisted"):
                rec["unlisted"] = True
            out.append(rec)

    for s in data["slides"]:
        if isinstance(s, dict) and s.get("appendix"):
            t = s.get("type", "content")
            if t == "content" and s.get("layout") == "pillars":
                out.append({"kind": "overview", "chi": -1, "src": s, "appendix": True})
            elif t == "content":
                cid = s.get("chapter")
                out.append({
                    "kind": "content",
                    "chi": ids.index(cid) if cid in ids else -1,
                    "src": s,
                    "tab": 0,
                    "tabs": 1,
                    "appendix": True,
                })
            else:
                out.append({"kind": t, "chi": -1, "src": s, "appendix": True})
    return out


# ----------------------------------------------------------------------------- free-canvas fragment loader
DEFS_TAG_RE = re.compile(r"<defs\b[^>]*>(.*?)</defs>", re.S | re.I)
ID_ATTR_RE = re.compile(r'\bid="([^"]+)"')
STYLE_BLOCK_RE = re.compile(r"<style\b[^>]*>(.*?)</style>", re.S | re.I)
SCRIPT_BLOCK_RE = re.compile(r"<script\b[^>]*>(.*?)</script>", re.S | re.I)
BODY_RE = re.compile(r"<body\b[^>]*>(.*?)</body>", re.S | re.I)
SLIDE_OPEN_RE = re.compile(r"<(section|div)\b([^>]*\bclass=[\"'][^\"']*\bslide\b[^\"']*[\"'][^>]*)>", re.I)
AUTO_NAV_RE = re.compile(r"(<nav\b[^>]*\bdata-auto-nav\b[^>]*>)(.*?)(</nav>)", re.S | re.I)
SLOT_OPEN_RE = re.compile(r'<div\b[^>]*\bdata-slot=["\']([^"\']+)["\'][^>]*>', re.I)
DIV_TOKEN_RE = re.compile(r"<div\b|</div\s*>", re.I)
TRAIL_SLOT_COMMENT_RE = re.compile(r"\s*<!--\s*/slot\s*-->", re.I)


def find_fragment(rec, idx, base_dir):
    s = rec["src"] or {}
    if s.get("file"):
        p = (base_dir / s["file"]).resolve()
        if not p.exists():
            raise StoryboardError(f"第 {idx} 頁找不到自由編排檔案：{s['file']}")
        return p
    if rec["kind"] == "toc":
        return None
    slides_dir = base_dir / "slides"
    if not slides_dir.is_dir():
        return None
    sid = s.get("id")
    if sid:
        p = slides_dir / f"{sid}.html"
        if p.exists():
            return p
    if not rec.get("appendix"):
        for pat in (f"{idx:02d}.html", f"{idx:02d}-*.html"):
            matches = sorted(slides_dir.glob(pat))
            if matches:
                return matches[0]
    return None


def _scope_defs_ids(markup, script_code, prefix):
    """Prefix SVG <defs> IDs per slide so filters/clipPaths/gradients never collide across slides."""
    defs_ids = []
    seen = set()
    dups = set()
    for m in DEFS_TAG_RE.finditer(markup):
        for im in ID_ATTR_RE.finditer(m.group(1)):
            gid = im.group(1)
            if gid in seen:
                dups.add(gid)
            else:
                seen.add(gid)
                defs_ids.append(gid)
    if dups:
        print(f"[WARN]  {prefix}: SVG <defs> 內部有重複 id：{', '.join(sorted(dups))}（可能造成 clipPath/漸層互相覆蓋）")
    for gid in defs_ids:
        new_id = f"{prefix}_{gid}"
        esc_id = re.escape(gid)
        markup = re.sub(rf'\bid="{esc_id}"', f'id="{new_id}"', markup)
        markup = re.sub(rf'url\(#{esc_id}\)', f'url(#{new_id})', markup)
        markup = re.sub(rf'(xlink:)?href="#{esc_id}"', rf'\1href="#{new_id}"', markup)
        if script_code:
            script_code = re.sub(rf'url\(#{esc_id}\)', f'url(#{new_id})', script_code)
            script_code = re.sub(rf'(xlink:)?href="#{esc_id}"', rf'\1href="#{new_id}"', script_code)
    return markup, script_code


def _find_slot_asset(slot_name, mode, assets_dir):
    if not assets_dir.is_dir():
        return None
    candidates = []
    if mode:
        candidates.append(f"{slot_name}-{mode}")
    candidates.append(slot_name)
    for stem in candidates:
        for ext in ASSET_EXTS:
            p = assets_dir / f"{stem}{ext}"
            if p.exists():
                return p
    return None


def _replace_slots(markup, assets_dir, mode, found_slots):
    """Swap .asset-slot[data-slot] inner markup using balanced <div> scanning (no magic <!-- /slot --> needed)."""
    out = []
    pos = 0
    n = len(markup)
    while pos < n:
        m = SLOT_OPEN_RE.search(markup, pos)
        if not m:
            out.append(markup[pos:])
            break
        out.append(markup[pos:m.start()])
        open_tag = m.group(0)
        slot_name = m.group(1).strip()
        slot_mode_m = re.search(r'\bdata-mode=["\']([^"\']+)["\']', open_tag)
        smode = slot_mode_m.group(1) if slot_mode_m else mode

        # Scan forward for matching </div>
        depth = 1
        close_start = -1
        close_end = -1
        for tm in DIV_TOKEN_RE.finditer(markup, m.end()):
            tok = tm.group(0).lower()
            if tok.startswith("</"):
                depth -= 1
                if depth == 0:
                    close_start = tm.start()
                    close_end = tm.end()
                    break
            else:
                depth += 1

        if close_start == -1:
            # Unclosed <div>: preserve untouched and record as not upgraded
            found_slots.append({"slot": slot_name, "mode": smode, "upgraded": None})
            out.append(open_tag)
            pos = m.end()
            continue

        # Consume optional legacy trailing <!-- /slot --> marker
        tail_m = TRAIL_SLOT_COMMENT_RE.match(markup, close_end)
        block_end = tail_m.end() if tail_m else close_end
        close_tag = markup[close_start:close_end]

        asset = _find_slot_asset(slot_name, smode, assets_dir)
        if asset:
            mime, _ = mimetypes.guess_type(str(asset))
            mime = mime or "image/png"
            b64 = base64.b64encode(asset.read_bytes()).decode("ascii")
            img = f'<img class="slot-img" src="data:{mime};base64,{b64}" alt="">'
            out.append(f"{open_tag}{img}{close_tag}")
            found_slots.append({"slot": slot_name, "mode": smode, "upgraded": str(asset.name)})
        else:
            out.append(markup[m.start():block_end])
            found_slots.append({"slot": slot_name, "mode": smode, "upgraded": None})
        pos = block_end
    return "".join(out)


def _populate_auto_nav(markup, chapters, chi):
    if not chapters:
        return markup

    def repl(m):
        open_tag, _, close_tag = m.groups()
        items = []
        for i, c in enumerate(chapters):
            lab = esc(c["label"])
            items.append(f'<b class="on">{lab}</b>' if i == chi else f"<span>{lab}</span>")
        return open_tag + "".join(items) + close_tag

    return AUTO_NAV_RE.sub(repl, markup)


IMG_SRC_RE = re.compile(r'(<img\b[^>]*?\bsrc=")([^"]+)(")', re.I)
VIDEO_POSTER_RE = re.compile(r'(<video\b[^>]*?\bposter=")([^"]+)(")', re.I)
EXT_MEDIA_SRC_RE = re.compile(r'<(?:video|audio|source)\b[^>]*?\bsrc=["\']([^"\']+)["\']', re.I)


def _inline_local_imgs(markup, base_dir):
    """Inline relative local image files (e.g. assets/*.jpg) as base64 data URIs so deck.html is 100% standalone."""
    def repl(m):
        pre, src, post = m.groups()
        if src.startswith(("data:", "http://", "https://", "//", "#")):
            return m.group(0)
        p = (base_dir / src).resolve()
        if not p.is_file():
            return m.group(0)
        mime, _ = mimetypes.guess_type(str(p))
        mime = mime or "image/png"
        b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        return f"{pre}data:{mime};base64,{b64}{post}"

    return IMG_SRC_RE.sub(repl, markup)


def _inline_video_posters(markup, base_dir):
    """Inline relative local <video poster="..."> images so static/print frames stay offline-safe while video src stays external."""
    def repl(m):
        pre, poster, post = m.groups()
        if poster.startswith(("data:", "http://", "https://", "//", "#")):
            return m.group(0)
        p = (base_dir / poster).resolve()
        if not p.is_file():
            return m.group(0)
        mime, _ = mimetypes.guess_type(str(p))
        mime = mime or "image/png"
        b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        return f"{pre}data:{mime};base64,{b64}{post}"

    return VIDEO_POSTER_RE.sub(repl, markup)


def _check_external_media(markup, base_dir, slide_id, media_refs):
    """Keep <video>/<audio> src external (never Base64-inline large media) and warn if relative files are missing."""
    for m in EXT_MEDIA_SRC_RE.finditer(markup):
        src = m.group(1).strip()
        if not src or src.startswith(("http://", "https://", "//", "data:")):
            continue
        p = (base_dir / src).resolve()
        exists = p.is_file()
        media_refs.append({"slide": slide_id, "src": src, "exists": exists})
        if not exists:
            print(f"[WARN]  {slide_id}: 外連影音檔案不存在：{src}（請確認相對路徑與輸出 deck.html 對應）")


ANCESTOR_PREFIX_RE = re.compile(r"^((?:html|body|#stage|#viewport)[^\s>+~]*)\s+(.+)$", re.I | re.S)
SHELL_GLOBAL_RE = re.compile(r"^(?:html|body|#stage|#viewport|#nav|#tabs|#ctrl-bar|#notes|#curtain|#toast|#deck-[\w-]+)\b", re.I)


def _scope_selector_list(sel_text, slide_id):
    """Scope a CSS selector list to [data-slide-scope="slide_id"] (0,1,0 specificity).

    Using an attribute scope instead of #s-N keeps Layer 2 module state classes uncrushed,
    preserves full styling inside Grid Overview / Lightbox clones (which strip DOM IDs),
    and prevents bare selectors (.card, h2) from leaking across parallel-authored slides.
    """
    scope_sel = f'[data-slide-scope="{slide_id}"]'
    lead_prefix = []
    pos = 0
    while pos < len(sel_text):
        ws_m = re.match(r"\s+", sel_text[pos:])
        if ws_m:
            lead_prefix.append(ws_m.group(0))
            pos += ws_m.end()
            continue
        if sel_text.startswith("/*", pos):
            end_c = sel_text.find("*/", pos + 2)
            end_c = len(sel_text) if end_c == -1 else end_c + 2
            lead_prefix.append(sel_text[pos:end_c])
            pos = end_c
            continue
        break
    prefix_str = "".join(lead_prefix)
    clean_sel = re.sub(r"/\*.*?\*/", " ", sel_text[pos:], flags=re.S)

    parts, buf, depth_p, depth_b = [], [], 0, 0
    for ch in clean_sel:
        if ch == "(":
            depth_p += 1
        elif ch == ")":
            depth_p = max(0, depth_p - 1)
        elif ch == "[":
            depth_b += 1
        elif ch == "]":
            depth_b = max(0, depth_b - 1)
        if ch == "," and depth_p == 0 and depth_b == 0:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf))

    out, seen_norm = [], set()
    for raw_sel in parts:
        s = raw_sel.strip()
        if not s:
            continue
        if re.fullmatch(r'\.slide(?:\.[\w-]+|\[[^\]]+\]|:[a-z-]+(?:\([^)]*\))?)*', s):
            s = re.sub(r'(?<![\w-])\.slide(?![\w-])', f'.slide{scope_sel}', s)
        else:
            s = re.sub(r'(?<![\w-])\.slide(?![\w-])', scope_sel, s)
        s = re.sub(r':root\b', scope_sel, s)
        s = re.sub(r'^\*(?=(?:::(?:before|after)|:(?:before|after))?$)', f'{scope_sel} *', s)
        s = re.sub(r'^(?:html|body)(?=$|\s)', scope_sel, s)
        if scope_sel not in s:
            anc = ANCESTOR_PREFIX_RE.match(s)
            if anc:
                s = f"{anc.group(1)} {scope_sel} {anc.group(2)}"
            elif not SHELL_GLOBAL_RE.match(s):
                s = f"{scope_sel} {s}"
        if s not in seen_norm:
            seen_norm.add(s)
            out.append(s)
    return (prefix_str + ", ".join(out)) if out else sel_text


KEYFRAMES_DEF_RE = re.compile(r"(@(?:-\w+-)?keyframes\s+)([A-Za-z_][\w-]*)", re.I)
ANIM_PROP_RE = re.compile(r"(\banimation(?:-name)?\s*:\s*)([^;{}]+)", re.I)


def _scope_keyframes_css(css, slide_id):
    """Prefix per-slide @keyframes names and matching animation(-name) references to prevent cross-slide collisions."""
    prefix = slide_id.replace("-", "") + "_"
    kf_names = {m.group(2) for m in KEYFRAMES_DEF_RE.finditer(css)}
    if not kf_names:
        return css
    css = KEYFRAMES_DEF_RE.sub(lambda m: f"{m.group(1)}{prefix}{m.group(2)}", css)
    kf_alt = "|".join(re.escape(k) for k in sorted(kf_names, key=len, reverse=True))
    tok_re = re.compile(rf"(?<![\w-])({kf_alt})(?![\w-])")

    def repl_anim(m):
        prop, val = m.group(1), m.group(2)
        return prop + tok_re.sub(lambda tm: prefix + tm.group(1), val)

    return ANIM_PROP_RE.sub(repl_anim, css)


def _scope_slide_css(css, slide_id):
    """Scope selectors to [data-slide-scope=slide_id] and prefix per-slide @keyframes."""
    css = _scope_keyframes_css(css, slide_id)
    res = []
    buf = []
    i, n = 0, len(css)
    stack = []
    in_str = None
    while i < n:
        ch = css[i]
        if in_str:
            buf.append(ch)
            if ch == "\\" and i + 1 < n:
                i += 1
                buf.append(css[i])
            elif ch == in_str:
                in_str = None
            i += 1
            continue
        if ch in ('"', "'"):
            in_str = ch
            buf.append(ch)
            i += 1
            continue
        if ch == "/" and i + 1 < n and css[i + 1] == "*":
            end = css.find("*/", i + 2)
            end = n if end == -1 else end + 2
            buf.append(css[i:end])
            i = end
            continue
        if ch == "{":
            header = "".join(buf)
            buf = []
            in_raw = any(k in ("rule", "at_raw") for k in stack)
            h_strip = header.lstrip()
            if in_raw:
                res.append(header + "{")
                stack.append("at_raw")
            elif h_strip.startswith("@"):
                res.append(header + "{")
                if re.match(r"@(?:media|supports|layer|container)\b", h_strip, re.I):
                    stack.append("at_nested")
                else:
                    stack.append("at_raw")
            else:
                res.append(_scope_selector_list(header, slide_id) + "{")
                stack.append("rule")
            i += 1
            continue
        if ch == "}":
            res.append("".join(buf) + "}")
            buf = []
            if stack:
                stack.pop()
            i += 1
            continue
        buf.append(ch)
        i += 1
    if buf:
        res.append("".join(buf))
    return "".join(res)


def load_free_slide(path, rec, data, idx, base_dir, found_slots, media_refs, local):
    """Parse a per-slide HTML fragment (either full HTML or <section class="slide"> fragment)."""
    raw = path.read_text(encoding="utf-8")
    where = path.name
    styles = STYLE_BLOCK_RE.findall(raw)
    scripts = SCRIPT_BLOCK_RE.findall(raw)
    body_m = BODY_RE.search(raw)
    content = body_m.group(1) if body_m else raw
    content = STYLE_BLOCK_RE.sub("", content)
    content = SCRIPT_BLOCK_RE.sub("", content).strip()

    slide_id = f"s-{idx}"
    s = rec["src"] or {}
    notes = esc(s.get("notes", ""))
    mode = str((data.get("meta") or {}).get("mode") or "")

    script_joined = "\n".join(sc.strip() for sc in scripts if sc.strip())
    content, script_joined = _scope_defs_ids(content, script_joined, f"s{idx}")
    content = _populate_auto_nav(content, listed_chapters(data), rec["chi"])
    content = _replace_slots(content, base_dir / "assets", mode, found_slots)
    content = REMOTE_FONT_LINK_RE.sub("", content)
    content = _inline_local_imgs(content, base_dir)
    content = local.markup(content, where, path.parent)
    content = _inline_video_posters(content, base_dir)
    _check_external_media(content, base_dir, slide_id, media_refs)

    # Ensure outer <section class="slide canvas" ...> wrapper carries thin-shell data attributes + data-slide-scope
    extra_attrs = (
        f' id="{slide_id}" data-slide-scope="{slide_id}" data-kind="{esc(rec["kind"])}" data-chi="{rec["chi"]}" '
        f'data-tab="{rec.get("tab", 0)}" data-tabs="{rec.get("tabs", 1)}" data-notes="{notes}"'
    )
    if rec.get("appendix"):
        extra_attrs += f' data-appendix="1" data-id="{esc(s.get("id", ""))}"'
    if rec.get("unlisted"):
        extra_attrs += ' data-unlisted="1"'

    m = SLIDE_OPEN_RE.search(content)
    if m:
        tag, attrs = m.group(1), m.group(2)
        if "canvas" not in attrs:
            attrs = re.sub(r'class=(["\'])([^"\']*)\1', r'class="\2 canvas"', attrs, count=1)
        # Strip any pre-existing id / data-slide-scope on outer slide element to keep deterministic scoping
        attrs = re.sub(r'\bid=["\'][^"\']*["\']', "", attrs)
        attrs = re.sub(r'\bdata-slide-scope=["\'][^"\']*["\']', "", attrs)
        if s.get("surface") and "data-surface=" not in attrs:
            extra_attrs += f' data-surface="{esc(s["surface"])}"'
        if s.get("nav") and "data-nav=" not in attrs:
            extra_attrs += f' data-nav="{esc(s["nav"])}"'
        elif rec.get("unlisted") and "data-nav=" not in attrs:
            extra_attrs += ' data-nav="none"'
        if s.get("transition") and "data-transition=" not in attrs:
            extra_attrs += f' data-transition="{esc(s["transition"])}"'
        replaced = f"<{tag} {attrs.strip()}{extra_attrs}>"
        content = content[:m.start()] + replaced + content[m.end():]
        if rec.get("appendix") and 'class="back"' not in content:
            content = content.replace(replaced, replaced + '<button class="back" type="button">← 返回</button>', 1)
    else:
        if s.get("surface"):
            extra_attrs += f' data-surface="{esc(s["surface"])}"'
        if s.get("nav"):
            extra_attrs += f' data-nav="{esc(s["nav"])}"'
        elif rec.get("unlisted"):
            extra_attrs += ' data-nav="none"'
        if s.get("transition"):
            extra_attrs += f' data-transition="{esc(s["transition"])}"'
        back = '<button class="back" type="button">← 返回</button>' if rec.get("appendix") else ""
        content = f'<section class="slide canvas"{extra_attrs}>{back}{content}</section>'

    # Scope per-slide styles cleanly to [data-slide-scope="s-{idx}"] + prefix @keyframes
    scoped_styles = []
    for css in styles:
        css_clean = css.strip()
        if not css_clean:
            continue
        css_clean = local.css(_scope_slide_css(REMOTE_FONT_IMPORT_RE.sub("", css_clean), slide_id), where, path.parent)
        scoped_styles.append(f"/* {path.name} */\n{css_clean}")

    wrapped_script = ""
    if script_joined:
        wrapped_script = (
            f"(function(slide){{\n{script_joined}\n}})(document.getElementById('{slide_id}'));"
        )
    return content, "\n".join(scoped_styles), wrapped_script, raw


# ----------------------------------------------------------------------------- deterministic business components
STATE_LABEL = {"done": "已完成", "doing": "進行中", "target": "目標", "na": "—"}
RISK_LABEL = {"red": "需介入", "yellow": "注意", "green": "正常"}


def source_line(s):
    return f'<p class="source">資料來源：{esc(s["source"])}</p>' if s.get("source") else ""


def render_pillars(s, motion):
    pillars = s.get("pillars") or []
    stagger = s.get("stagger") or ("down" if motion == "vertical" else "none")
    cols = []
    for i, p in enumerate(pillars):
        k = i if stagger == "down" else (len(pillars) - 1 - i if stagger == "up" else 0)
        items = "".join(f"<li>{rich(x)}</li>" for x in p.get("items", []))
        stats = "".join(
            f'<div class="stat"><div class="sv" data-fit="figure">{number_html(st.get("value"))}</div>'
            f'<div class="sl">{rich(st.get("label"))}</div></div>'
            for st in p.get("stats", [])
        )
        link = f' data-link="{esc(p["link"])}"' if p.get("link") else ""
        more = '<span class="more">看細節 →</span>' if p.get("link") else ""
        kicker = f'<div class="pk">{esc(p.get("kicker"))}</div>' if p.get("kicker") else ""
        sub = f'<p class="psub">{rich(p.get("sub"))}</p>' if p.get("sub") else ""
        ul = f"<ul>{items}</ul>" if items else ""
        st_html = f'<div class="stats">{stats}</div>' if stats else ""
        cols.append(
            f'<div class="pillar rv" style="--k:{k}"{link}>{kicker}<h3>{rich(p.get("heading"))}</h3>'
            f'{sub}{ul}{st_html}{more}</div>'
        )
    return f'<div class="pillars" style="--n:{len(pillars)}">{"".join(cols)}</div>'


def render_status_table(s):
    stages = s.get("stages") or []
    head = (
        "<tr><th class='c-name'>項目</th><th class='c-owner'>負責</th>"
        + "".join(f"<th>{esc(x)}</th>" for x in stages)
        + "<th class='c-prog'>進度</th><th class='c-risk'>風險</th><th class='c-sup'>需要的支援</th></tr>"
    )
    body = []
    for g in s.get("groups") or []:
        note = f"<span class='g-note'>{esc(g['note'])}</span>" if g.get("note") else ""
        body.append(f"<tr class='grp'><td colspan='{len(stages) + 5}'>{esc(g.get('name'))}{note}</td></tr>")
        for r in g.get("rows") or []:
            cells = []
            for c in r.get("cells") or []:
                c = c if isinstance(c, dict) else {"state": c}
                stt = c.get("state", "na")
                date = f"<b>{esc(c['date'])}</b> " if c.get("date") else ""
                cells.append(f"<td class='st st-{esc(stt)}'><i></i>{date}{STATE_LABEL.get(stt, '')}</td>")
            pr = r.get("progress")
            prog = (
                f"<td class='c-prog'><span class='bar'><span style='width:{int(pr)}%'></span></span>{int(pr)}%</td>"
                if isinstance(pr, (int, float)) else "<td class='c-prog'>—</td>"
            )
            risk = r.get("risk", "green")
            sup = esc(r.get("support") or r.get("note") or "")
            body.append(
                f"<tr class='rk-{esc(risk)}'><td class='c-name'>{esc(r.get('name'))}</td>"
                f"<td class='c-owner'>{esc(r.get('owner', ''))}</td>{''.join(cells)}{prog}"
                f"<td class='c-risk'><span class='dot dot-{esc(risk)}'></span>{RISK_LABEL.get(risk, '')}</td>"
                f"<td class='c-sup'>{sup}</td></tr>"
            )
    summary = ""
    if s.get("summary"):
        summary = "<ul class='st-summary'>" + "".join(f"<li>{rich(x)}</li>" for x in s["summary"]) + "</ul>"
    return f"{summary}<table class='status-table'><thead>{head}</thead><tbody>{''.join(body)}</tbody></table>"


def render_fallback_layout(s):
    lay = s.get("layout")
    foot_note = f'<p class="lnote rv">{rich(s["note"])}</p>' if s.get("note") else ""
    if lay == "point":
        key = s.get("key", "")
        whole = "" if EMPH_RE.search(key) else " whole"
        sup = f'<p class="support rv">{rich(s["support"])}</p>' if s.get("support") else ""
        return f'<div class="point"><p class="key rv{whole}" data-fit="phrase" data-role="summary">{display(key)}</p>{sup}</div>'
    if lay == "number":
        note = f'<p class="note rv">{rich(s["note"])}</p>' if s.get("note") else ""
        return (
            f'<div class="number" data-fit-group="figure">'
            f'<div class="value rv" data-fit="figure">{number_html(s.get("value"))}</div>'
            f'<div class="label rv">{rich(s.get("label"))}</div>{note}</div>'
        )
    if lay == "stats":
        cells = "".join(
            '<div class="stat rv">'
            + (f'<div class="sh">{rich(st["heading"])}</div>' if st.get("heading") else "")
            + f'<div class="sv" data-fit="figure">{number_html(st.get("value"))}</div>'
            + f'<div class="sl">{rich(st.get("label"))}</div>'
            + (f'<div class="sn">{rich(st["note"])}</div>' if st.get("note") else "")
            + "</div>"
            for st in s.get("stats", [])
        )
        lead = f'<p class="stats-lead rv" data-role="summary">{rich(s["lead"])}</p>' if s.get("lead") else ""
        return f'<div class="stats-page" data-fit-group="figure">{lead}<div class="stats-row" style="--n:{len(s.get("stats", []))}">{cells}</div>{foot_note}</div>'
    if lay == "bullets":
        lis = "".join(f'<li class="rv">{rich(x)}</li>' for x in s.get("items", []))
        return f'<div><ul class="bullets">{lis}</ul>{foot_note}</div>'
    if lay == "steps":
        items = s.get("items", [])

        def step(i, x):
            if isinstance(x, dict):
                d = f'<span class="d">{rich(x["detail"])}</span>' if x.get("detail") else ""
                return f'<li class="rv"><span class="n">{i:02d}</span><span class="t">{rich(x.get("label"))}</span>{d}</li>'
            return f'<li class="rv"><span class="n">{i:02d}</span><span class="t">{rich(x)}</span></li>'

        return f'<div><ol class="steps" style="--n:{len(items)}">{"".join(step(i, x) for i, x in enumerate(items, 1))}</ol>{foot_note}</div>'
    if lay == "compare":
        def col(side):
            v = s.get(side) or {}
            lis = "".join(f"<li>{rich(x)}</li>" for x in v.get("items", []))
            return f'<div class="col rv"><h3>{rich(v.get("heading"))}</h3><ul>{lis}</ul></div>'

        return f'<div><div class="compare">{col("left")}{col("right")}</div>{foot_note}</div>'
    if lay == "lanes":
        stages = [x for x in s.get("stages", []) if isinstance(x, dict)]
        names = list(s.get("lanes") or []) + ["原本", "現在"]

        def lane(i, x):
            old = "".join(f"<li>{rich(o)}</li>" for o in x.get("before", []))
            d = f'<span class="d">{rich(x["detail"])}</span>' if x.get("detail") else ""
            ch = f'<div class="lc">{rich(x["change"])}</div>' if x.get("change") else '<div class="lc"></div>'
            return f'<div class="lane rv"><ul class="lo">{old}</ul>{ch}<div class="ln"><span class="n">{i + 1:02d}</span><span class="t">{rich(x.get("after"))}</span>{d}</div></div>'

        return (
            f'<div><div class="lanes" style="--n:{len(stages)}">'
            f'<div class="ll">{rich(names[0])} / {rich(names[1])}</div>'
            f'{"".join(lane(i, x) for i, x in enumerate(stages))}</div>{foot_note}</div>'
        )
    if lay == "timeline":
        events = s.get("events", [])

        def ev(x):
            x = x if isinstance(x, dict) else {"label": x}
            d = f'<span class="d">{rich(x["detail"])}</span>' if x.get("detail") else ""
            return f'<li class="rv"><span class="w">{rich(x.get("when", ""))}</span><span class="t">{rich(x.get("label"))}</span>{d}</li>'

        return f'<div><ol class="tl" style="--n:{len(events)}">{"".join(ev(x) for x in events)}</ol>{foot_note}</div>'
    if lay == "table":
        cols, rows = s.get("columns", []), s.get("rows", [])
        is_num = lambda c: bool(CELL_NUM_RE.match(EMPH_RE.sub(r"\1", str(c)).strip()))  # noqa: E731
        numeric = [bool(rows) and all(i < len(r) and is_num(r[i]) for r in rows) for i in range(len(cols))]
        cls = lambda i: ' class="num"' if i < len(numeric) and numeric[i] else ""  # noqa: E731
        head = "".join(f"<th{cls(i)}>{rich(c)}</th>" for i, c in enumerate(cols))
        body = "".join("<tr class='rv'>" + "".join(f"<td{cls(i)}>{rich(c)}</td>" for i, c in enumerate(r)) + "</tr>" for r in rows)
        return f'<div><table class="tbl"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>{foot_note}</div>'
    if lay == "quote":
        src = f'<cite class="rv">{rich(s["source"])}</cite>' if s.get("source") else ""
        return f'<blockquote class="quote"><p class="rv">{rich(s.get("text"))}</p>{src}</blockquote>'
    if lay == "image":
        cap = f'<p class="caption rv">{rich(s["caption"])}</p>' if s.get("caption") else ""
        return f'<div class="image"><div class="img rv"><img src="{esc(s.get("src"))}" alt="{esc(s.get("alt", ""))}"></div>{cap}</div>'
    if s.get("summary"):
        return f'<div class="point"><p class="key rv" data-role="summary">{rich(s["summary"])}</p>{foot_note}</div>'
    return ""


def static_nav(chapters, chi, tab, tabs, sources):
    labels = "".join(f'<span class="{"on" if i == chi else ""}">{esc(c["label"])}</span>' for i, c in enumerate(chapters))
    tabs_html = ""
    if tabs > 2 and sources:
        tabs_html = '<div class="stabs">' + "".join(
            f'<span class="{"on" if i == tab else ""}">{esc(src.get("tab") or src.get("title"))}</span>'
            for i, src in enumerate(sources)
        ) + "</div>"
    return f'<div class="snav"><div class="slabels">{labels}</div>{tabs_html}</div>'


def render_component_slide(rec, data, idx, total, ch_sources):
    s, kind = rec["src"] or {}, rec["kind"]
    meta, chapters = data["meta"], listed_chapters(data)
    notes = esc(s.get("notes", ""))
    attrs = f'id="s-{idx}" data-kind="{kind}" data-chi="{rec["chi"]}" data-notes="{notes}"'
    if s.get("surface"):
        attrs += f' data-surface="{esc(s["surface"])}"'
    if s.get("nav"):
        attrs += f' data-nav="{esc(s["nav"])}"'
    elif rec.get("unlisted"):
        attrs += ' data-nav="none"'
    if rec.get("unlisted"):
        attrs += ' data-unlisted="1"'
    if s.get("transition"):
        attrs += f' data-transition="{esc(s["transition"])}"'
    back = ""
    if rec.get("appendix"):
        attrs += f' data-appendix="1" data-id="{esc(s.get("id"))}"'
        back = '<button class="back" type="button">← 返回</button>'
    pageno = f'<div class="pageno">{"附件" if rec.get("appendix") else f"{idx:02d}"}</div>'
    foot = f'<footer class="foot"><span class="pg">{"附件" if rec.get("appendix") else f"{idx:02d} / {total:02d}"}</span></footer>'
    more = f'<button class="more-btn" type="button" data-link="{esc(s["link"])}">看細節 →</button>' if s.get("link") else ""

    if kind == "status":
        cont = "（續）" if s.get("continued") else ""
        return (
            f'<section class="slide status" {attrs}>{back}<header class="st-head">'
            f'<h2 class="title" data-role="title">{esc(s.get("title"))}{cont}</h2>'
            f'<div class="legend"><span><i class="st-done"></i>已完成</span><span><i class="st-doing"></i>進行中</span>'
            f'<span><i class="st-target"></i>目標</span><span class="dot dot-red"></span>需介入'
            f'<span class="dot dot-yellow"></span>注意<span class="dot dot-green"></span>正常</div></header>'
            f'<div class="st-body">{render_status_table(s)}</div>{source_line(s)}{pageno}</section>'
        )

    if kind == "overview":
        motion = motion_for(data["structure"])
        kicker = f'<div class="ov-kicker rv">{esc(s.get("title"))}</div>' if s.get("title") else ""
        return (
            f'<section class="slide overview" {attrs}>{back}<header class="ov-head">{kicker}'
            f'<h2 class="ov-headline rv">{rich(s.get("headline"))}</h2></header>'
            f'{render_pillars(s, motion)}{source_line(s)}{more}</section>'
        )

    if kind == "cover":
        who = esc(meta.get("presenter") or "")
        has_who = bool(who or meta.get("date"))
        route = (
            (f'<div class="who"><i>{esc(meta.get("date", ""))}</i>{who}</div>' if has_who else "")
            + "".join(f'<div><i>{i + 1:02d}</i>{esc(c["label"])}</div>' for i, c in enumerate(chapters))
        )
        parts = [
            f'<h1 class="cover-title rv" data-fit="phrase">{display(meta.get("title"))}</h1>',
            f'<p class="cover-sub rv">{rich(meta.get("subtitle"))}</p>' if meta.get("subtitle") else "",
        ]
        kicker = f'<div class="kicker rv">{esc(meta.get("kicker"))}</div>' if meta.get("kicker") else ""
        return (
            f'<section class="slide cmp cover" {attrs}>{kicker}<div class="cover-inner">{"".join(parts)}</div>'
            f'<div class="route rv{"" if has_who else " no-who"}" style="--n:{len(chapters)}">{route}</div></section>'
        )

    if kind == "toc":
        lis = "".join(
            f'<li class="{"on" if rec["chi"] in (-1, i) else "off"}"><span class="i">{i + 1:02d}</span>'
            f'<span class="l">{esc(c["label"])}</span></li>'
            for i, c in enumerate(chapters)
        )
        return f'<section class="slide toc" {attrs}><ol class="toc-list">{lis}</ol></section>'

    if kind == "shock":
        sub = f'<p class="shock-sub">{rich(s["sub"])}</p>' if s.get("sub") else ""
        return (
            f'<section class="slide cmp shock" {attrs}><div class="shock-inner">'
            f'<p class="shock-text" data-fit="phrase" data-role="shock">{display(s.get("text"))}</p>{sub}</div>{source_line(s)}</section>'
        )

    if kind == "closing":
        sub = f'<p class="closing-sub rv">{rich(s["sub"])}</p>' if s.get("sub") else ""
        return (
            f'<section class="slide cmp closing" {attrs}><div class="closing-inner">'
            f'<p class="closing-text rv" data-fit="phrase">{display(s.get("text", ""))}</p>{sub}</div></section>'
        )

    # content fallback component
    snav = "" if rec.get("unlisted") else static_nav(chapters, rec["chi"], rec.get("tab", 0), rec.get("tabs", 1), ch_sources[rec["chi"]] if 0 <= rec["chi"] < len(ch_sources) else [])
    tabbed = " tabbed" if rec.get("tabs", 1) > 2 else ""
    attrs += f' data-tab="{rec.get("tab", 0)}" data-tabs="{rec.get("tabs", 1)}"'
    return (
        f'<section class="slide cmp content layout-{esc(s.get("layout", "free"))}{tabbed}" {attrs}>{back}{snav}'
        f'<header class="slide-head"><h2 class="title" data-role="title">{esc(s.get("title"))}</h2></header>'
        f'<div class="body">{render_fallback_layout(s)}</div>'
        f'{"" if s.get("layout") == "quote" else source_line(s)}{more}{foot}</section>'
    )


# ----------------------------------------------------------------------------- deck assembly & 3-layer on-demand injector
SHELL_CSS = (ASSETS_DIR / "shell.css").read_text(encoding="utf-8")
RUNTIME_JS = (ASSETS_DIR / "runtime.js").read_text(encoding="utf-8")

PRESENTER_ASSETS = {
    "grid": ("presenter/grid-overview.css", "presenter/grid-overview.js", "G 總覽"),
    "annotator": ("presenter/annotator.css", "presenter/annotator.js", "A 畫筆 · L 雷射"),
    "speaker": (None, "presenter/speaker-view.js", "S 講者"),
}

COMPONENT_PARTS = [
    ("status-table", lambda h: bool(re.search(r'\bclass=["\'][^"\']*(?<![-\w])(?:status-table|slide\b[^"\']*(?<![-\w])status)(?![-\w])', h)), "components/status-table.css"),
    ("pillars", lambda h: bool(re.search(r'\bclass=["\'][^"\']*(?<![-\w])(?:pillars|slide\b[^"\']*(?<![-\w])overview)(?![-\w])', h)), "components/pillars.css"),
    ("toc", lambda h: bool(re.search(r'\bclass=["\'][^"\']*(?<![-\w])(?:toc-list|slide\b[^"\']*(?<![-\w])toc)(?![-\w])', h)), "components/toc.css"),
    ("cmp-fallback", lambda h: bool(re.search(r'\bclass=["\'][^"\']*(?<![-\w])cmp(?![-\w])', h)), "components/cmp-fallback.css"),
    ("device-frame", lambda h: bool(re.search(r'\bclass=["\'][^"\']*(?<![-\w])device-(?:browser|phone|tablet|frame)(?![-\w])', h)), "components/device-frame.css"),
]

CONTENT_MODULES = [
    (
        "live-controls",
        lambda ctx: bool(re.search(r'\blive-ctrl\b|<input\b[^>]*type=["\']range["\']|\bdata-(?:segmented|toggle|presets|reset)\b', ctx["html"])),
        "modules/live-controls.css",
        "modules/live-controls.js",
    ),
    (
        "fit",
        lambda ctx: ctx["component_count"] > 0 or bool(re.search(r'\bdata-fit\b', ctx["html"])),
        None,
        "fit.js",
    ),
    (
        "media",
        lambda ctx: bool(re.search(r'\bdata-(?:slide-video|sound-demo|sound-ab)\b', ctx["html"])),
        "modules/media.css",
        "modules/media.js",
    ),
    (
        "flow-carousel",
        lambda ctx: bool(re.search(r'\bdata-flow-carousel\b', ctx["html"])),
        "modules/flow-carousel.css",
        "modules/flow-carousel.js",
    ),
    (
        "coverflow",
        lambda ctx: bool(re.search(r'\bdata-(?:coverflow|marquee)\b', ctx["html"])),
        "modules/coverflow.css",
        "modules/coverflow.js",
    ),
    (
        "linked-highlight",
        lambda ctx: bool(re.search(r'\bdata-ref\s*=', ctx["html"])),
        "modules/linked-highlight.css",
        "modules/linked-highlight.js",
    ),
    (
        "compare-slider",
        lambda ctx: bool(re.search(r'\bdata-compare-slider\b', ctx["html"])),
        "modules/compare-slider.css",
        "modules/compare-slider.js",
    ),
    (
        "code-stage",
        lambda ctx: bool(re.search(r'\bdata-(?:code-stage|typewriter)\b', ctx["html"])),
        "modules/code-stage.css",
        "modules/code-stage.js",
    ),
    (
        "visual-flair",
        lambda ctx: bool(re.search(r'\bdata-(?:zoomable|tilt|spotlight-hover)\b', ctx["html"])),
        "modules/visual-flair.css",
        "modules/visual-flair.js",
    ),
    (
        "motion-workday",
        lambda ctx: bool(re.search(r'\bdata-(?:ruler-progress|bento-expand)\b', ctx["html"])),
        "modules/motion/workday-kit.css",
        "modules/motion/workday-kit.js",
    ),
    (
        "motion-counsel",
        lambda ctx: bool(re.search(r'\bdata-(?:rank-race|odometer|rack-focus)\b', ctx["html"])),
        "modules/motion/counsel-kit.css",
        "modules/motion/counsel-kit.js",
    ),
    (
        "motion-apple",
        lambda ctx: bool(re.search(r'\bdata-(?:split-mask|spotlight-sweep|depth-deck|colorize-wipe)\b', ctx["html"])),
        "modules/motion/apple-kit.css",
        "modules/motion/apple-kit.js",
    ),
    (
        "motion-story",
        lambda ctx: bool(re.search(r'\bdata-(?:popup-fold|chat-replay)\b', ctx["html"])),
        "modules/motion/story-kit.css",
        "modules/motion/story-kit.js",
    ),
]

HERO_MODULE_DETECTORS = [
    ("flow-carousel", re.compile(r'\bdata-flow-carousel\b')),
    ("coverflow", re.compile(r'\bdata-coverflow\b')),
    ("compare-slider", re.compile(r'\bdata-compare-slider\b')),
    ("slide-video", re.compile(r'\bdata-slide-video\b')),
    ("code-stage", re.compile(r'\bdata-code-stage\b')),
    ("depth-deck", re.compile(r'\bdata-depth-deck\b')),
    ("rank-race", re.compile(r'\bdata-rank-race\b')),
]

HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
DATA_FX_RE = re.compile(r'\bdata-fx=["\']([^"\']+)["\']')


def _read_asset(rel):
    p = ASSETS_DIR / rel
    return p.read_text(encoding="utf-8") if p.is_file() else ""


def _size_asset(rel):
    if not rel:
        return 0
    p = ASSETS_DIR / rel
    return p.stat().st_size if p.is_file() else 0


def _collect_layered_assets(slides_html, slides_list, component_count, meta):
    """3-Layer fine-grained on-demand injection + Order-Within-Flexibility soft guardrails."""
    clean_html = HTML_COMMENT_RE.sub("", slides_html)
    clean_slides = [HTML_COMMENT_RE.sub("", s) for s in slides_list]
    ctx = {"html": clean_html, "component_count": component_count}
    css_parts, js_parts = [], []
    used_mods, skipped_mods = [], []
    used_components, used_fx = [], []
    saved_bytes = 0
    gov_warnings = []

    # ---- Layer 1: Presenter Chrome (delivery default or explicit meta.presenter_tools)
    presenter_tools = default_presenter_tools(meta)
    hint_extras = []
    for name, (css_rel, js_rel, hint_txt) in PRESENTER_ASSETS.items():
        if name in presenter_tools:
            if css_rel:
                css_parts.append(_read_asset(css_rel))
            if js_rel:
                js_parts.append(_read_asset(js_rel))
            hint_extras.append(hint_txt)
        else:
            saved_bytes += _size_asset(css_rel) + _size_asset(js_rel)

    # ---- Layer 2a: Fine-grained Component CSS (assets/components/*)
    needs_shared = False
    for cname, pred, css_rel in COMPONENT_PARTS:
        if pred(clean_html):
            used_components.append(cname)
            if cname != "device-frame":
                needs_shared = True
        else:
            saved_bytes += _size_asset(css_rel)
    if used_components:
        used_mods.append("components(" + "+".join(used_components) + ")")
        if needs_shared:
            css_parts.append(_read_asset("components/shared.css"))
        else:
            saved_bytes += _size_asset("components/shared.css")
        for cname, _, css_rel in COMPONENT_PARTS:
            if cname in used_components:
                css_parts.append(_read_asset(css_rel))
    else:
        skipped_mods.append("components")
        saved_bytes += _size_asset("components/shared.css")

    # ---- Layer 2b: Per-effect Ambient FX (assets/modules/fx/*) — fx/core.js reads data-fx on root <section class="slide">
    fx_hits = []
    for idx_fx, sl_clean in enumerate(clean_slides, 1):
        root_m = SLIDE_OPEN_RE.search(sl_clean)
        root_tag = root_m.group(0) if root_m else ""
        root_fx = [m.group(1).strip() for m in DATA_FX_RE.finditer(root_tag) if m.group(1).strip()]
        inner_clean = sl_clean[root_m.end():] if root_m else sl_clean
        inner_fx = [m.group(1).strip() for m in DATA_FX_RE.finditer(inner_clean) if m.group(1).strip()]
        if inner_fx:
            gov_warnings.append(
                f"[WARN]  s-{idx_fx}: data-fx=\"{inner_fx[0]}\" 寫在內層元素而非 <section class=\"slide\"> 根標籤，fx/core.js 不會啟動；請移至 <section class=\"slide\" data-fx=\"...\">。"
            )
        for fx_name in root_fx:
            if fx_name not in fx_hits:
                fx_hits.append(fx_name)
    valid_fx = sorted(f for f in fx_hits if f in FX_EFFECTS)
    unknown_fx = sorted(f for f in fx_hits if f not in FX_EFFECTS)
    for uf in unknown_fx:
        gov_warnings.append(f"[WARN]  ambient-fx: 未登錄的 data-fx=\"{uf}\"（可用：{', '.join(sorted(FX_EFFECTS))}）。")
    if valid_fx:
        used_fx = valid_fx
        used_mods.append("ambient-fx(" + "+".join(valid_fx) + ")")
        css_parts.append(_read_asset("modules/fx/base.css"))
        js_parts.append(_read_asset("modules/fx/core.js"))
        for fx_name in sorted(FX_EFFECTS):
            rel = f"modules/fx/{fx_name}.js"
            if fx_name in valid_fx:
                js_parts.append(_read_asset(rel))
            else:
                saved_bytes += _size_asset(rel)
    else:
        skipped_mods.append("ambient-fx")
        saved_bytes += _size_asset("modules/fx/base.css") + _size_asset("modules/fx/core.js")
        for fx_name in sorted(FX_EFFECTS):
            saved_bytes += _size_asset(f"modules/fx/{fx_name}.js")

    # ---- Layer 2c: Content Modules
    used_mod_keys = set()
    if used_components:
        used_mod_keys.add("components")
    if valid_fx:
        used_mod_keys.add("ambient-fx")
    for name, pred, css_rel, js_rel in CONTENT_MODULES:
        if pred(ctx):
            used_mods.append(name)
            used_mod_keys.add(name)
            if css_rel:
                css_parts.append(_read_asset(css_rel))
            if js_rel:
                js_parts.append(_read_asset(js_rel))
        else:
            skipped_mods.append(name)
            saved_bytes += _size_asset(css_rel) + _size_asset(js_rel)

    # ---- Soft Governance Guardrails (non-blocking [WARN])
    stage_mode = str(meta.get("stage_mode") or "").lower()
    fx_slide_count = 0
    for idx, sl_html in enumerate(clean_slides, 1):
        heroes = [hname for hname, pat in HERO_MODULE_DETECTORS if pat.search(sl_html)]
        if len(heroes) >= 2:
            gov_warnings.append(
                f"[WARN]  s-{idx}: 單頁同時出現多個主角級互動模組（{', '.join(heroes)}），建議每頁保留 1 個主要焦點。"
            )
        root_m = SLIDE_OPEN_RE.search(sl_html)
        has_root_fx = bool(root_m and DATA_FX_RE.search(root_m.group(0)))
        if has_root_fx:
            fx_slide_count += 1
        if stage_mode == "briefing":
            b_viol = []
            if has_root_fx:
                b_viol.append("ambient-fx")
            for k_pat, k_name in (
                (r"\bdata-coverflow\b", "coverflow"),
                (r"\bdata-marquee\b", "marquee"),
                (r"\bdata-tilt\b", "data-tilt"),
                (r"\bdata-spotlight-hover\b", "spotlight-hover"),
                (r"\bdata-spotlight-sweep\b", "spotlight-sweep"),
                (r"\bdata-depth-deck\b", "depth-deck"),
                (r"\bdata-colorize-wipe\b", "colorize-wipe"),
            ):
                if re.search(k_pat, sl_html):
                    b_viol.append(k_name)
            if b_viol:
                gov_warnings.append(
                    f"[WARN]  s-{idx}: stage_mode=briefing 不建議使用高舞台裝飾模組（{', '.join(b_viol)}）。"
                )
    if stage_mode == "pitch" and fx_slide_count > 1:
        gov_warnings.append(
            f"[WARN]  stage_mode=pitch: 全份簡報有 {fx_slide_count} 頁使用 ambient-fx（建議最多 1 頁，通常僅封面）。"
        )
    elif stage_mode == "keynote" and fx_slide_count > 2:
        gov_warnings.append(
            f"[WARN]  stage_mode=keynote: 全份簡報有 {fx_slide_count} 頁使用 ambient-fx（建議最多 2 頁，通常僅封面＋結尾或轉折）。"
        )

    # ---- Style-specific avoid_motions soft governance from styles/index.json (v4.7.3)
    style_id = str(meta.get("style") or "").strip().lower()
    if style_id:
        idx_path = SKILL_ROOT / "styles" / "index.json"
        if idx_path.is_file():
            try:
                s_idx = json.loads(idx_path.read_text(encoding="utf-8"))
                s_rec = next((s for s in s_idx.get("styles", []) if str(s.get("id", "")).lower() == style_id), None)
                avoid_list = (s_rec or {}).get("motion_dna", {}).get("avoid_motions") or []
                avoid_detectors = {
                    "spotlight-sweep": re.compile(r"\bdata-spotlight-sweep\b"),
                    "depth-deck": re.compile(r"\bdata-depth-deck\b"),
                    "colorize-wipe": re.compile(r"\bdata-colorize-wipe\b"),
                    "popup-fold": re.compile(r"\bdata-popup-fold\b"),
                    "chat-replay": re.compile(r"\bdata-chat-replay\b"),
                    "coverflow": re.compile(r"\bdata-(?:coverflow|marquee)\b"),
                    "code-stage": re.compile(r"\bdata-(?:code-stage|typewriter)\b"),
                    "data-tilt": re.compile(r"\bdata-tilt\b"),
                    "status-table": re.compile(r'\bclass=["\'][^"\']*(?<![-\w])(?:status-table|slide\b[^"\']*(?<![-\w])status)(?![-\w])'),
                    "confetti-burst": re.compile(r'\bdata-fx=["\']confetti-burst["\']'),
                    "data-stream": re.compile(r'\bdata-fx=["\']data-stream["\']'),
                }
                for idx_s, sl_html in enumerate(clean_slides, 1):
                    hits = []
                    root_m = SLIDE_OPEN_RE.search(sl_html)
                    root_tag = root_m.group(0) if root_m else ""
                    for av in avoid_list:
                        if av == "ambient-fx":
                            if DATA_FX_RE.search(root_tag):
                                hits.append("ambient-fx")
                        elif av in avoid_detectors and avoid_detectors[av].search(sl_html):
                            hits.append(av)
                    if hits:
                        gov_warnings.append(
                            f"[WARN]  s-{idx_s}: style={style_id} 風格 DNA 不建議混用（{', '.join(hits)}；見 styles/index.json avoid_motions）。"
                        )
            except Exception:
                pass

    declared = meta.get("modules")
    if isinstance(declared, list):
        allow = {str(x).strip().lower() for x in declared if str(x).strip()}
        extras = sorted(m for m in used_mod_keys if m not in allow and m not in ("fit", "components"))
        if extras:
            gov_warnings.append(
                f"[WARN]  meta.modules: 投影片使用了未宣告於白名單的模組（{', '.join(extras)}）；已自動注入，建議同步更新 storyboard.yaml。"
            )
        unused = sorted(m for m in allow if m not in used_mod_keys and m not in ("fit", "components"))
        if unused:
            gov_warnings.append(
                f"[WARN]  meta.modules: 白名單宣告了但投影片未實際使用的模組（{', '.join(unused)}）；未注入以節省體積，建議同步清理 storyboard.yaml。"
            )

    return {
        "presenter_tools": presenter_tools,
        "hint_extras": hint_extras,
        "used_mods": used_mods,
        "skipped_mods": skipped_mods,
        "used_fx": used_fx,
        "saved_bytes": saved_bytes,
        "module_css": "\n".join(p for p in css_parts if p),
        "module_js": "\n".join(p for p in js_parts if p),
        "warnings": gov_warnings,
    }


def finish_page(shell_parts, sources, text, local, fonts_mode):
    """Shared last step for decks and samples: fonts + local files -> template fields and a report."""
    link, font_css, rep = build_fonts(sources, text, fonts_mode)
    parts, shared_css, kb = local.finish(shell_parts, text)
    return link, font_css + shared_css, parts, rep, kb


NOTES_ATTR_RE = re.compile(r'\bdata-notes="[^"]*"')


def used_text(*parts):
    """Text that can show up on the canvas. Speaker notes and the control bar use system fonts."""
    return html.unescape(NOTES_ATTR_RE.sub("", "\n".join(p for p in parts if p)))


def parse_only(raw, records):
    """--only 1,2 or --only cover,02-auto -> set of 1-based page numbers in the finished deck."""
    names = {}
    for i, r in enumerate(records, 1):
        src = r["src"] or {}
        for key in (src.get("id"), Path(str(src["file"])).stem if src.get("file") else None):
            if key:
                names[str(key)] = i
    picked = set()
    for tok in re.split(r"[,\s，、]+", raw.strip()):
        n = int(tok) if tok.isdigit() else names.get(tok)
        if not n or not 1 <= n <= len(records):
            raise StoryboardError(f"--only 找不到「{tok}」。可用頁碼 1–{len(records)}，或頁面的 id／檔名：{'、'.join(names) or '（沒有）'}")
        picked.add(n)
    return picked


PAGE_TPL = """<!doctype html>
<html lang="{lang}" data-shape="{shape}" data-motion="{motion}" data-format="{fmt}" data-style="{style}" data-mode="{mode}" data-stage-mode="{stage_mode}" data-nav-mode="{nav_mode}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
{fonts}
<style>
{asset_css}
{shell_css}
{module_css}
{deck_css}
{slide_css}
</style>
</head>
<body>
<div id="viewport"><div id="stage">
<div id="nav"></div><div id="tabs"></div>
{slides}
<div id="morph-layer" aria-hidden="true"></div>
<div id="curtain"></div>
</div></div>
<div id="notes"></div>
<div id="toast" role="status" aria-live="polite"></div>
<div id="hint">{hint_text}</div>
<script>window.DECK={deck_json};</script>
<script>{runtime_js}</script>
<script>{module_js}</script>
<script>{slide_js}</script>
<script>if(window.__deck&&window.__deck.boot)window.__deck.boot();</script>
</body>
</html>
"""


def assemble_deck(data, base_dir, only=None, fonts_mode="embed"):
    meta = data["meta"]
    records = expand(data)
    local = LocalFiles(base_dir)
    listed = listed_chapters(data)
    ids = [c["id"] for c in listed]
    ch_sources = [
        [
            s for s in main_slides(data)
            if s.get("type", "content") == "content"
            and not s.get("unlisted")
            and s.get("chapter") == cid
            and s.get("layout") not in ("pillars", "status-table")
        ]
        for cid in ids
    ]
    total = sum(1 for r in records if not r.get("appendix"))

    deck_css = ""
    css_path = base_dir / (meta.get("style_css") or "deck.css")
    if css_path.exists():
        deck_css = css_path.read_text(encoding="utf-8")
    deck_css_raw, deck_css = deck_css, local.css(REMOTE_FONT_IMPORT_RE.sub("", deck_css), css_path.name, css_path.parent)

    slides_html, slide_css_parts, slide_js_parts, font_sources = [], [], [], [deck_css_raw]
    found_slots = []
    media_refs = []
    free_count = 0

    for idx, rec in enumerate(records, 1):
        if only and idx not in only:
            continue
        frag = find_fragment(rec, idx, base_dir)
        if frag is not None:
            free_count += 1
            s_html, s_css, s_js, raw = load_free_slide(frag, rec, data, idx, base_dir, found_slots, media_refs, local)
            slides_html.append(s_html)
            if s_css:
                slide_css_parts.append(s_css)
            if s_js:
                slide_js_parts.append(s_js)
            font_sources.append(raw)
        else:
            slides_html.append(render_component_slide(rec, data, idx, total, ch_sources))

    slides_joined = "\n".join(slides_html)
    component_count = len(slides_html) - free_count
    layers = _collect_layered_assets(slides_joined, slides_html, component_count, meta)
    for w in layers["warnings"]:
        print(w)

    motion = motion_for(data["structure"])
    stage_mode = str(meta.get("stage_mode") or "").lower()
    nav_mode = str(meta.get("nav_mode") or ("divider-only" if stage_mode == "keynote" else "top-bar")).lower()

    hint_base = ["← → 翻頁", "F 全螢幕", "N 備註", "B 靜態"] + layers["hint_extras"] + ["P 列印"]

    deck_json = {
        "title": re.sub(r"==", "", str(meta.get("title", "Deck"))),
        "style": str(meta.get("style") or meta.get("theme") or ""),
        "mode": str(meta.get("mode") or ""),
        "stageMode": stage_mode,
        "navMode": nav_mode,
        "presenterTools": layers["presenter_tools"],
        "modules": layers["used_mods"],
        "fx": layers["used_fx"],
        "chapters": [c["label"] for c in listed],
        "tabs": [
            [] if listed[i].get("tabs") is False else [(s.get("tab") or s.get("title")) for s in ch_sources[i]]
            for i in range(len(listed))
        ],
        "motion": motion,
    }
    if only:
        deck_json["samplePages"] = sorted(only)

    hint_text = " · ".join(hint_base)
    slide_css, slide_js = "\n".join(slide_css_parts), "\n".join(slide_js_parts)
    text = used_text(slides_joined, slide_css, slide_js, deck_css, json.dumps([deck_json[k] for k in ("title", "chapters", "tabs")], ensure_ascii=False))
    fonts, asset_css, (deck_css, slide_css, slides_joined), font_rep, img_kb = finish_page(
        [deck_css, slide_css, slides_joined], font_sources, text, local, fonts_mode)
    if font_rep["missing"]:
        deck_json["fontsMissing"] = sorted({f"{f} {w}" for f, w, _ in font_rep["missing"]})

    html_out = PAGE_TPL.format(
        lang=esc(meta.get("lang", "zh-Hant")),
        shape=toc_shape(motion),
        motion=motion,
        fmt=esc(meta.get("format", "deck")),
        style=esc(meta.get("style") or meta.get("theme") or ""),
        mode=esc(meta.get("mode") or ""),
        stage_mode=esc(stage_mode),
        nav_mode=esc(nav_mode),
        title=esc(deck_json["title"]),
        fonts=fonts,
        asset_css=asset_css,
        shell_css=SHELL_CSS,
        module_css=layers["module_css"],
        deck_css=deck_css,
        slide_css=slide_css,
        slides=slides_joined,
        hint_text=hint_text,
        deck_json=json.dumps(deck_json, ensure_ascii=False),
        slide_js=slide_js,
        runtime_js=RUNTIME_JS,
        module_js=layers["module_js"],
    )
    return html_out, {
        "fonts": font_rep,
        "local_kb": img_kb,
        "local_count": len(local.files),
        "local_missing": local.missing,
        "external": external_refs(html_out),
        "total": len(slides_html),
        "free": free_count,
        "component": component_count,
        "slots": found_slots,
        "presenter_tools": layers["presenter_tools"],
        "modules": layers["used_mods"],
        "skipped_modules": layers["skipped_mods"],
        "saved_bytes": layers["saved_bytes"],
        "media": media_refs,
        "warnings": layers["warnings"],
    }


# ----------------------------------------------------------------------------- Step 3b comparison sheet builder
FULL_DOC_RE = re.compile(r"<!doctype\b|<html\b", re.I)


EXT_MEDIA_ATTR_RE = re.compile(r'(<(?:video|audio|source)\b[^>]*?\bsrc=["\'])([^"\']+)(["\'])', re.I)


def _rebase_preview_media(markup, asset_base, preview_dir):
    """Adjust relative <video>/<audio>/<source> src paths so samples/.preview/*.html locates external media."""
    def repl(m):
        pre, src, post = m.groups()
        s = src.strip()
        if not s or s.startswith(("http://", "https://", "//", "data:", "/")):
            return m.group(0)
        target = (asset_base / s).resolve()
        if target.is_file():
            rel = os.path.relpath(target, preview_dir).replace("\\", "/")
            return f"{pre}{rel}{post}"
        return m.group(0)

    return EXT_MEDIA_ATTR_RE.sub(repl, markup)


def _wrap_sample_fragment(sample_path, samples_dir, sb_data, man, deck_css, item_meta, fonts_mode="embed"):
    """Wrap a Step 3b slide fragment into samples/.preview/<name> with shell + deck.css + modules.
    Full standalone HTML samples (legacy) are left untouched and return False.
    """
    raw = sample_path.read_text(encoding="utf-8")
    preview_dir = samples_dir / ".preview"
    preview_path = preview_dir / sample_path.name
    if FULL_DOC_RE.search(raw):
        if preview_path.exists():
            preview_path.unlink()
        return False

    sb_meta = dict((sb_data or {}).get("meta") or {})
    man_meta = dict(man.get("meta") or {})
    for k in ("style", "mode", "stage_mode", "nav_mode", "lang", "format", "style_css"):
        if k in man and man[k] is not None:
            man_meta[k] = man[k]
    preview_meta = {**sb_meta, **man_meta, "presenter_tools": []}
    chapters = (sb_data or {}).get("chapters") or man.get("chapters") or []
    structure = (sb_data or {}).get("structure") or {"axis": "time"}
    preview_data = {"meta": preview_meta, "chapters": chapters, "structure": structure, "slides": (sb_data or {}).get("slides") or []}

    listed = listed_chapters(preview_data)
    ch_ids = [c.get("id") for c in listed]
    ch_sources = [
        [
            s for s in main_slides(preview_data)
            if s.get("type", "content") == "content"
            and not s.get("unlisted")
            and s.get("chapter") == cid
            and s.get("layout") not in ("pillars", "status-table")
        ]
        for cid in ch_ids
    ]
    stem_l = sample_path.stem.lower()
    src_slide = {}
    if sb_data:
        for sl in sb_data.get("slides") or []:
            if not isinstance(sl, dict):
                continue
            f_val = str(sl.get("file") or "")
            if (f_val and Path(f_val).name == sample_path.name) or (sl.get("id") and sl.get("id") == sample_path.stem):
                src_slide = sl
                break

    kind = item_meta.get("kind") or src_slide.get("type")
    if not kind:
        if "cover" in stem_l:
            kind = "cover"
        elif "closing" in stem_l:
            kind = "closing"
        elif "shock" in stem_l:
            kind = "shock"
        else:
            kind = "content"
    chi = item_meta.get("chi")
    if chi is None:
        cid = src_slide.get("chapter")
        if kind != "content":
            chi = -1
        elif cid in ch_ids:
            chi = ch_ids.index(cid)
        else:
            chi = 0 if listed else -1

    tab_idx = 0
    tabs_cnt = 1
    if 0 <= chi < len(ch_sources) and ch_sources[chi]:
        if listed[chi].get("tabs") is False:
            tabs_cnt = 1
        else:
            tabs_cnt = len(ch_sources[chi])
            if src_slide in ch_sources[chi]:
                tab_idx = ch_sources[chi].index(src_slide)

    src_copy = dict(src_slide)
    for k in ("surface", "nav", "transition"):
        if item_meta.get(k):
            src_copy[k] = item_meta[k]

    rec = {"kind": kind, "chi": chi, "src": src_copy, "tab": tab_idx, "tabs": tabs_cnt}
    asset_base = samples_dir.parent if ((samples_dir.parent / "assets").is_dir() or (samples_dir.parent / "storyboard.yaml").is_file()) else samples_dir
    local = LocalFiles(asset_base)
    s_html, s_css, s_js, s_raw = load_free_slide(sample_path, rec, preview_data, 1, asset_base, [], [], local)
    deck_css_raw, deck_css = deck_css, local.css(REMOTE_FONT_IMPORT_RE.sub("", deck_css), "deck.css", samples_dir, samples_dir.parent)
    s_html = _rebase_preview_media(s_html, asset_base, preview_dir)
    layers = _collect_layered_assets(s_html, [s_html], 0, preview_meta)
    for w in layers["warnings"]:
        print(f"  ({sample_path.name}) {w}")

    motion = motion_for(structure)
    stage_mode = str(preview_meta.get("stage_mode") or "").lower()
    nav_mode = str(preview_meta.get("nav_mode") or ("divider-only" if stage_mode == "keynote" else "top-bar")).lower()
    deck_json = {
        "title": sample_path.stem,
        "style": str(preview_meta.get("style") or preview_meta.get("theme") or ""),
        "mode": str(preview_meta.get("mode") or ""),
        "stageMode": stage_mode,
        "navMode": nav_mode,
        "presenterTools": [],
        "modules": layers["used_mods"],
        "fx": layers["used_fx"],
        "chapters": [c.get("label") or c.get("name") or c.get("id", "") for c in listed],
        "tabs": [
            [] if listed[i].get("tabs") is False else [(s.get("tab") or s.get("title") or "") for s in ch_sources[i]]
            for i in range(len(listed))
        ],
        "motion": motion,
    }
    text = used_text(s_html, s_css, s_js, deck_css, json.dumps([deck_json[k] for k in ("title", "chapters", "tabs")], ensure_ascii=False))
    fonts, asset_css, (deck_css, s_css, s_html), font_rep, _ = finish_page([deck_css, s_css, s_html], [deck_css_raw, s_raw], text, local, fonts_mode)
    fonts_ok = report_fonts(font_rep, f"{sample_path.name}：")
    for where, ref in local.missing:
        print(f"[WARN]  {where}: 找不到 url({ref})，畫面上會缺圖。")
    html_out = PAGE_TPL.format(
        lang=esc(preview_meta.get("lang", "zh-Hant")),
        shape=toc_shape(motion),
        motion=motion,
        fmt=esc(preview_meta.get("format", "deck")),
        style=esc(deck_json["style"]),
        mode=esc(deck_json["mode"]),
        stage_mode=esc(stage_mode),
        nav_mode=esc(nav_mode),
        title=esc(sample_path.stem),
        fonts=fonts,
        asset_css=asset_css,
        shell_css=SHELL_CSS,
        module_css=layers["module_css"],
        deck_css=deck_css,
        slide_css=s_css,
        slides=s_html,
        hint_text="",
        deck_json=json.dumps(deck_json, ensure_ascii=False),
        slide_js=s_js,
        runtime_js=RUNTIME_JS,
        module_js=layers["module_js"],
    )
    preview_dir.mkdir(parents=True, exist_ok=True)
    preview_path.write_text(html_out, encoding="utf-8")
    return "ok" if fonts_ok else "font"


def _render_palettes_section(palettes):
    if not palettes:
        return ""
    cards = []
    for p in palettes:
        if not isinstance(p, dict):
            continue
        name = esc(p.get("name") or "配色方案")
        role = f'<span class="pal-role">{esc(p["role"])}</span>' if p.get("role") else ""
        note = f'<p class="pal-note">{esc(p["note"])}</p>' if p.get("note") else ""
        swatches = []
        if isinstance(p.get("swatches"), list):
            for sw in p["swatches"]:
                if isinstance(sw, dict):
                    col, lab = str(sw.get("color") or ""), str(sw.get("label") or sw.get("color") or "")
                else:
                    col, lab = str(sw), str(sw)
                if col:
                    swatches.append((lab, col))
        else:
            for key, lab in (("bg", "底色"), ("bg2", "次底"), ("surface", "次底"), ("fg", "主字"), ("focus", "焦點"), ("accent", "焦點"), ("alert", "警示"), ("accent2", "警示")):
                val = p.get(key)
                if val and not any(x[0] == lab for x in swatches):
                    swatches.append((lab, str(val)))
        chips = "".join(
            f'<div class="sw"><span class="sw-dot" style="background:{esc(col)}"></span>'
            f'<span class="sw-lab">{esc(lab)}</span><code>{esc(col)}</code></div>'
            for lab, col in swatches
        )
        cards.append(
            f'<div class="pal-card"><div class="pal-head"><strong>{name}</strong>{role}</div>'
            f'<div class="pal-swatches">{chips}</div>{note}</div>'
        )
    if not cards:
        return ""
    cols = min(3, max(1, len(cards)))
    return (
        f'<section class="grp palettes"><h2>主題配色方案<span class="note">三組 OKLCH 調色候選（含對比與主題理由）</span></h2>'
        f'<div class="pal-row" style="--pcols:{cols}">{"".join(cards)}</div></section>'
    )


def build_sheet(samples_dir, out_path, title_override=None, fonts_mode="embed"):
    samples_dir = Path(samples_dir).resolve()
    manifest_path = samples_dir / "manifest.json"
    title = title_override or "風格樣張與配色對照（Step 3b）"
    subtitle = "選定風格的 2–3 張真實內容樣張（確認後直接沿用為正式頁面與活範本），搭配三組 OKLCH 主題配色對照。"
    groups = []
    palettes = []
    man = {}

    if manifest_path.exists():
        man = json.loads(manifest_path.read_text(encoding="utf-8"))
        title = title_override or man.get("title", title)
        subtitle = man.get("subtitle", subtitle)
        groups = man.get("groups", [])
        palettes = man.get("palettes") or []
    else:
        htmls = sorted(p for p in samples_dir.glob("*.html") if p.name != "sheet.html")
        if not htmls:
            raise StoryboardError(f"{samples_dir} 裡沒有找到任何樣張 HTML 檔。")
        groups = [{"heading": "樣張總覽", "note": "", "items": [{"file": p.name, "caption": p.stem} for p in htmls]}]

    # Load sibling storyboard.yaml & deck.css (respecting meta.style_css) to wrap fragment samples into .preview/
    sb_data = None
    sb_path = samples_dir.parent / "storyboard.yaml"
    if sb_path.is_file():
        try:
            sb_data = load(sb_path)
        except Exception:
            sb_data = None
    style_css_name = (
        (man.get("meta") or {}).get("style_css")
        or man.get("style_css")
        or ((sb_data or {}).get("meta") or {}).get("style_css")
    )
    css_cands = []
    if style_css_name:
        css_cands.extend([samples_dir / style_css_name, samples_dir.parent / style_css_name])
    css_cands.extend([samples_dir / "deck.css", samples_dir.parent / "deck.css"])
    deck_css = ""
    for cand in css_cands:
        if cand.is_file():
            deck_css = cand.read_text(encoding="utf-8")
            break

    item_lookup = {}
    for g in groups:
        for it in g.get("items") or []:
            if isinstance(it, dict) and it.get("file"):
                item_lookup[it["file"]] = it

    wrapped_count, fonts_ok = 0, True
    for html_file in sorted(p for p in samples_dir.glob("*.html") if p.name != "sheet.html"):
        state = _wrap_sample_fragment(html_file, samples_dir, sb_data, man, deck_css, item_lookup.get(html_file.name, {}), fonts_mode)
        if state:
            wrapped_count += 1
            fonts_ok = fonts_ok and state == "ok"

    parts = [
        '<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">',
        f"<title>{esc(title)}</title>",
        "<!--FONTS--><style>"
        "*{box-sizing:border-box;margin:0;padding:0}"
        'body{width:2000px;background:#ECEAE4;color:#1C1D20;font-family:"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;padding:44px 44px 56px}'
        "h1{font-weight:900;font-size:40px;line-height:1.2}p.sub{margin-top:10px;font-weight:400;font-size:21px;line-height:1.5;color:#52555C}"
        "section.grp{margin-top:36px}section.grp h2{font-weight:900;font-size:26px;line-height:1.25;display:flex;align-items:baseline;gap:14px}"
        "section.grp h2 span.note{font-weight:400;font-size:19px;line-height:1.3;color:#5A5D64}"
        ".pal-row{margin-top:14px;display:grid;grid-template-columns:repeat(var(--pcols,3),minmax(0,1fr));gap:20px}"
        ".pal-card{background:#fff;border:1px solid #CFCAC0;padding:16px 18px;border-radius:4px}"
        ".pal-head{display:flex;align-items:center;justify-content:space-between;gap:10px;font-size:20px}"
        ".pal-role{font-size:14px;font-weight:700;padding:2px 9px;border-radius:999px;background:#E5EFEA;color:#0E6B4F}"
        ".pal-swatches{margin-top:12px;display:flex;flex-wrap:wrap;gap:10px}"
        ".sw{display:flex;align-items:center;gap:6px;background:#F6F5F0;border:1px solid #DFDCD3;border-radius:4px;padding:5px 8px}"
        ".sw-dot{width:22px;height:22px;border-radius:3px;border:1px solid rgba(0,0,0,.18);flex:none}"
        ".sw-lab{font-size:14px;font-weight:700;color:#2A2C30}"
        ".sw code{font-size:13px;color:#5A5D64;font-family:ui-monospace,Consolas,monospace}"
        ".pal-note{margin-top:10px;font-size:16px;line-height:1.45;color:#52555C}"
        ".row{margin-top:14px;display:grid;grid-template-columns:repeat(var(--cols,3),minmax(0,1fr));gap:20px}"
        "figure{background:#fff;border:1px solid #CFCAC0;padding:10px;border-radius:4px}"
        "figure img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;background:#1A1B1E}"
        "figcaption{margin-top:10px;font-weight:700;font-size:19px;line-height:1.35;color:#2A2C30}"
        "figcaption small{display:block;margin-top:4px;font-weight:400;font-size:16px;line-height:1.4;color:#5E6168}"
        "</style></head><body>",
        f"<h1>{esc(title)}</h1><p class='sub'>{esc(subtitle)}</p>",
    ]
    pal_html = _render_palettes_section(palettes)
    if pal_html:
        parts.append(pal_html)
    for g in groups:
        items = g.get("items") or []
        cols = min(3, max(1, len(items)))
        note = f'<span class="note">{esc(g.get("note", ""))}</span>' if g.get("note") else ""
        parts.append(f'<section class="grp"><h2>{esc(g.get("heading", ""))}{note}</h2><div class="row" style="--cols:{cols}">')
        for it in items:
            fname = it["file"]
            stem = Path(fname).stem
            cap = esc(it.get("caption", stem))
            desc = f"<small>{esc(it['detail'])}</small>" if it.get("detail") else ""
            parts.append(f'<figure><img src="img/{esc(stem)}.jpg" alt="{cap}"><figcaption>{cap}{desc}</figcaption></figure>')
        parts.append("</div></section>")
    parts.append("</body></html>")

    page = "\n".join(parts)
    link, css, rep = build_fonts(["@fonts family=Noto+Sans+TC:wght@400;700;900"], used_text(page), fonts_mode)
    fonts_ok = report_fonts(rep, "對照頁：") and fonts_ok
    out_path.write_text(page.replace("<!--FONTS-->", f"{link}<style>{css}</style>", 1), encoding="utf-8")
    if wrapped_count:
        print(f"已替 {wrapped_count} 張片段樣張自動套殼產生預覽：{samples_dir / '.preview'}")
    return fonts_ok


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", nargs="?", help="path/to/storyboard.yaml")
    ap.add_argument("--sheet", help="build Step 3b comparison sheet.html for a samples directory")
    ap.add_argument("--title", help="optional title override for --sheet")
    ap.add_argument("--out", help="output HTML path")
    ap.add_argument("--force", action="store_true", help="assemble even if lint reports errors")
    ap.add_argument("--only", metavar="PAGES", help="assemble sample pages only: page numbers in the finished deck, or slide ids / file stems (1,2 or cover,02-auto)")
    ap.add_argument("--fonts", choices=("embed", "link"), default="embed", help="embed: subset and embed (default); link: Google Fonts link, needs the network")
    ap.add_argument("--write-upgrade-list", action="store_true", help="write/refresh IMAGE_UPGRADE.md scaffold for data-slot elements")
    a = ap.parse_args()

    if a.sheet:
        sdir = Path(a.sheet).resolve()
        out = Path(a.out) if a.out else sdir / "sheet.html"
        try:
            fonts_ok = build_sheet(sdir, out, a.title, a.fonts)
        except StoryboardError as e:
            sys.exit(f"[ERROR] {e}")
        print(f"已輸出樣張對照頁：{out}")
        sys.exit(0 if fonts_ok else 1)

    if not a.target:
        ap.print_help()
        sys.exit(2)

    try:
        data = load(a.target)
        records = expand(data) if a.only else []
        only = parse_only(a.only, records) if a.only else None
    except StoryboardError as e:
        sys.exit(f"[ERROR] {e}")

    base = Path(a.target).resolve().parent
    picked = [records[i - 1]["src"] for i in sorted(only) if records[i - 1]["src"]] if only else None
    errors, warnings, infos = lint(data, base_dir=base, only=picked)
    for line in errors + warnings + infos:
        print(line)
    if errors and not a.force:
        sys.exit("\nlint 有錯誤，未組裝。修正 storyboard 後重試（或加 --force 強制組裝）。")

    out = Path(a.out) if a.out else base / ("deck-samples.html" if only else "deck.html")
    try:
        html_out, stats = assemble_deck(data, base, only, a.fonts)
    except StoryboardError as e:
        sys.exit(f"[ERROR] {e}")

    out.write_text(html_out, encoding="utf-8")
    if only:
        print(f"\n只組樣張：第 {'、'.join(map(str, sorted(only)))} 頁（全份 {len(records)} 頁）。章節數、必現詞、頁數與時間要等全份組裝才檢查。")
    print(f"\n已組裝：{out}（共 {stats['total']} 頁：自由畫布 {stats['free']} 頁、商務／自動元件 {stats['component']} 頁）")
    pt_str = ", ".join(stats["presenter_tools"]) if stats["presenter_tools"] else "無"
    used_str = ", ".join(stats["modules"]) if stats["modules"] else "無（純輕底盤）"
    skip_str = ", ".join(stats["skipped_modules"]) if stats["skipped_modules"] else "無"
    saved_kb = stats["saved_bytes"] / 1024
    print(f"講者工具（Layer 1）：[{pt_str}]")
    print(f"內容模組（Layer 2）：已注入 [{used_str}]｜略過 [{skip_str}]（省下 {saved_kb:.1f} KB）")
    fonts_ok = report_fonts(stats["fonts"])
    if stats["local_count"]:
        print(f"樣式裡的本機檔案：{stats['local_count']} 個已內嵌（{stats['local_kb']:.0f} KB）")
    for where, ref in stats["local_missing"]:
        print(f"[WARN]  {where}: 找不到 url({ref})，畫面上會缺圖。")
    outside = [u for u in stats["external"] if "fonts.g" not in u]
    if outside:
        print(f"[WARN]  還有 {len(outside)} 個東西要連網才看得到：{'、'.join(outside[:5])}")
    print(f"檔案大小：{len(html_out.encode('utf-8')) / 1048576:.2f} MB")
    if stats["media"]:
        ok_m = sum(1 for x in stats["media"] if x["exists"])
        print(f"外連影音：共 {len(stats['media'])} 筆（{ok_m} 筆本機檔案存在，保持相對路徑未轉 Base64）")
    if stats["slots"]:
        upgraded = [x for x in stats["slots"] if x["upgraded"]]
        pending = [x for x in stats["slots"] if not x["upgraded"]]
        print(f"圖像插槽：共 {len(stats['slots'])} 個（已換上升級圖 {len(upgraded)} 個，使用零等待程式版 {len(pending)} 個）")
        if a.write_upgrade_list:
            up_path = base / "IMAGE_UPGRADE.md"
            lines = [
                "# 可選 AI 升級生圖清單（IMAGE_UPGRADE）",
                "",
                "目前簡報已可完整播放（零等待程式版）。若想把以下插槽升級成更精緻的 AI 生圖或真實照片，請將 **16:9、1920×1080 以上、無文字** 的圖檔放進 `assets/`，再重跑 `assemble.py` 與 `check.mjs` 即可無縫替換，文字層與動態皆自動保留。",
                "",
                "| 插槽檔名（放 `assets/`） | 明暗 | 目前狀態 | 建議提示詞與留白區 |",
                "|---|---|---|---|",
            ]
            for x in stats["slots"]:
                status = f"已升級（`{x['upgraded']}`）" if x["upgraded"] else "程式版運作中（可選升級）"
                suffix = f"-{x['mode']}" if x["mode"] else ""
                lines.append(f"| `{x['slot']}{suffix}.png`（或 `{x['slot']}.png`） | {x['mode'] or '—'} | {status} | （請依該頁內容與風格憲法補齊構圖留白、色碼與無字提示詞） |")
            up_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            print(f"已產出升級清單草稿：{up_path}")
    if not fonts_ok:
        sys.exit("\n檔案已寫出，但有字型沒包進去，別台機器會看到別的字。照上面的說明處理後重新組裝。")


if __name__ == "__main__":
    main()
