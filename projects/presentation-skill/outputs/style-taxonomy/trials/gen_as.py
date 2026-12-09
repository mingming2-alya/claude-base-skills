#!/usr/bin/env python3
"""產生 as.html：ASCII 字元畫的招牌頁，第四版（2026-12-09，濃淡畫法）。

標竿是使用者給的參考（inputs/style-references/ascii-benchmark-2026-12-09.md）：
深色底、整片鋪滿字、字當墨點做出光影與體積、顏色極少、即時算而且會動。
題目是實體產品說明：虛構的「山雀筆電：第二代改了什麼」。

這一版的講究（做的時候逐條對照；標「※」的是簡單版可以省的）：
  1. 字是墨點，不是線：每一格的字由受光算出來（as3d_tonal.js）。亮度決定字的濃淡，也決定字色的深淺
     （白三階、冰藍兩階）；暗部是「暗色的密字」，不是「亮色的疏字」。輪廓不另外描字，東西佔一格幾成，字就淡幾成。
  2. 每種材質有自己的一組字：金屬是橫的筆畫，玻璃是點，鍵帽是一塊一塊，散熱片是直的筆畫，桌面是稀疏的灰塵。
     大面積不會整排同一個字，靠的是光（一圈光往外暗、影子）與材質（髮絲紋、皺摺），不是亂數。
  3. 列高壓到接近字高（一格 8×13、字重 800），列與列之間沒有黑縫，才是一片墨而不是一條條掃描線。
  4. 整個畫面是一體的：桌面也在同一套算圖裡，只留筆電周圍一圈光，往外很快暗進黑色（使用者：背景不能搶）；
     筆電的影子落在桌上；螢幕是黑玻璃，有斜的反光，也照得出鍵盤。桌面的點往右長長地淡掉，說明底下是乾淨的。
  5. 看得到整台筆電：右前方略高處往下看（透視，近大遠小，四分之三側面），螢幕、鍵盤、觸控板都認得出來，也有體積。
     鍵帽刻意畫得比真的少而大（四排十二顆），字元畫才分得出一顆一顆。
  6. 顏色只有三種意思：白＝筆電，冰藍＝第二代改過的零件，灰＝桌面。
  7. 改了什麼要畫得出來：改過的零件上方的鍵帽整顆染成冰藍，三樣東西之間留一排、一欄不染色的鍵；
     風扇是一個圓，轉的時候鍵跟著一明一暗。上一代主機板的範圍是一圈白色「•」點線（經過的格子清空，像刻一道細溝），
     框裡現在是三樣東西：縮小的主機板、多出來的風扇、加深的電池。掀開之後俯看內部，三個零件依序亮起。※（簡單版只留冰藍的鍵與說明）
  8. 是活的，而且要順：風扇在轉，整台慢慢擺動，可以用手拖著轉；游標移到哪裡，光就偏向哪裡（影子與反光跟著動）。
     每一格都跟著畫面更新的頻率重算（字先畫成小圖、貼到畫布上，不經過文字排版；控制程式在 as_ctrl.js）。※
  9. 說明在右邊，句型一樣：零件、這一代做了什麼；換來的數字最大，旁邊寫它是什麼、上一代是多少。
     引線是一條細的直線，從零件上的一個圈拉到說明，跟著零件動。引線與說明是標註，不是字元畫的一部分；
     字元畫裡的點線只留給上一代主機板的框，兩種線不會混在一起。
 10. 每個字是一顆粒子（使用者要的是「變形金剛、流體奈米機器人」的感覺）：筆電從撒滿整頁的塵點聚攏出來；
     掀開是外觀的字流過去重組成內部，合回去也是；換到下一頁，是這一頁的字流過去組成下一頁（示範用的下一頁是三個大數字）。
     配對照相對位置（左上去左上），看起來是整團東西被拉成新的形狀，不是炸開再聚回來；下面的先到、上面的後到。
     播放的順序：聚攏 → 變形成內部 → 主機板、風扇、電池依序亮起（引線與說明同時到）→ 停一下 → 變形回外觀。※
 11. 畫面一開始就是完成的樣子（由 Node 先算好寫進頁面），沒有程式也看得到。

簡單版不能省的：1、2、3、4、5、6、9、11。

走過的彎路：
  前三版把字當線畫工程圖（任意角度線圖 6.5 分、格點線框 7 分、加厚的格點圖 7.5 分），使用者指出沒有質感、看得出是程式排的，
  並給了濃淡畫法的參考；線圖因此整個不用，程式在 git 歷史裡。
  濃淡的第一張試畫把內部零件貼在純黑底上，她說像剝離的、不是一體；加了受光的桌面後又說背景太搶。
  第四版一開始是「一格一條光線、十階固定字、平行投影、斜看」：螢幕是最大的一塊空框，鍵盤面被壓成薄薄一條，零件糊成一團。
  接手後三輪獨立審查之間改掉的（細節在 as3d_tonal.js 檔頭）：輪廓的挑字法換了三次，最後不描輪廓；亂數過渡拿掉；
  列高 16px 改 13px；正面對稱的角度像一塊牌子，改成四分之三側面；透出來的冰藍原本是一整片，改成整顆鍵染色並留空隙；
  字元畫的引線改成細直線；上一代的範圍從幾段灰色短線改成完整的一圈點線。
  使用者看過後說動效卡、沒有即時的感覺，也沒有從背景聚攏出來的效果（2026-12-10）：原本每張把七層文字塞回頁面重排，
  加上每格四條光線，一秒大約十張。改成畫布貼圖、每格先打一條光線（輪廓才補打），並把「列印進場、外殼一格格散掉」換成粒子變形。

執行：python3 gen_as.py（需要 node、fonttools、brotli）
"""
import base64
import html
import io
import json
import pathlib
import subprocess

