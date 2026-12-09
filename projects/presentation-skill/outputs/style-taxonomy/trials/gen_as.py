#!/usr/bin/env python3
"""產生 as.html：拆解製圖・ASCII 字元圖的招牌頁，第三版（2026-12-09，格點畫法）。

使用者的要求：招牌頁是這個風格的活招牌，定義這個風格的上限（招牌頁＝最精緻的做工）；
題目要是真實的簡報題型。這一版是實體產品說明：一台虛構的筆電拆開來，標出這一代改了什麼。

字元畫的講究（做的時候逐條對照；標「※」的是簡單版可以省的）：
  1. 字要看得出是字：每格 8×16，一個字就是一筆。字型用 JetBrains Mono（底線左右接得起來，橫線不會斷成虛線）。
  2. 零件對齊格點（as3d.js）：寬是橫的「_」、高是直的「|」、深度是一列一個「\\」（往左上斜，右邊才乾淨），
     所以每條稜線都是同一種字連成的，轉角照字元畫的老規矩接。
  3. 三個面三種深淺，用字的墨量分：上面留白，正面一排「=」，左側面「#」。零件因此有厚度，縮小了看也是一塊一塊的。※
  4. 由後往前一個一個蓋上去，被擋住的線不畫；零件之間留得出空隙（風扇與主機板之間 6 欄）。
  5. 線分三級：輪廓粗，面與面之間的稜線細，零件上的細節（鍵帽、葉片、晶片、電芯的縫、螺絲）細而淡。※
  6. 顏色只有兩種意思：紅＝這一代改的，灰＝沿用上一代的。還沒講到的零件是墨色。
  7. 改了什麼要畫得出來，不靠字：主機板縮小後，上一代的範圍用虛線留在原地；多的那顆風扇是紅的，
     葉片的方向跟舊的那顆相反；電池後面多出來的兩排畫斜線「/」（全圖唯一往右斜的字）。※
  8. 沒改的東西少畫：鍵盤面只畫前半（截斷線一道折），螢幕不畫；圖面留給改過的零件。
  9. 風扇是手排的：外圈是斜的橢圓，裡面一圈括號當彎葉片，中間是軸。圓的東西不硬用直線湊。※
 10. 骨架是拆解圖：左邊是拆開的東西，右邊是文字，中間拉引線；引線也是字元，從零件的面上出發，
     只走空的地方，不穿過別的零件，停在說明第一行的高度。五條裡四條是一條橫線，主機板那條多一段斜的。
 11. 右邊每一則的句型一樣：零件、這一代做了什麼；換來的數字（絕對值）最大，旁邊寫它是什麼、上一代是多少。
 12. 動態是這個媒材自己的：一列一列印出來，一列一列拆開（都是整格地跳），
     然後照右邊由上到下的順序（也是因果的順序），零件一個一個從上一代變成這一代、變紅、拉出引線。播完就靜止。※
 13. 畫面一開始就是完成的樣子（由 Node 先算好寫進頁面），沒有程式也看得到。

簡單版不能省的：1、2、4、6、8、10、11、13。

走過的彎路（記下來免得重來）：
  - 逐格算受光、用字元濃淡當照片：在這個解析度下每一層都糊成一片點。
  - 任意角度的線圖（每格 4×8，可以拖著轉）：字太小看不出是字，斜線一下「/」一下「//」。獨立審查 6.5 分。
    自由旋轉因此拿掉：任意角度下，線沒辦法都落在字元本來就有的方向上。
  - 格點線圖（每格 8×16，全部是空白線框、零件高 1 列、整台都畫）：乾淨但沒有份量，手機上只是一張細線圖；
    沒改的鍵盤面佔四成；主機板縮短只露出一列虛線。獨立審查 7 分。
  - 現在的做法：零件加厚、三個面三種深淺；鍵盤面截短；主機板的舊範圍畫成虛線；圖裡不再刻小字。
舊版（訂位系統的拆解圖，手排字元）保留在 gen_as_v2_flow.py。

執行：python3 gen_as.py（需要 node、fonttools、brotli）
"""
import html
import json
import pathlib
import subprocess

