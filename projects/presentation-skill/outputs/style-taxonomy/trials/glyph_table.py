#!/usr/bin/env python3
"""量出每個字的「形狀」：把一格（8×16）切成 2 欄 × 3 列共六塊，量字在每一塊裡蓋了多少墨。
as3d_tonal.js 用這張表挑字：每一格取六個亮度，挑六塊墨量最接近的那個字，
所以輪廓會選到斜線、底線、引號這些「形狀對」的字，不是只看整格的濃淡。

字型是 vendor/ 的 JetBrains Mono Bold（頁面上字元畫用的那一支），字級 13.3333px、行高 16px，
跟頁面的排法一樣（基線在行框上緣往下 12.8px）。量的時候放大 8 倍。

執行：python3 glyph_table.py   →  印出一段 JS（GLYPHS），貼進 as3d_tonal.js。
"""
import io
import json

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

K = 8                                   # 放大倍數
CW, CH, SIZE = 8, 13, 13.3333
CHARS = "".join(chr(c) for c in range(33, 127))


def main():
    f = TTFont("vendor/jetbrains-mono-latin-800-normal.woff2")
    f.flavor = None
    buf = io.BytesIO()
    f.save(buf)
    buf.seek(0)
    font = ImageFont.truetype(buf, round(SIZE * K))
    base = ((CH - 1.32 * SIZE) / 2 + 1.02 * SIZE) * K     # 半行距 (行高 − 1.32×字級)/2
    out = {}
    for ch in CHARS:
        im = Image.new("L", (CW * K, CH * K), 0)
        ImageDraw.Draw(im).text((0, base), ch, font=font, fill=255, anchor="ls")
        px = im.load()
        v = []
        for ry in range(3):
            for rx in range(2):
                x0, x1 = rx * CW * K // 2, (rx + 1) * CW * K // 2
                y0, y1 = ry * CH * K // 3, (ry + 1) * CH * K // 3
                s = sum(px[x, y] for y in range(y0, y1) for x in range(x0, x1))
                v.append(s / 255 / ((x1 - x0) * (y1 - y0)))
        out[ch] = v
    top = max(max(v) for v in out.values())
    rows = sorted(out.items(), key=lambda kv: sum(kv[1]))
    print("// 由 glyph_table.py 量出：每個字在 2×3 六塊裡的墨量（0 到 99，最濃的一塊是 99）。順序：左上、右上、左中、右中、左下、右下。")
    print("var GLYPHS = " + json.dumps({k: [round(x / top * 99) for x in v] for k, v in rows}, ensure_ascii=False, separators=(",", ":")) + ";")


if __name__ == "__main__":
    main()
