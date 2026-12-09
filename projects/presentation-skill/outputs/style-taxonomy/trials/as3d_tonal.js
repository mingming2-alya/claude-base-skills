/* ASCII 字元畫：筆電的濃淡算圖（第四版）。瀏覽器與 Node 共用，頁面由 gen_as.py 產生。內容為虛構。
 * 第三版（格點線圖）使用者不採用，程式留在 git 歷史裡。
 *
 * 標竿是使用者給的參考（見 inputs/style-references/ascii-benchmark-2026-12-09.md）：
 * 深色底、整片鋪滿字、字當墨點做出光影與體積、顏色極少、即時算而且會動。
 * 使用者看過第一張試畫後的三個要求：看得到整台筆電；強調色用冰藍；
 * 主體不能像貼在黑底上，整個畫面要是一體的。
 *
 * 做法：每一格往立體模型打一條光線（正交投影），打到哪個面就算那個面的受光，
 * 再往光源補打一條，看有沒有被擋住（影子）。亮度換成字的疏密（RAMP）。
 * 「一體」靠三件事：地面也是同一套算圖的一部分（一盞燈照下來，往四周很快暗掉，筆電的影子落在上面；
 * 使用者看過後說背景太搶，所以桌面只留筆電周圍一圈光、字要暗而稀）；
 * 每一格都有字，沒有空的黑底；強調色的光會染到旁邊的格子。
 * 顏色五層：w 白＝筆電　a 冰藍＝這一代改的零件（透過鍵盤面看得到）　h 暗藍＝強調色染到的地方　d 灰＝地面　l 引線。
 *
 * 模型的單位是 mm：x 往右、y 往上、z 往後，原點在機身正中央的桌面上。
 *
 * 狀態 st：
 *   yaw、pitch 鏡頭的角度（度）　open 鍵盤面與螢幕散掉的程度（0 整台、1 只剩內部）
 *   t 時間（秒，風扇會轉）　lit 哪些零件已經講到（變藍）　scale 每一欄代表幾 mm　ox、oy 機身中央落在第幾欄、第幾列
 *   fade 桌面的字到第幾欄淡完（右邊留給說明文字）　rows 只印出前幾列（列印進場用）　leads 引線：[{part, row, col, n}]，從零件拉到第 row 列、第 col 欄，n 是畫出幾格
 */
