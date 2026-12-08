#!/usr/bin/env python3
"""產生 ex.html（拆解製圖・3D 拆解模型的平面等角圖）與 ex3.html（同一頁加上選配外掛：瀏覽器裡的真 3D）。
座標用算的，避免手寫出錯。執行：python3 gen_ex.py"""
import pathlib

CX, W, D = 820, 280, 140          # 中心 x、半寬、半深
# (名稱, 規格, 頂面 y, 厚度, 頂面色, 左側色, 右側色, 收合時的位移, 是否為重點層)
LAYERS = [
    ("上蓋", "進氣孔 3 道", 170, 34, "#F6F7F8", "#C5CAD0", "#DADEE3", 250, False),
    ("感測模組", "量 PM2.5 與溫濕度", 340, 44, "#E4E7EB", "#B4BAC2", "#CBD0D6", 130, False),
    ("主機板", "藍牙傳到手機", 520, 20, "#2F8060", "#1D5A42", "#256B4F", 0, False),
    ("電池", "一顆用 18 個月", 690, 60, "#F5AE45", "#C97F17", "#E0952A", -120, True),
    ("底座", "磁吸，可貼牆", 880, 40, "#BCC1C8", "#878D96", "#9FA5AD", -250, False),
]

def pts(*p):
    return " ".join(f"{x},{y}" for x, y in p)

def slab(y, t, top, left, right):
    return (
        f'<polygon points="{pts((CX - W, y), (CX, y + D), (CX, y + D + t), (CX - W, y + t))}" fill="{left}"/>'
        f'<polygon points="{pts((CX, y + D), (CX + W, y), (CX + W, y + t), (CX, y + D + t))}" fill="{right}"/>'
        f'<polygon points="{pts((CX, y - D), (CX + W, y), (CX, y + D), (CX - W, y))}" fill="{top}"/>'
    )

def detail(i, y):
    if i == 0:   # 上蓋的三道進氣孔
        return "".join(f'<line x1="{CX - 90 + k * 50}" y1="{y - 5 + k * 25}" x2="{CX + 10 + k * 50}" y2="{y - 55 + k * 25}" stroke="#8E949C" stroke-width="10" stroke-linecap="round"/>' for k in range(3))
    if i == 1:   # 感測器：一個矮圓柱
        return (f'<ellipse cx="{CX}" cy="{y}" rx="92" ry="46" fill="#9AA1AA"/><rect x="{CX - 92}" y="{y - 26}" width="184" height="26" fill="#9AA1AA"/>'
                f'<ellipse cx="{CX}" cy="{y - 26}" rx="92" ry="46" fill="#D5D9DE"/><ellipse cx="{CX}" cy="{y - 26}" rx="44" ry="22" fill="#3A4047"/>')
    if i == 2:   # 主機板上的晶片與天線
        return (f'<polygon points="{pts((CX - 60, y - 20), (CX + 10, y - 55), (CX + 80, y - 20), (CX + 10, y + 15))}" fill="#1B1F24"/>'
                f'<polygon points="{pts((CX - 150, y + 5), (CX - 110, y - 15), (CX - 70, y + 5), (CX - 110, y + 25))}" fill="#D9A21B"/>'
                f'<polyline points="{pts((CX + 110, y + 10), (CX + 150, y - 10), (CX + 130, y - 20), (CX + 170, y - 40))}" fill="none" stroke="#D9E7DF" stroke-width="6"/>')
    if i == 3:   # 電池的正極標記
        return f'<polygon points="{pts((CX - 30, y), (CX, y - 15), (CX + 30, y), (CX, y + 15))}" fill="#7A4A05"/>'
    return "".join(  # 底座四個磁吸點
        f'<ellipse cx="{CX + dx}" cy="{y + dy}" rx="22" ry="11" fill="#5F656D"/>' for dx, dy in ((0, -80), (150, 0), (0, 80), (-150, 0)))

