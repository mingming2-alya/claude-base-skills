/* ASCII 字元畫招牌頁的控制程式。gen_as.py 把 __大寫名稱__ 換成資料後放進頁面（放在 as3d_tonal.js 後面）。
 *
 * 使用者看過第四版後的兩個要求（2026-12-10）：
 *   1. 動起來要順，要有「即時算」的感覺（原本每張要把七層文字塞回頁面重排，大約一秒十張）。
 *   2. 筆電要從背景的塵點慢慢聚攏出來；掀開、合回、換到下一頁都是同一種感覺：每個字像一顆奈米機器人，流過去重新組成下一個形狀。
 *
 * 做法：
 *   畫布：每個字先畫成小圖（每種顏色一排），之後每一格只是貼圖，不經過文字排版。每一格都用畫面更新的頻率重算重畫。
 *   變形（morph）：把「現在畫面上屬於主體的每一格」與「下一個畫面的每一格」配對，每一格是一顆粒子，
 *     從原位置流到新位置（路徑帶一點旋、出發時間由下往上錯開、飛行途中縮成小點、落地變成新的字）。
 *     配對照「相對位置」：來源的外框對到目標的外框，左上去左上、右下去右下，所以看起來是整團東西被拉成新的形狀，不是炸開再聚回來。
 *     一開始的聚攏＝「撒滿整頁的塵點」變形成筆電；掀開＝外觀變形成內部；換頁＝筆電變形成下一頁的大數字。
 *   變形進行中，目標畫面是固定的一張（擺動暫停），落地後才繼續即時算。
 *   沒有畫布、或使用者要求減少動態時，頁面顯示的是預先算好的那一張文字（完成的樣子）。
 */