(function (root) {
  "use strict";
  var COLS = 240, ROWS = 68, CW = 8, CH = 16;
  var RAMP = " .:-=+*#%@";
  var RAD = Math.PI / 180;

  function hash(a, b) { var h = (a * 374761393 + b * 668265263) | 0; h = (h ^ (h >>> 13)) * 1274126177 | 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }

  /* 模型：方塊（k 0）、直立的圓柱（k 1）、桌面（k 2）。part 是零件名；shell 是外殼（鍵盤面、螢幕），改過的零件會從它底下透出來。 */
  function scene(st) {
    var S = [];
    function box(part, x0, x1, y0, y1, z0, z1, o) { var b = { k: 0, part: part, x0: x0, x1: x1, y0: y0, y1: y1, z0: z0, z1: z1 }; if (o) for (var q in o) b[q] = o[q]; S.push(b); return b; }
    function cyl(part, cx, cz, r, y0, y1, o) { var c = { k: 1, part: part, cx: cx, cz: cz, r: r, y0: y0, y1: y1 }; if (o) for (var q in o) c[q] = o[q]; S.push(c); return c; }
    S.push({ k: 2, part: "ground" });
    // 機身下半：底板與四面牆
    box("tray", -150, 150, 0, 3, -100, 100, { tex: "floor" });
    box("tray", -150, -146, 3, 15, -100, 100); box("tray", 146, 150, 3, 15, -100, 100);
    box("tray", -146, 146, 3, 15, -100, -96); box("tray", -146, 146, 3, 15, 96, 100);
    // 電池（前半）：四顆電芯；後面多出來的 20 mm 是這一代加的
    for (var i = 0; i < 4; i++) box("cell", -138 + i * 70, -138 + i * 70 + 66, 3, 12, -94, -36, { tex: "cell" });
    box("batt", -138, 138, 3, 12, -34, -14, { tex: "strip" });
    // 左風扇（沿用）、主機板、右風扇（這一代加的）
    box("fan1", -140, -68, 3, 11, 4, 92, { tex: "housing" });
    cyl("fan1", -104, 48, 33, 11, 13, { tex: "fan", dir: 1 });
    box("board", -56, 50, 3, 6, 10, 92, { tex: "pcb" });
    box("board", -24, 12, 6, 11, 36, 72, { tex: "plate" });
    box("board", -50, -32, 6, 10, 16, 64, { tex: "chip" }); box("board", 24, 44, 6, 9, 16, 34, { tex: "chip" }); box("board", 22, 46, 6, 9, 66, 88, { tex: "chip" });
    box("fan1", -68, -24, 9, 12, 50, 58, { tex: "pipe" });
    box("fan2", 68, 140, 3, 11, 4, 92, { tex: "housing" });
    cyl("fan2", 104, 48, 33, 11, 13, { tex: "fan", dir: -1 });
    box("fan2", 12, 68, 9, 12, 50, 58, { tex: "pipe" });
    // 外殼：鍵盤面與螢幕。掀開時不是飛走，是一格一格散掉（見 render）
    if (st.open < 1) {
      box("deck", -150, 150, 15, 18, -100, 100, { shell: 1, tex: "keys" });
      box("screen", -150, 150, 18, 212, 97, 102, { shell: 1, tex: "screen" });
    }
    return S;
  }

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
    if (Math.abs(dy) > 1e-9) { t = (c.y1 - oy) / dy; x = ox + dx * t - c.cx; z = oz + dz * t - c.cz; if (t > 1e-4 && x * x + z * z <= c.r * c.r) { best = t; ny = dy > 0 ? -1 : 1; } }
    var A = dx * dx + dz * dz, px = ox - c.cx, pz = oz - c.cz;
    if (A > 1e-9) { var B = 2 * (px * dx + pz * dz), C = px * px + pz * pz - c.r * c.r, D = B * B - 4 * A * C; if (D >= 0) { t = (-B - Math.sqrt(D)) / (2 * A); y = oy + dy * t; if (t > 1e-4 && t < best && y >= c.y0 && y <= c.y1) { best = t; nx = (px + dx * t) / c.r; nz = (pz + dz * t) / c.r; ny = 0; } } }
    if (best > 1e8) return false;
    out.t = best; out.nx = nx; out.ny = ny; out.nz = nz;
    return true;
  }
  var H = { t: 0, nx: 0, ny: 0, nz: 0 };
  /* 打一條光線。res.o 是最近的非外殼零件，res.g 是最近的外殼。 */
  function cast(S, ox, oy, oz, dx, dy, dz, res) {
    res.o = null; res.g = null; res.t = 1e9; res.gt = 1e9;
    for (var i = 0; i < S.length; i++) {
      var p = S[i], ok;
      if (p.k === 2) { if (dy >= -1e-9) continue; H.t = -oy / dy; if (H.t < 1e-4) continue; H.nx = 0; H.ny = 1; H.nz = 0; ok = true; }
      else ok = p.k ? hitCyl(p, ox, oy, oz, dx, dy, dz, H) : hitBox(p, ox, oy, oz, dx, dy, dz, H);
      if (!ok) continue;
      if (p.shell) { if (H.t < res.gt) { res.gt = H.t; res.g = p; res.gnx = H.nx; res.gny = H.ny; res.gnz = H.nz; } }
      else if (H.t < res.t) { res.t = H.t; res.o = p; res.nx = H.nx; res.ny = H.ny; res.nz = H.nz; }
    }
  }
  var SH = {};
  function shadow(S, x, y, z, nx, ny, nz, L) {
    cast(S, x + nx * 0.4 + L[0] * 0.4, y + ny * 0.4 + L[1] * 0.4, z + nz * 0.4 + L[2] * 0.4, L[0], L[1], L[2], SH);
    return (SH.o && SH.o.k !== 2) || SH.g ? 1 : 0;
  }

  /* 表面的花紋：回傳亮度的倍數。 */
  function tex(p, x, y, z, nx, ny, nz, st) {
    var a, r, u, w;
    switch (p.tex) {
      case "fan":
        if (ny < 0.5) return 1;
        u = x - p.cx; w = z - p.cz; r = Math.sqrt(u * u + w * w); a = Math.atan2(w, u);
        if (r < 7) return 1.3; if (r < 10) return 0.12; if (r > 30) return 0.95;
        return 0.1 + 1.25 * Math.pow(0.5 + 0.5 * Math.sin(a * 7 + p.dir * (st.t || 0) * 5 + r * 0.2 * p.dir), 3);
      case "housing": return ny > 0.5 ? 0.8 : 0.7;
      case "cell": return ny > 0.5 ? 0.78 : 0.75;
      case "strip": return ny > 0.5 ? (Math.floor((x + z + 1000) / 6) % 2 ? 1.25 : 0.35) : 1.1;
      case "pcb": return ny > 0.5 ? 0.42 : 0.7;
      case "chip": return ny > 0.5 ? 1.05 : 0.8;
      case "floor": return 0.1;
      case "keys":                               // 鍵盤面：鍵帽亮、縫暗；前面是觸控板
        if (ny < 0.5) return 0.75;
        if (z > 0 && z < 88 && Math.abs(x) < 130) {
          var row = Math.floor(z / 17.6), kz = z - row * 17.6, kx = (x + 130 + row * 4.5) % 18.6;
          return (kz < 2.6 || kx < 2.6) ? 0.16 : 0.95;
        }
        if (z > -86 && z < -22 && Math.abs(x) < 44) return (z < -83 || z > -25 || Math.abs(x) > 41) ? 0.3 : 0.72;
        return 0.62;
      case "screen":                             // 螢幕：外框亮，畫面暗而有掃描線
        if (nz > -0.5) return 0.7;
        if (Math.abs(x) > 142 || y > p.y1 - 8 || y < p.y0 + 12) return 1.05;
        return 0.015 + 0.42 * Math.pow(Math.max(0, 1 - Math.abs((y - p.y0) - 120 + x * 0.5) / 30), 1.5);
      default: return 1;
    }
  }

  /* 引線：從零件上的一點往右拉一條橫線，到說明旁邊再轉直，停在說明那一列。零件會動，所以每一格重算。 */
  var ANCHOR = { board: [-6, 14, 78], fan: [104, 14, 44], batt: [70, 14, -24] };
  var TURN = { board: 150, fan: 153, batt: 147 };
  function leaders(st, Rx, Rz, Ux, Uy, Uz, s) {
    var out = {}, L = st.leads || [];
    for (var q = 0; q < L.length; q++) {
      var a = ANCHOR[L[q].part], x = a[0], y = a[1] - 40, z = a[2], cells = [];
      var c0 = Math.round(st.ox + (x * Rx + z * Rz) / s), r0 = Math.round(st.oy - (x * Ux + y * Uy + z * Uz) / (2 * s));
      var ct = TURN[L[q].part], r1 = L[q].row, c1 = L[q].col, c, r;
      cells.push([c0, r0, "o"]);
      for (c = c0 + 1; c < ct; c++) cells.push([c, r0, "-"]);
      if (r1 === r0) cells.push([ct, r0, "-"]);
      else {
        var step = r1 > r0 ? 1 : -1;
        cells.push([ct, r0, "+"]);
        for (r = r0 + step; r !== r1 && Math.abs(r - r0) < ROWS; r += step) cells.push([ct, r, "|"]);
        cells.push([ct, r1, "+"]);
      }
      for (c = ct + 1; c <= c1; c++) cells.push([c, r1, "-"]);
      for (var i = 0; i < cells.length && i < L[q].n; i++) if (cells[i][0] >= 0 && cells[i][0] < COLS && cells[i][1] >= 0 && cells[i][1] < ROWS) out[cells[i][1] * COLS + cells[i][0]] = cells[i][2];
    }
    return out;
  }

  function render(st) {
    var S = scene(st), a = (st.yaw || 0) * RAD, pt = (st.pitch || 0) * RAD, s = st.scale || 2.4;
    var ca = Math.cos(a), sa = Math.sin(a), cp = Math.cos(pt), sp = Math.sin(pt);
    var Rx = ca, Rz = -sa, Fx = cp * sa, Fy = -sp, Fz = cp * ca, Ux = sp * sa, Uy = cp, Uz = sp * ca;
    var L = [-0.48, 0.72, -0.5], lit = st.lit || {}, xray = 1 - st.open;
    var n = COLS * ROWS, lum = new Float32Array(n), dep = new Float32Array(n), col = new Uint8Array(n), id = new Int16Array(n);
    var res = {}, r, c, i, hx, hy, hz, d, v;
    var BB = { x0: -152, x1: 152, y0: -1, y1: 215, z0: -102, z1: 104 };
    function changed(p) { return (p.part === "board" && lit.board) || (p.part === "fan2" && lit.fan) || (p.part === "batt" && lit.batt); }
    for (r = 0; r < ROWS; r++) for (c = 0; c < COLS; c++) {
      i = r * COLS + c;
      var sx = (c - st.ox) * s, sy = -(r - st.oy) * 2 * s;
      var ox = Rx * sx + Ux * sy - Fx * 1500, oy = Uy * sy - Fy * 1500 + 40, oz = Rz * sx + Uz * sy - Fz * 1500;
      if (hitBox(BB, ox, oy, oz, Fx, Fy, Fz, H)) cast(S, ox, oy, oz, Fx, Fy, Fz, res);
      else { res.g = null; res.gt = 1e9; res.o = S[0]; res.t = -oy / Fy; res.nx = 0; res.ny = 1; res.nz = 0; }
      var p = res.o, g = res.g && res.gt < res.t && hash(c * 7 + 3, r * 13 + 5) >= st.open * 1.1 ? res.g : null, pt2 = res.t, gt = res.gt;
      var pn = [res.nx, res.ny, res.nz], gn = [res.gnx, res.gny, res.gnz];
      var pv = 0, isCh = false;
      if (p) {
        hx = ox + Fx * pt2; hy = oy + Fy * pt2; hz = oz + Fz * pt2;
        if (p.k === 2) {                         // 桌面：一盞燈照下來，往四周漸暗
          var rr = (hx * hx + (hz + 20) * (hz + 20)) / (250 * 250);
          pv = 0.3 * Math.exp(-rr * 1.3) * Math.max(0, Math.min(1, (st.fade == null ? 1e9 : st.fade - c) / 14));
          if (pv > 0.02 && !g && hx > -160 && hx < 420 && hz > -110 && hz < 330 && shadow(S, hx, hy, hz, 0, 1, 0, L)) pv *= 0.22;
        } else {
          d = Math.max(0, pn[0] * L[0] + pn[1] * L[1] + pn[2] * L[2]);
          isCh = changed(p);
          pv = (0.16 + 0.84 * d * (g || !shadow(S, hx, hy, hz, pn[0], pn[1], pn[2], L) ? 1 : 0.3)) * tex(p, hx, hy, hz, pn[0], pn[1], pn[2], st);
        }
      }
      if (g) {                                   // 外殼在前面：畫外殼；底下是改過的零件就透出來
        hx = ox + Fx * gt; hy = oy + Fy * gt; hz = oz + Fz * gt;
        d = Math.max(0, gn[0] * L[0] + gn[1] * L[1] + gn[2] * L[2]);
        var tk = tex(g, hx, hy, hz, gn[0], gn[1], gn[2], st);
        v = (0.16 + 0.84 * d * (shadow(S, hx, hy, hz, gn[0], gn[1], gn[2], L) ? 0.3 : 1)) * tk;
        if (isCh && g.part === "deck" && gn[1] > 0.5) { lum[i] = Math.min(1, (0.2 + 1.1 * pv) * (0.8 + 0.2 * tk)); col[i] = 2; }
        else { lum[i] = v; col[i] = 1; }
        dep[i] = gt; id[i] = -(S.indexOf(g) + 1);
      } else if (p) {
        lum[i] = pv; dep[i] = pt2;
        col[i] = p.k === 2 ? 3 : isCh ? 2 : 1; id[i] = p.k === 2 ? 0 : S.indexOf(p) + 1;
      } else { lum[i] = 0; col[i] = 3; dep[i] = 1e9; id[i] = 0; }
    }
    // 零件交界：比較遠的那一格壓暗；強調色的光染到旁邊
    var W = [], A = [], Hh = [], D = [], Ll = [], lim = st.rows == null ? ROWS : st.rows, LD = leaders(st, Rx, Rz, Ux, Uy, Uz, s);
    for (r = 0; r < ROWS; r++) {
      var lw = "", la = "", lh = "", ld = "", ll = "";
      for (c = 0; c < COLS; c++) {
        i = r * COLS + c; v = lum[i]; var k = col[i];
        if (k !== 3 && id[i] !== 0) {
          var j = c > 0 ? i - 1 : i, u2 = r > 0 ? i - COLS : i;
          if ((id[j] !== id[i] && dep[i] > dep[j] + 2) || (id[u2] !== id[i] && dep[i] > dep[u2] + 2)) v *= 0.3;
        }
        if (k !== 2) {                           // 附近有強調色：染一點
          var near = 0;
          for (var dr = -2; dr <= 2 && !near; dr++) for (var dc = -4; dc <= 4; dc++) { var rr2 = r + dr, cc = c + dc; if (rr2 >= 0 && rr2 < ROWS && cc >= 0 && cc < COLS && col[rr2 * COLS + cc] === 2) { near = 1; break; } }
          if (near && k === 3) { k = 4; v = Math.max(v, 0.14); }
        }
        var q = Math.pow(Math.min(1, v), 0.8) * (RAMP.length - 1) + (hash(c, r) - 0.5) * Math.min(0.7, 0.15 + v * 2.2);
        q = q < 0 ? 0 : q > RAMP.length - 1 ? RAMP.length - 1 : Math.round(q);
        var chh = r < lim ? RAMP[q] : " ";
        if (LD[i]) { k = 5; chh = LD[i]; }
        lw += k === 1 ? chh : " "; la += k === 2 ? chh : " "; lh += k === 4 ? chh : " "; ld += k === 3 ? chh : " "; ll += k === 5 ? chh : " ";
      }
      W.push(lw); A.push(la); Hh.push(lh); D.push(ld); Ll.push(ll);
    }
    return { w: W.join("\n"), a: A.join("\n"), h: Hh.join("\n"), d: D.join("\n"), l: Ll.join("\n") };
  }

  var api = { render: render, COLS: COLS, ROWS: ROWS, CW: CW, CH: CH };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.AS3D = api;
})(this);
