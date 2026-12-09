/* as3d.js：把一台拆開的筆電即時算成字元畫（ASCII 招牌頁用）。瀏覽器與 Node 共用。
   做法：正交投影，逐格射線打在方塊上，取深度、法線與零件編號；
   面用字元的濃淡表現受光（含表面花紋），輪廓與轉折用 | - / \ 描出來。
   AS3D.render(state) 回傳三層字串：hot（這一代改的）、cold（沿用的）、ink（引線）。 */
(function (root) {
  "use strict";
  var COLS = 172, ROWS = 76, CW = 6, CH = 12;      // 畫的格子：172×76，每格 6×12
  var RAMP = " .:;=+*#%@";                      // 由淡到濃
  var DEG = Math.PI / 180;

  // ── 零件（單位約為公釐；厚度放大過，拆解圖的慣例） ──
  // layer：拆開時跟著哪一層走。hot：這一代有改。
  function parts() {
    var P = [];
    function box(id, layer, hot, cx, cy, cz, hx, hy, hz, tex, rot) {
      P.push({ id: id, layer: layer, hot: hot, c: [cx, cy, cz], h: [hx, hy, hz], tex: tex || null, rot: rot || 0 });
    }
    // 底蓋
    box("base", "base", true, 0, 4, 0, 160, 4, 110, "base");
    // 主機板（後半）與上面的晶片
    box("board", "board", true, -6, 12, 52, 118, 2, 46, "board");
    box("cpu", "board", true, -6, 16, 58, 17, 2, 17, "chip");
    box("ram", "board", true, -70, 16, 50, 28, 2, 9, "chip");
    box("ssd", "board", true, 66, 16, 40, 34, 2, 10, "chip");
    // 電池（前半）
    box("batt", "board", true, 0, 14, -52, 146, 5, 48, "batt");
    // 散熱：兩顆風扇、熱管、鰭片
    box("fanL", "thermal", true, -118, 26, 62, 30, 5, 30, "fan");
    box("fanR", "thermal", true, 118, 26, 62, 30, 5, 30, "fan");
    box("pipe", "thermal", true, 0, 24, 62, 88, 2, 5, "pipe");
    box("finL", "thermal", true, -118, 26, 100, 30, 5, 6, "fin");
    box("finR", "thermal", true, 118, 26, 100, 30, 5, 6, "fin");
    // 鍵盤面
    box("deck", "deck", false, 0, 38, 0, 160, 4, 110, "deck");
    // 螢幕：以鍵盤面後緣為軸往後仰
    box("screen", "deck", false, 0, 42 + 104, 110, 160, 104, 3, "screen", 50 * DEG);
    return P;
  }
  var LIFT = { base: -92, board: 0, thermal: 72, deck: 178 };   // 拆開到底時各層的位移

  function fract(x) { return x - Math.floor(x); }
  // 表面花紋：回傳亮度倍率（1 是原本的亮度，越小越暗）。face：0 上、1 前後、2 左右。
  function texture(name, face, u, v, p) {
    if (name === "deck" && face === 0) {
      var x = u + p.h[0], z = p.h[2] - v;                        // z：從後緣往前
      if (z > 14 && z < 118 && x > 12 && x < 2 * p.h[0] - 12) {  // 鍵盤區
        var fx = fract((x - 12) / 19.7), fz = fract((z - 14) / 17.3);
        return (fx < 0.16 || fz < 0.2) ? 1.0 : 0.5;
      }
      if (z > 128 && z < 208 && Math.abs(u) < 58) {              // 觸控板
        var e = Math.min(z - 128, 208 - z, 58 - Math.abs(u));
        return e < 3.2 ? 0.45 : 0.92;
      }
      return 1.0;
    }
    if (name === "screen" && face === 1) {
      var ex = p.h[0] - Math.abs(u), ey = p.h[1] - Math.abs(v);
      if (ex < 7 || ey < 7) return 0.38;                         // 邊框
      var g = fract((u * 0.9 - v) / 150);                        // 玻璃的斜向反光
      return 0.52 + (g < 0.22 ? 0.42 : g < 0.3 ? 0.2 : 0.0) + 0.1 * (v / p.h[1]);
    }
    if (name === "batt" && face === 0) {
      if (fract((u + p.h[0]) / 73) < 0.035) return 0.4;          // 電芯之間的縫
      if (Math.abs(u) < 40 && Math.abs(v) < 12) return 0.62;     // 標籤
      return 0.9;
    }
    if (name === "board" && face === 0) {
      return 0.66 + 0.16 * (fract((u + v * 0.6) / 13) < 0.5 ? 1 : 0);   // 線路
    }
    if (name === "chip") return face === 0 ? 0.42 : 0.5;
    if (name === "fan" && face === 0) {
      var r = Math.sqrt(u * u + v * v);
      if (r > 27) return 0.95;
      if (r < 6) return 0.35;
      var a = Math.atan2(v, u);
      return Math.sin(9 * a + r * 0.16) > 0.1 ? 0.4 : 0.9;       // 扇葉
    }
    if (name === "fin") return fract((u + p.h[0]) / 5) < 0.5 ? 0.45 : 0.95;
    if (name === "pipe") return 0.5;
    if (name === "base" && face === 0) {
      if (v > 60 && v < 96 && Math.abs(u) < 120) return fract((u + 200) / 8) < 0.45 ? 0.4 : 0.92;   // 進氣孔
      return 0.94;
    }
    return 1.0;
  }

  function render(st) {
    var yaw = st.yaw * DEG, pit = st.pitch * DEG, ex = st.explode;
    var sy = Math.sin(yaw), cy = Math.cos(yaw), sp = Math.sin(pit), cp = Math.cos(pit);
    var R = [cy, 0, -sy], U = [sy * sp, cp, cy * sp], F = [sy * cp, -sp, cy * cp];
    var Lx = -0.42, Ly = 0.74, Lz = -0.52;
    var S = st.scale || 1.62, OX = st.ox || 70, OY = st.oy || 44;
    var P = parts(), n = COLS * ROWS, i, k;
    var ID = new Int16Array(n).fill(-1), T = new Float32Array(n).fill(1e9), NF = new Int8Array(n), LUM = new Float32Array(n);
    // 每個零件預先算好位移與旋轉
    for (k = 0; k < P.length; k++) {
      var p = P[k];
      p.oy = LIFT[p.layer] * ex;
      p.sr = Math.sin(p.rot); p.cr = Math.cos(p.rot);
      p.piv = [0, p.c[1] - p.h[1] + p.oy, p.c[2]];               // 螢幕的軸在它的下緣
    }
    // 射一條線：回傳打到的零件、深度、面、亮度（放在 hit 裡）
    var hit = { id: -1, t: 1e9, nf: 0, lum: 0 };
    function cast(px, py) {
      var ox = px * R[0] + py * U[0] - 900 * F[0], oy = px * R[1] + py * U[1] - 900 * F[1], oz = px * R[2] + py * U[2] - 900 * F[2];
      var best = 1e9, bid = -1, bn = 0, bl = 0;
      for (var k = 0; k < P.length; k++) {
        var p = P[k];
        var x0 = ox - p.c[0], y0 = oy - (p.c[1] + p.oy), z0 = oz - p.c[2], dx = F[0], dy = F[1], dz = F[2];
        if (p.rot) {                                           // 轉進零件自己的座標（繞 x 軸、以下緣為軸）
          var yy = oy - p.piv[1], zz = oz - p.piv[2];
          y0 = yy * p.cr + zz * p.sr - p.h[1]; z0 = -yy * p.sr + zz * p.cr;
          var ddy = dy * p.cr + dz * p.sr; dz = -dy * p.sr + dz * p.cr; dy = ddy;
        }
        var t0 = -1e9, t1 = 1e9, ax = 0, sg = 0, o = [x0, y0, z0], d = [dx, dy, dz];
        for (var a = 0; a < 3; a++) {
          var inv = 1 / d[a], ta = (-p.h[a] - o[a]) * inv, tb = (p.h[a] - o[a]) * inv, s = -1;
          if (ta > tb) { var tt = ta; ta = tb; tb = tt; s = 1; }
          if (ta > t0) { t0 = ta; ax = a; sg = s; }
          if (tb < t1) t1 = tb;
        }
        if (t0 < t1 && t0 > 0 && t0 < best) {
          best = t0; bid = k;
          var hx = o[0] + d[0] * t0, hy = o[1] + d[1] * t0, hz = o[2] + d[2] * t0;
          var nx = 0, ny = 0, nz = 0, u, v, face;
          if (ax === 1) { ny = sg; face = 0; u = hx; v = hz; } else if (ax === 2) { nz = sg; face = 1; u = hx; v = hy; } else { nx = sg; face = 2; u = hz; v = hy; }
          if (p.rot) { var ny2 = ny * p.cr - nz * p.sr; nz = ny * p.sr + nz * p.cr; ny = ny2; }
          var base = 0.2 + 0.72 * Math.max(0, ny) + 0.42 * Math.max(0, -nz) + 0.16 * Math.max(0, -nx);   // 上面最亮、正面次之、側面最暗
          bl = base * (p.tex ? texture(p.tex, face, u, v, p) : 1);
          bn = face * 2 + (sg > 0 ? 1 : 0) + 1;
        }
      }
      hit.id = bid; hit.t = best; hit.nf = bn; hit.lum = bl;
    }
    var gx, gy;
    for (gy = 0; gy < ROWS; gy++) {
      for (gx = 0; gx < COLS; gx++) {
        cast((gx + 0.5 - OX) * CW / S, -(gy + 0.5 - OY) * CH / S);
        i = gy * COLS + gx; ID[i] = hit.id; T[i] = hit.t; NF[i] = hit.nf; LUM[i] = hit.lum;
      }
    }
    // 轉成字元：面用濃淡；邊界那幾格再射四條線，看哪幾個角落不一樣，決定用 | - / \ 哪一個
    var hot = [], cold = [], ink = [];
    var lit = st.lit || {};
    var EDGE = { 5: "|", 10: "|", 3: "-", 12: "-", 7: "/", 14: "/", 8: "/", 1: "/", 11: "\\", 13: "\\", 4: "\\", 2: "\\", 9: "/", 6: "\\" };
    function key(a) { return ID[a] * 8 + NF[a]; }
    for (gy = 0; gy < ROWS; gy++) {
      var hr = "", cr = "";
      for (gx = 0; gx < COLS; gx++) {
        i = gy * COLS + gx;
        var ch = " ", own = ID[i], kc = key(i);
        var edge = (gx > 0 && key(i - 1) !== kc) || (gx < COLS - 1 && key(i + 1) !== kc) || (gy > 0 && key(i - COLS) !== kc) || (gy < ROWS - 1 && key(i + COLS) !== kc);
        if (edge) {
          // 四個角落：左上 8、右上 4、左下 2、右下 1；跟中心相同的記 1
          var bits = 0, front = -1, ft = 1e9, fl = 0, q;
          for (q = 0; q < 4; q++) {
            cast((gx + 0.25 + 0.5 * (q & 1) - OX) * CW / S, -(gy + 0.25 + 0.5 * (q >> 1) - OY) * CH / S);
            if (hit.id >= 0 && hit.t < ft) { ft = hit.t; front = hit.id; fl = hit.lum; }
            if (hit.id * 8 + hit.nf === kc) bits |= (8 >> q);
          }
          // 這一格裡最前面的零件來畫這條線；全空就不畫
          if (front >= 0) {
            if (bits === 15 || bits === 0) {
              var dk0 = 0.14 + 0.86 * Math.pow(1 - Math.min(1, own >= 0 ? LUM[i] : fl), 0.8);
              ch = RAMP.charAt(Math.max(1, Math.min(RAMP.length - 1, Math.round(dk0 * (RAMP.length - 1)))));
            } else ch = EDGE[bits];
            own = front;
          }
        } else if (own >= 0) {
          var dk = 0.14 + 0.86 * Math.pow(1 - Math.min(1, LUM[i]), 0.8);
          ch = RAMP.charAt(Math.max(1, Math.min(RAMP.length - 1, Math.round(dk * (RAMP.length - 1)))));
        }
        if (own >= 0 && ch !== " ") {
          var pp = P[own];
          if (pp.hot && lit[pp.layer === "board" ? (pp.id === "batt" ? "batt" : "board") : pp.layer]) { hr += ch; cr += " "; } else { hr += " "; cr += ch; }
        } else { hr += " "; cr += " "; }
      }
      hot.push(hr); cold.push(cr); ink.push(new Array(COLS + 1).join(" "));
    }
    // 引線：從零件上的一點往右拉到文字那一列
    function proj(x, y, z) {
      return [Math.round((x * R[0] + y * R[1] + z * R[2]) * S / CW + OX - 0.5), Math.round(-(x * U[0] + y * U[1] + z * U[2]) * S / CH + OY - 0.5)];
    }
    var anchors = { thermal: [150, 26 + LIFT.thermal * ex, 62], board: [116, 12, 30], batt: [148, 16, -70], base: [162, 4 + LIFT.base * ex, -40] };
    (st.leaders || []).forEach(function (L) {
      if (!lit[L.part]) return;
      var a = proj.apply(null, anchors[L.part]), row = a[1], col = a[0] + 1, turn = L.turn, c, r2;
      function put(rr, cc, chx) { if (rr >= 0 && rr < ROWS && cc >= 0 && cc < COLS) ink[rr] = ink[rr].substr(0, cc) + chx + ink[rr].substr(cc + 1); }
      put(row, col, "o");
      for (c = col + 1; c < turn; c++) put(row, c, "-");
      if (row !== L.row) {
        put(row, turn, "+");
        for (r2 = Math.min(row, L.row) + 1; r2 < Math.max(row, L.row); r2++) put(r2, turn, "|");
        put(L.row, turn, "+");
      } else put(row, turn, "-");
      for (c = turn + 1; c < COLS; c++) put(L.row, c, "-");
    });
    return { hot: hot.join("\n"), cold: cold.join("\n"), ink: ink.join("\n") };
  }

  root.AS3D = { render: render, COLS: COLS, ROWS: ROWS, CW: CW, CH: CH };
  if (typeof module !== "undefined") module.exports = root.AS3D;
})(typeof window !== "undefined" ? window : globalThis);