from fontTools import subset
from fontTools.ttLib import TTFont

from chargrid import font_uri

HERE = pathlib.Path(__file__).parent
COLS, ROWS, CW, CH = 240, 83, 8, 13
TITLE = "山雀筆電：第二代改了什麼"

# 右邊的說明，由上到下的順序就是出現的順序（也是因果的順序）。
# 零件、停在第幾列、名稱、這一代做了什麼、換來的數字、單位、它是什麼、上一代是多少
LABELS = [
    ("board", 26, "主機板", "縮小，空出位置給風扇與電池", "82", "cm²", "面積", "上一代 192 cm²"),
    ("fan", 43, "散熱模組", "多一顆風扇", "43", "°C", "滿載時鍵盤面溫度", "上一代 48°C"),
    ("batt", 60, "電池", "加深 20 mm，容量 72 Wh", "16", "小時", "續航", "上一代 12 小時"),
]
LCOL = 156                            # 桌面的點淡到這一欄為止
LX = (LCOL + 2) * CW + 6              # 說明的左緣
LEAD_X = LX - 18                      # 引線停在說明左邊這個位置
# 鏡頭：右前方略高處往下看（透視，四分之三側面）。鍵盤面在前面所以大；螢幕在後面往後仰、往右上斜，不會碰到左上的標題。
BASE = dict(yaw=-20, pitch=48, dist=600, scale=3.56, ox=71, oy=52.6)      # 整台
INSIDE = dict(yaw=-10, pitch=64, dist=600, scale=2.45, ox=74, oy=40)      # 外殼散掉後，更俯一點、更近一點看內部
FINAL = dict(BASE, open=0, t=0.4, fade=LCOL + 2, lit={k[0]: 1 for k in LABELS})
KEYLINE = "冰藍：第二代改過的零件　　點線框：上一代主機板的範圍"


def node(expr):
    js = "const A=require(%s);process.stdout.write(JSON.stringify(%s));" % (json.dumps(str(HERE / "as3d_tonal.js")), expr)
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


def art_font(weight, chars):
    """JetBrains Mono（SIL OFL 1.1，放在 vendor/），只留用到的字，包成 data URI。每個字寬 0.6 em，字級 13.33px 時一格 8px。"""
    font = TTFont(HERE / "vendor" / f"jetbrains-mono-latin-{weight}-normal.woff2")
    opt = subset.Options()
    opt.flavor = "woff2"
    opt.layout_features = []
    sub = subset.Subsetter(opt)
    sub.populate(text=chars)
    sub.subset(font)
    buf = io.BytesIO()
    font.save(buf)
    return "data:font/woff2;base64," + base64.b64encode(buf.getvalue()).decode(), len(buf.getvalue())


