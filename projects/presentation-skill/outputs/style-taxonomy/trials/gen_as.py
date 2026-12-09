#!/usr/bin/env python3
"""產生 as.html：拆解製圖・ASCII 字元圖的招牌頁，第三版（2026-12-09）。

使用者的要求：招牌頁是這個風格的活招牌，定義這個風格的上限；題目要是真實的簡報題型。
這一版的題目是實體產品說明：一台筆電（虛構的 K14）拆開來，標出這一代跟上一代不同的地方。

字元畫的講究（做的時候逐條對照）：
  1. 畫是算出來的：as3d.js 把立體的筆電模型逐格射線算成字元。面用字元的濃淡表現受光與表面花紋
     （鍵帽、扇葉、鰭片、電芯、玻璃反光），輪廓與轉折用 | - / \\ 描。字元小而密（每格 6×12）。
  2. 只有兩種墨色有意思：紅＝這一代改的零件，灰＝沿用上一代的。引線與文字用墨黑。
  3. 骨架是拆解圖：左邊是拆開的東西，右邊是文字，中間拉引線；引線也是字元畫的一部分。
  4. 說明文字不小於 26px，用等寬字，數字是主角：每個改動都寫「上一代 → 這一代」與它換來什麼。
  5. 動態是這個媒材自己的：整台先合著轉一個角度，再一層一層拆開，然後照由上到下的順序，
     改過的零件一個一個變紅、拉出引線、出現說明。播完就靜止；之後可以用手拖著轉。
  6. 畫面一開始就是完成的樣子（由 Node 先算好寫進頁面），沒有程式也看得到。

舊版（訂位系統的拆解圖，手排字元）保留在 gen_as_v2_flow.py。

執行：python3 gen_as.py（需要 node、fonttools、brotli）
"""
import html
import json
import pathlib
import subprocess

from chargrid import font_uri

HERE = pathlib.Path(__file__).parent
COLS, ROWS, CW, CH = 172, 76, 6, 12
AX, AY = 54, 138                      # 畫的左上角
TITLE = "K14 筆電第二代：這一代改了什麼"

# 右邊的說明：零件、名稱、上一代 → 這一代、換來什麼。由上到下的順序就是出現的順序。
LABELS = [
    ("thermal", "散熱模組", "單風扇", "雙風扇", "滿載時鍵盤面", "48°C", "43°C"),
    ("board", "主機板", "面積 100%", "82%", "空出的位置", "", "給電池"),
    ("batt", "電池", "56 Wh", "70 Wh", "續航", "9 小時", "12 小時"),
    ("base", "底蓋", "鋁", "鎂鋁", "整機", "1.42 kg", "1.29 kg"),
]
LX = 1130                             # 說明的左緣
LY0, LSTEP = 300, 172                 # 第一則的頂、每則的間距
FINAL = dict(yaw=32, pitch=30, explode=1, scale=1.5, lit={k[0]: 1 for k in LABELS})


def leaders():
    out = []
    for i, lab in enumerate(LABELS):
        row = round((LY0 + i * LSTEP + 22 - AY) / CH)
        out.append(dict(part=lab[0], row=row, turn=150 + i * 4))
    return out


def bake(state):
    js = "const A=require(%s);process.stdout.write(JSON.stringify(A.render(%s)));" % (json.dumps(str(HERE / "as3d.js")), json.dumps(state))
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


