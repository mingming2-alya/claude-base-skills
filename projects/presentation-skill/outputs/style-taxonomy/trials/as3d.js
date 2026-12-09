/* as3d.js：把一台拆開的筆電即時算成字元畫（ASCII 招牌頁用）。瀏覽器與 Node 共用。

   畫法是字元畫自己的立體畫法（斜投影）：寬是橫的、高是直的、深度往右上斜出去，
   所以稜線剛好落在字元本來就有的三個方向上：_ 與 -、|、以及 ,' 這一對（深度）。
   1. 面：每一格射一條線打在實心零件上；每個面只給一種深淺（上面最淡、正面次之、右側面最深），
      被別的零件遮到光的地方再深一階，換成對應墨量的字元。底蓋的上面留白。
   2. 線：稜線、圓的邊、零件上的細節（扇葉、鰭片、電芯的縫、進氣孔）都是立體的線段，
      投影之後一格一格換成字元，被擋住的不畫。
   3. 沿用上一代的零件（螢幕、鍵盤面）只畫線、不填面；被實心零件擋到的地方不畫。
   零件的厚度比實物誇大（拆解圖的慣例），這樣側面才畫得出來。
   state：yaw、pitch（度，轉動用）、obl（0 到 1，斜投影的程度；定格時 yaw=pitch=0、obl=1）、explode（0 到 1）、
   lit（哪幾項已經變紅）、leaders（引線）。
   AS3D.render(state) 回傳四層字串：hot（改過的面）、line（改過的線）、cold（沿用的與還沒輪到的）、ink（引線）。 */