CSS = """
/* ASCII 字元畫（第四版，濃淡畫法）：筆電，字元畫由 as3d_tonal.js 即時算出。內容為虛構。由 gen_as.py 產生。 */
@font-face{font-family:"AsArt";font-weight:400;src:url(%(a400)s) format("woff2")}
@font-face{font-family:"AsArt";font-weight:700;src:url(%(a700)s) format("woff2")}
@font-face{font-family:"AsArt";font-weight:800;src:url(%(a800)s) format("woff2")}
@font-face{font-family:"AsMono";font-weight:400;src:url(%(f400)s) format("woff2")}
@font-face{font-family:"AsMono";font-weight:700;src:url(%(f700)s) format("woff2")}
.as4{position:absolute;inset:0;background:#070808;color:#ECE8DF;font-family:"AsArt","AsMono",monospace;overflow:hidden}
.as4-art{position:absolute;left:0;top:0;width:1920px;height:1080px;cursor:grab;touch-action:none}
.as4-art pre{position:absolute;inset:0;margin:0;font:800 13.3333px/13px "AsArt",monospace;white-space:pre;user-select:none}
.as4-cv{position:absolute;left:0;top:0;width:1920px;height:1080px;display:none;pointer-events:none}
.as4-live .as4-cv{display:block}
.as4-live .as4-art pre{display:none}
.as4-morph .as4-lead g{visibility:hidden!important}
.as4-p2 .as4-lab,.as4-p2 .as4-key,.as4-p2 .as4-lead{visibility:hidden!important}
.as4-p2n{position:absolute;top:744px;white-space:nowrap;visibility:hidden;font-size:28px;line-height:38px}
.as4-p2show .as4-p2n{visibility:visible}
.as4-p2n b{font-size:44px;font-weight:800;color:#6FE9F5;margin-right:16px}
.as4-p2n s{display:block;text-decoration:none;color:#9C988F;word-spacing:-0.3em}
.as4-w{color:#F2EEE5}
.as4-m{color:#A5A199}
.as4-n{color:#66645F}
.as4-a{color:#6FE9F5;text-shadow:0 0 7px rgba(80,220,240,.6)}
.as4-h{color:#3FAFC4}
.as4-d{color:#5A5854}
.as4-l{color:#F2EEE5}
.as4-lead{position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none}
.as4-lead line{stroke:#CFCBC2;stroke-width:1.6}
.as4-lead circle{fill:#070808;stroke:#F2EEE5;stroke-width:2}
.as4-ttl{position:absolute;left:64px;top:30px;font-weight:700;font-size:52px;line-height:1.2;white-space:nowrap}
.as4-lab{position:absolute;left:%(lx)spx;width:620px;white-space:nowrap}
.as4-lab h3{margin:0;font-size:32px;line-height:40px;font-weight:700}
.as4-lab h3 span{font-weight:400;margin-left:20px;color:#D8D4CB;word-spacing:-0.3em}
.as4-lab p{margin:4px 0 0;display:grid;grid-template-columns:206px auto;align-items:center;font-size:26px;line-height:34px}
.as4-lab p b{font-size:72px;line-height:76px;font-weight:800;color:#6FE9F5;letter-spacing:-1px}
.as4-lab p b i{font-style:normal;font-size:40px;letter-spacing:0;margin-left:4px}
.as4-lab p span{display:block}
.as4-lab p s{display:block;text-decoration:none;color:#9C988F;word-spacing:-0.3em}
.as4-key{position:absolute;left:%(lx)spx;top:1006px;font-size:24px;line-height:32px;white-space:nowrap;color:#9C988F}
.as4-key b{color:#6FE9F5;font-weight:700}
.as4-wait .as4-lab,.as4-wait .as4-key,.as4-wait .as4-lead g{visibility:hidden}
.as4-wait .as4-lead g.on{visibility:visible}
.as4-wait .as4-lab.on,.as4-wait .as4-key.on{visibility:visible}
"""

TITLE2 = "山雀筆電：第二代的三個數字"      # 下一頁（示範換頁用）：同樣三個數字放大
P2_X, P2_BASE, P2_SIZE = [70, 690, 1310], 690, 430   # 三個大數字的左緣、基線、字級（px）


def page2_cover():
    """下一頁的三個大數字：用字元畫的字型畫出來，量每一格（8×13）蓋了幾成，回傳每格一個 0 到 9 的數字。"""
    from PIL import Image, ImageDraw, ImageFont
    f = TTFont(HERE / "vendor" / "jetbrains-mono-latin-800-normal.woff2")
    f.flavor = None
    buf = io.BytesIO()
    f.save(buf)
    buf.seek(0)
    font = ImageFont.truetype(buf, P2_SIZE)
    im = Image.new("L", (COLS * CW, ROWS * CH), 0)
    d = ImageDraw.Draw(im)
    for x, lab in zip(P2_X, LABELS):
        d.text((x, P2_BASE), lab[4], font=font, fill=255, anchor="ls")
    small = im.resize((COLS, ROWS), Image.BOX)
    return "".join(str(min(9, round(v / 255 * 9))) for v in small.tobytes())


