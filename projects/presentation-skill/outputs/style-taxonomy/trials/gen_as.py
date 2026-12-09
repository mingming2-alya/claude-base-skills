#!/usr/bin/env python3
"""產生 as.html：ASCII 字元畫的招牌頁，第四版（2026-12-09，濃淡畫法）。

標竿是使用者給的參考（inputs/style-references/ascii-benchmark-2026-12-09.md）：
深色底、整片鋪滿字、字當墨點做出光影與體積、顏色極少、即時算而且會動。
題目是實體產品說明：虛構的「山雀筆電：第二代改了什麼」。

這一版的講究（做的時候逐條對照；標「※」的是簡單版可以省的）：
  1. 字是墨點，不是線：每一格的字由受光算出來（as3d_tonal.js）。平的面照濃淡挑字，
     輪廓照形狀挑字（一格取六個點，挑六塊墨量最接近的字；墨量由 glyph_table.py 從字型量出來）。
  2. 每種材質有自己的一組字：金屬是橫的筆畫加細顆粒，玻璃是點，鍵帽是一塊一塊，散熱片是直的筆畫，桌面是稀疏的灰塵。
     看得出材質，就不會整面同一個字。
  3. 整個畫面是一體的：桌面也在同一套算圖裡，只留筆電周圍一圈光，往外很快暗進黑色（使用者：背景不能搶）；
     筆電的影子落在桌上；螢幕是黑玻璃，照得出鍵盤（冰藍的鍵也照得到）。
  4. 看得到整台筆電：正面略高處往下看（透視，近大遠小），螢幕、鍵盤、觸控板都認得出來。
     鍵盤面在前面所以大，改過的零件看得清楚。鍵帽刻意畫得比真的少而大（四排十二顆），字元畫才分得出一顆一顆。
  5. 顏色只有三種意思：白＝筆電，冰藍＝第二代改過的零件，灰＝桌面。
  6. 改了什麼要畫得出來：改過的零件上方的鍵帽變成冰藍（零件越亮鍵越亮，風扇轉的時候鍵跟著一明一暗）；
     點線框是上一代主機板的範圍，框裡現在是三樣東西：縮小的主機板、多出來的風扇、加深的電池。
     掀開之後俯看內部，三個零件依序亮起。※（簡單版只留冰藍的鍵與說明）
  7. 是活的：風扇在轉，整台慢慢擺動，可以用手拖著轉；游標移到哪裡，光就偏向哪裡（影子與反光跟著動）。每一格都是當下算的。※
  8. 說明在右邊，句型一樣：零件、這一代做了什麼；換來的數字最大，旁邊寫它是什麼、上一代是多少。
     引線從零件拉到說明，跟著零件動；主機板的引線往上走，不穿過右邊的風扇。
  9. 動態照內容的順序：印出整台 → 外殼散掉、鏡頭靠近看內部 → 主機板、風扇、電池依序亮起 → 鏡頭退回、外殼長回去。
     外殼先散掉鏡頭才靠近，收的時候反過來，外殼不會蓋到標題。播完回到慢慢擺動。※
 10. 畫面一開始就是完成的樣子（由 Node 先算好寫進頁面），沒有程式也看得到。

簡單版不能省的：1、2、3、4、5、8、10。

走過的彎路：
  前三版把字當線畫工程圖（任意角度線圖 6.5 分、格點線框 7 分、加厚的格點圖 7.5 分），使用者指出沒有質感、看得出是程式排的，
  並給了濃淡畫法的參考；線圖因此整個不用，程式在 git 歷史裡。
  濃淡的第一張試畫把內部零件貼在純黑底上，她說像剝離的、不是一體；加了受光的桌面後又說背景太搶。
  第四版一開始是「一格一條光線、十階固定字、平行投影、斜看」：螢幕是最大的一塊空框，鍵盤面被壓成薄薄一條，零件糊成一團。
  接手後改的順序與原因：① 一格取六點、輪廓看形狀挑字（輪廓才不是鋸齒色塊）；② 但表面的小紋理也看形狀挑字會變成一鍋亂碼，
  所以只有輪廓看形狀，表面一律看濃淡，鍵帽與零件的紋理要大到跨好幾格；③ 輪廓用的字從全部符號減到十七個筆畫單純的，才有規律；
  ④ 平行投影斜看時螢幕永遠佔一半、鍵盤面很薄，改成透視的正面俯看；⑤ 透出來的零件原本整塊蓋掉鍵盤，改成鍵帽照畫、只是染色。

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
COLS, ROWS, CW, CH = 240, 68, 8, 16
TITLE = "山雀筆電：第二代改了什麼"

# 右邊的說明，由上到下的順序就是出現的順序（也是因果的順序）。
# 零件、停在第幾列、名稱、這一代做了什麼、換來的數字、單位、它是什麼、上一代是多少
LABELS = [
    ("board", 21, "主機板", "縮小，空出位置給風扇與電池", "82", "cm²", "面積", "上一代 192 cm²"),
    ("fan", 35, "散熱模組", "多一顆風扇", "43", "°C", "滿載時鍵盤面溫度", "上一代 48°C"),
    ("batt", 49, "電池", "加深 20 mm，容量 72 Wh", "16", "小時", "續航", "上一代 12 小時"),
]
LCOL = 156                            # 引線停在第幾欄
LX = (LCOL + 2) * CW + 6              # 說明的左緣
# 鏡頭：正面略高處往下看（透視）。鍵盤面在前面所以大，改過的零件看得清楚；螢幕在後面往後仰。
BASE = dict(yaw=0, pitch=50, dist=600, scale=3.1, ox=77, oy=46.2)      # 整台
INSIDE = dict(yaw=0, pitch=66, dist=600, scale=2.3, ox=77, oy=38.5)    # 外殼散掉後，更俯一點、更近一點看內部
FINAL = dict(BASE, open=0, t=0.4, fade=LCOL + 2, lit={k[0]: 1 for k in LABELS},
             leads=[dict(part=k[0], row=k[1], col=LCOL, n=999) for k in LABELS])
KEYLINE = "冰藍：第二代改過的零件　　點線：上一代主機板的範圍"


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
.as4-art{position:absolute;left:0;top:-4px;width:1920px;height:1088px;cursor:grab;touch-action:none}
.as4-art pre{position:absolute;inset:0;margin:0;font:700 13.3333px/16px "AsArt",monospace;white-space:pre;user-select:none}
.as4-w{color:#ECE8DF}
.as4-a{color:#6FE9F5;text-shadow:0 0 7px rgba(80,220,240,.6)}
.as4-h{color:#3FAFC4}
.as4-d{color:#5A5854}
.as4-l{color:#CFCBC2}
.as4-ttl{position:absolute;left:64px;top:30px;font-weight:700;font-size:52px;line-height:1.2;white-space:nowrap}
.as4-lab{position:absolute;left:%(lx)spx;width:620px;white-space:nowrap}
.as4-lab h3{margin:0;font-size:32px;line-height:40px;font-weight:700}
.as4-lab h3 span{font-weight:400;margin-left:20px;color:#D8D4CB}
.as4-lab p{margin:4px 0 0;display:grid;grid-template-columns:206px auto;align-items:center;font-size:26px;line-height:34px}
.as4-lab p b{font-size:72px;line-height:76px;font-weight:800;color:#6FE9F5;letter-spacing:-1px}
.as4-lab p b i{font-style:normal;font-size:40px;letter-spacing:0;margin-left:4px}
.as4-lab p span{display:block}
.as4-lab p s{display:block;text-decoration:none;color:#9C988F}
.as4-key{position:absolute;left:%(lx)spx;top:1000px;font-size:24px;line-height:32px;white-space:nowrap;color:#9C988F}
.as4-key b{color:#6FE9F5;font-weight:700}
.as4-wait .as4-lab,.as4-wait .as4-key{visibility:hidden}
.as4-wait .as4-lab.on,.as4-wait .as4-key.on{visibility:visible}
"""