(function (root) {
  "use strict";
  var COLS = 240, ROWS = 116, CW = 4, CH = 8;          // 畫的格子：240×116，每格 4×8
  var RAMP = " .:*+cx%#XMB";                           // 照粗體字的墨量由淡到濃排（量過）
  var DEG = Math.PI / 180;
  var OBLX = 0.36, OBLY = 0.6;                         // 深度每 1 公釐，在畫面上往右、往上各走幾公釐
  var LIFT = { top: 158, th: 30, mid: 0, base: -52 };           // 拆開到底時各層的位移（公釐）

  function ring(r, n) { var p = []; for (var j = 0; j <= n; j++) p.push([r * Math.cos(j / n * 6.2832), r * Math.sin(j / n * 6.2832)]); return p; }
  function rect(x0, z0, x1, z1) { return [[x0, z0], [x1, z0], [x1, z1], [x0, z1], [x0, z0]]; }

  // ── 零件（單位：公釐；機身 320×220，厚度誇大） ──
  // group：屬於哪一項改動（thermal／board／batt／base），決定什麼時候變紅。
  // tone：上面的深淺（0 留白，1 最濃）；正面與側面會自動再深一點。
  // decals：畫在上面的細節，零件自己的座標 [x, z] 的折線。
  function scene() {
    var S = [], G = [], OLD = [], k, d;
    function box(group, layer, c, h, tone, decals) { S.push({ kind: "box", group: group, layer: layer, c: c, h: h, tone: tone, decals: decals || [] }); }
    function cyl(group, layer, c, r, hy, tone, decals) { S.push({ kind: "cyl", group: group, layer: layer, c: c, h: [r, hy, r], tone: tone, decals: decals || [] }); }
    // 底蓋：一圈內緣、後面一排進氣孔、前面一條腳墊
    d = [rect(-150, -100, 150, 100), rect(-120, -92, 120, -84)];
    for (k = 0; k < 11; k++) d.push([[-100 + k * 20, 62], [-100 + k * 20, 90]]);
    box("base", "base", [0, 4, 0], [160, 8, 110], 0, d);
    // 主機板、兩條記憶體、固態硬碟
    box("board", "mid", [-8, 13.5, 63], [94, 1.5, 33], 0.2, [rect(14, -29, 34, -19), rect(62, 8, 86, 26), rect(-90, -29, -76, -8), rect(-34, 20, -6, 29)]);
    box("board", "mid", [-62, 18, 50], [24, 3, 7], 0.62);
    box("board", "mid", [-62, 18, 72], [24, 3, 7], 0.62);
    box("board", "mid", [52, 17, 44], [30, 2, 9], 0.45, [rect(-26, -5, -10, 5)]);
    // 散熱：均熱板、兩條熱管、兩顆風扇、兩排鰭片
    box("thermal", "th", [-8, 18, 62], [22, 3, 22], 0.3, [rect(-14, -14, 14, 14)]);
    box("thermal", "th", [-4, 23.2, 56], [104, 2.2, 3.4], 0.5);
    box("thermal", "th", [-4, 23.2, 68], [108, 2.2, 3.4], 0.5);
    var fanD = [ring(7, 14), ring(24.5, 36)];
    cyl("thermal", "th", [-128, 20, 62], 29, 8, 0.08, fanD);
    cyl("thermal", "th", [128, 20, 62], 29, 8, 0.08, fanD);
    S[S.length - 1].fan = S[S.length - 2].fan = true;
    var finD = []; for (k = 1; k < 10; k++) finD.push([[-29 + k * 5.8, -6], [-29 + k * 5.8, 6]]);
    box("thermal", "th", [-128, 20, 101], [29, 8, 6], 0.1, finD);
    box("thermal", "th", [128, 20, 101], [29, 8, 6], 0.1, finD);
    // 電池：三顆電芯、標籤、接頭
    box("batt", "mid", [0, 19, -46], [150, 7, 56], 0.1,
      [[[-50, -56], [-50, 56]], [[50, -56], [50, 56]], rect(-30, -22, 30, 2), [[-22, -14], [22, -14]], [[-22, -6], [6, -6]], rect(84, 44, 112, 56)]);
    // 上一代電池的後緣（虛線）：主機板縮小之後，電池往後多出一條
    OLD.push({ layer: "mid", y: 26.4, pts: [[-150, -12], [150, -12]] });
    S[S.length - 1].grow = 34;                                 // 電池自己的座標：z 大於這個值的那一條是這一代多出來的
    // 鍵盤：五排鍵、最下面一排中間是空白鍵；觸控板
    var keys = [rect(-146, 6, 146, 100), rect(-54, -98, 54, -26)], kz, kx;
    for (k = 1; k < 5; k++) { kz = 6 + 94 * k / 5; keys.push([[-146, kz], [146, kz]]); }
    for (k = 0; k < 5; k++) for (kx = 1; kx < 14; kx++) {
      if (k === 0 && kx > 4 && kx < 10) continue;                // 空白鍵
      var xx = -146 + 292 * (kx + (k % 2) * 0.5) / 14.5;
      keys.push([[xx, 6 + 94 * k / 5], [xx, 6 + 94 * (k + 1) / 5]]);
    }
    G.push({ kind: "box", layer: "top", c: [0, 36, 0], h: [160, 4, 110], rot: 0, top: keys });
    // 螢幕：內框，右上角兩道斜線表示玻璃
    G.push({ kind: "box", layer: "top", c: [0, 40 + 92, 110], h: [160, 92, 3], rot: 0,
      front: [rect(-152, -82, 152, 84), [[96, 22], [128, 70]], [[76, 44], [92, 68]]] });
    return { solids: S, ghosts: G, old: OLD };
  }

  function render(st) {
    var yaw = (st.yaw || 0) * DEG, pit = (st.pitch || 0) * DEG, ex = st.explode, ob = st.obl == null ? 1 : st.obl, obx = ob * OBLX, oby = ob * OBLY;
    var sy = Math.sin(yaw), cy = Math.cos(yaw), sp = Math.sin(pit), cp = Math.cos(pit);
    var R = [cy, 0, -sy], U = [sy * sp, cp, cy * sp], F = [sy * cp, -sp, cy * cp];
    var D = [F[0] - obx * R[0] - oby * U[0], F[1] - obx * R[1] - oby * U[1], F[2] - obx * R[2] - oby * U[2]];   // 視線的方向（斜投影）
    var Ld = (function () { var v = [-0.55, 0.75, -0.36], n = Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]); return [v[0] / n, v[1] / n, v[2] / n]; })();
    var S = st.scale || 1.7, OX = st.ox == null ? 78 : st.ox, OY = st.oy == null ? 52 : st.oy;
    var sc = scene(), P = sc.solids, G = sc.ghosts, lit = st.lit || {};
    var n = COLS * ROWS, i, k, p;
    for (k = 0; k < P.length; k++) P[k].oy = P[k].c[1] + LIFT[P[k].layer] * ex;

    // 一條線打在所有實心零件上。回傳最近的那一個（寫進 hit）。
    var hit = { id: -1, t: 1e9, face: 0, x: 0, y: 0, z: 0 };
    function cast(ox, oy, oz, dx, dy, dz, anyOnly) {
      var best = 1e9, bid = -1, bf = 0;
      for (var k = 0; k < P.length; k++) {
        var p = P[k], x0 = ox - p.c[0], y0 = oy - p.oy, z0 = oz - p.c[2], t = -1, f = 0;
        if (p.kind === "box") {
          var t0 = -1e9, t1 = 1e9, ax = 0, sg = 0, o = [x0, y0, z0], d = [dx, dy, dz], miss = false;
          for (var a = 0; a < 3; a++) {
            if (Math.abs(d[a]) < 1e-9) { if (Math.abs(o[a]) > p.h[a]) { miss = true; break; } continue; }
            var inv = 1 / d[a], ta = (-p.h[a] - o[a]) * inv, tb = (p.h[a] - o[a]) * inv, s = -1;
            if (ta > tb) { var tt = ta; ta = tb; tb = tt; s = 1; }
            if (ta > t0) { t0 = ta; ax = a; sg = s; }
            if (tb < t1) t1 = tb;
          }
          if (!miss && t0 < t1 && t0 > 1e-4) { t = t0; f = ax === 1 ? (sg > 0 ? 0 : 1) : ax === 2 ? (sg > 0 ? 3 : 2) : (sg > 0 ? 5 : 4); }
        } else {                                              // 直立的圓柱
          var r = p.h[0], hy = p.h[1], A = dx * dx + dz * dz, tc = -1, ts = -1;
          if (dy < -1e-9) {                                    // 上蓋
            var tt2 = (hy - y0) / dy, xx = x0 + dx * tt2, zz = z0 + dz * tt2;
            if (tt2 > 1e-4 && xx * xx + zz * zz <= r * r) tc = tt2;
          }
          if (A > 1e-9) {
            var Bq = x0 * dx + z0 * dz, Cq = x0 * x0 + z0 * z0 - r * r, Dq = Bq * Bq - A * Cq;
            if (Dq > 0) { var t3 = (-Bq - Math.sqrt(Dq)) / A, yy = y0 + dy * t3; if (t3 > 1e-4 && Math.abs(yy) <= hy) ts = t3; }
          }
          if (tc > 0 && (ts < 0 || tc < ts)) { t = tc; f = 0; } else if (ts > 0) { t = ts; f = 6; }
        }
        if (t > 0 && t < best) { best = t; bid = k; bf = f; if (anyOnly) break; }
      }
      hit.id = bid; hit.t = best; hit.face = bf;
      if (bid >= 0 && !anyOnly) { p = P[bid]; hit.x = ox + dx * best - p.c[0]; hit.y = oy + dy * best - p.oy; hit.z = oz + dz * best - p.c[2]; }
    }

    // ── 面 ──
    var ID = new Int16Array(n).fill(-1), T = new Float32Array(n).fill(1e9), TONE = new Float32Array(n);
    var NRM = [[0, 1, 0], [0, -1, 0], [0, 0, -1], [0, 0, 1], [-1, 0, 0], [1, 0, 0]];
    for (var gy = 0; gy < ROWS; gy++) {
      for (var gx = 0; gx < COLS; gx++) {
        var px = (gx + 0.5 - OX) * CW / S, py = -(gy + 0.5 - OY) * CH / S;
        var ox = px * R[0] + py * U[0] - 900 * D[0], oy = px * R[1] + py * U[1] - 900 * D[1], oz = px * R[2] + py * U[2] - 900 * D[2];
        cast(ox, oy, oz, D[0], D[1], D[2], false);
        if (hit.id < 0) continue;
        i = gy * COLS + gx; p = P[hit.id];
        var lx = hit.x, ly = hit.y, lz = hit.z, face = hit.face, nx, ny, nz, bid = hit.id, bt = hit.t, tone;
        if (face === 6) { var rr = Math.sqrt(lx * lx + lz * lz) || 1; nx = lx / rr; ny = 0; nz = lz / rr; } else { nx = NRM[face][0]; ny = NRM[face][1]; nz = NRM[face][2]; }
        if (face === 0) {
          tone = p.tone;
          if (p.grow && lz > p.grow) tone = 0.34;
          if (p.fan) {                                         // 扇葉：一圈彎的深淺相間
            var fr = Math.sqrt(lx * lx + lz * lz);
            if (fr < 7) tone = 0.5; else if (fr < 24.5) tone = Math.sin(7 * Math.atan2(lz, lx) + fr * 0.22) > 0.1 ? 0.36 : 0.0;
          }
        }
        else tone = Math.max(p.tone, 0.08) + 0.2 + 0.3 * (1 - Math.max(0, nx * Ld[0] + ny * Ld[1] + nz * Ld[2]) / 0.6);   // 背光的面比較深
        if (face === 0) {                                      // 影子：從打到的點往光的方向再射一條線
          cast(lx + p.c[0], ly + p.oy + 0.7, lz + p.c[2], Ld[0], Ld[1], Ld[2], true);
          if (hit.id >= 0) tone += 0.085;
        }
        ID[i] = bid; T[i] = bt; TONE[i] = tone;
      }
    }

    // 四層字元格
    var HOT = [], LINE = [], COLD = [], INK = [], blank = new Array(COLS + 1).join(" ");
    for (gy = 0; gy < ROWS; gy++) { HOT.push(blank.split("")); LINE.push(blank.split("")); COLD.push(blank.split("")); INK.push(blank.split("")); }
    for (gy = 0; gy < ROWS; gy++) for (gx = 0; gx < COLS; gx++) {
      i = gy * COLS + gx;
      if (ID[i] < 0) continue;
      var ch = RAMP.charAt(Math.max(0, Math.min(RAMP.length - 1, Math.round(TONE[i] * (RAMP.length - 1)))));
      if (ch !== " ") (lit[P[ID[i]].group] ? HOT : COLD)[gy][gx] = ch;
    }

    // ── 線 ──
    function proj(x, y, z) {
      var f = x * F[0] + y * F[1] + z * F[2];
      return [(x * R[0] + y * R[1] + z * R[2] + obx * f) * S / CW + OX, -(x * U[0] + y * U[1] + z * U[2] + oby * f) * S / CH + OY, f + 900];
    }
    // 沿著線每隔 1 像素取一點，看線在這一格的方向與位置，換成字元：
    // 平的用 _ 與 -（落在格子的上、中、下）；直的用 |；陡的斜線用 / 或 \\；
    // 緩的斜線用兩個字一組：往右上是 , 接 '，往右下是 ` 接 .
    // mode：1 改過的零件（深紅線）、0 還沒輪到的零件（灰）、2 沿用的零件（灰，被實心零件擋到就不畫）
    var BEST = new Float32Array(n), STAMP = new Int32Array(n), stampNo = 0;
    function put1(mode, gx, gy, ch, depth, dist) {
      if (gx < 0 || gy < 0 || gx >= COLS || gy >= ROWS) return;
      var c = gy * COLS + gx;
      if (STAMP[c] === stampNo && dist >= BEST[c]) return;
      if (mode === 2 ? ID[c] >= 0 : depth > T[c] + 4) return;
      STAMP[c] = stampNo; BEST[c] = dist;
      HOT[gy][gx] = " ";
      if (mode === 1) { COLD[gy][gx] = " "; LINE[gy][gx] = ch; } else { LINE[gy][gx] = " "; COLD[gy][gx] = ch; }
    }
    function seg(a, b, mode) {
      var dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
      var len = Math.sqrt(dx * dx * CW * CW + dy * dy * CH * CH);
      if (len < 1e-6) return;
      var ang = Math.atan2(-dy * CH, dx * CW) / DEG;
      if (ang > 90) ang -= 180; if (ang <= -90) ang += 180;
      var steps = Math.ceil(len), aa = Math.abs(ang), up = ang > 0;
      for (var s = 0; s <= steps; s++) {
        var t = s / steps, x = a[0] + dx * t, y = a[1] + dy * t, gx = Math.floor(x), gy = Math.floor(y), qx = x - gx, qy = y - gy, d = a[2] + dz * t;
        var cx = Math.abs(qx - 0.5), cyy = Math.abs(qy - 0.5);
        if (aa < 16) {
          if (qy < 0.28) put1(mode, gx, gy - 1, "_", d, cx + qy);
          else if (qy > 0.72) put1(mode, gx, gy, "_", d, cx + (1 - qy));
          else put1(mode, gx, gy, "-", d, cx + cyy);
        } else if (aa < 56) {
          if (qy > 0.6) put1(mode, gx, gy, up ? "," : ".", d, cx);
          else if (qy < 0.4) put1(mode, gx, gy, up ? "'" : "`", d, cx);
          else put1(mode, gx, gy, "-", d, cx + 0.2);
        } else if (aa < 77) put1(mode, gx, gy, up ? "/" : "\\", d, cx + cyy);
        else put1(mode, gx, gy, "|", d, cyy + cx);
      }
    }
    function path(pts, mode) { stampNo++; for (var j = 0; j < pts.length - 1; j++) seg(pts[j], pts[j + 1], mode); }
    // 虛線：把線切成一小段一小段，隔一段畫一段（灰色）
    function dashed(pts) {
      for (var j = 0; j < pts.length - 1; j++) {
        var a = pts[j], b = pts[j + 1], L = Math.sqrt(Math.pow((b[0] - a[0]) * CW, 2) + Math.pow((b[1] - a[1]) * CH, 2)), nseg = Math.max(1, Math.round(L / 12));
        for (var q = 0; q < nseg; q += 2) {
          var t0 = q / nseg, t1 = Math.min(1, (q + 1) / nseg);
          path([[a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0, a[2] + (b[2] - a[2]) * t0], [a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1, a[2] + (b[2] - a[2]) * t1]], 0);
        }
      }
    }

    var CORN = [[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]];
    // 12 條稜線：兩端的角、相鄰的兩個面（0 +x、1 -x、2 +y、3 -y、4 +z、5 -z）
    var EDGES = [[0, 1, 3, 5], [1, 2, 0, 5], [2, 3, 2, 5], [3, 0, 1, 5], [4, 5, 3, 4], [5, 6, 0, 4], [6, 7, 2, 4], [7, 4, 1, 4], [0, 4, 1, 3], [1, 5, 0, 3], [2, 6, 0, 2], [3, 7, 1, 2]];
    var FN = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
    function boxLines(b, oy, mode) {
      function w(l) { return proj(l[0] + b.c[0], l[1] + oy, l[2] + b.c[2]); }
      var front = FN.map(function (nn) { return nn[0] * D[0] + nn[1] * D[1] + nn[2] * D[2] < -1e-6; });
      var c = CORN.map(function (s) { return w([s[0] * b.h[0], s[1] * b.h[1], s[2] * b.h[2]]); });
      EDGES.forEach(function (e) { if (front[e[2]] || front[e[3]]) path([c[e[0]], c[e[1]]], mode); });
      (b.decals || b.top || []).forEach(function (d) { path(d.map(function (q) { return w([q[0], b.h[1] + 0.3, q[1]]); }), mode); });
      (b.front || []).forEach(function (d) { path(d.map(function (q) { return w([q[0], q[1], -b.h[2] - 0.3]); }), mode); });
    }
    function cylLines(b, oy, mode) {
      var r = b.h[0], hy = b.h[1], N = 48, j, a, vx = D[0], vz = D[2], vl = Math.sqrt(vx * vx + vz * vz) || 1, top = [], bot = [];
      for (j = 0; j <= N; j++) { a = j / N * 6.2832; top.push(proj(b.c[0] + r * Math.cos(a), oy + hy, b.c[2] + r * Math.sin(a))); }
      path(top, mode);
      for (j = 0; j <= N; j++) {                              // 底圈只畫朝著我們的那一半
        a = j / N * 6.2832;
        if (Math.cos(a) * vx + Math.sin(a) * vz < 0.02) bot.push(proj(b.c[0] + r * Math.cos(a), oy - hy, b.c[2] + r * Math.sin(a)));
        else { if (bot.length > 1) path(bot, mode); bot = []; }
      }
      if (bot.length > 1) path(bot, mode);
      [1, -1].forEach(function (s) {
        var tx = b.c[0] + s * r * (-vz / vl), tz = b.c[2] + s * r * (vx / vl);
        path([proj(tx, oy + hy, tz), proj(tx, oy - hy, tz)], mode);
      });
      b.decals.forEach(function (d) { path(d.map(function (q) { return proj(b.c[0] + q[0], oy + hy + 0.3, b.c[2] + q[1]); }), mode); });
    }
    for (k = 0; k < G.length; k++) boxLines(G[k], G[k].c[1] + LIFT[G[k].layer] * ex, 2);
    for (k = 0; k < P.length; k++) { p = P[k]; (p.kind === "box" ? boxLines : cylLines)(p, p.oy, lit[p.group] ? 1 : 0); }
    if (st.old !== false) sc.old.forEach(function (o) { dashed(o.pts.map(function (q) { return proj(q[0], o.y + LIFT[o.layer] * ex, q[1]); })); });

    // ── 引線：從零件上的一點往右拉，轉直角到文字那一列 ──
    var anchors = { thermal: [150, 28 + LIFT.th * ex, 44], board: [86, 15, 34], batt: [150, 19, -102], base: [160, 6 + LIFT.base * ex, -110] };
    (st.leaders || []).forEach(function (L) {
      if (!lit[L.part]) return;
      var a = anchors[L.part], q = proj(a[0], a[1], a[2]), col = Math.round(q[0]) + 1, row = Math.floor(q[1]), c, r2;
      function put(rr, cc, chx) { if (rr >= 0 && rr < ROWS && cc >= 0 && cc < COLS) INK[rr][cc] = chx; }
      put(row, col, "o");
      for (c = col + 1; c < L.turn; c++) put(row, c, "-");
      if (row !== L.row) {
        put(row, L.turn, "+");
        for (r2 = Math.min(row, L.row) + 1; r2 < Math.max(row, L.row); r2++) put(r2, L.turn, "|");
        put(L.row, L.turn, "+");
      } else put(row, L.turn, "-");
      for (c = L.turn + 1; c < COLS; c++) put(L.row, c, "-");
    });
    function join(g) { return g.map(function (r) { return r.join(""); }).join("\n"); }
    return { hot: join(HOT), line: join(LINE), cold: join(COLD), ink: join(INK) };
  }

  root.AS3D = { render: render, COLS: COLS, ROWS: ROWS, CW: CW, CH: CH };
  if (typeof module !== "undefined") module.exports = root.AS3D;
})(typeof window !== "undefined" ? window : globalThis);
