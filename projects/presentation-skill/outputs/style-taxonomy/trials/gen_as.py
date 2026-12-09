#!/usr/bin/env python3
"""產生 as.html：拆解製圖・ASCII 字元圖的招牌頁，第三版（2026-12-09）。

使用者的要求：招牌頁是這個風格的活招牌，定義這個風格的上限；題目要是真實的簡報題型。
這一版的題目是實體產品說明：一台筆電（虛構的 K14）拆開來，標出這一代跟上一代不同的地方。

字元畫的講究（做的時候逐條對照）：
  1. 畫是算出來的立體模型（as3d.js），用字元畫自己的立體畫法（斜投影）：寬是橫的、高是直的、
     深度往右上斜，所以稜線剛好落在字元本來就有的方向上（_ 與 -、|、/）。
  2. 面：每個面只給一種深淺（上面最淡、正面次之、右側面最深），被別的零件遮到光的地方再深一階，
     用對應墨量的字元；底蓋的上面留白。字元小而密（每格 4×8）。
  3. 線：稜線、圓的邊、零件上的細節（扇葉、鰭片、電芯的縫、標籤、進氣孔、鍵帽、觸控板、
     螢幕內框與玻璃斜線）都是立體的線段，投影後換成字元，被擋住的不畫。
  4. 顏色只有兩種意思：紅＝這一代改的零件（面是紅、線是深紅），灰線＝沿用上一代的（螢幕、鍵盤面，
     只畫線不填面）。引線與文字用墨黑。虛線＝上一代電池的後緣，多出來的那一條比較密。
  5. 骨架是拆解圖：左邊是拆開的東西（螢幕、鍵盤面、散熱模組、主機板、電池、底蓋），右邊是文字，
     中間拉引線；引線也是字元。
  6. 右邊每一項：零件與改了什麼一行，換來的數字最大，旁邊寫它是什麼、上一代是多少。
  7. 動態是這個媒材自己的：整台先合著轉過來，再一層一層拆開，然後由上到下，改過的零件一個一個
     變紅、拉出引線、出現說明。播完就靜止；之後可以用手拖著轉。
  8. 畫面一開始就是完成的樣子（由 Node 先算好寫進頁面），沒有程式也看得到。

走過的彎路（記下來免得重來）：先試過「逐格算受光、用字元濃淡當照片」的畫法，在這個解析度下
每一層都糊成一片點；改成「工程線圖＋每面一種深淺」，再把投影從任意角度改成斜投影，線才乾淨。

舊版（訂位系統的拆解圖，手排字元）保留在 gen_as_v2_flow.py。

執行：python3 gen_as.py（需要 node、fonttools、brotli）
"""
import html
import json
import pathlib
import subprocess

from chargrid import font_uri

HERE = pathlib.Path(__file__).parent
COLS, ROWS, CW, CH = 240, 116, 4, 8
AX, AY = 40, 126                      # 畫的左上角
FIT_COLS, FIT_ROWS = (3, 196), (5, 111)  # 筆電要放進的範圍（右邊留給引線）
TITLE = "K14 筆電第二代：這一代改了什麼"

# 右邊的說明，由上到下的順序就是出現的順序：
# 零件、名稱、改了什麼（上一代、這一代）、換來的數字、它是什麼、上一代是多少
LABELS = [
    ("thermal", "散熱模組", "單風扇", "雙風扇", "43°C", "滿載時鍵盤面", "上一代 48°C"),
    ("board", "主機板", "", "面積縮小", "82%", "面積，空出的位置讓給電池", "上一代 100%"),
    ("batt", "電池", "56 Wh", "70 Wh", "12 小時", "續航", "上一代 9 小時"),
    ("base", "底蓋", "鋁", "鎂鋁", "1.29 kg", "整機重量", "上一代 1.42 kg"),
]
LX = 1040                             # 說明的左緣
LY0, LSTEP = 196, 200                 # 第一則的頂、每則的間距
FINAL = dict(yaw=0, pitch=0, obl=1, explode=1, scale=1.0, lit={k[0]: 1 for k in LABELS})


def leaders():
    return [dict(part=lab[0], row=round((LY0 + i * LSTEP + 20 - AY) / CH), turn=214 + i * 6) for i, lab in enumerate(LABELS)]


def bake(state):
    js = "const A=require(%s);process.stdout.write(JSON.stringify(A.render(%s)));" % (json.dumps(str(HERE / "as3d.js")), json.dumps(state))
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