CSS = """
/* 拆解製圖・ASCII 字元圖（第三版）：筆電拆解，字元畫由 as3d.js 即時算出。內容為虛構。由 gen_as.py 產生。 */
@font-face{font-family:"AsMono";font-weight:400;src:url(%(f400)s) format("woff2")}
@font-face{font-family:"AsMono";font-weight:700;src:url(%(f700)s) format("woff2")}
.as3{position:absolute;inset:0;background:#F4F0E6;color:#1C1B19;font-family:"AsMono",monospace;overflow:hidden}
.as3::before{content:"";position:absolute;inset:0;opacity:.5;mix-blend-mode:multiply;pointer-events:none;
  background-image:url("data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' width='240' height='240'%%3E%%3Cfilter id='n'%%3E%%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' seed='7'/%%3E%%3CfeColorMatrix values='0 0 0 0 .55 0 0 0 0 .5 0 0 0 0 .42 0 0 0 .16 0'/%%3E%%3C/filter%%3E%%3Crect width='240' height='240' filter='url(%%23n)'/%%3E%%3C/svg%%3E")}
.as3-ttl{position:absolute;left:54px;top:44px;font-weight:700;font-size:58px;line-height:1.2;white-space:nowrap}
.as3-art{position:absolute;left:%(ax)spx;top:%(ay)spx;width:%(aw)spx;height:%(ah)spx;cursor:grab;touch-action:none}
.as3-art pre{position:absolute;inset:0;margin:0;font:400 12px/12px "AsMono",monospace;white-space:pre;user-select:none}
.as3-cold{color:#48443D;font-weight:700}
.as3-hot{color:#A81F17;font-weight:700}
.as3-ink{color:#1C1B19}
.as3-lab{position:absolute;left:%(lx)spx;width:760px}
.as3-lab h3{margin:0;font-size:40px;line-height:1.15;font-weight:700}
.as3-lab p{margin:8px 0 0;font-size:30px;line-height:1.3;white-space:nowrap}
.as3-lab b{font-weight:700;color:#B4281F}
.as3-lab s{text-decoration:none;color:#6B665C}
.as3-key{position:absolute;left:54px;top:1018px;font-size:26px;white-space:nowrap}
.as3-key i{font-style:normal;font-weight:700}
.as3-key .h{color:#B4281F}.as3-key .c{color:#5F5A51}
.as3-wait .as3-lab{visibility:hidden}
.as3-wait .as3-lab.on{visibility:visible}
"""

# 頁面上的控制程式：播放（合著轉 → 拆開 → 一個一個變紅）與拖曳轉動
CTRL = r"""
(function(){
  var root=document.currentScript.parentNode, art=root.querySelector('.as3-art');
  var L={hot:art.querySelector('.as3-hot'),cold:art.querySelector('.as3-cold'),ink:art.querySelector('.as3-ink')};
  var ORDER=%(order)s, LEAD=%(leaders)s, FINAL=%(final)s;
  var st={yaw:FINAL.yaw,pitch:FINAL.pitch,explode:1,scale:FINAL.scale,ox:FINAL.ox,oy:FINAL.oy,lit:FINAL.lit,leaders:LEAD}, raf=0, playing=false;
  function draw(){var r=AS3D.render(st);L.hot.textContent=r.hot;L.cold.textContent=r.cold;L.ink.textContent=r.ink;}
  function ease(x){return x<0?0:x>1?1:x*x*(3-2*x);}
  function play(){
    cancelAnimationFrame(raf);playing=true;root.classList.add('as3-wait');
    root.querySelectorAll('.as3-lab').forEach(function(e){e.classList.remove('on');});
    var t0=performance.now();
    (function step(now){
      var t=(now-t0)/1000, lit={};
      st.yaw=FINAL.yaw+34*(1-ease(t/2.6)); st.pitch=FINAL.pitch;
      st.explode=ease((t-2.9)/2.8);
      ORDER.forEach(function(p,i){ if(t>6.2+i*1.7){lit[p]=1;root.querySelector('.as3-lab[data-part="'+p+'"]').classList.add('on');} });
      st.lit=lit; draw();
      if(t<6.2+ORDER.length*1.7) raf=requestAnimationFrame(step); else {playing=false;st.lit=FINAL.lit;root.classList.remove('as3-wait');draw();}
    })(t0);
  }
  var sc=root.closest('.scale');
  if(sc&&window.MutationObserver){var was=sc.classList.contains('play');new MutationObserver(function(){var is=sc.classList.contains('play');if(is&&!playing)play();was=is;}).observe(sc,{attributes:true,attributeFilter:['class']});}
  var drag=null;
  art.addEventListener('pointerdown',function(e){if(playing)return;drag={x:e.clientX,y:e.clientY,yaw:st.yaw,pitch:st.pitch};art.setPointerCapture(e.pointerId);});
  art.addEventListener('pointermove',function(e){if(!drag)return;st.yaw=drag.yaw+(e.clientX-drag.x)*0.35;st.pitch=Math.max(12,Math.min(58,drag.pitch+(e.clientY-drag.y)*0.25));cancelAnimationFrame(raf);raf=requestAnimationFrame(draw);});
  art.addEventListener('pointerup',function(){drag=null;});
  draw();
})();
"""


