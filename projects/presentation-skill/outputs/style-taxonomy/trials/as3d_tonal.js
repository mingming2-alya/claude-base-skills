/* ASCII 字元畫：筆電的濃淡算圖（第四版）。瀏覽器與 Node 共用，頁面由 gen_as.py 產生。內容為虛構。
 * 第三版（格點線圖）使用者不採用，程式留在 git 歷史裡。
 *
 * 標竿是使用者給的參考（見 inputs/style-references/ascii-benchmark-2026-12-09.md）：
 * 深色底、整片鋪滿字、字當墨點做出光影與體積、顏色極少、即時算而且會動。
 * 使用者看過試畫後的要求：看得到整台筆電；強調色用冰藍；主體不能像貼在黑底上，整個畫面要是一體的；背景不能搶。
 *
 * 做法（2026-12-09 接手後重寫的部分標「★」）：
 * ★ 每一格取 2×3 六個點，各往立體模型打一條光線（正交投影），算出六個亮度；
 *   六個亮度差不多的格子（平的面）照濃淡挑字，差很多的格子（輪廓、交界）挑「形狀最像」的字
 *   （每個字在六塊裡的墨量由 glyph_table.py 量好，放在下面的 GLYPHS）。所以輪廓是斜線、底線、引號，不是鋸齒狀的色塊。
 * ★ 平的面不會整排同一個字：光有遠近（一圈光往外暗、螢幕的光落在鍵盤上）、有影子、材質有紋理，
 *   相鄰兩階之間用不成團的雜訊（interleaved gradient noise）過渡。
 * ★ 模型有細節：螢幕往後仰、黑色鍵盤井與鍵帽、觸控板、機身前緣的凹槽；
 *   內部是電池（四顆電芯＋這一代加深的一條）、兩顆風扇（葉片在轉）、主機板（散熱片、晶片）、導熱管。
 * ★ 改了什麼畫得出來：改過的零件從鍵盤面底下透出冰藍色；點線框是上一代主機板的範圍。
 * 「一體」靠三件事：桌面也是同一套算圖的一部分（一圈光、筆電的影子落在上面）；每一格都有字；強調色會染到旁邊。
 * 顏色五層：w 白＝筆電　a 冰藍＝這一代改的零件　h 暗藍＝強調色染到的地方與上一代的範圍　d 灰＝桌面　l 引線。
 *
 * 模型的單位是 mm：x 往右、y 往上、z 往後，原點在機身正中央的桌面上。
 *
 * 狀態 st：
 *   yaw、pitch 鏡頭的角度（度）　open 鍵盤面與螢幕散掉的程度（0 整台、1 只剩內部，內部零件同時長高）
 *   t 時間（秒，風扇會轉）　lit 哪些零件已經講到（變藍）　scale 每一欄代表幾 mm　ox、oy 機身中央落在第幾欄、第幾列
 *   lx、lz 光的方向偏移（游標移動時光跟著動）
 *   fade 桌面的字到第幾欄淡完（右邊留給說明文字）　rows 只印出前幾列（列印進場用）
 *   leads 引線：[{part, row, col, n}]，從零件拉到第 row 列、第 col 欄，n 是畫出幾格
 */
