"""把 .pptx 每一頁的文字、表格、圖表數字、講者備註印出來。不用裝任何套件。
用法：python tools/read_pptx.py work/task2/weekly.pptx"""
import posixpath
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

getattr(sys.stdout, "reconfigure", lambda **_: None)(encoding="utf-8")
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def rels(z, part):
    d, n = posixpath.split(part)
    try:
        root = ET.fromstring(z.read(f"{d}/_rels/{n}.rels"))
    except KeyError:
        return {}
    return {r.get("Id"): (r.get("Type").rsplit("/", 1)[-1], posixpath.normpath(posixpath.join(d, r.get("Target"))) if not r.get("Target").startswith("/") else r.get("Target")[1:])
            for r in root if r.get("TargetMode") != "External"}


def paras(el):
    out = []
    for p in el.iter(A + "p"):
        t = "".join((x.text or "") if x.tag == A + "t" else "\n" for x in p.iter() if x.tag in (A + "t", A + "br"))
        if t.strip():
            out.append(t.strip())
    return out


def chart(z, part):
    root, out = ET.fromstring(z.read(part)), []
    vals = lambda el: [v.text for v in el.iter(C + "v")] if el is not None else []
    for s in root.iter(C + "ser"):
        name, cat, val = vals(s.find(C + "tx")), vals(s.find(C + "cat")), vals(s.find(C + "val"))
        num = [re.sub(r"\.0$", "", v) for v in val]
        out.append(f"[圖表] {''.join(name) or '數列'}：" + "、".join(f"{c}={v}" for c, v in zip(cat or [str(i + 1) for i in range(len(num))], num)))
    return out


def shapes(z, tree, rel):
    for el in tree:
        if el.tag == P + "grpSp":
            yield from shapes(z, el, rel)
        elif el.tag == P + "graphicFrame":
            tbl = el.find(f".//{A}tbl")
            if tbl is not None:
                for r in tbl.iter(A + "tr"):
                    yield "[表格] " + "｜".join(" ".join(paras(c)) or "（空白）" for c in r.iter(A + "tc"))
            c = el.find(f".//{C}chart")
            if c is not None:
                yield from chart(z, rel[c.get(R + "id")][1])
        elif el.tag == P + "sp":
            ph = el.find(f".//{P}ph")
            kind = "[標題]" if ph is not None and ph.get("type") in ("title", "ctrTitle") else "[文字]"
            t = paras(el)
            if t:
                yield f"{kind} " + "\n       ".join(t)
        elif el.tag == P + "pic":
            yield "[圖片] 這裡有一張圖，讀不出內容"


def main(path):
    with zipfile.ZipFile(path) as z:
        top = "ppt/presentation.xml"
        rel = rels(z, top)
        for i, s in enumerate(ET.fromstring(z.read(top)).iter(P + "sldId"), 1):
            part = rel[s.get(R + "id")][1]
            r = rels(z, part)
            print(f"===== 第 {i} 頁 =====")
            for line in shapes(z, ET.fromstring(z.read(part)).find(f".//{P}spTree"), r):
                print(line)
            for typ, target in r.values():
                if typ == "notesSlide":
                    for sp in ET.fromstring(z.read(target)).iter(P + "sp"):
                        ph = sp.find(f".//{P}ph")
                        if ph is not None and ph.get("type") == "body" and paras(sp):
                            print("[講者備註] " + " ".join(paras(sp)))
            print()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