def main():
    baked = node("A.render(%s)" % json.dumps(FINAL))
    text = TITLE + TITLE2 + KEYLINE + "".join("".join(l[2:]) for l in LABELS) + "→ 0123456789"
    chars = "".join(sorted(set("".join(baked.values())) - {"\n"} | set(text) | set(" .:-=+*#%@~;!|\u2022")))
    f400, n400 = font_uri(400, chars)
    f700, n700 = font_uri(700, chars)
    latin = "".join(c for c in chars if ord(c) < 0x2000 or c == "−")   # 字元畫用的字（含點線框的「•」）
    a400, m400 = art_font(400, latin)
    a700, m700 = art_font(700, latin)
    a800, m800 = art_font(800, latin)
    css = CSS % dict(a400=a400, a700=a700, a800=a800, f400=f400, f700=f700, lx=LX)
    out = ["<style>" + css + "</style>", '<div class="as4">', '<div class="as4-art">']
    for k in "dnmhwal":
        out.append(f'<pre class="as4-{k}">{html.escape(baked[k])}</pre>')
    out.append("</div>")
    out.append('<canvas class="as4-cv" width="1920" height="1080" aria-hidden="true"></canvas>')
    anchors = node("(function(){var st=%s;return %s.map(function(p){return A.anchor(st,p);});})()" % (json.dumps(FINAL), json.dumps([l[0] for l in LABELS])))
    out.append('<svg class="as4-lead" viewBox="0 0 1920 1080" aria-hidden="true">')
    for (part, row, *_), a in zip(LABELS, anchors):
        x, y, ty = (a[0] + 0.5) * CW, (a[1] + 0.5) * CH, row * CH + CH / 2
        d = ((LEAD_X - x) ** 2 + (ty - y) ** 2) ** 0.5
        k = 7 / d
        out.append(f'<g data-part="{part}"><line x1="{x + (LEAD_X - x) * k:.1f}" y1="{y + (ty - y) * k:.1f}" x2="{LEAD_X}" y2="{ty:.1f}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="6"/></g>')
    out.append("</svg>")
    out.append(f'<div class="as4-ttl">{html.escape(TITLE)}</div>')
    for part, row, name, did, big, unit, what, prev in LABELS:
        y = row * CH + CH // 2 - 20                       # 引線（那一列的中線）對到這一則第一行的中線
        out.append(f'<div class="as4-lab" data-part="{part}" style="top:{y}px"><h3>{html.escape(name)}<span>{html.escape(did)}</span></h3>'
                   f'<p><b>{html.escape(big)}<i>{html.escape(unit)}</i></b><span>{html.escape(what)}<s>{html.escape(prev)}</s></span></p></div>')
    k1, k2 = KEYLINE.split("：", 1)
    out.append(f'<div class="as4-key"><b>{html.escape(k1)}</b>：{html.escape(k2)}</div>')
    out.append("<script>" + (HERE / "as3d_tonal.js").read_text(encoding="utf-8") + "</script>")
    for x, (part, row, name, did, big, unit, what, prev) in zip(P2_X, LABELS):
        out.append(f'<div class="as4-p2n" style="left:{x + 10}px"><b>{html.escape(unit)}</b>{html.escape(name)}的{html.escape(what)}<s>{html.escape(prev)}</s></div>')
    ctrl = (HERE / "as_ctrl.js").read_text(encoding="utf-8")
    for key, val in dict(ORDER=[l[0] for l in LABELS], ROWOF={l[0]: l[1] for l in LABELS}, BASE=BASE, INSIDE=INSIDE, LCOL=LCOL, LEADX=LEAD_X,
                         P2=page2_cover(), TITLES=[TITLE, TITLE2]).items():
        assert f"__{key}__" in ctrl, key
        ctrl = ctrl.replace(f"__{key}__", json.dumps(val, ensure_ascii=False))
    out.append("<script>" + ctrl + "</script>")
    out.append("</div>")
    (HERE / "as.html").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"as.html：字元畫 {COLS}×{ROWS}，字型 {n400 + n700 + m400 + m700 + m800} bytes")


if __name__ == "__main__":
    main()
