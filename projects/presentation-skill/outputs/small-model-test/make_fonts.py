"""從 Google Fonts 的可變字型裁出測試包要附的三個檔（Big5 全部漢字 ＋ 拉丁 ＋ 標點）。
用法：python3 make_fonts.py <放 ns.ttf nserif.ttf inter.ttf 的資料夾> <輸出資料夾>"""
import sys
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
src, out = map(Path, sys.argv[1:3]); out.mkdir(exist_ok=True)
big5 = set()
for hi in range(0xA1, 0xFA):
    for lo in [*range(0x40, 0x7F), *range(0xA1, 0xFF)]:
        try: big5.add(bytes([hi, lo]).decode("big5"))
        except UnicodeDecodeError: pass
chars = {ord(c) for c in big5 if len(c) == 1} | set(range(0x20, 0x250)) | set(range(0x2000, 0x2700)) | set(range(0x3000, 0x3100)) | set(range(0xFF00, 0xFFF0))
for name, file, axes in [("NotoSansTC", "ns.ttf", {"wght": (400, 800)}), ("NotoSerifTC-Bold", "nserif.ttf", {"wght": 700}), ("Inter", "inter.ttf", {"wght": (400, 800), "opsz": 28})]:
    f = TTFont(src / file)
    o = subset.Options(); o.layout_features = ["*"]; o.name_IDs = [0, 1, 2, 13, 14]; o.notdef_outline = True
    s = subset.Subsetter(o); s.populate(unicodes=chars); s.subset(f)
    f = instantiateVariableFont(f, axes); f.flavor = "woff2"; f.save(out / f"{name}.woff2")
    print(name, round((out / f"{name}.woff2").stat().st_size / 1e6, 2), "MB")