# 頁面上的控制程式：平常慢慢擺動、風扇在轉、可以拖；按播放時走一遍「印出 → 掀開 → 依序亮起 → 合回去」
CTRL = r"""
(function(){
  var root=document.currentScript.parentNode, art=root.querySelector('.as4-art');
  var NAMES=['d','h','w','a','l'], L={};
  NAMES.forEach(function(n){L[n]=art.querySelector('.as4-'+n);});
  var ORDER=%(order)s, ROWOF=%(rowof)s, BASE=%(base)s, INSIDE=%(inside)s, LCOL=%(lcol)d, ROWS=%(rows)d;
  var playing=false, t0=0, clock=0, dyaw=0, dpitch=0, last=0, visible=true, raf=0, lx=0, lz=0, tlx=0, tlz=0;
  var still=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function ease(x){return x<0?0:x>1?1:x*x*(3-2*x);}
  function clamp(x){return x<0?0:x>1?1:x;}
  function mix(a,b,k){return a+(b-a)*k;}
  function show(p){root.querySelector('.as4-lab[data-part="'+p+'"]').classList.add('on');}
  function draw(st){var r=AS3D.render(st);NAMES.forEach(function(n){L[n].textContent=r[n];});}
  var T_PRINT=0.3, D_PRINT=2.2, T_OPEN=3.2, D_OPEN=2.6, T_FIRST=6.4, T_EACH=3.0, D_CLOSE=2.6;
  function state(now){
    var sway=Math.sin(clock*0.45)*4, st, k=0, kc=0, lit={}, leads=[], rows=ROWS;
    if(playing){
      var t=(now-t0)/1000, tClose=T_FIRST+ORDER.length*T_EACH;
      // 外殼先散掉，鏡頭才靠近；收的時候鏡頭先退回來，外殼才長回去（外殼不會蓋到標題）
      k=ease((t-T_OPEN)/(D_OPEN*0.55))-ease((t-tClose-D_CLOSE*0.45)/(D_CLOSE*0.55));
      kc=ease((t-T_OPEN-D_OPEN*0.35)/(D_OPEN*0.65))-ease((t-tClose)/(D_CLOSE*0.65));
      rows=Math.round(clamp((t-T_PRINT)/D_PRINT)*ROWS);
      ORDER.forEach(function(p,i){
        var u=t-(T_FIRST+i*T_EACH); if(u<0)return;
        lit[p]=1; leads.push({part:p,row:ROWOF[p],col:LCOL,n:Math.round(clamp((u-0.9)/0.9)*200)});
        if(u>1.8)show(p);
      });
      if(t>tClose+D_CLOSE){root.querySelector('.as4-key').classList.add('on');}
      if(t>tClose+D_CLOSE+0.6){playing=false;root.classList.remove('as4-wait');}
    } else { ORDER.forEach(function(p){lit[p]=1;leads.push({part:p,row:ROWOF[p],col:LCOL,n:999});}); }
    lx+=(tlx-lx)*0.18; lz+=(tlz-lz)*0.18;
    st={yaw:mix(BASE.yaw,INSIDE.yaw,kc)+sway*(1-0.6*kc)+dyaw, pitch:Math.max(24,Math.min(78,mix(BASE.pitch,INSIDE.pitch,kc)+dpitch)),
        scale:mix(BASE.scale,INSIDE.scale,kc), ox:mix(BASE.ox,INSIDE.ox,kc), oy:mix(BASE.oy,INSIDE.oy,kc), dist:BASE.dist,
        open:k, t:clock, lit:lit, leads:leads, rows:rows, fade:LCOL+2, lx:lx, lz:lz};
    return st;
  }
  function loop(now){
    raf=0;
    if(now-last>=48){ clock+=Math.min(0.1,(now-last)/1000); last=now; draw(state(now)); }
    if(playing||(visible&&!still)||drag) raf=requestAnimationFrame(loop);
  }
  function kick(){ if(!raf){ last=performance.now()-48; raf=requestAnimationFrame(loop); } }
  function play(){
    playing=true; t0=performance.now(); dyaw=0; dpitch=0; root.classList.add('as4-wait');
    root.querySelectorAll('.as4-lab,.as4-key').forEach(function(e){e.classList.remove('on');});
    kick();
  }
  var sc=root.closest('.scale');
  if(sc&&window.MutationObserver){new MutationObserver(function(){if(sc.classList.contains('play')&&!playing)play();}).observe(sc,{attributes:true,attributeFilter:['class']});}
  if(window.IntersectionObserver){new IntersectionObserver(function(es){visible=es[0].isIntersecting;if(visible)kick();}).observe(root);}
  var drag=null;
  art.addEventListener('pointerdown',function(e){if(playing)return;drag={x:e.clientX,y:e.clientY,yaw:dyaw,pitch:dpitch};art.setPointerCapture(e.pointerId);kick();});
  art.addEventListener('pointermove',function(e){
    if(!drag){var b=art.getBoundingClientRect();tlx=((e.clientX-b.left)/b.width-0.4)*1.1;tlz=((e.clientY-b.top)/b.height-0.5)*-0.8;return;}   // 沒按著：光跟著游標
    dyaw=Math.max(-60,Math.min(60,drag.yaw+(e.clientX-drag.x)*0.3));dpitch=Math.max(-24,Math.min(26,drag.pitch+(e.clientY-drag.y)*0.2));});
  art.addEventListener('pointerleave',function(){tlx=0;tlz=0;});
  art.addEventListener('pointerup',function(){drag=null;});
  art.addEventListener('pointercancel',function(){drag=null;});
  if(!still)kick();
})();
"""