(function (root) {
  "use strict";
  var COLS = 240, ROWS = 68, CW = 8, CH = 16, SX = 2, SY = 3, NX = COLS * SX, NY = ROWS * SY;
  var RAD = Math.PI / 180;
  // 由 glyph_table.py 量出：每個字在 2×3 六塊裡的墨量（0 到 99，最濃的一塊是 99）。順序：左上、右上、左中、右中、左下、右下。
  var GLYPHS = {"`":[16,11,0,0,0,0],".":[0,0,1,1,19,19],"-":[0,0,26,26,0,0],"'":[16,15,11,10,0,0],",":[0,0,0,0,46,14],":":[0,0,18,18,18,18],"_":[0,0,0,0,38,37],";":[0,0,18,18,44,15],"\"":[31,31,21,21,0,0],"~":[0,0,53,51,0,0],"!":[17,17,26,26,13,13],"^":[23,23,36,36,0,0],"<":[0,3,65,55,0,16],">":[3,0,56,65,16,0],"=":[0,0,67,69,3,3],"+":[1,1,67,64,6,6],"*":[4,4,70,70,8,8],"r":[0,0,81,58,29,0],"|":[26,24,38,34,26,23],"?":[32,34,30,52,22,5],"\\":[51,0,38,37,0,51],"/":[0,51,37,39,51,0],"L":[31,0,72,0,40,38],"v":[0,0,71,70,24,24],"l":[52,8,54,18,13,44],")":[38,20,0,72,38,20],"(":[19,39,72,1,19,39],"T":[47,47,34,38,14,15],"c":[0,0,79,48,36,37],"x":[0,0,68,69,32,32],"Y":[32,32,58,55,15,14],"z":[0,0,61,65,46,35],"i":[10,18,48,47,38,47],"t":[22,5,83,46,16,37],"u":[0,0,71,71,36,35],"7":[51,51,20,65,26,5],"f":[16,42,78,51,22,7],"J":[14,45,11,73,42,32],"y":[0,0,73,72,43,29],"s":[0,0,70,75,36,40],"]":[29,46,5,67,29,45],"[":[45,31,65,7,44,30],"n":[0,0,84,81,29,29],"1":[35,25,20,59,35,47],"4":[5,30,89,65,5,31],"}":[57,7,53,46,56,7],"{":[8,56,49,51,8,55],"I":[38,40,34,38,37,38],"j":[0,28,31,76,36,55],"e":[0,0,88,70,35,33],"o":[0,0,79,78,36,36],"F":[46,39,86,35,29,0],"C":[38,40,72,15,35,37],"a":[0,0,70,89,40,39],"Z":[36,45,44,36,46,35],"V":[32,31,71,68,23,23],"w":[0,0,92,91,34,34],"3":[35,44,28,72,38,35],"h":[31,0,86,81,29,29],"9":[40,40,60,85,18,13],"6":[15,20,85,62,36,37],"2":[40,38,33,61,47,37],"k":[31,0,87,76,29,33],"X":[34,33,65,66,31,32],"P":[47,41,88,60,29,0],"m":[0,0,98,96,36,36],"#":[23,23,91,93,20,20],"A":[25,26,81,81,29,29],"5":[45,32,57,65,37,36],"d":[0,30,82,83,39,40],"E":[45,36,86,29,43,35],"S":[40,41,58,61,38,37],"p":[0,0,85,81,73,38],"q":[0,0,80,86,38,74],"b":[32,0,87,81,41,39],"%":[47,23,71,73,22,46],"U":[32,32,72,72,35,37],"K":[31,34,89,74,29,32],"G":[38,40,74,66,35,37],"&":[35,32,88,54,41,42],"O":[38,39,72,72,35,37],"H":[31,31,88,88,29,29],"g":[0,0,81,86,53,80],"D":[47,38,72,73,45,35],"8":[40,41,78,79,37,38],"0":[40,40,80,80,36,36],"R":[47,39,88,82,29,31],"M":[42,42,91,92,26,27],"N":[45,28,90,96,26,41],"Q":[40,39,72,72,36,70],"B":[48,39,87,80,44,37],"$":[51,49,73,72,49,45],"W":[41,42,99,98,35,35],"@":[37,41,86,92,62,46]};

  /* ---------- 挑字 ---------- */
  /* 每種材質有自己的一組字（字階），照量到的墨量由淡到濃；amp 是兩階之間過渡的寬度（1＝完全用機率撒點，桌面的灰塵感；小＝一帶一帶的）。 */
  var MATS = {
    ground: [" .:-", 1.0],                         // 桌面：稀疏的點
    metal:  [" .-:=+*#%@", 0.9],                     // 機身的金屬：橫向的筆畫
    glass:  [" .:;+*", 0.35],                      // 螢幕：點狀的光
    key:    [" .:=#%@", 0.2],                      // 鍵帽
    part:   [" .:-=+*#%@", 0.3],                   // 內部零件
    pouch:  [" .-~=#%", 0.3],                      // 電芯的鋁箔袋
    fin:    [" .:!|#@", 0.2],                      // 散熱片：直的筆畫
    blade:  [" .:-=+*#%@", 0.3]                    // 風扇葉片
  };
  var MATN = ["ground", "metal", "glass", "key", "part", "pouch", "fin", "blade"], MI = {}, MR = [];
  var SHAPED = [0, 0, 0, 0, 0, 0, 0, 0];           // 哪些材質的紋理也看形狀挑字（鍵帽、葉片）；其他材質只有輪廓看形狀
  var EDGE = " .:'\"^-_=+*|/\\#%@";              // 輪廓用：看形狀挑。只留十七個筆畫單純的符號（不放英文字母、括號），輪廓才會是重複而有規律的字
  var Q = 6, CACHE = new Int16Array(Q * Q * Q * Q * Q * Q), NORM = [0, 0, 0, 0, 0, 0];
  var EV = [], EC = [], k0, k1, INKTOP = 0;
  function ink(ch) { var s = 0; if (ch !== " ") for (var q = 0; q < 6; q++) s += GLYPHS[ch][q]; return s; }
  (function () {
    for (k0 = 0; k0 < CACHE.length; k0++) CACHE[k0] = -1;
    for (var ch in GLYPHS) { for (k1 = 0; k1 < 6; k1++) if (GLYPHS[ch][k1] > NORM[k1]) NORM[k1] = GLYPHS[ch][k1]; }
    INKTOP = ink("@");
    NORM[0] = NORM[1] = Math.max(NORM[0], NORM[1]); NORM[2] = NORM[3] = Math.max(NORM[2], NORM[3]); NORM[4] = NORM[5] = Math.max(NORM[4], NORM[5]);
    for (k0 = 0; k0 < EDGE.length; k0++) {
      var g = EDGE[k0] === " " ? [0, 0, 0, 0, 0, 0] : GLYPHS[EDGE[k0]], v = [];
      for (k1 = 0; k1 < 6; k1++) v.push(Math.min(1, g[k1] / (NORM[k1] * 0.86)));
      EV.push(v); EC.push(EDGE[k0]);
    }
    for (k0 = 0; k0 < MATN.length; k0++) {
      var m = MATS[MATN[k0]], fi = [];
      for (k1 = 0; k1 < m[0].length; k1++) fi.push(ink(m[0][k1]) / INKTOP);
      MI[MATN[k0]] = k0; MR.push({ ch: m[0], fi: fi, amp: m[1] });
    }
  })();
  function hash(a, b) { var h = Math.imul(a + 7919, 0x27d4eb2d) ^ Math.imul(b + 104729, 0x165667b1); h = Math.imul(h ^ (h >>> 15), 0x85ebca6b); h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
  function pickFlat(v, m, c, r) {
    var R = MR[m], FI = R.fi, top = FI[FI.length - 1], t = v > top ? top : v, k = 0;
    while (k < FI.length - 2 && FI[k + 1] <= t) k++;
    var f = (t - FI[k]) / (FI[k + 1] - FI[k]);
    return R.ch[f > 0.5 + (hash(c, r) - 0.5) * R.amp ? k + 1 : k];
  }
  var QV = [0, 0, 0, 0, 0, 0];
  function pickEdge(v) {
    var idx = 0, i, j, q;
    for (i = 0; i < 6; i++) { q = Math.round(v[i] * (Q - 1)); q = q < 0 ? 0 : q > Q - 1 ? Q - 1 : q; QV[i] = q / (Q - 1); idx = idx * Q + q; }
    if (CACHE[idx] < 0) {
      var best = 1e9, bi = 0, d, e;
      for (j = 0; j < EV.length; j++) { d = 0; for (i = 0; i < 6; i++) { e = QV[i] - EV[j][i]; d += e * e; } if (d < best) { best = d; bi = j; } }
      CACHE[idx] = bi;
    }
    return EC[CACHE[idx]];
  }

  /* ---------- 模型：全部是方塊；螢幕是繞著轉軸往後仰的方塊（rot）。part 是零件名，ch 是它屬於哪一項改動，shell 是外殼。 ---------- */
  var LID = 12 * RAD, LC = Math.cos(LID), LS = Math.sin(LID);
  function scene(st) {
    var S = [], E = st.open || 0, yk = 1 + 1.5 * E;
    function box(part, x0, x1, y0, y1, z0, z1, o) { var b = { part: part, x0: x0, x1: x1, y0: y0, y1: y1, z0: z0, z1: z1 }; if (o) for (var q in o) b[q] = o[q]; S.push(b); return b; }
    function in_(part, x0, x1, h0, h1, z0, z1, o) { return box(part, x0, x1, 3 + h0 * yk, 3 + h1 * yk, z0, z1, o); }
    // 機身下半：底板與四面牆
    box("tray", -150, 150, 0, 3, -100, 100, { tex: "floor", mat: 1 });
    box("tray", -150, -146, 3, 15, -100, 100, { tex: "wall", mat: 1 }); box("tray", 146, 150, 3, 15, -100, 100, { tex: "wall", mat: 1 });
    box("tray", -146, 146, 3, 15, -100, -96, { tex: "wall", mat: 1 }); box("tray", -146, 146, 3, 15, 96, 100, { tex: "wall", mat: 1 });
    // 電池：四顆電芯（沿用）；後面多出來的 20 mm 是這一代加的
    for (var i = 0; i < 4; i++) in_("cell", -138 + i * 70, -138 + i * 70 + 66, 0, 9, -94, -8, { tex: "cell", mat: 5 });
    in_("batt", -138, 138, 0, 9, -4, 16, { tex: "cell", mat: 5, ch: "batt" });
    // 左風扇（沿用）、主機板（縮小）、右風扇（這一代加的）
    in_("fan1", -138, -66, 0, 8, 20, 92, { tex: "fan", mat: 4, dir: 1, cx: -102, cz: 56 });
    in_("board", -62, 52, 0, 2.5, 20, 92, { tex: "pcb", mat: 4, ch: "board" });
    in_("plate", -22, 14, 2.5, 8, 40, 76, { tex: "plate", mat: 6, ch: "board" });
    in_("chipA", -55, -37, 2.5, 6, 26, 70, { tex: "chip", mat: 4, ch: "board" });
    in_("chipB", 26, 46, 2.5, 5.5, 24, 42, { tex: "chip", mat: 4, ch: "board" });
    in_("chipC", 24, 48, 2.5, 5.5, 66, 88, { tex: "chip", mat: 4, ch: "board" });
    in_("pipe1", -66, -22, 8, 10.5, 54, 62, { tex: "pipe", mat: 5 });
    in_("pipe2", 14, 66, 8, 10.5, 54, 62, { tex: "pipe", mat: 5, ch: "fan" });
    in_("fan2", 66, 138, 0, 8, 20, 92, { tex: "fan", mat: 4, dir: -1, cx: 102, cz: 56, ch: "fan" });
    // 外殼：鍵盤面與螢幕。掀開時是一格一格散掉（見 render）
    if (E < 1) {
      box("deck", -150, 150, 15, 18, -100, 100, { shell: 1, tex: "keys", mat: 1 });
      box("lid", -150, 150, 0, 196, -2.5, 2.5, { shell: 1, tex: "screen", mat: 1, rot: 1, py: 18, pz: 98, c: LC, s: LS });
    }
    return S;
  }
  var GHOST = [-67, 143, -12, 96.5];           // 上一代主機板的範圍（x0、x1、z0、z1）：實際是 200 × 96 mm（192 cm²），往外推一點當框，才不會跟零件擠在同一格

  function hitBox(b, ox, oy, oz, dx, dy, dz, out) {
    var t0 = -1e9, t1 = 1e9, n = 0, s = 0, a, c, t;
    if (Math.abs(dx) < 1e-9) { if (ox < b.x0 || ox > b.x1) return false; } else { a = (b.x0 - ox) / dx; c = (b.x1 - ox) / dx; if (a > c) { t = a; a = c; c = t; } if (a > t0) { t0 = a; n = 0; s = dx > 0 ? -1 : 1; } if (c < t1) t1 = c; }
    if (Math.abs(dy) < 1e-9) { if (oy < b.y0 || oy > b.y1) return false; } else { a = (b.y0 - oy) / dy; c = (b.y1 - oy) / dy; if (a > c) { t = a; a = c; c = t; } if (a > t0) { t0 = a; n = 1; s = dy > 0 ? -1 : 1; } if (c < t1) t1 = c; }
    if (Math.abs(dz) < 1e-9) { if (oz < b.z0 || oz > b.z1) return false; } else { a = (b.z0 - oz) / dz; c = (b.z1 - oz) / dz; if (a > c) { t = a; a = c; c = t; } if (a > t0) { t0 = a; n = 2; s = dz > 0 ? -1 : 1; } if (c < t1) t1 = c; }
    if (t0 > t1 || t1 < 0 || t0 < 1e-4) return false;
    out.t = t0; out.nx = n === 0 ? s : 0; out.ny = n === 1 ? s : 0; out.nz = n === 2 ? s : 0;
    return true;
  }
  function hit(p, ox, oy, oz, dx, dy, dz, out) {
    if (!p.rot) return hitBox(p, ox, oy, oz, dx, dy, dz, out);
    var y = oy - p.py, z = oz - p.pz;
    if (!hitBox(p, ox, y * p.c + z * p.s, -y * p.s + z * p.c, dx, dy * p.c + dz * p.s, -dy * p.s + dz * p.c, out)) return false;
    y = out.ny; z = out.nz; out.ny = y * p.c - z * p.s; out.nz = y * p.s + z * p.c;
    return true;
  }
  /* 把零件照某個方向投到一張粗格子上，光線只需要試落在同一格裡的零件。鏡頭一張、光源一張。 */
  function accel(S, ax, ay, az, bx, by, bz, T, cam) {
    var n = S.length, ext = [], g0 = 1e9, g1 = -1e9, h0 = 1e9, h1 = -1e9, i, k;
    for (i = 0; i < n; i++) {
      var p = S[i], a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9;
      for (k = 0; k < 8; k++) {
        var x = k & 1 ? p.x1 : p.x0, y = k & 2 ? p.y1 : p.y0, z = k & 4 ? p.z1 : p.z0, w;
        if (p.rot) { w = p.py + y * p.c - z * p.s; z = p.pz + y * p.s + z * p.c; y = w; }
        var a = x * ax + y * ay + z * az, b = x * bx + y * by + z * bz;
        if (cam) { w = cam.D / ((x - cam.ex) * cam.fx + (y - cam.ey) * cam.fy + (z - cam.ez) * cam.fz); a = (a - cam.ea) * w; b = (b - cam.eb) * w; }
        if (a < a0) a0 = a; if (a > a1) a1 = a; if (b < b0) b0 = b; if (b > b1) b1 = b;
      }
      ext.push([a0, a1, b0, b1]);
      if (a0 < g0) g0 = a0; if (a1 > g1) g1 = a1; if (b0 < h0) h0 = b0; if (b1 > h1) h1 = b1;
    }
    var nx = Math.floor((g1 - g0) / T) + 1, ny = Math.floor((h1 - h0) / T) + 1, L = new Array(nx * ny);
    for (i = 0; i < n; i++) {
      var e = ext[i], i0 = Math.floor((e[0] - g0) / T), i1 = Math.floor((e[1] - g0) / T), j0 = Math.floor((e[2] - h0) / T), j1 = Math.floor((e[3] - h0) / T);
      for (var j = j0; j <= j1; j++) for (k = i0; k <= i1; k++) { var q = j * nx + k; if (!L[q]) L[q] = []; L[q].push(S[i]); }
    }
    return { x0: g0, y0: h0, T: T, nx: nx, ny: ny, L: L };
  }
  function look(A, a, b) { var i = Math.floor((a - A.x0) / A.T), j = Math.floor((b - A.y0) / A.T); return i < 0 || j < 0 || i >= A.nx || j >= A.ny ? null : A.L[j * A.nx + i] || null; }

  function sstep(a, b, x) { x = (x - a) / (b - a); x = x < 0 ? 0 : x > 1 ? 1 : x; return x * x * (3 - 2 * x); }
  /* 一段 [c−f/2, c+f/2] 有多少落在 [a, b] 裡（紋理比取樣點細的時候用，免得閃） */
  function cover(c, f, a, b) { var lo = Math.max(a, c - f / 2), hi = Math.min(b, c + f / 2); return hi <= lo ? 0 : (hi - lo) / f; }
  var KOFF = [0, 11, 5.5, 0], KP = 22.3, KG = 2.1, KR = 22, KGZ = 3.2;
  function keys(x, z, fx, fz) {                    // 鍵盤井裡的鍵帽：回傳 0（井底）到 1（鍵帽）。四排、每排十二顆（比真的少，字元畫才分得出一顆一顆）
    var row = Math.floor((z - 4) / KR); if (row < 0) row = 0; if (row > 3) row = 3;
    var kz = z - 4 - row * KR, cz = cover(kz, fz, KGZ, KR - KGZ), cx;
    if (row === 0 && x > -67 && x < 45) cx = cover(x, fx, -66.9 + KG, 44.6 - KG);
    else { var kx = (x + 133.8 + KOFF[row]) % KP; cx = cover(kx, fx, KG, KP - KG); }
    return cx * cz;
  }

  function render(st) {
    var S = scene(st), E = st.open || 0, yk = 1 + 1.5 * E, a = (st.yaw || 0) * RAD, pt = (st.pitch || 0) * RAD, s = st.scale || 2.4;
    var ca = Math.cos(a), sa = Math.sin(a), cp = Math.cos(pt), sp = Math.sin(pt);
    var Rx = ca, Rz = -sa, Fx = cp * sa, Fy = -sp, Fz = cp * ca, Ux = sp * sa, Uy = cp, Uz = sp * ca;
    var L0 = -0.48 + (st.lx || 0), L1 = 0.72, L2 = -0.5 + (st.lz || 0), ll = Math.sqrt(L0 * L0 + L1 * L1 + L2 * L2); L0 /= ll; L1 /= ll; L2 /= ll;
    var lh = Math.sqrt(L0 * L0 + L2 * L2) || 1, Ax = L2 / lh, Az = -L0 / lh, Bx = L1 * Az, By = L2 * Ax - L0 * Az, Bz = -L1 * Ax;
    var lit = st.lit || {}, fade = st.fade == null ? 1e9 : st.fade;
    /* 透視：鏡頭在離目標點 D mm 的地方；scale 是「目標點那麼遠的地方，一欄代表幾 mm」。近的大、遠的小，鍵盤面在前面所以大，螢幕在後面所以小。 */
    var D = st.dist || 560, TY = 40, ex = -Fx * D, ey = TY - Fy * D, ez = -Fz * D;
    var CAM = { D: D, ex: ex, ey: ey, ez: ez, fx: Fx, fy: Fy, fz: Fz, ea: ex * Rx + ez * Rz, eb: ex * Ux + ey * Uy + ez * Uz };
    var CA = accel(S, Rx, 0, Rz, Ux, Uy, Uz, 14, CAM), LA = accel(S, Ax, 0, Az, Bx, By, Bz, 14);
    var FX0 = s / SX, FZ0 = 2 * s / SY / Math.max(0.25, Uz), fx = FX0, fz = FZ0;   // 一個取樣點在桌面上大約多寬、多深（mm），越遠越大
    var n = NX * NY, lum = new Float32Array(n), dep = new Float32Array(n), cls = new Uint8Array(n), mat = new Uint8Array(n), id = new Int16Array(n);
    var H = { t: 0, nx: 0, ny: 0, nz: 0 };

    function shadow(x, y, z, nx, ny, nz) {         // 回傳被擋住的程度（0 到 1）；外殼散掉的時候它的影子也跟著淡
      var ox = x + nx * 0.5 + L0 * 0.5, oy = y + ny * 0.5 + L1 * 0.5, oz = z + nz * 0.5 + L2 * 0.5;
      var list = look(LA, ox * Ax + oz * Az, ox * Bx + oy * By + oz * Bz), blk = 0;
      if (!list) return 0;
      for (var i = 0; i < list.length; i++) if (hit(list[i], ox, oy, oz, L0, L1, L2, H)) { if (!list[i].shell) return 1; blk = 1 - E; }
      return blk;
    }
    function isCh(p) { return p.ch && lit[p.ch]; }
    var MAT = 1, GL = 0;
    /* 這一點的鍵盤面底下，有沒有改過（而且已經講到）的零件 */
    function under(x, z) {
      var best = null;
      for (var q = 0; q < S.length; q++) { var b = S[q]; if (b.ch && lit[b.ch] && x >= b.x0 && x <= b.x1 && z >= b.z0 && z <= b.z1 && (!best || b.y1 > best.y1)) best = b; }
      return best;
    }
    /* 鍵盤面上透出冰藍的亮度：鍵帽照樣一顆一顆，底下的零件越亮它越亮 */
    function xtint(p, hx, hz, px, pz) {
      var v = xlum(p, px, pz), ok;
      MAT = p.mat;
      if (hz > 2 && hz < 94 && Math.abs(hx) < 136) { ok = (hz < 4 || hz > 92 || Math.abs(hx) > 133.8) ? 0 : keys(hx, hz, fx, fz); MAT = 3; return 0.05 + 0.2 * v + ok * (0.3 + 0.62 * v); }
      return 0.34 + 0.66 * v;
    }
    /* 從鍵盤面透出來的時候，零件只留大塊的明暗（細的紋理在這個大小只會變成雜點） */
    function xlum(p, x, z) {
      var u, w, r;
      switch (p.tex) {
        case "fan": u = x - p.cx; w = z - p.cz; r = Math.sqrt(u * u + w * w);     // 葉片轉的時候，上面的鍵跟著一明一暗
          return r > 30 ? 0.92 : r < 9 ? 1 : 0.15 + 0.75 * sstep(0.35, 0.75, 0.5 + 0.5 * Math.sin(Math.atan2(w, u) * 7 + p.dir * (st.t || 0) * 5 + r * 0.11 * p.dir));
        case "pcb": return 0.38;
        case "plate": return 1;
        case "chip": return 0.86;
        case "pipe": return 1;
        default: return 0.9;
      }
    }
    /* 表面的花紋：回傳這一點有多亮（還沒乘上受光）。 */
    function tex(p, x, y, z, nx, ny, nz) {
      var u, w, r, e, v;
      MAT = p.mat;
      switch (p.tex) {
        case "keys":
          if (ny < 0.5) return 0.62;
          if (z > 2 && z < 94 && Math.abs(x) < 136) { MAT = 3; v = (z < 4 || z > 92 || Math.abs(x) > 133.8) ? 0 : keys(x, z, fx, fz); return 0.03 + v * 0.5; }
          if (z > -90 && z < -20 && Math.abs(x) < 54) { e = Math.min(54 - Math.abs(x), Math.min(z + 90, -20 - z)); return e < 4.2 ? 0.06 : 0.44; }   // 觸控板：一圈細邊、裡面略暗
          return 0.62;
        case "screen":
          v = (y - p.py) * p.c + (z - p.pz) * p.s;                                   // 沿著螢幕往上的距離
          if (-ny * p.s + nz * p.c > -0.5) return 0.72;                               // 背面與側邊
          if (v > 190.5) return -0.85; if (Math.abs(x) > 143.5) return -0.6; if (v < 3) return -0.3;   // 外框的金屬邊：上緣最亮
          MAT = 2; GL = 1;
          if (Math.abs(x) > 140 || v > 187 || v < 11) return -0.02;                   // 黑邊
          e = (v - 96) * 0.82 + x * 0.55;                                              // 一道斜的反光，兩邊柔柔地淡掉
          return -(0.03 + 0.26 * Math.exp(-(e - 44) * (e - 44) / 1300) + 0.1 * Math.exp(-(e + 40) * (e + 40) / 240));   // 負值＝不吃主光
        case "wall": return 0.62;
        case "floor":
          if (ny < 0.5) return 0.78;
          return 0.06;
        case "cell":
          if (ny < 0.5) return 0.55;
          e = Math.min(Math.min(x - p.x0, p.x1 - x), Math.min(z - p.z0, p.z1 - z));
          return 0.36 + 0.42 * sstep(0, 9, e);
        case "fan":
          if (ny < 0.5) return 0.62;
          u = x - p.cx; w = z - p.cz; r = Math.sqrt(u * u + w * w);
          if (r > 31) return Math.abs(Math.abs(u) - 31.5) < 2.6 && Math.abs(Math.abs(w) - 31.5) < 2.6 ? 0.15 : 0.74;
          if (r > 27.5) return 0.12 + 0.75 * Math.max(0, -(u * L0 + w * L2) / (r * lh));  // 開口的內壁：背光那一側亮
          MAT = 7;
          if (r < 7) return 0.82; if (r < 9.5) return 0.1;
          return 0.05 + 0.95 * sstep(0.35, 0.75, 0.5 + 0.5 * Math.sin(Math.atan2(w, u) * 7 + p.dir * (st.t || 0) * 5 + r * 0.11 * p.dir));
        case "pcb":
          if (ny < 0.5) return 0.5;
          u = Math.floor((x + 200) / 7); w = Math.floor((z + 200) / 7); r = hash(u, w);
          e = Math.abs((x + 200) % 7 - 3.5) < 1.6 && Math.abs((z + 200) % 7 - 3.5) < 1.6;
          return r < 0.2 && e ? 0.62 : 0.2 + 0.07 * ((u + w) & 1);
        case "plate": return ny < 0.5 ? 0.7 : 0.55 + 0.45 * (Math.floor((x + 200) / 4.5) & 1);
        case "chip":
          if (ny < 0.5) return 0.45;
          e = Math.min(Math.min(x - p.x0, p.x1 - x), Math.min(z - p.z0, p.z1 - z));
          return e < 1.8 ? 0.3 : 0.84;
        case "pipe": if (ny < 0.5) return 0.5; e = (z - (p.z0 + p.z1) / 2) / 4; return 1.1 - 0.55 * e * e;
        default: return 1;
      }
    }
    /* 受光：環境光＋主光（一圈光，離圈心越遠越暗）＋螢幕落在鍵盤面上的光。 */
    function shade(p, x, y, z, nx, ny, nz) {
      var k = tex(p, x, y, z, nx, ny, nz);
      if (k < 0) return -k;
      var d = nx * L0 + ny * L1 + nz * L2; if (d < 0) d = 0;
      if (d > 0) d *= 1 - 0.78 * shadow(x, y, z, nx, ny, nz);
      var pool = 0.3 + 0.8 * Math.exp(-((x + 24) * (x + 24) + (z + 44) * (z + 44)) / 38000);
      var v = k * (0.1 + 1.15 * d * pool);
      if (p.part === "deck" && ny > 0.5) v *= 0.55 + 0.45 * sstep(98, 70, z);   // 轉軸附近暗一點：螢幕擋住了一部分的光
      return v;
    }

    var res_o, res_t, res_g, res_gt, pn0, pn1, pn2, gn0, gn1, gn2, sr, sc, i, j, list, p, g, ok, v;
    for (sr = 0; sr < NY; sr++) {
      var cr = (sr / SY) | 0, sy = -((sr + 0.5) / SY - 0.5 - st.oy) * 2 * s;
      for (sc = 0; sc < NX; sc++) {
        i = sr * NX + sc;
        var cc = sc >> 1, sx = ((sc + 0.5) / SX - 0.5 - st.ox) * s;
        var ox = ex, oy = ey, oz = ez, dx = Fx * D + Rx * sx + Ux * sy, dy = Fy * D + Uy * sy, dz = Fz * D + Rz * sx + Uz * sy, dl = Math.sqrt(dx * dx + dy * dy + dz * dz);
        dx /= dl; dy /= dl; dz /= dl;
        res_o = null; res_g = null; res_t = dy < -1e-6 ? -oy / dy : 1e9; res_gt = 1e9; pn0 = 0; pn1 = 1; pn2 = 0;
        list = look(CA, sx, sy);
        if (list) for (j = 0; j < list.length; j++) {
          p = list[j];
          if (!hit(p, ox, oy, oz, dx, dy, dz, H)) continue;
          if (p.shell) { if (H.t < res_gt) { res_gt = H.t; res_g = p; gn0 = H.nx; gn1 = H.ny; gn2 = H.nz; } }
          else if (H.t < res_t) { res_t = H.t; res_o = p; pn0 = H.nx; pn1 = H.ny; pn2 = H.nz; }
        }
        p = res_o; g = res_g && res_gt < res_t && hash(cc * 7 + 3, cr * 13 + 5) >= E * 1.1 ? res_g : null;
        var hx, hy, hz;
        if (g) {
          fx = FX0 * res_gt / D; fz = FZ0 * res_gt / D;
          hx = ox + dx * res_gt; hy = oy + dy * res_gt; hz = oz + dz * res_gt;
          if (p && isCh(p) && g.part === "deck" && gn1 > 0.5) {            // 鍵盤面底下是改過的零件：透出來
            var px = ox + dx * res_t, py = oy + dy * res_t, pz = oz + dz * res_t;
            lum[i] = xtint(p, hx, hz, px, pz); mat[i] = MAT; cls[i] = 2; dep[i] = res_gt; id[i] = -(S.indexOf(g) + 1);
          } else {
            GL = 0; v = shade(g, hx, hy, hz, gn0, gn1, gn2); cls[i] = 1; mat[i] = MAT; dep[i] = res_gt; id[i] = -(S.indexOf(g) + 1);
            if (GL) {                                // 螢幕是黑玻璃：照出鍵盤（冰藍的鍵也照得到）
              var dn = dx * gn0 + dy * gn1 + dz * gn2, rx = dx - 2 * dn * gn0, ry = dy - 2 * dn * gn1, rz = dz - 2 * dn * gn2, bt = 1e9, bp = null, b0 = 0, b1 = 0, b2 = 0, qx, qz, v2 = 0, cy = 0, up;
              for (j = S.length - 2; j < S.length - 1; j++) { if (hit(S[j], hx, hy, hz, rx, ry, rz, H) && H.t < bt) { bt = H.t; bp = S[j]; b0 = H.nx; b1 = H.ny; b2 = H.nz; } }   // 只照得到鍵盤面（倒數第二個方塊）
              if (bp) {
                qx = hx + rx * bt; qz = hz + rz * bt; fx = FX0 * (res_gt + bt) / D; fz = FZ0 * (res_gt + bt) / D * 1.6;
                up = bp.part === "deck" && b1 > 0.5 ? under(qx, qz) : null;
                if (up) { v2 = xtint(up, qx, qz, qx, qz); cy = 1; } else v2 = shade(bp, qx, hy + ry * bt, qz, b0, b1, b2);
                MAT = 2;
                v2 *= 0.5 * (1 - E);
                if (cy && v2 > v) cls[i] = 2;
                v += v2;
              }
            }
            lum[i] = v;
          }
        } else if (p) {
          fx = FX0 * res_t / D; fz = FZ0 * res_t / D;
          hx = ox + dx * res_t; hy = oy + dy * res_t; hz = oz + dz * res_t;
          lum[i] = shade(p, hx, hy, hz, pn0, pn1, pn2); cls[i] = isCh(p) ? 2 : 1; mat[i] = MAT; dep[i] = res_t; id[i] = S.indexOf(p) + 1;
        } else if (res_t > 1e8) { lum[i] = 0; cls[i] = 0; mat[i] = 0; dep[i] = 1e9; id[i] = 0; }
        else {                                     // 桌面：只留筆電周圍一圈光，往外很快暗掉
          hx = ox + dx * res_t; hz = oz + dz * res_t;
          var rr = (hx * hx + (hz + 20) * (hz + 20)) / 62500, f = (fade - cc) / 14;
          v = 0.25 * Math.exp(-rr * 1.3) * (f < 0 ? 0 : f > 1 ? 1 : f);
          if (v > 0.015) {
            v *= 1 - 0.8 * shadow(hx, 0, hz, 0, 1, 0);
            var ax0 = Math.max(Math.abs(hx) - 150, 0), az0 = Math.max(Math.abs(hz) - 100, 0);   // 機身貼著桌面的地方更暗
            v *= 0.35 + 0.65 * sstep(0, 26, Math.sqrt(ax0 * ax0 + az0 * az0));
          }
          lum[i] = v; cls[i] = 0; mat[i] = 0; dep[i] = res_t; id[i] = 0;
        }
      }
    }
    // 零件交界：比較遠的那一點壓暗，前後才分得開
    var lum2 = new Float32Array(n);
    for (sr = 0; sr < NY; sr++) for (sc = 0; sc < NX; sc++) {
      i = sr * NX + sc; v = lum[i];
      if (id[i] !== 0) {
        if ((sc > 0 && id[i - 1] !== id[i] && dep[i] > dep[i - 1] + 2.5) || (sc < NX - 1 && id[i + 1] !== id[i] && dep[i] > dep[i + 1] + 2.5) ||
            (sr > 0 && id[i - NX] !== id[i] && dep[i] > dep[i - NX] + 2.5) || (sr < NY - 1 && id[i + NX] !== id[i] && dep[i] > dep[i + NX] + 2.5)) v *= 0.3;
      }
      lum2[i] = v;
    }
    // 上一代主機板的範圍：一圈點線，畫在零件上方（跟引線一樣是標註，一格一個字，隔一格畫一個）
    function proj(x, y, z) { var w = D / ((x - ex) * Fx + (y - ey) * Fy + (z - ez) * Fz); return [(st.ox + ((x - ex) * Rx + (z - ez) * Rz) * w / s + 0.5) * SX, (st.oy - ((x - ex) * Ux + (y - ey) * Uy + (z - ez) * Uz) * w / (2 * s) + 0.5) * SY]; }
    var GH = {};
    if (lit.board) {
      var gy = E < 1 ? Math.max(18.2, 3 + 8 * yk * E + 1) : 3 + 8 * yk + 1, G = GHOST, seg = [[G[0], G[3], G[1], G[3]], [G[1], G[3], G[1], G[2]], [G[1], G[2], G[0], G[2]], [G[0], G[2], G[0], G[3]]];
      for (j = 0; j < 4; j++) {
        var q0 = proj(seg[j][0], gy, seg[j][1]), q1 = proj(seg[j][2], gy, seg[j][3]), horiz = Math.abs(q1[0] - q0[0]) / SX > Math.abs(q1[1] - q0[1]) / SY;
        var steps = Math.ceil(horiz ? Math.abs(q1[0] - q0[0]) / SX : Math.abs(q1[1] - q0[1]) / SY);
        for (var m = 0; m <= steps; m++) {
          var qc = Math.round((q0[0] + (q1[0] - q0[0]) * m / steps) / SX - 0.5), qr = Math.round((q0[1] + (q1[1] - q0[1]) * m / steps) / SY - 0.5);
          if (qc < 0 || qc >= COLS || qr < 0 || qr >= ROWS) continue;
          if (horiz ? (qc & 1) : 0) continue;
          GH[qr * COLS + qc] = horiz ? "-" : ":";
        }
      }
    }
    // 每一格：六個亮度 → 一個字、一個顏色
    var kind = new Uint8Array(COLS * ROWS), chs = new Array(COLS * ROWS), V = [0, 0, 0, 0, 0, 0], r, c;
    for (r = 0; r < ROWS; r++) for (c = 0; c < COLS; c++) {
      var cnt = [0, 0, 0, 0], mc = [0, 0, 0, 0, 0, 0, 0, 0], mx = 0, mn = 9, sum = 0, mm = 0, sil = 0, i0 = r * SY * NX + c * SX;
      for (j = 0; j < 6; j++) { i = (r * SY + (j >> 1)) * NX + c * SX + (j & 1); cnt[cls[i]]++; if (id[i] !== id[i0]) sil = 1; if (++mc[mat[i]] > mc[mm] || (mc[mat[i]] === mc[mm] && mat[i] > mm)) mm = mat[i]; }
      var k = cnt[2] >= 2 ? 2 : cnt[1] >= 2 ? 1 : cnt[0] === 6 ? 0 : cnt[2] ? 2 : cnt[1] ? 1 : 0;
      for (j = 0; j < 6; j++) {
        i = (r * SY + (j >> 1)) * NX + c * SX + (j & 1);
        v = lum2[i];
        v = v <= 0 ? 0 : v >= 1 ? 1 : v;
        V[j] = v; sum += v; if (v > mx) mx = v; if (v < mn) mn = v;
      }
      if (mx - mn < 0.14 || !(sil || SHAPED[mm])) chs[r * COLS + c] = pickFlat(sum / 6, mm, c, r);
      else { for (j = 0; j < 6; j++) V[j] = mx * Math.pow(V[j] / mx, 1.4); chs[r * COLS + c] = pickEdge(V); }
      kind[r * COLS + c] = k;
    }
    var lim = st.rows == null ? ROWS : st.rows, LD = leaders(st, proj, yk);
    var W = [], A = [], Hh = [], D = [], Ll = [];
    for (r = 0; r < ROWS; r++) {
      var lw = "", la = "", lhh = "", ld = "", lq = "";
      for (c = 0; c < COLS; c++) {
        i = r * COLS + c; var kk = kind[i], chh = r < lim ? chs[i] : " ";
        if (kk === 0) {                            // 附近有強調色：桌面染一點
          var near = 0;
          for (var dr = -2; dr <= 2 && !near; dr++) for (var dc = -4; dc <= 4; dc++) { var r2 = r + dr, c2 = c + dc; if (r2 >= 0 && r2 < ROWS && c2 >= 0 && c2 < COLS && kind[r2 * COLS + c2] === 2) { near = 1; break; } }
          if (near) { kk = 3; if (chh === " " && r < lim) chh = "."; }
        }
        if (GH[i] && r < lim && kk !== 2) { kk = 3; chh = GH[i]; }
        if (LD[i]) { kk = 5; chh = LD[i]; }
        lw += kk === 1 ? chh : " "; la += kk === 2 ? chh : " "; lhh += kk === 3 ? chh : " "; ld += kk === 0 ? chh : " "; lq += kk === 5 ? chh : " ";
      }
      W.push(lw); A.push(la); Hh.push(lhh); D.push(ld); Ll.push(lq);
    }
    return { w: W.join("\n"), a: A.join("\n"), h: Hh.join("\n"), d: D.join("\n"), l: Ll.join("\n") };
  }

  /* 引線：從零件上的一點拉到說明那一列。零件會動，所以每一格重算。
   * 主機板在中間，引線先往上走到說明那一列再往右（不穿過右邊的風扇）；風扇與電池在右緣，先往右出去再轉直。 */
  var ANCHOR = { board: [-4, 8, 84, "v"], fan: [134, 8, 56, "h", 150], batt: [134, 9, 6, "h", 147] };
  function leaders(st, proj, yk) {
    var out = {}, L = st.leads || [], E = st.open || 0;
    for (var q = 0; q < L.length; q++) {
      var a = ANCHOR[L[q].part], y = Math.max(18, 3 + a[1] * yk * E), pp = proj(a[0], y, a[2]), cells = [];
      var c0 = Math.round(pp[0] / SX - 0.5), r0 = Math.round(pp[1] / SY - 0.5), r1 = L[q].row, c1 = L[q].col, c, r, step;
      cells.push([c0, r0, "o"]);
      if (a[3] === "v") {
        step = r1 > r0 ? 1 : -1;
        if (r1 !== r0) { for (r = r0 + step; r !== r1 && Math.abs(r - r0) < ROWS; r += step) cells.push([c0, r, "|"]); cells.push([c0, r1, "+"]); }
        for (c = c0 + 1; c <= c1; c++) cells.push([c, r1, "-"]);
      } else {
        var ct = Math.max(a[4], c0 + 2);
        for (c = c0 + 1; c < ct; c++) cells.push([c, r0, "-"]);
        if (r1 === r0) cells.push([ct, r0, "-"]);
        else {
          step = r1 > r0 ? 1 : -1;
          cells.push([ct, r0, "+"]);
          for (r = r0 + step; r !== r1 && Math.abs(r - r0) < ROWS; r += step) cells.push([ct, r, "|"]);
          cells.push([ct, r1, "+"]);
        }
        for (c = ct + 1; c <= c1; c++) cells.push([c, r1, "-"]);
      }
      for (var i = 0; i < cells.length && i < L[q].n; i++) if (cells[i][0] >= 0 && cells[i][0] < COLS && cells[i][1] >= 0 && cells[i][1] < ROWS) out[cells[i][1] * COLS + cells[i][0]] = cells[i][2];
    }
    return out;
  }

  /* 模型上的一點落在第幾欄、第幾列（給頁面排說明用） */
  function project(st, x, y, z) {
    var a = (st.yaw || 0) * RAD, pt = (st.pitch || 0) * RAD, s = st.scale || 2.4, ca = Math.cos(a), sa = Math.sin(a), cp = Math.cos(pt), sp = Math.sin(pt), D = st.dist || 560;
    var Fx = cp * sa, Fy = -sp, Fz = cp * ca, vx = x + Fx * D, vy = y - 40 + Fy * D, vz = z + Fz * D, w = D / (vx * Fx + vy * Fy + vz * Fz);
    return [st.ox + (vx * ca - vz * sa) * w / s, st.oy - (vx * sp * sa + vy * cp + vz * sp * ca) * w / (2 * s)];
  }
  var api = { render: render, project: project, COLS: COLS, ROWS: ROWS, CW: CW, CH: CH };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.AS3D = api;
})(this);