(function () {
  "use strict";
  var root = document.currentScript.parentNode, art = root.querySelector('.as4-art'), cv = root.querySelector('.as4-cv'), ctx = cv && cv.getContext ? cv.getContext('2d') : null;
  var ORDER = __ORDER__, ROWOF = __ROWOF__, BASE = __BASE__, INSIDE = __INSIDE__, LCOL = __LCOL__, LEADX = __LEADX__, COV = __P2__, TITLES = __TITLES__;
  var COLS = AS3D.COLS, ROWS = AS3D.ROWS, CW = AS3D.CW, CH = AS3D.CH, N = COLS * ROWS, W = 1920, HH = 1080;
  if (!ctx || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches)) return;

  /* ---------- 字的小圖 ---------- */
  var K = 1, PAD = 6, TW = 0, TH = 0, atlas = null;
  var COLORS = ['#5A5854', '#F2EEE5', '#6FE9F5', '#3FAFC4', null, '#F2EEE5', '#A5A199', '#66645F'];   // 顏色層：0 桌面、1 白、2 冰藍、3 暗藍、5 點線框、6 中灰、7 暗灰
  function buildAtlas(force) {
    var b = root.getBoundingClientRect(), k = force || (SOFT ? 1 : (window.devicePixelRatio || 1) * b.width / W > 1.2 ? 2 : 1);
    if (atlas && k === K) return;
    K = k; cv.width = W * K; cv.height = HH * K; TW = (CW + 2 * PAD) * K; TH = (CH + 2 * PAD) * K;
    atlas = document.createElement('canvas'); atlas.width = TW * 96; atlas.height = TH * 8;
    var a = atlas.getContext('2d'); a.font = '800 ' + (13.3333 * K) + 'px AsArt, monospace'; a.textBaseline = 'alphabetic';
    for (var kk = 0; kk < 8; kk++) {
      if (!COLORS[kk]) continue;
      a.fillStyle = COLORS[kk];
      if (kk === 2) { a.shadowColor = 'rgba(80,220,240,.6)'; a.shadowBlur = 7 * K; } else { a.shadowColor = 'transparent'; a.shadowBlur = 0; }
      for (var g = 1; g < 96; g++) a.fillText(g === 95 ? '•' : String.fromCharCode(g + 32), (g * (CW + 2 * PAD) + PAD) * K, (kk * (CH + 2 * PAD) + PAD + 11.3) * K);
    }
  }
  /* 兩種貼法。平常用 drawImage（有顯示卡加速時最快）；量到畫一張超過 12 毫秒（沒有加速的環境），
     就改成自己把字的像素寫進一張整頁的像素表、一次送上畫布（不靠顯示卡，時間固定）。 */
  var SOFT = false, img = null, buf = null, TILE = null, BG = 0xff080807;
  function goSoft() {
    SOFT = true; atlas = null; K = 0; buildAtlas(1);
    var a = atlas.getContext('2d').getImageData(0, 0, atlas.width, atlas.height).data, k, g, x, y, o, al, src, off, val;
    TILE = [];
    for (k = 0; k < 8; k++) for (g = 0; g < 96; g++) {
      off = []; val = [];
      if (COLORS[k]) for (y = 0; y < TH; y++) for (x = 0; x < TW; x++) {
        o = ((k * TH + y) * atlas.width + g * TW + x) * 4; al = a[o + 3]; if (al < 12) continue;
        off.push((y - PAD) * W + (x - PAD));
        val.push((255 << 24 | Math.round(8 + (a[o + 2] - 8) * al / 255) << 16 | Math.round(8 + (a[o + 1] - 8) * al / 255) << 8 | Math.round(7 + (a[o] - 7) * al / 255)) >>> 0);
      }
      TILE.push({ off: new Int32Array(off), val: new Uint32Array(val) });
    }
    img = ctx.createImageData(W, HH); buf = new Uint32Array(img.data.buffer);
  }
  function spr(code, k, x, y) {
    var g = code === 0x2022 ? 95 : code - 32;
    if (SOFT) {
      x = Math.round(x); y = Math.round(y); if (x < PAD || y < PAD || x > W - CW - PAD || y > HH - CH - PAD) return;
      var t = TILE[k * 96 + g], off = t.off, val = t.val, base = y * W + x, j, n = off.length, d;
      for (j = 0; j < n; j++) { d = base + off[j]; if ((val[j] & 0xff00) > (buf[d] & 0xff00)) buf[d] = val[j]; }   // 重疊的地方留比較亮的
      return;
    }
    g *= TW;                                     // 只有冰藍的字帶光暈，要貼整塊；其餘的只貼字本身那一小塊（貼的面積小四倍）
    if (k === 2) ctx.drawImage(atlas, g, k * TH, TW, TH, (x - PAD) * K, (y - PAD) * K, TW, TH);
    else ctx.drawImage(atlas, g + (PAD - 1) * K, k * TH + (PAD - 1) * K, (CW + 2) * K, (CH + 2) * K, (x - 1) * K, (y - 1) * K, (CW + 2) * K, (CH + 2) * K);
  }
  function begin() { if (SOFT) buf.fill(BG); else ctx.clearRect(0, 0, cv.width, cv.height); }
  function end() { if (SOFT) ctx.putImageData(img, 0, 0); }
  function drawCells(R, groundOnly) {
    var c = R.c, k = R.k, o = R.o, i = 0, r, q;
    for (r = 0; r < ROWS; r++) for (q = 0; q < COLS; q++, i++) { if (c[i] === 32 || (groundOnly && o[i])) continue; spr(c[i], k[i], q * CW, r * CH); }
  }

  /* ---------- 狀態 ---------- */
  var page = 0, inside = 0, clock = 0, dyaw = 0, dpitch = 0, lx = 0, lz = 0, tlx = 0, tlz = 0, lit = {}, growT = {}, drag = null;
  var STAT = window.__as4stat = { calc: 0, draw: 0, n: 0, soft: 0 };   // 量測用：算一張、畫一張各幾毫秒（平滑過）
  var pending = null;
  var visible = false, raf = 0, last = 0, morph = null, timers = [], started = false, pmx = -9999, pmy = -9999;
  var ttl = root.querySelector('.as4-ttl');
  var G = {}; ORDER.forEach(function (p) { var g = root.querySelector('.as4-lead g[data-part="' + p + '"]'); G[p] = { g: g, line: g.querySelector('line'), dot: g.querySelector('circle') }; });
  function clamp(x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
  function litAll() { lit = {}; ORDER.forEach(function (p) { lit[p] = 1; growT[p] = -1e9; }); }
  function state() {
    var C = inside ? INSIDE : BASE, sway = Math.sin(clock * 0.45) * (inside ? 2 : 5);
    lx += (tlx - lx) * 0.18; lz += (tlz - lz) * 0.18;
    return { yaw: C.yaw + sway + dyaw, pitch: Math.max(24, Math.min(78, C.pitch + dpitch)), scale: C.scale, ox: C.ox, oy: C.oy, dist: C.dist, open: inside, t: clock, lit: lit, fade: LCOL + 2, lx: lx, lz: lz };
  }
  /* 引線：從零件上的一點拉一條直線到說明。零件會動，所以每一張重算；grow 是畫出幾成（從零件往說明長） */
  function lead(st, p, grow) {
    var a = AS3D.anchor(st, p), x = (a[0] + 0.5) * CW, y = (a[1] + 0.5) * CH, ty = ROWOF[p] * CH + CH / 2, d = Math.sqrt((LEADX - x) * (LEADX - x) + (ty - y) * (ty - y)) || 1, k = 7 / d, g = Math.max(k, grow);
    G[p].dot.setAttribute('cx', x.toFixed(1)); G[p].dot.setAttribute('cy', y.toFixed(1));
    G[p].line.setAttribute('x1', (x + (LEADX - x) * k).toFixed(1)); G[p].line.setAttribute('y1', (y + (ty - y) * k).toFixed(1));
    G[p].line.setAttribute('x2', (x + (LEADX - x) * g).toFixed(1)); G[p].line.setAttribute('y2', (y + (ty - y) * g).toFixed(1));
  }
  function hideNotes() { root.classList.add('as4-wait'); root.querySelectorAll('.as4-lab,.as4-key,.as4-lead g').forEach(function (e) { e.classList.remove('on'); }); }
  function showNotes() { root.classList.remove('as4-wait'); }
  function wait(sec, fn) { timers.push({ at: performance.now() + sec * 1000, fn: fn }); }

  /* ---------- 下一頁：三個大數字（墨量由 gen_as.py 先算好，這裡只決定每一格當下多亮：一道光慢慢掃過去，游標附近也會亮） ---------- */
  var P2 = { c: new Uint16Array(N), k: new Uint8Array(N), o: new Uint8Array(N) };
  function p2cells(now) {
    var bx = ((now * 0.26) % 3100) - 500, i = 0, r, q, v, d, L, x, y, lum, k;
    for (r = 0; r < ROWS; r++) for (q = 0; q < COLS; q++, i++) {
      v = COV.charCodeAt(i) - 48;
      if (v <= 0) { P2.c[i] = 32; P2.k[i] = 0; P2.o[i] = 0; continue; }
      x = q * CW; y = r * CH; d = (x - bx - y * 0.4) / 260; L = Math.exp(-d * d);
      d = ((x - pmx) * (x - pmx) + (y - pmy) * (y - pmy)) / 70000; if (d < 6) L = Math.max(L, Math.exp(-d));
      lum = v / 9 * (0.4 + 0.6 * L); k = lum > 0.38 ? 2 : 3;
      P2.c[i] = AS3D.pick(lum / (k === 2 ? 1 : 0.6), 4, q, r); P2.k[i] = k; P2.o[i] = P2.c[i] !== 32 ? 1 : 0;
    }
    return P2;
  }

  /* ---------- 變形 ---------- */
  function snap(R) { return { c: R.c.slice(), k: R.k.slice(), o: R.o.slice() }; }
  function listOf(R) {                           // 畫面上屬於主體的每一格：位置、字、顏色層
    var x = [], y = [], c = [], k = [], i = 0, r, q;
    for (r = 0; r < ROWS; r++) for (q = 0; q < COLS; q++, i++) if (R.o[i]) { x.push(q * CW); y.push(r * CH); c.push(R.c[i]); k.push(R.k[i]); }
    return { n: x.length, x: x, y: y, c: c, k: k };
  }
  function dust(n) {                             // 撒滿整頁的塵點
    var x = [], y = [], c = [], k = [], i, h;
    for (i = 0; i < n; i++) { h = Math.random(); x.push(Math.random() * (W + 80) - 40); y.push(Math.random() * (HH + 60) - 30); c.push(h < 0.7 ? 46 : h < 0.92 ? 58 : 43); k.push(h < 0.5 ? 7 : 0); }
    return { n: n, x: x, y: y, c: c, k: k };
  }
  var GB = 20;
  function box(L) { var a = [1e9, 1e9, -1e9, -1e9], i; for (i = 0; i < L.n; i++) { if (L.x[i] < a[0]) a[0] = L.x[i]; if (L.y[i] < a[1]) a[1] = L.y[i]; if (L.x[i] > a[2]) a[2] = L.x[i]; if (L.y[i] > a[3]) a[3] = L.y[i]; } return a; }
  function slot(L, b, i) { return Math.min(GB - 1, Math.floor((L.y[i] - b[1]) / (b[3] - b[1] + 1e-6) * GB)) * GB + Math.min(GB - 1, Math.floor((L.x[i] - b[0]) / (b[2] - b[0] + 1e-6) * GB)); }
  function buckets(L, b) { var B = [], i; for (i = 0; i < GB * GB; i++) B.push([]); for (i = 0; i < L.n; i++) B[slot(L, b, i)].push(i); return B; }
  function nearest(B, g) {                       // 這一格沒有東西，就找最近的有東西的格子
    if (B[g].length) return g;
    var gu = g % GB, gv = (g / GB) | 0, rad, du, dv, u, v;
    for (rad = 1; rad < GB; rad++) for (dv = -rad; dv <= rad; dv++) for (du = -rad; du <= rad; du++) {
      if (Math.max(Math.abs(du), Math.abs(dv)) !== rad) continue;
      u = gu + du; v = gv + dv; if (u < 0 || v < 0 || u >= GB || v >= GB) continue;
      if (B[v * GB + u].length) return v * GB + u;
    }
    return -1;
  }
  function startMorph(A, B, ground, dur, done) {
    if (!A.n || !B.n) { if (done) done(); return; }
    var ba = box(A), bb = box(B), BA = buckets(A, ba), BBk = buckets(B, bb), ptr = new Int32Array(GB * GB), used = new Uint8Array(A.n), sa = [], tb = [], i, g, arr;
    for (i = 0; i < B.n; i++) { g = nearest(BA, slot(B, bb, i)); arr = BA[g]; var a = arr[ptr[g]++ % arr.length]; used[a] = 1; sa.push(a); tb.push(i); }
    for (i = 0; i < A.n; i++) if (!used[i]) { g = nearest(BBk, slot(A, ba, i)); arr = BBk[g]; sa.push(i); tb.push(arr[(Math.random() * arr.length) | 0]); }
    var M = sa.length, m = { n: M, sx: new Float32Array(M), sy: new Float32Array(M), tx: new Float32Array(M), ty: new Float32Array(M), sc: new Uint16Array(M), sk: new Uint8Array(M), tc: new Uint16Array(M), tk: new Uint8Array(M), dl: new Float32Array(M), sw: new Float32Array(M), t0: performance.now(), dur: dur * 1000, ground: ground, done: done };
    for (i = 0; i < M; i++) {
      var s = sa[i], t = tb[i];
      m.sx[i] = A.x[s]; m.sy[i] = A.y[s]; m.sc[i] = A.c[s]; m.sk[i] = A.k[s]; m.tx[i] = B.x[t]; m.ty[i] = B.y[t]; m.tc[i] = B.c[t]; m.tk[i] = B.k[t];
      m.dl[i] = 0.06 + 0.3 * (1 - B.y[t] / HH) + 0.19 * Math.random();                          // 出發時間：下面的先到，上面的後到，再加一點參差
      m.sw[i] = 0.3 * Math.sin(A.x[s] * 0.011 + A.y[s] * 0.017) * Math.cos(A.x[s] * 0.007 - A.y[s] * 0.013);   // 路徑往哪一側彎：相鄰的粒子彎向同一側，才像一股一股的流
    }
    morph = m; root.classList.add('as4-morph');
  }
  var MID = [46, 58, 43];                        // 飛行途中縮成的小點：. : +
  function drawMorph(now) {
    var m = morph, u = (now - m.t0) / m.dur, i, e, dx, dy, s, x, y;
    begin();
    if (m.ground && u > 0.25) drawCells(m.ground, true);
    for (i = 0; i < m.n; i++) {
      e = (u - m.dl[i]) / 0.45; e = e < 0 ? 0 : e > 1 ? 1 : e; e = e * e * (3 - 2 * e);
      dx = m.tx[i] - m.sx[i]; dy = m.ty[i] - m.sy[i]; s = Math.sin(Math.PI * e) * m.sw[i];
      x = m.sx[i] + dx * e - dy * s; y = m.sy[i] + dy * e + dx * s;
      if (e < 0.1) spr(m.sc[i], m.sk[i], x, y);
      else if (e > 0.9) spr(m.tc[i], m.tk[i], x, y);
      else spr(MID[(i + ((e * 7) | 0)) % 3], e < 0.5 ? m.sk[i] : m.tk[i], x, y);
    }
    end();
    if (u >= 1) {
      morph = null; root.classList.remove('as4-morph'); if (m.done) m.done();
      if (pending) { var f = pending; pending = null; f(); }   // 變形途中按的鈕，等這一段落地再做
    }
  }
  function gather(done) { var B = snap(AS3D.cells(state())), LB = listOf(B); startMorph(dust(LB.n), LB, B, 4.2, done); }          // 塵點聚成筆電
  function toView(v, done) { var A = listOf(AS3D.cells(state())); inside = v; dyaw = 0; dpitch = 0; var B = snap(AS3D.cells(state())); startMorph(A, listOf(B), B, 2.8, done); }   // 外觀 ↔ 內部

  /* ---------- 播放：聚攏 → 變形成內部 → 三個零件依序亮起 → 變形回外觀 ---------- */
  function stepLit(i) {
    if (i >= ORDER.length) { wait(1.4, function () { toView(0, function () { showNotes(); }); }); return; }
    var p = ORDER[i]; lit[p] = 1; growT[p] = performance.now() + 300; G[p].g.classList.add('on');
    wait(0.9, function () { root.querySelector('.as4-lab[data-part="' + p + '"]').classList.add('on'); if (i === 0) root.querySelector('.as4-key').classList.add('on'); });
    wait(2.8, function () { stepLit(i + 1); });
  }
  function play() {
    if (morph) { pending = play; return; }
    if (page === 1) { goPage(0); return; }
    timers = []; hideNotes(); lit = {}; inside = 0; dyaw = 0; dpitch = 0;
    gather(function () { wait(0.8, function () { toView(1, function () { wait(0.5, function () { stepLit(0); }); }); }); });
  }
  /* ---------- 換頁：畫面上的字流過去，組成下一頁 ---------- */
  function goPage(n) {
    if (morph) { pending = function () { goPage(n); }; return; }
    if (n === page) return;
    var now = performance.now(), A = listOf(page === 0 ? AS3D.cells(state()) : p2cells(now)), B;
    timers = []; page = n; ttl.textContent = TITLES[n]; var nb = document.getElementById('as-next'); if (nb) nb.textContent = n ? '回到上一頁' : '換到下一頁';
    if (n === 1) { root.classList.add('as4-p2'); B = snap(p2cells(now)); startMorph(A, listOf(B), B, 3.2, function () { root.classList.add('as4-p2show'); }); }
    else { root.classList.remove('as4-p2show'); inside = 0; dyaw = 0; dpitch = 0; litAll(); B = snap(AS3D.cells(state())); startMorph(A, listOf(B), B, 3.2, function () { root.classList.remove('as4-p2'); showNotes(); }); }
  }

  /* ---------- 每一張 ---------- */
  function frame(now) {
    raf = 0;
    var dt = Math.min(0.1, (now - last) / 1000), i; last = now;
    for (i = 0; i < timers.length; i++) if (timers[i].at <= now) { var f = timers.splice(i--, 1)[0].fn; f(); }
    if (morph) drawMorph(now);
    else {
      begin();
      if (page === 0) {
        clock += dt;
        var st = state(), t1 = performance.now(), R = AS3D.cells(st), t2 = performance.now(); drawCells(R, false);
        end(); STAT.calc += (t2 - t1 - STAT.calc) * 0.1; STAT.draw += (performance.now() - t2 - STAT.draw) * 0.1; STAT.n++;
        if (!SOFT && STAT.n > 40 && STAT.draw > 12) { goSoft(); STAT.soft = 1; }
        ORDER.forEach(function (p) { if (lit[p]) lead(st, p, clamp((now - growT[p]) / 700)); });
      } else { drawCells(p2cells(now), false); end(); }
    }
    if (visible) raf = requestAnimationFrame(frame);
  }
  function kick() { if (!raf && atlas) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  function start() {
    buildAtlas(); root.classList.add('as4-live'); litAll();
    if (window.IntersectionObserver) new IntersectionObserver(function (es) {
      visible = es[0].isIntersecting;
      if (visible && !started) { started = true; hideNotes(); gather(function () { showNotes(); }); }   // 第一次捲到這一頁：從塵點聚攏出來
      if (visible) kick();
    }, { threshold: 0.15 }).observe(root);
    else { visible = true; started = true; kick(); }
    window.addEventListener('resize', function () { var k = K; buildAtlas(); if (K !== k) kick(); });
  }
  if (document.fonts && document.fonts.load) document.fonts.load('800 13px AsArt').then(start, start); else start();

  var sc = root.closest('.scale');
  if (sc && window.MutationObserver) new MutationObserver(function () { if (sc.classList.contains('play')) play(); }).observe(sc, { attributes: true, attributeFilter: ['class'] });
  document.addEventListener('click', function (e) { if (e.target && e.target.id === 'as-next') goPage(page ? 0 : 1); });   // 按鈕在這段程式後面才出現在頁面上，所以掛在整份文件上
  art.addEventListener('pointerdown', function (e) { if (morph || page !== 0) return; drag = { x: e.clientX, y: e.clientY, yaw: dyaw, pitch: dpitch }; art.setPointerCapture(e.pointerId); });
  art.addEventListener('pointermove', function (e) {
    var b = art.getBoundingClientRect(), u = (e.clientX - b.left) / b.width, v = (e.clientY - b.top) / b.height;
    pmx = u * W; pmy = v * HH;
    if (!drag) { tlx = (u - 0.4) * 1.1; tlz = (v - 0.5) * -0.8; return; }                      // 沒按著：光跟著游標
    dyaw = Math.max(-45, Math.min(75, drag.yaw + (e.clientX - drag.x) * 0.3)); dpitch = Math.max(-24, Math.min(26, drag.pitch + (e.clientY - drag.y) * 0.2));
  });
  art.addEventListener('pointerleave', function () { tlx = 0; tlz = 0; pmx = pmy = -9999; });
  art.addEventListener('pointerup', function () { drag = null; });
  art.addEventListener('pointercancel', function () { drag = null; });
})();