def fit(state):
    """把整台筆電放大、移到範圍的正中間：算一次，量外框，調大小與位置，重複幾次。"""
    state.setdefault("ox", 100)
    state.setdefault("oy", 58)
    for _ in range(4):
        b = bake(dict(state, leaders=[]))
        rows = ["".join(next((c for c in cs if c != " "), " ") for cs in zip(*trio))
                for trio in zip(*(b[k].split("\n") for k in ("hot", "line", "cold")))]
        ys = [i for i, r in enumerate(rows) if r.strip()]
        xs = [j for r in rows for j, ch in enumerate(r) if ch != " "]
        w, h = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
        k = min((FIT_COLS[1] - FIT_COLS[0]) / w, (FIT_ROWS[1] - FIT_ROWS[0]) / h)
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        state["ox"] = sum(FIT_COLS) / 2 - (cx - state["ox"]) * k
        state["oy"] = sum(FIT_ROWS) / 2 - (cy - state["oy"]) * k
        state["scale"] *= k
    print("外框", min(xs), max(xs), min(ys), max(ys), "比例 %.2f" % state["scale"])
    return state


CSS = """
/* 拆解製圖・ASCII 字元圖（第三版）：筆電拆解，字元畫由 as3d.js 即時算出。內容為虛構。由 gen_as.py 產生。 */
@font-face{font-family:"AsMono";font-weight:400;src:url(%(f400)s) format("woff2")}
@font-face{font-family:"AsMono";font-weight:700;src:url(%(f700)s) format("woff2")}
.as3{position:absolute;inset:0;background:#F3EFE4;color:#1C1B19;font-family:"AsMono",monospace;overflow:hidden}
.as3::before{content:"";position:absolute;inset:0;opacity:.55;mix-blend-mode:multiply;pointer-events:none;
  background-image:url("data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' width='240' height='240'%%3E%%3Cfilter id='n'%%3E%%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' seed='7'/%%3E%%3CfeColorMatrix values='0 0 0 0 .55 0 0 0 0 .5 0 0 0 0 .42 0 0 0 .16 0'/%%3E%%3C/filter%%3E%%3Crect width='240' height='240' filter='url(%%23n)'/%%3E%%3C/svg%%3E")}
.as3-ttl{position:absolute;left:54px;top:36px;font-weight:700;font-size:58px;line-height:1.2;white-space:nowrap}
.as3-art{position:absolute;left:%(ax)spx;top:%(ay)spx;width:%(aw)spx;height:%(ah)spx;cursor:grab;touch-action:none}
.as3-art pre{position:absolute;inset:0;margin:0;font:700 8px/8px "AsMono",monospace;white-space:pre;user-select:none}
.as3-cold{color:#7C776C}
.as3-hot{color:#C2392B}
.as3-line{color:#7E140D}
.as3-ink{color:#1C1B19}
.as3-lab{position:absolute;left:%(lx)spx;width:840px;white-space:nowrap}
.as3-lab h3{margin:0;font-size:32px;line-height:40px;font-weight:700}
.as3-lab h3 span{font-weight:400;margin-left:20px}
.as3-lab s{text-decoration:none;color:#6E695F}
.as3-lab b{font-weight:700;color:#B4281F}
.as3-lab p{margin:2px 0 0;display:flex;align-items:baseline;gap:22px;font-size:28px;line-height:1}
.as3-lab p b{font-size:78px;line-height:88px;letter-spacing:-1px}
.as3-key{position:absolute;left:%(lx)spx;top:1002px;font-size:24px;white-space:nowrap;color:#3A3833}
.as3-key i{font-style:normal;font-weight:700}
.as3-key .h{color:#B4281F}.as3-key .c{color:#6E695F}
.as3-wait .as3-lab{visibility:hidden}
.as3-wait .as3-lab.on{visibility:visible}
"""