from chargrid import font_uri

from fontTools import subset
from fontTools.ttLib import TTFont
import base64
import io

HERE = pathlib.Path(__file__).parent
COLS, ROWS, CW, CH = 145, 60, 8, 16
AX, AY = 40, 60                      # 畫的左上角
TITLE = "山雀筆電：第二代改了什麼"

# 右邊的說明，由上到下的順序就是出現的順序。每一則的句型一樣：
# 零件、名稱、這一代做了什麼；換來的數字（絕對值）、單位、它是什麼、上一代是多少
LABELS = [
    ("board", "主機板", "縮小，空出位置給風扇與電池", "82", "cm²", "面積", "上一代 192 cm²"),
    ("fan", "散熱模組", "多一顆風扇", "43", "°C", "滿載時鍵盤面溫度", "上一代 48°C"),
    ("batt", "電池", "加深 20 mm，54 → 72 Wh", "16", "小時", "續航", "上一代 12 小時"),
]
# 沿用上一代的零件：只有名稱，灰字
OLD = [("deck", "鍵盤面"), ("base", "底蓋")]
LX = 1218                             # 說明的左緣
ALL = [k[0] for k in LABELS] + [k[0] for k in OLD]
FINAL = dict(l1=8, l2=24, pull=5, bs=3, bt=2, fan=1, lit={k[0]: 1 for k in LABELS}, lead={k: 999 for k in ALL})


def node(expr):
    js = "const A=require(%s);process.stdout.write(JSON.stringify(%s));" % (json.dumps(str(HERE / "as3d.js")), expr)
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


