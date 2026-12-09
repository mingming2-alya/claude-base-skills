/* ASCII 字元畫：筆電的濃淡算圖（第四版，試畫中，還沒接上頁面）。瀏覽器與 Node 共用。內容為虛構。
 * 目前發布的頁面仍由 as3d.js（第三版線圖）與 gen_as.py 產生；這個檔做好後會取代它們。
 *
 * 標竿是使用者給的參考（見 inputs/style-references/ascii-benchmark-2026-12-09.md）：
 * 深色底、整片鋪滿字、字當墨點做出光影與體積、顏色極少、主體是特寫、即時算而且會動。
 *
 * 做法：每一格往立體模型打一條光線（正交投影），打到哪個面就算那個面的受光，
 * 再往光源補打一條，看有沒有被別的零件擋住（影子）。亮度換成字的疏密（RAMP），
 * 顏色只有三種：白＝沿用的零件、紅＝這一代改的零件、暗＝外殼的透視影與背景的雜點。
 * 零件交界的那一格壓暗，形體才分得開。
 *
 * 模型的單位是 mm：x 往右、y 往上、z 往後，原點在機身正中央的底面。
 *
 * 狀態 st：
 *   yaw、pitch 鏡頭的角度（度）　open 外殼掀開的程度（0 整台、1 只剩內部）
 *   t 時間（秒，風扇會轉）　lit 哪些零件已經講到（變紅；沒講到的先是白的）
 *   scale 每一欄代表幾 mm　ox、oy 機身中央落在第幾欄、第幾列
 */