# 頁面上的控制程式：播放（合著轉過來 → 拆開 → 一個一個變紅）與拖曳轉動
CTRL = r"""
(function(){
  var root=document.currentScript.parentNode, art=root.querySelector('.as3-art');
  var L={hot:art.querySelector('.as3-hot'),line:art.querySelector('.as3-line'),cold:art.querySelector('.as3-cold'),ink:art.querySelector('.as3-ink')};
  var ORDER=%(order)s, LEAD=%(leaders)s, FINAL=%(final)s;
  var st={yaw:0,pitch:0,obl:1,explode:1,scale:FINAL.scale,ox:FINAL.ox,oy:FINAL.oy,lit:FINAL.lit,leaders:LEAD}, raf=0, playing=false;
  function draw(){var r=AS3D.render(st);L.hot.textContent=r.hot;L.line.textContent=r.line;L.cold.textContent=r.cold;L.ink.textContent=r.ink;}
  function ease(x){return x<0?0:x>1?1:x*x*(3-2*x);}
  // 轉動的姿勢：正面時用斜投影；轉開之後斜投影慢慢退掉，換成真的從上面往下看 30 度
  var tilt=0;
  function pose(yaw,tl){st.yaw=yaw;tilt=tl;var o=Math.max(0,1-Math.abs(yaw)/26);st.obl=o;st.pitch=30*(1-o)+tl;}
  var T_TURN=3.0, T_OPEN=3.2, T_FIRST=6.8, T_EACH=1.9;
  function play(){
    cancelAnimationFrame(raf);playing=true;root.classList.add('as3-wait');
    root.querySelectorAll('.as3-lab').forEach(function(e){e.classList.remove('on');});
    var t0=performance.now();
    (function step(now){
      var t=(now-t0)/1000, lit={};
      pose(38*(1-ease(t/T_TURN)),0);
      st.explode=ease((t-T_OPEN)/3.0);
      ORDER.forEach(function(p,i){ if(t>T_FIRST+i*T_EACH){lit[p]=1;root.querySelector('.as3-lab[data-part="'+p+'"]').classList.add('on');} });
      st.lit=lit; draw();
      if(t<T_FIRST+ORDER.length*T_EACH) raf=requestAnimationFrame(step); else {playing=false;st.lit=FINAL.lit;pose(0,0);root.classList.remove('as3-wait');draw();}
    })(t0);
  }
  var sc=root.closest('.scale');
  if(sc&&window.MutationObserver){new MutationObserver(function(){if(sc.classList.contains('play')&&!playing)play();}).observe(sc,{attributes:true,attributeFilter:['class']});}
  var drag=null;
  art.addEventListener('pointerdown',function(e){if(playing)return;drag={x:e.clientX,y:e.clientY,yaw:st.yaw,tilt:tilt};art.setPointerCapture(e.pointerId);});
  art.addEventListener('pointermove',function(e){if(!drag)return;pose(Math.max(-75,Math.min(75,drag.yaw+(e.clientX-drag.x)*0.35)),Math.max(-8,Math.min(30,drag.tilt+(e.clientY-drag.y)*0.2)));cancelAnimationFrame(raf);raf=requestAnimationFrame(draw);});
  art.addEventListener('pointerup',function(){drag=null;});
  art.addEventListener('pointercancel',function(){drag=null;});
})();
"""


def main():
    fit(FINAL)
    final = dict(FINAL, leaders=leaders())
    baked = bake(final)
    art_chars = set("".join(baked.values())) - {"\n"}
    text = TITLE + "".join("".join(l[1:]) for l in LABELS) + "紅＝這一代改的　灰線＝沿用上一代　虛線＝上一代電池的後緣→ "
    chars = "".join(sorted(art_chars | set(text) | set(" .:*+cx%#XMB_-|/\\o,'`")))
    f400, n400 = font_uri(400, chars)
    f700, n700 = font_uri(700, chars)
    css = CSS % dict(f400=f400, f700=f700, ax=AX, ay=AY, aw=COLS * CW, ah=ROWS * CH, lx=LX)
    out = ["<style>" + css + "</style>", '<div class="as3">', f'<div class="as3-ttl">{html.escape(TITLE)}</div>',
           '<div class="as3-art">']
    for k in ("cold", "hot", "line", "ink"):
        out.append(f'<pre class="as3-{k}">{html.escape(baked[k])}</pre>')
    out.append("</div>")
    for i, (part, name, was, now, big, what, prev) in enumerate(LABELS):
        y = LY0 + i * LSTEP
        out.append(f'<div class="as3-lab" data-part="{part}" style="top:{y}px"><h3>{html.escape(name)}<span>{('<s>' + html.escape(was) + ' →</s> ') if was else ''}<b>{html.escape(now)}</b></span></h3>'
                   f'<p><b>{html.escape(big)}</b><span>{html.escape(what)}　<s>{html.escape(prev)}</s></span></p></div>')
    out.append('<div class="as3-key"><i class="h">紅</i>＝這一代改的　<i class="c">灰線</i>＝沿用上一代　<i class="c">虛線</i>＝上一代電池的後緣</div>')
    out.append("<script>" + (HERE / "as3d.js").read_text(encoding="utf-8") + "</script>")
    out.append("<script>" + CTRL % dict(order=json.dumps([l[0] for l in LABELS]), leaders=json.dumps(leaders()), final=json.dumps(FINAL)) + "</script>")
    out.append("</div>")
    (HERE / "as.html").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"as.html：字元畫 {COLS}×{ROWS}，字型 {n400 + n700} bytes")


if __name__ == "__main__":
    main()