def main():
    baked = node("A.render(%s)" % json.dumps(FINAL))
    text = TITLE + KEYLINE + "".join("".join(l[2:]) for l in LABELS) + "→ 0123456789"
    chars = "".join(sorted(set("".join(baked.values())) - {"\n"} | set(text) | set(" .:-=+*#%@o|")))
    f400, n400 = font_uri(400, chars)
    f700, n700 = font_uri(700, chars)
    latin = "".join(c for c in chars if ord(c) < 0x2000 or c == "−")
    a400, m400 = art_font(400, latin)
    a700, m700 = art_font(700, latin)
    a800, m800 = art_font(800, latin)
    css = CSS % dict(a400=a400, a700=a700, a800=a800, f400=f400, f700=f700, lx=LX)
    out = ["<style>" + css + "</style>", '<div class="as4">', '<div class="as4-art">']
    for k in "dhwal":
        out.append(f'<pre class="as4-{k}">{html.escape(baked[k])}</pre>')
    out.append("</div>")
    out.append(f'<div class="as4-ttl">{html.escape(TITLE)}</div>')
    for part, row, name, did, big, unit, what, prev in LABELS:
        y = -4 + row * CH + CH - 4 - 20                   # 引線（那一列的中線）對到這一則第一行的中線
        out.append(f'<div class="as4-lab" data-part="{part}" style="top:{y}px"><h3>{html.escape(name)}<span>{html.escape(did)}</span></h3>'
                   f'<p><b>{html.escape(big)}<i>{html.escape(unit)}</i></b><span>{html.escape(what)}<s>{html.escape(prev)}</s></span></p></div>')
    k1, k2 = KEYLINE.split("：", 1)
    out.append(f'<div class="as4-key"><b>{html.escape(k1)}</b>：{html.escape(k2)}</div>')
    out.append("<script>" + (HERE / "as3d_tonal.js").read_text(encoding="utf-8") + "</script>")
    out.append("<script>" + CTRL % dict(order=json.dumps([l[0] for l in LABELS]), rowof=json.dumps({l[0]: l[1] for l in LABELS}),
                                        base=json.dumps(BASE), inside=json.dumps(INSIDE), lcol=LCOL, rows=ROWS) + "</script>")
    out.append("</div>")
    (HERE / "as.html").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"as.html：字元畫 {COLS}×{ROWS}，字型 {n400 + n700 + m400 + m700 + m800} bytes")


if __name__ == "__main__":
    main()