(function (root) {
  "use strict";
  var COLS = 240, ROWS = 68, CW = 8, CH = 16;
  var RAMP = " .:-=+*#%@";
  var RAD = Math.PI / 180;

  function hash(a, b) { var h = (a * 374761393 + b * 668265263) | 0; h = (h ^ (h >>> 13)) * 1274126177 | 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }

  /* 模型：一堆方塊與直立的圓柱。part 是零件名（決定紅不紅），ghost 是外殼（只留透視影）。 */
  function scene(st) {
    var S = [];
    function box(part, x0, x1, y0, y1, z0, z1, o) { var b = { k: 0, part: part, x0: x0, x1: x1, y0: y0, y1: y1, z0: z0, z1: z1 }; if (o) for (var q in o) b[q] = o[q]; S.push(b); return b; }
    function cyl(part, cx, cz, r, y0, y1, o) { var c = { k: 1, part: part, cx: cx, cz: cz, r: r, y0: y0, y1: y1 }; if (o) for (var q in o) c[q] = o[q]; S.push(c); return c; }
    // 底盤：一塊底板，四周一圈矮邊（高度都比實際誇張，濃淡才做得出體積）
    box("tray", -150, 150, 0, 3, -100, 100, { tex: "floor" });
    box("tray", -150, -146, 3, 9, -100, 100); box("tray", 146, 150, 3, 9, -100, 100);
    box("tray", -146, 146, 3, 9, 96, 100);
    // 電池（前半）：四顆電芯；後面多出來的 20 mm 是這一代加的
    for (var i = 0; i < 4; i++) box("cell", -138 + i * 70, -138 + i * 70 + 66, 3, 19, -94, -36, { tex: "cell" });
    box("batt", -138, 138, 3, 19, -34, -14, { tex: "strip" });
    // 左風扇（沿用）、主機板、右風扇（這一代加的）
    box("fan1", -140, -68, 3, 21, 4, 92, { tex: "housing" });
    cyl("fan1", -104, 48, 33, 21, 24, { tex: "fan", dir: 1 });
    box("board", -56, 50, 3, 8, 10, 92, { tex: "pcb" });
    box("board", -24, 12, 8, 15, 36, 72, { tex: "plate" });                     // 處理器上的均熱板
    box("board", -50, -32, 8, 13, 16, 64, { tex: "chip" }); box("board", 24, 44, 8, 12, 16, 34, { tex: "chip" }); box("board", 22, 46, 8, 11, 66, 88, { tex: "chip" });
    box("fan1", -68, -24, 12, 17, 50, 58, { tex: "pipe" });                     // 導熱管（沿用）
    box("fan2", 68, 140, 3, 21, 4, 92, { tex: "housing" });
    cyl("fan2", 104, 48, 33, 21, 24, { tex: "fan", dir: -1 });
    box("fan2", 12, 68, 12, 17, 50, 58, { tex: "pipe" });                       // 導熱管（這一代加的）
    // 外殼：鍵盤面與螢幕。掀開時往上移走
    if (st.open < 1) {
      var lift = st.open * 260;
      box("deck", -150, 150, 26 + lift, 30 + lift, -100, 100, { ghost: 1, tex: "keys" });
      box("screen", -150, 150, 30 + lift, 215 + lift, 100, 104, { ghost: 1, tex: "screen" });
    }
    return S;
  }

  /* 光線打方塊、圓柱。回傳距離與法線。 */
  function hitBox(b, ox, oy, oz, dx, dy, dz, out) {
    var t0 = -1e9, t1 = 1e9, n = 0, s = 0, a, c, t;
    if (Math.abs(dx) < 1e-9) { if (ox < b.x0 || ox > b.x1) return false; } else { a = (b.x0 - ox) / dx; c = (b.x1 - ox) / dx; if (a > c) { t = a; a = c; c = t; } if (a > t0) { t0 = a; n = 0; s = dx > 0 ? -1 : 1; } if (c < t1) t1 = c; }
    if (Math.abs(dy) < 1e-9) { if (oy < b.y0 || oy > b.y1) return false; } else { a = (b.y0 - oy) / dy; c = (b.y1 - oy) / dy; if (a > c) { t = a; a = c; c = t; } if (a > t0) { t0 = a; n = 1; s = dy > 0 ? -1 : 1; } if (c < t1) t1 = c; }
    if (Math.abs(dz) < 1e-9) { if (oz < b.z0 || oz > b.z1) return false; } else { a = (b.z0 - oz) / dz; c = (b.z1 - oz) / dz; if (a > c) { t = a; a = c; c = t; } if (a > t0) { t0 = a; n = 2; s = dz > 0 ? -1 : 1; } if (c < t1) t1 = c; }
    if (t0 > t1 || t1 < 0 || t0 < 1e-4) return false;
    out.t = t0; out.nx = n === 0 ? s : 0; out.ny = n === 1 ? s : 0; out.nz = n === 2 ? s : 0;
    return true;
  }
  function hitCyl(c, ox, oy, oz, dx, dy, dz, out) {
    var best = 1e9, nx = 0, ny = 0, nz = 0, t, x, z, y;
    if (Math.abs(dy) > 1e-9) {                 // 上蓋
      t = (c.y1 - oy) / dy; x = ox + dx * t - c.cx; z = oz + dz * t - c.cz;
      if (t > 1e-4 && x * x + z * z <= c.r * c.r) { best = t; ny = dy > 0 ? -1 : 1; }
    }
    var A = dx * dx + dz * dz, px = ox - c.cx, pz = oz - c.cz;
    if (A > 1e-9) {                            // 側面
      var B = 2 * (px * dx + pz * dz), C = px * px + pz * pz - c.r * c.r, D = B * B - 4 * A * C;
      if (D >= 0) { t = (-B - Math.sqrt(D)) / (2 * A); y = oy + dy * t; if (t > 1e-4 && t < best && y >= c.y0 && y <= c.y1) { best = t; nx = (px + dx * t) / c.r; nz = (pz + dz * t) / c.r; ny = 0; } }
    }
    if (best > 1e8) return false;
    out.t = best; out.nx = nx; out.ny = ny; out.nz = nz;
    return true;
  }
  var H = { t: 0, nx: 0, ny: 0, nz: 0 };
  function cast(S, ox, oy, oz, dx, dy, dz, res, skipGhost) {
    res.o = null; res.g = null; res.t = 1e9; res.gt = 1e9;
    for (var i = 0; i < S.length; i++) {
      var p = S[i];
      if (p.ghost && skipGhost) continue;
      if (!(p.k ? hitCyl(p, ox, oy, oz, dx, dy, dz, H) : hitBox(p, ox, oy, oz, dx, dy, dz, H))) continue;
      if (p.ghost) { if (H.t < res.gt) { res.gt = H.t; res.g = p; res.gnx = H.nx; res.gny = H.ny; res.gnz = H.nz; } }
      else if (H.t < res.t) { res.t = H.t; res.o = p; res.nx = H.nx; res.ny = H.ny; res.nz = H.nz; }
    }
  }

  /* 零件表面的花紋：回傳亮度的倍數。x、y、z 是打到的那一點。 */
  function tex(p, x, y, z, ny, st) {
    var a, r, u, w;
    switch (p.tex) {
      case "fan":
        if (ny < 0.5) return 1;
        u = x - p.cx; w = z - p.cz; r = Math.sqrt(u * u + w * w); a = Math.atan2(w, u);
        if (r < 7) return 1.3;                                   // 軸
        if (r < 10) return 0.12;
        if (r > 30) return 0.95;                                 // 外圈
        return 0.1 + 1.25 * Math.pow(0.5 + 0.5 * Math.sin(a * 7 + p.dir * (st.t || 0) * 5 + r * 0.2 * p.dir), 3);
      case "housing": return ny > 0.5 ? 0.8 : 0.7;
      case "cell": return ny > 0.5 ? 0.78 : 0.75;
      case "strip": return ny > 0.5 ? (Math.floor((x + z + 1000) / 6) % 2 ? 1.25 : 0.35) : 1.1;   // 斜紋：這一段是多出來的
      case "pcb": return ny > 0.5 ? 0.42 : 0.7;
      case "chip": return ny > 0.5 ? 1.05 : 0.8;
      case "plate": return 1.15;
      case "pipe": return 1.1;
      case "floor": return 0.06;
      default: return 1;
    }
  }
  /* 外殼的透視影：鍵帽的格線、觸控板、螢幕的框。回傳要不要留一個暗字。 */
  function ghostMark(p, x, y, z, c, r) {
    if (p.tex === "keys") {
      if (z > -5 && z < 88 && Math.abs(x) < 128) { var kz = (z + 5) % 18.6, kx = (x + 128 + Math.floor((z + 5) / 18.6) * 5) % 18.3; return (kz < 2.2 || kx < 2.2) ? 0.55 : 0.12; }
      if (z > -88 && z < -22 && Math.abs(x) < 42) return (z < -85 || z > -25 || Math.abs(x) > 39) ? 0.55 : 0.1;
      return (Math.abs(x) > 146 || Math.abs(z) > 96) ? 0.6 : 0.16;
    }
    if (Math.abs(x) > 142 || y > 192 + (p.y0 - 16) || y < p.y0 + 8) return 0.55;
    return 0.14;
  }

  function render(st) {
    var S = scene(st), a = (st.yaw || 0) * RAD, pt = (st.pitch || 0) * RAD, s = st.scale || 1.6;
    var ca = Math.cos(a), sa = Math.sin(a), cp = Math.cos(pt), sp = Math.sin(pt);
    var Rx = ca, Rz = -sa, Fx = cp * sa, Fy = -sp, Fz = cp * ca, Ux = sp * sa, Uy = cp, Uz = sp * ca;
    var Lx = -0.5, Ly = 0.76, Lz = -0.42, lit = st.lit || {};
    var n = COLS * ROWS, lum = new Float32Array(n), dep = new Float32Array(n), col = new Uint8Array(n), id = new Int16Array(n);
    var res = {}, sh = {}, r, c, i;
    for (r = 0; r < ROWS; r++) for (c = 0; c < COLS; c++) {
      i = r * COLS + c;
      var sx = (c - st.ox) * s, sy = -(r - st.oy) * 2 * s;
      var ox = Rx * sx + Ux * sy - Fx * 900, oy = Uy * sy - Fy * 900 + 6, oz = Rz * sx + Uz * sy - Fz * 900;
      cast(S, ox, oy, oz, Fx, Fy, Fz, res, false);
      var p = res.o, g = res.g && res.gt < res.t ? res.g : null;
      if (p) {
        var hx = ox + Fx * res.t, hy = oy + Fy * res.t, hz = oz + Fz * res.t;
        var d = Math.max(0, res.nx * Lx + res.ny * Ly + res.nz * Lz);
        cast(S, hx + res.nx * 0.3 + Lx * 0.3, hy + res.ny * 0.3 + Ly * 0.3, hz + res.nz * 0.3 + Lz * 0.3, Lx, Ly, Lz, sh, true);
        var v = (0.16 + 0.84 * d * (sh.o ? 0.3 : 1)) * tex(p, hx, hy, hz, res.ny, st);
        var red = (p.part === "board" && lit.board) || (p.part === "fan2" && lit.fan) || (p.part === "batt" && lit.batt);
        if (g) v *= 0.55 + 0.45 * st.open;
        lum[i] = v; dep[i] = res.t; col[i] = red ? 2 : 1; id[i] = S.indexOf(p) + 1;
      } else { lum[i] = 0; dep[i] = 1e9; col[i] = 0; id[i] = 0; }
      if (g) {                                   // 外殼的透視影：疊在上面的暗字
        var gx = ox + Fx * res.gt, gy = oy + Fy * res.gt, gz = oz + Fz * res.gt;
        var m = ghostMark(g, gx, gy, gz, c, r) * (1 - st.open * 0.9);
        if (!p) { lum[i] = m * 0.8; col[i] = 3; id[i] = -1; dep[i] = res.gt; }
        else if (m > 0.4 && col[i] === 1) { lum[i] = Math.max(lum[i] * 0.6, 0.3); }
      }
    }
    // 零件交界：比較遠的那一格壓暗
    var out = { w: "", r: "", d: "" }, W = [], Rr = [], Dd = [];
    for (r = 0; r < ROWS; r++) {
      var lw = "", lr = "", ld = "";
      for (c = 0; c < COLS; c++) {
        i = r * COLS + c;
        var v2 = lum[i], k = col[i];
        if (k === 1 || k === 2) {
          var j = c > 0 ? i - 1 : i, u2 = r > 0 ? i - COLS : i;
          if ((id[j] !== id[i] && dep[i] > dep[j] + 1.5) || (id[u2] !== id[i] && dep[i] > dep[u2] + 1.5)) v2 *= 0.25;
        }
        var ch = " ";
        if (k === 0) { if (hash(c, r) < 0.012) { ch = hash(r, c) < 0.5 ? "." : ":"; k = 3; } }
        else { var q = Math.pow(Math.min(1, v2), 0.8) * (RAMP.length - 1) + (hash(c, r) - 0.5) * 0.6; q = q < 0 ? 0 : q > RAMP.length - 1 ? RAMP.length - 1 : Math.round(q); ch = RAMP[q]; }
        lw += k === 1 ? ch : " "; lr += k === 2 ? ch : " "; ld += k === 3 ? ch : " ";
      }
      W.push(lw); Rr.push(lr); Dd.push(ld);
    }
    out.w = W.join("\n"); out.r = Rr.join("\n"); out.d = Dd.join("\n");
    return out;
  }

  var api = { render: render, COLS: COLS, ROWS: ROWS, CW: CW, CH: CH };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.AS3D = api;
})(this);