def art_font(weight, chars):
    """字元畫用的字型：JetBrains Mono（SIL OFL 1.1，放在 vendor/），只留用到的字，包成 data URI。
    選它是因為底線「_」左右接得起來，橫線不會斷成虛線；每個字寬 0.6 em，所以字級 13.33px 時剛好一格 8px。"""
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
/* 拆解製圖・ASCII 字元圖（第三版）：筆電拆解，字元畫由 as3d.js 畫在格點上。內容為虛構。由 gen_as.py 產生。 */
@font-face{font-family:"AsArt";font-weight:400;src:url(%(a400)s) format("woff2")}
@font-face{font-family:"AsArt";font-weight:700;src:url(%(a700)s) format("woff2")}
@font-face{font-family:"AsArt";font-weight:800;src:url(%(a800)s) format("woff2")}
@font-face{font-family:"AsMono";font-weight:400;src:url(%(f400)s) format("woff2")}
@font-face{font-family:"AsMono";font-weight:700;src:url(%(f700)s) format("woff2")}
.as3{position:absolute;inset:0;background:#F4F0E6;color:#1B1A18;font-family:"AsArt","AsMono",monospace;overflow:hidden}
.as3::before{content:"";position:absolute;inset:0;opacity:.5;mix-blend-mode:multiply;pointer-events:none;
  background-image:url("data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' width='320' height='320'%%3E%%3Cfilter id='n'%%3E%%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='3' seed='11'/%%3E%%3CfeColorMatrix values='0 0 0 0 .5 0 0 0 0 .46 0 0 0 0 .38 0 0 0 .2 0'/%%3E%%3C/filter%%3E%%3Crect width='320' height='320' filter='url(%%23n)'/%%3E%%3C/svg%%3E")}
.as3-ttl{position:absolute;left:64px;top:28px;font-weight:700;font-size:52px;line-height:1.2;white-space:nowrap}
.as3-art{position:absolute;left:%(ax)spx;top:%(ay)spx;width:%(aw)spx;height:%(ah)spx}
.as3-art pre{position:absolute;inset:0;margin:0;font:400 13.3333px/16px "AsArt",monospace;white-space:pre;user-select:none;text-shadow:0 0 .6px currentColor}
.as3-art .as3-cold{color:#57534B;font-weight:800}
.as3-art .as3-faint{color:#777268}
.as3-art .as3-coldi{color:#57534B}
.as3-art .as3-linei{color:#8C1A12}
.as3-art .as3-lead{color:#69645B}
.as3-art .as3-line{color:#8C1A12;font-weight:800}
.as3-art .as3-hot{color:#C4372A;font-weight:700}
.as3-art .as3-ink{color:#1B1A18;font-weight:800}
.as3-art .as3-inkd{color:#1B1A18}
.as3-lab{position:absolute;left:%(lx)spx;width:680px;white-space:nowrap}
.as3-lab h3{margin:0;font-size:32px;line-height:40px;font-weight:700}
.as3-lab h3 span{font-weight:400;margin-left:22px}
.as3-lab s{text-decoration:none;color:#69645B}
.as3-lab h3 b{font-weight:700;color:#B4281F}
.as3-lab p{margin:2px 0 0;display:flex;align-items:baseline;font-size:28px;line-height:1}
.as3-lab p b{font-size:72px;line-height:76px;font-weight:700;color:#B4281F;letter-spacing:-1px}
.as3-lab p b i{font-style:normal;font-size:40px;letter-spacing:0;margin-left:6px}
.as3-lab p span{margin-left:24px}
.as3-lab p s{margin-left:22px}
.as3-old{font-size:28px;line-height:40px;color:#69645B}
.as3-old b{font-weight:700;margin-right:22px}
.as3-key{position:absolute;left:%(lx)spx;top:176px;font-size:24px;line-height:44px;white-space:nowrap;color:#69645B}
.as3-key i{font-style:normal;font-weight:700;color:#B4281F;display:inline-block;width:112px}
.as3-wait .as3-lab,.as3-wait .as3-key{visibility:hidden}
.as3-wait .as3-lab.on,.as3-wait .as3-key.on{visibility:visible}
"""

# 頁面上的控制程式：一列一列印出來 → 一列一列拆開 → 沿用的零件標上名稱 → 改過的零件一個一個從上一代變成這一代
CTRL = r"""
(function(){
  var root=document.currentScript.parentNode, art=root.querySelector('.as3-art');
  var NAMES=AS3D.NAMES, L={};
  NAMES.forEach(function(n){L[n]=art.querySelector('.as3-'+n);});
  var ORDER=%(order)s, OLD=%(old)s, FINAL=%(final)s, LEN=%(len)s;
  var raf=0, playing=false, last='';
  function draw(st){var k=JSON.stringify(st);if(k===last)return;last=k;var r=AS3D.render(st);NAMES.forEach(function(n){L[n].textContent=r[n];});}
  function ease(x){return x<0?0:x>1?1:x*x*(3-2*x);}
  function clamp(x){return x<0?0:x>1?1:x;}
  function show(p){root.querySelector('.as3-lab[data-part="'+p+'"]').classList.add('on');}
  var T_PRINT=0.4, D_PRINT=2.4, T_OPEN=3.4, D_OPEN=3.2, T_OLD=7.2, T_FIRST=9.6, T_EACH=3.0;
  function play(){
    cancelAnimationFrame(raf);playing=true;root.classList.add('as3-wait');
    root.querySelectorAll('.as3-lab,.as3-key').forEach(function(e){e.classList.remove('on');});
    var t0=performance.now();
    (function step(now){
      var t=(now-t0)/1000, e=ease((t-T_OPEN)/D_OPEN);
      var st={l1:Math.round(FINAL.l1*e),l2:Math.round(FINAL.l2*e),pull:Math.round(FINAL.pull*e),bs:0,bt:0,fan:0,lit:{},lead:{},rows:%(first)d+Math.round(clamp((t-T_PRINT)/D_PRINT)*(%(rows)d-%(first)d))};
      OLD.forEach(function(p){ var u=t-T_OLD; if(u<0)return; st.lead[p]=Math.round(clamp(u/0.8)*LEN[p]); if(u>0.8)show(p); });
      ORDER.forEach(function(p,i){
        var u=t-(T_FIRST+i*T_EACH); if(u<0)return;
        st.lit[p]=1;
        if(p==='board')st.bs=u<0.4?0:u<0.7?1:u<1.0?2:3;
        if(p==='fan')st.fan=u<0.4?0:1;
        if(p==='batt')st.bt=u<0.4?0:u<0.8?1:2;
        st.lead[p]=Math.round(clamp((u-1.3)/0.8)*LEN[p]);
        if(u>2.1)show(p);
      });
      var end=T_FIRST+ORDER.length*T_EACH;
      if(t>end-0.5)root.querySelector('.as3-key').classList.add('on');
      draw(st);
      if(t<end) raf=requestAnimationFrame(step); else {playing=false;root.classList.remove('as3-wait');draw(FINAL);}
    })(t0);
  }
  var sc=root.closest('.scale');
  if(sc&&window.MutationObserver){new MutationObserver(function(){if(sc.classList.contains('play')&&!playing)play();}).observe(sc,{attributes:true,attributeFilter:['class']});}
})();
"""


def main():
    baked = node("A.render(%s)" % json.dumps(FINAL))
    compact = node("A.plain(%s)" % json.dumps(dict(l1=0, l2=0, pull=0, bs=0, bt=0, fan=0))).split("\n")
    first = next(i for i, r in enumerate(compact) if r.strip())      # 合著的時候最上面一列：從這一列開始印
    lead = node("Object.fromEntries(Object.entries(A.LEAD).map(([k,v])=>[k,{len:v.length,row:v[v.length-1][1]}]))")
    text = TITLE + "".join("".join(l[1:]) for l in LABELS) + "".join(o[1] for o in OLD) + "沿用上一代的範圍電池加深部分→ 0123456789"
    chars = "".join(sorted(set("".join(baked.values())) - {"\n"} | set(text) | set(" _|/\\.-'()[]:=#o+0123456789")))
    f400, n400 = font_uri(400, chars)
    f700, n700 = font_uri(700, chars)
    latin = "".join(c for c in chars if ord(c) < 0x2000 or c == "−")
    a400, m400 = art_font(400, latin)
    a700, m700 = art_font(700, latin)
    a800, m800 = art_font(800, latin)
    css = CSS % dict(a400=a400, a700=a700, a800=a800, f400=f400, f700=f700, ax=AX, ay=AY, aw=COLS * CW, ah=ROWS * CH, lx=LX)
    out = ["<style>" + css + "</style>", '<div class="as3">', f'<div class="as3-ttl">{html.escape(TITLE)}</div>',
           '<div class="as3-art">']
    for k in ("faint", "coldi", "cold", "lead", "hot", "linei", "line", "inkd", "ink"):
        out.append(f'<pre class="as3-{k}">{html.escape(baked[k])}</pre>')
    out.append("</div>")

    def top(part):                     # 引線停在這一則第一行的高度
        return AY + (lead[part]["row"] + 1) * CH - 27

    for part, name, did, big, unit, what, prev in LABELS:
        out.append(f'<div class="as3-lab" data-part="{part}" style="top:{top(part)}px"><h3>{html.escape(name)}<span>{html.escape(did)}</span></h3>'
                   f'<p><b>{html.escape(big)}<i>{html.escape(unit)}</i></b><span>{html.escape(what)}</span><s>{html.escape(prev)}</s></p></div>')
    for part, name in OLD:
        out.append(f'<div class="as3-lab as3-old" data-part="{part}" style="top:{top(part)}px"><b>{html.escape(name)}</b>沿用上一代</div>')
    out.append('<div class="as3-key"><div><i>_ _ _ _</i>上一代主機板的範圍</div><div><i>////</i>電池加深的部分</div></div>')
    out.append("<script>" + (HERE / "as3d.js").read_text(encoding="utf-8") + "</script>")
    out.append("<script>" + CTRL % dict(order=json.dumps([l[0] for l in LABELS]), old=json.dumps([o[0] for o in OLD]), final=json.dumps(FINAL),
                                        len=json.dumps({k: v["len"] for k, v in lead.items()}), rows=ROWS, first=first) + "</script>")
    out.append("</div>")
    (HERE / "as.html").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"as.html：字元畫 {COLS}×{ROWS}，字型 {n400 + n700 + m400 + m700 + m800} bytes")


if __name__ == "__main__":
    main()