def fit(state):
    """把整台筆電放進畫的範圍中間：先算一次，量出外框，再調位置。"""
    for _ in range(2):
        b = bake(dict(state, leaders=[]))
        rows = [("".join(a if a != " " else c for a, c in zip(h, k))) for h, k in zip(b["hot"].split("\n"), b["cold"].split("\n"))]
        ys = [i for i, r in enumerate(rows) if r.strip()]
        xs = [j for r in rows for j, ch in enumerate(r) if ch != " "]
        state["ox"] = state.get("ox", 70) + (2 + 140) / 2 - (min(xs) + max(xs)) / 2
        state["oy"] = state.get("oy", 44) + (ROWS - 1) / 2 - (min(ys) + max(ys)) / 2
        print("外框", min(xs), max(xs), min(ys), max(ys))
    return state


def main():
    fit(FINAL)
    final = dict(FINAL, leaders=leaders())
    baked = bake(final)
    art_chars = set("".join(baked.values())) - {"\n"}
    text = TITLE + "".join("".join(l[1:]) for l in LABELS) + "上一代這一代改的沿用螢幕鍵盤面→：，（）紅灰色可以用手拖著轉 0123456789.%°CkgWh"
    f400, n400 = font_uri(400, "".join(sorted(art_chars | set(text) | {" "})))
    f700, n700 = font_uri(700, "".join(sorted(art_chars | set(text) | {" "})))
    css = CSS % dict(f400=f400, f700=f700, ax=AX, ay=AY, aw=COLS * CW, ah=ROWS * CH, lx=LX)
    out = ["<style>" + css + "</style>", '<div class="as3">', f'<div class="as3-ttl">{html.escape(TITLE)}</div>',
           '<div class="as3-art">',
           f'<pre class="as3-cold">{html.escape(baked["cold"])}</pre>',
           f'<pre class="as3-hot">{html.escape(baked["hot"])}</pre>',
           f'<pre class="as3-ink">{html.escape(baked["ink"])}</pre>', "</div>"]
    for i, (part, name, was, now, what, w2, n2) in enumerate(LABELS):
        y = LY0 + i * LSTEP
        second = f'{html.escape(what)}　<s>{html.escape(w2)} →</s> <b>{html.escape(n2)}</b>' if w2 else f'{html.escape(what)}<b>{html.escape(n2)}</b>'
        out.append(f'<div class="as3-lab" data-part="{part}" style="top:{y}px"><h3>{html.escape(name)}</h3>'
                   f'<p><s>{html.escape(was)} →</s> <b>{html.escape(now)}</b></p><p>{second}</p></div>')
    out.append('<div class="as3-key"><i class="h">紅色</i>：這一代改的　<i class="c">灰色</i>：沿用上一代（螢幕、鍵盤面）　可以用手拖著轉</div>')
    out.append("<script>" + (HERE / "as3d.js").read_text(encoding="utf-8") + "</script>")
    out.append("<script>" + CTRL % dict(order=json.dumps([l[0] for l in LABELS]), leaders=json.dumps(leaders()), final=json.dumps(FINAL)) + "</script>")
    out.append("</div>")
    (HERE / "as.html").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"as.html：字元畫 {COLS}×{ROWS}，字型 {n400 + n700} bytes")


if __name__ == "__main__":
    main()