def main():
    svg, labels, css = [], [], []
    for i in reversed(range(len(LAYERS))):   # 由下往上畫，上層蓋住下層
        name, spec, y, t, top, left, right, off, hot = LAYERS[i]
        svg.append(f'<g class="ly l{i}">{slab(y, t, top, left, right)}{detail(i, y)}</g>')
    for i, (name, spec, y, t, top, left, right, off, hot) in enumerate(LAYERS):
        ly = y + t // 2
        svg.append(f'<g class="ld d{i}"><circle cx="{CX + W}" cy="{ly}" r="8" fill="#1E2328"/><line x1="{CX + W}" y1="{ly}" x2="1190" y2="{ly}" stroke="#1E2328" stroke-width="3" pathLength="1"/></g>')
        labels.append(f'<div class="lb b{i}{" hot" if hot else ""}" style="top:{ly - 50}px"><i>0{i + 1}</i><div><b>{name}</b><span>{spec}</span></div></div>')
        css.append(f".play .ex .l{i}{{animation:ex-open 1.8s cubic-bezier(.22,1,.36,1) .5s both;--o:{off}px}}")
        css.append(f".play .ex .d{i} line{{animation:ex-draw .7s cubic-bezier(.22,1,.36,1) {2.8 + i * .45:.2f}s both}}")
        css.append(f".play .ex .d{i} circle,.play .ex .b{i}{{animation:ex-in .6s {3.0 + i * .45:.2f}s both}}")
    html = f"""<style>
/* 拆解製圖・3D 拆解模型：一個東西一層一層浮開，每層拉一條引線標出名稱與規格。內容為虛構。 */
.ex{{position:absolute;inset:0;background:linear-gradient(180deg,#F1F3F5,#DDE0E4);color:#1E2328;font-family:"Noto Sans TC",sans-serif;overflow:hidden}}
.ex svg{{position:absolute;inset:0}}
.ex .ttl{{position:absolute;left:96px;top:72px;font-size:66px;font-weight:900;line-height:1.25}}
.ex .dim{{position:absolute;left:96px;top:952px;font-size:28px;font-weight:500;color:#4A5158;border-top:3px solid #1E2328;padding-top:12px}}
.ex .lb{{position:absolute;left:1214px;display:flex;align-items:center;gap:22px;height:100px}}
.ex .lb i{{font-style:normal;font-family:"JetBrains Mono",monospace;font-size:30px;font-weight:700;color:#6A727B}}
.ex .lb b{{display:block;font-size:44px;font-weight:900;line-height:1.2}}
.ex .lb span{{display:block;font-size:28px;font-weight:500;color:#3F464D}}
.ex .lb.hot b,.ex .lb.hot i{{color:#A85F00}}
.ex .ld line{{stroke-dasharray:1;stroke-dashoffset:0}}
/* 動態：先是組好的樣子，往上下浮開，再由上到下一層一層標出來 */
@keyframes ex-open{{from{{transform:translateY(var(--o))}}to{{transform:none}}}}
@keyframes ex-draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
@keyframes ex-in{{from{{opacity:0}}to{{opacity:1}}}}
{chr(10).join(css)}
</style>
<div class="ex">
  <svg viewBox="0 0 1920 1080" aria-label="空氣感測器的五層拆解圖">{''.join(svg)}</svg>
  <div class="ttl">空氣感測器<br>拆開看五層</div>
  <div class="dim">實際高度 42 mm　直徑 86 mm</div>
  {''.join(labels)}
</div>
"""
    pathlib.Path(__file__).with_name("ex.html").write_text(html, encoding="utf-8")
    print("ex.html written")

    # ---- ex3.html：同一頁加上選配外掛（瀏覽器裡的真 3D）。外掛沒載入時，顯示的就是上面的平面等角圖。
    # 依賴 ex.html 的樣式（兩個片段要放在同一頁）。外掛由 build.py 在頁尾載入後呼叫 window.__ex3init()。
    n_static = len(LAYERS)
    fb = "".join(svg)          # 平面等角圖與靜態引線
    layers_js = ",".join(
        "{c:0x%s,h:%.2f,off:%.2f,ly:%d}" % (top[1:], t / 100, off / 60, y + t // 2)
        for (name, spec, y, t, top, left, right, off, hot) in LAYERS)
    html3 = f"""<style>
/* 拆解製圖・3D 拆解模型＋選配外掛（three.js）：模型可以拖曳轉動、合起與拆開。外掛沒載入時退回平面等角圖。 */
.ex3 .gl{{position:absolute;left:370px;top:0;width:900px;height:1080px;display:none}}
.ex3 .gl canvas{{display:block;touch-action:pan-y;cursor:grab}}
.ex3 .dyn{{display:none;pointer-events:none}}
.ex3 .dyn line{{stroke:#1E2328;stroke-width:3}}
.ex3 .dyn circle{{fill:#1E2328}}
.ex3 .hint{{position:absolute;left:96px;top:872px;font-size:28px;font-weight:700;color:#4A5158;display:none}}
.ex3.on3d .gl,.ex3.on3d .dyn,.ex3.on3d .hint{{display:block}}
.ex3.on3d .fb{{display:none}}
</style>
<div class="ex ex3" id="ex3">
  <svg class="fb" viewBox="0 0 1920 1080" aria-label="空氣感測器的五層拆解圖">{fb}</svg>
  <div class="gl"></div>
  <svg class="dyn" viewBox="0 0 1920 1080" aria-hidden="true"></svg>
  <div class="ttl">空氣感測器<br>拆開看五層</div>
  <div class="hint">拖曳模型可以轉動</div>
  <div class="dim">實際高度 42 mm　直徑 86 mm</div>
  {''.join(labels)}
</div>
<script>
(function(){{
  var root = document.getElementById('ex3'), ready = false;
  function say(t){{ var st = document.getElementById('ex3-status'); if (st) st.textContent = t; }}
  window.__ex3fail = function(){{ if (!ready) say('外掛沒有載入，現在顯示的是基本做法（平面等角圖）。'); }};
  setTimeout(window.__ex3fail, 6000);   // 連不上又沒有回報錯誤時，6 秒後也當作沒載入
  window.__ex3init = function(){{
    var T = window.THREE, W = 900, H = 1080, LEFT = 370, S = 6.4;
    if (!T) return window.__ex3fail();
    var r;
    try {{ r = new T.WebGLRenderer({{ antialias: true, alpha: true }}); }}
    catch (e) {{ say('這個瀏覽器開不了 3D，現在顯示的是基本做法（平面等角圖）。'); return; }}
    r.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2)); r.setSize(W, H);
    root.querySelector('.gl').appendChild(r.domElement);
    var scene = new T.Scene(), cam = new T.OrthographicCamera(-S, S, S * H / W, -S * H / W, 0.1, 100);
    cam.position.set(10, 8.2, 10); cam.lookAt(0, 0, 0); cam.updateMatrixWorld();
    scene.add(new T.AmbientLight(0xffffff, 0.6));
    var sun = new T.DirectionalLight(0xffffff, 0.5); sun.position.set(-6, 12, 8); scene.add(sun);
    var grp = new T.Group(); scene.add(grp);
    function box(w, h, d, c){{ return new T.Mesh(new T.BoxGeometry(w, h, d), new T.MeshLambertMaterial({{ color: c }})); }}
    function cyl(rad, h, c){{ return new T.Mesh(new T.CylinderGeometry(rad, rad, h, 40), new T.MeshLambertMaterial({{ color: c }})); }}
    var L = [{layers_js}], total = 0, layers = [];
    L.forEach(function(l){{ total += l.h; }});
    var top = total / 2;
    L.forEach(function(l, i){{
      var g = new T.Group(), slab = box(5.6, l.h, 5.6, l.c); g.add(slab);
      var y = l.h / 2, m;
      if (i === 0) [-0.8, 0, 0.8].forEach(function(z){{ m = box(2.2, 0.03, 0.24, 0x8E949C); m.position.set(0, y, z); g.add(m); }});
      if (i === 1) {{ m = cyl(0.95, 0.28, 0xB9BFC7); m.position.y = y + 0.14; g.add(m); m = cyl(0.45, 0.03, 0x3A4047); m.position.y = y + 0.29; g.add(m); }}
      if (i === 2) {{ m = box(1.3, 0.14, 1.3, 0x1B1F24); m.position.set(0.3, y + 0.07, -0.3); g.add(m); m = box(0.7, 0.1, 0.7, 0xD9A21B); m.position.set(-1.6, y + 0.05, 0.9); g.add(m); m = box(0.12, 0.05, 1.6, 0xD9E7DF); m.position.set(1.9, y + 0.03, 1.2); g.add(m); }}
      if (i === 3) {{ m = box(0.6, 0.03, 0.6, 0x7A4A05); m.position.y = y; g.add(m); }}
      if (i === 4) [[-2, -2], [2, -2], [-2, 2], [2, 2]].forEach(function(p){{ m = cyl(0.24, 0.05, 0x5F656D); m.position.set(p[0], y, p[1]); g.add(m); }});
      g.userData = {{ base: top - l.h / 2, off: l.off, ly: l.ly }};
      top -= l.h; grp.add(g); layers.push(g);
    }});
    var dyn = root.querySelector('.dyn'), NS = 'http://www.w3.org/2000/svg', marks = [];
    layers.forEach(function(){{
      var ln = document.createElementNS(NS, 'line'), c = document.createElementNS(NS, 'circle');
      c.setAttribute('r', 8); dyn.appendChild(ln); dyn.appendChild(c); marks.push([ln, c]);
    }});
    var e = 1, v = new T.Vector3(), R = 4.05 / (2 * S) * W;
    function draw(){{
      layers.forEach(function(g, i){{
        g.position.y = g.userData.base + e * g.userData.off;
        v.set(0, g.position.y, 0).project(cam);
        var ax = LEFT + (v.x + 1) / 2 * W + R, ay = (1 - v.y) / 2 * H;
        marks[i][0].setAttribute('x1', ax); marks[i][0].setAttribute('y1', ay);
        marks[i][0].setAttribute('x2', 1190); marks[i][0].setAttribute('y2', g.userData.ly);
        marks[i][1].setAttribute('cx', ax); marks[i][1].setAttribute('cy', ay);
      }});
      r.render(scene, cam);
    }}
    var raf = 0, still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    function tween(to, ms, then){{
      cancelAnimationFrame(raf);
      if (still) {{ e = to; draw(); if (then) then(); return; }}
      var from = e, t0 = performance.now();
      (function step(now){{
        var k = Math.min(1, (now - t0) / ms), q = 1 - Math.pow(1 - k, 3);
        e = from + (to - from) * q; draw();
        if (k < 1) raf = requestAnimationFrame(step); else if (then) then();
      }})(t0);
    }}
    var down = false, px = 0, cv = r.domElement;
    cv.addEventListener('pointerdown', function(ev){{ down = true; px = ev.clientX; cv.setPointerCapture(ev.pointerId); cv.style.cursor = 'grabbing'; }});
    cv.addEventListener('pointermove', function(ev){{ if (!down) return; grp.rotation.y += (ev.clientX - px) * 0.009; px = ev.clientX; draw(); }});
    function up(){{ down = false; cv.style.cursor = 'grab'; }}
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
    var tg = document.getElementById('ex3-toggle');
    if (tg) {{ tg.hidden = false; tg.addEventListener('click', function(){{ tween(e > 0.5 ? 0 : 1, 1600); }}); }}
    var pl = document.getElementById('play-ex3');
    if (pl) pl.addEventListener('click', function(){{ e = 0; draw(); setTimeout(function(){{ tween(1, 1800); }}, 500); }});
    ready = true; root.classList.add('on3d'); draw();
    say('外掛已載入：真 3D，可以拖曳轉動、合起與拆開。');
  }};
}})();
</script>
"""
    pathlib.Path(__file__).with_name("ex3.html").write_text(html3, encoding="utf-8")
    print("ex3.html written")

if __name__ == "__main__":
    main()
