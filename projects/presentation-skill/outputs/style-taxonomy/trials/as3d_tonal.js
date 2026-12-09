/* ASCII 字元畫：筆電的濃淡算圖（第四版）。瀏覽器與 Node 共用，頁面由 gen_as.py 產生。內容為虛構。
 * 第三版（格點線圖）使用者不採用，程式留在 git 歷史裡。
 *
 * 標竿是使用者給的參考（見 inputs/style-references/ascii-benchmark-2026-12-09.md）：
 * 深色底、整片鋪滿字、字當墨點做出光影與體積、顏色極少、即時算而且會動。
 * 使用者看過試畫後的要求：看得到整台筆電；強調色用冰藍；主體不能像貼在黑底上，整個畫面要是一體的；背景不能搶。
 *
 * 做法：
 *   每一格取 2×2 四個點，各往立體模型打一條光線（透視投影），四個亮度平均成這一格的亮度，換成一個字與一個深淺。
 *   輪廓不另外描字：一格裡東西佔幾成，字就淡幾成（跟影像的反鋸齒一樣）。
 *   每種材質有自己的一組字（MATS），照字型裡量到的墨量由淡到濃排（墨量由 glyph_table.py 量好，放在下面的 GLYPHS）。
 *   顏色另外分深淺：白三階、冰藍兩階。暗的地方用「暗色的密字」，不是「亮色的疏字」，所以暗部還是一片墨，不是零星的點。
 *   大面積不會整排同一個字，靠的是光與材質，不是亂數：一圈光往外暗、有影子、金屬有髮絲紋、鋁箔袋有皺摺（平滑雜訊 vn）。
 *   螢幕是黑玻璃：有兩道斜的反光，也照得出鍵盤面（多打一條反射的光線）。
 *   模型：螢幕往後仰、黑色鍵盤井與鍵帽、觸控板；內部是電池（四顆電芯＋這一代加深的一條）、兩顆風扇（葉片在轉）、主機板（散熱片、晶片）、導熱管。
 *   改了什麼：外殼在的時候，改過的零件上方的鍵帽整顆染成冰藍（三樣東西之間留一排、一欄不染色的鍵）；
 *   上一代主機板的範圍是一圈「•」點線，經過的格子清空，像在畫面上刻一道細溝。
 * 「一體」靠三件事：桌面也是同一套算圖的一部分（一圈光、筆電的影子落在上面）；每一格都有字；強調色會染到旁邊。
 * 顏色七層：w、m、n 白的亮中暗三階＝筆電　a、h 冰藍的亮暗兩階＝這一代改的零件（h 也用在染到桌面的光）　d 灰＝桌面　l 上一代主機板的點線框。
 *
 * 走過的彎路（接手後三輪獨立審查之間改掉的）：
 *   輪廓曾經照「六塊墨量最像的字」挑（引號、斜線、括號混在一起，像亂碼），也試過只照邊的方向挑 | " _ / \（像另外描了一圈毛邊）；
 *   最後不描輪廓，交給亮度。相鄰兩階之間曾用亂數過渡（掌托上亂撒的 #），改成由光與材質決定。
 *   列高曾是 16px（字高只有 10px，列與列之間一道道黑縫，整張圖像掃描線），改成 13px。
 *   引線曾用字元畫（- | +），會跟點線框混在一起、也會穿過螢幕，改由頁面畫成細直線。
 *
 * 模型的單位是 mm：x 往右、y 往上、z 往後，原點在機身正中央的桌面上。
 *
 * 狀態 st：
 *   yaw、pitch 鏡頭的角度（度）　open 鍵盤面與螢幕散掉的程度（0 整台、1 只剩內部，內部零件同時長高）
 *   t 時間（秒，風扇會轉）　lit 哪些零件已經講到（變藍）　scale 每一欄代表幾 mm　ox、oy 機身中央落在第幾欄、第幾列
 *   lx、lz 光的方向偏移（游標移動時光跟著動）
 *   dist 鏡頭離目標點多遠（mm）　fade 桌面的字到第幾欄淡完（右邊留給說明文字）　rows 只印出前幾列（列印進場用）
 */
(function (root) {
  "use strict";
  var COLS = 240, ROWS = 83, CW = 8, CH = 13, RA = CH / CW, SX = 2, SY = 2, NX = COLS * SX, NY = ROWS * SY;   // 一格 8×13：列距壓到接近字高，列與列之間才不會有一道道黑縫
  var RAD = Math.PI / 180;
  // 由 glyph_table.py 量出：每個字在 2×3 六塊裡的墨量（0 到 99，最濃的一塊是 99）。順序：左上、右上、左中、右中、左下、右下。
  var GLYPHS = {"`":[20,15,0,0,0,0],".":[0,0,0,0,26,26],"'":[24,24,9,9,0,0],",":[0,0,0,0,48,18],"-":[0,0,34,34,0,0],"_":[0,0,0,0,38,36],":":[4,3,19,17,22,20],";":[4,3,19,17,48,18],"~":[0,0,64,64,0,0],"\"":[47,47,19,19,0,0],"!":[26,23,29,25,17,15],"^":[35,35,38,38,0,0],"<":[0,13,77,47,3,32],">":[13,0,50,74,33,3],"+":[5,5,72,72,12,12],"=":[0,0,70,73,21,22],"*":[8,8,69,70,18,18],"r":[7,9,83,66,44,0],"?":[42,48,42,51,28,3],"|":[36,36,37,37,35,35],"/":[1,72,37,39,71,1],"\\":[72,1,39,38,1,71],"L":[48,0,74,0,56,50],"v":[7,7,73,72,36,37],"l":[67,15,51,23,20,57],")":[50,30,5,69,50,30],"(":[30,52,69,5,29,51],"x":[7,7,66,67,48,48],"c":[6,6,81,47,51,52],"T":[64,64,37,37,22,22],"z":[9,9,58,69,63,44],"Y":[49,48,57,56,22,22],"y":[7,7,75,74,48,44],"i":[23,25,48,46,53,61],"t":[38,19,78,50,24,50],"u":[7,7,74,74,50,50],"e":[6,5,89,77,48,37],"f":[25,55,80,61,30,13],"j":[8,43,31,79,31,74],"J":[21,62,6,74,59,46],"7":[70,70,18,67,35,12],"n":[7,7,86,83,44,44],"1":[51,36,23,55,48,61],"s":[8,7,81,74,47,56],"o":[6,5,82,80,51,50],"4":[15,39,85,61,24,52],"}":[75,13,48,59,73,13],"I":[51,55,32,41,49,52],"[":[62,43,64,9,61,41],"]":[42,63,9,65,41,61],"{":[13,76,58,50,12,74],"a":[6,6,72,92,57,55],"C":[55,55,74,4,51,51],"F":[66,52,92,44,45,0],"w":[7,8,91,91,51,51],"Z":[47,64,45,39,62,47],"V":[48,47,71,68,35,35],"3":[42,63,23,76,52,52],"6":[27,27,87,67,51,54],"h":[48,7,86,83,44,44],"9":[56,56,63,88,23,27],"2":[56,54,25,66,65,48],"k":[48,7,90,76,44,50],"m":[10,7,99,93,55,52],"X":[51,50,61,62,47,48],"P":[64,58,90,66,43,0],"q":[8,7,84,86,55,87],"p":[7,8,86,84,87,55],"A":[39,38,79,79,47,47],"%":[65,34,67,67,33,63],"5":[60,44,51,74,50,52],"#":[42,44,86,86,39,37],"S":[56,54,58,63,54,53],"E":[61,47,87,39,57,46],"d":[8,50,84,86,55,57],"b":[50,8,87,84,57,55],"g":[8,8,84,86,64,93],"U":[49,49,74,74,52,50],"&":[48,42,90,54,56,59],"G":[55,55,77,65,51,51],"O":[55,53,74,74,51,50],"K":[48,52,92,74,44,49],"H":[48,48,91,92,44,44],"0":[54,52,82,80,51,49],"8":[56,58,78,80,53,55],"D":[66,55,74,74,62,51],"N":[65,42,90,89,36,61],"M":[61,62,91,91,39,41],"R":[67,57,91,81,43,46],"Q":[57,55,74,74,51,80],"$":[67,62,67,69,66,62],"B":[64,54,89,80,60,52],"W":[58,62,96,93,52,52],"@":[49,53,88,93,81,55]};

  /* ---------- 挑字 ---------- */
  /* 每種材質有自己的一組字（字階），照量到的墨量由淡到濃；amp 是兩階之間過渡的寬度（1＝完全用機率撒點，桌面的灰塵感；小＝一帶一帶的）。 */
  var MATS = {
    ground: [" .:-", 1.0],                         // 桌面：稀疏的點
    metal:  [" .:+*#%@", 0.14],                     // 機身的金屬：橫向的筆畫
    glass:  [" .:;+*", 0.35],                      // 螢幕：點狀的光
    key:    [" .:+*#%@", 0.0],                      // 鍵帽
    part:   [" .:+*#%@", 0.14],                   // 內部零件
    pouch:  [" .:+*#%", 0.14],                      // 電芯的鋁箔袋
    fin:    [" .:!|#@", 0.2],                      // 散熱片：直的筆畫
    blade:  [" .:+*#%@", 0.14]                    // 風扇葉片
  };
  var MATN = ["ground", "metal", "glass", "key", "part", "pouch", "fin", "blade"], MR = [];
  function ink(ch) { var s = 0; if (ch !== " ") for (var q = 0; q < 6; q++) s += GLYPHS[ch][q]; return s; }
  (function () {
    var top = ink("@"), k0, k1;
    for (k0 = 0; k0 < MATN.length; k0++) {
      var m = MATS[MATN[k0]], fi = [];
      for (k1 = 0; k1 < m[0].length; k1++) fi.push(ink(m[0][k1]) / top);
      MR.push({ ch: m[0], fi: fi, amp: m[1] });
    }
  })();
  function hash(a, b) { var h = Math.imul(a + 7919, 0x27d4eb2d) ^ Math.imul(b + 104729, 0x165667b1); h = Math.imul(h ^ (h >>> 15), 0x85ebca6b); h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
  /* 平滑的雜訊（0 到 1）：材質表面緩慢的明暗起伏，讓大面積不會整排同一個字 */
  function vn(x, y) {
    var xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
    var a = hash(xi, yi), b = hash(xi + 1, yi), c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1);
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
  }
  function pickFlat(v, m, c, r) {
    var R = MR[m], FI = R.fi, top = FI[FI.length - 1], t = v > top ? top : v, k = 0;
    while (k < FI.length - 2 && FI[k + 1] <= t) k++;
    var f = (t - FI[k]) / (FI[k + 1] - FI[k]);
    return R.ch[f > 0.5 + (hash(c, r) - 0.5) * R.amp ? k + 1 : k];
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
    for (var i = 0; i < 4; i++) in_("cell", -138 + i * 70, -138 + i * 70 + 66, 0, 9, -94, -14, { tex: "cell", mat: 5 });
    in_("batt", -138, 138, 0, 9, -10, 10, { tex: "cell", mat: 5, ch: "batt" });
    // 左風扇（沿用）、主機板（縮小）、右風扇（這一代加的）
    in_("fan1", -138, -66, 0, 8, 24, 92, { tex: "fan", mat: 4, dir: 1, cx: -102, cz: 58 });
    in_("board", -62, 58.6, 0, 2.5, 24, 92, { tex: "pcb", mat: 4, ch: "board" });
    in_("plate", -20, 18, 2.5, 8, 42, 76, { tex: "plate", mat: 6, ch: "board" });
    in_("chipA", -55, -37, 2.5, 6, 30, 72, { tex: "chip", mat: 4, ch: "board" });
    in_("chipB", 30, 50, 2.5, 5.5, 28, 44, { tex: "chip", mat: 4, ch: "board" });
    in_("chipC", 28, 52, 2.5, 5.5, 68, 88, { tex: "chip", mat: 4, ch: "board" });
    in_("pipe1", -66, -20, 8, 10.5, 55, 63, { tex: "pipe", mat: 5 });
    in_("pipe2", 18, 66, 8, 10.5, 55, 63, { tex: "pipe", mat: 5, ch: "fan" });
    in_("fan2", 66, 138, 0, 8, 24, 92, { tex: "fan", mat: 4, dir: -1, cx: 102, cz: 58, ch: "fan" });
    // 外殼：鍵盤面與螢幕。掀開時是一格一格散掉（見 render）
    if (E < 1) {
      box("deck", -150, 150, 15, 18, -100, 100, { shell: 1, tex: "keys", mat: 1 });
      box("lid", -150, 150, 0, 196, -2.5, 2.5, { shell: 1, tex: "screen", mat: 1, rot: 1, py: 18, pz: 98, c: LC, s: LS });
    }
    for (var q = 0; q < S.length; q++) S[q].ix = q + 1;
    return S;
  }
  var GHOST = [-66, 142, -20, 96.5];           // 上一代主機板的範圍（x0、x1、z0、z1）：實際是 200 × 96 mm（192 cm²），往外推一點當框，才不會跟零件擠在同一格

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
  var KOFF = [0, 11, 5.5, 0], KP = 22.3, KG = 2.1, KR = 22, KGZ = 3.2, KCX = 0, KCZ = 0;   // KCX、KCZ：剛算的那一點屬於哪顆鍵（鍵帽的中心）
  function keys(x, z, fx, fz) {                    // 鍵盤井裡的鍵帽：回傳 0（井底）到 1（鍵帽）。四排、每排十二顆（比真的少，字元畫才分得出一顆一顆）
    var row = Math.floor((z - 4) / KR); if (row < 0) row = 0; if (row > 3) row = 3;
    var kz = z - 4 - row * KR, cz = cover(kz, fz, KGZ, KR - KGZ), cx;
    KCZ = 4 + row * KR + KR / 2;
    if (row === 0 && x > -67 && x < 45) { cx = cover(x, fx, -66.9 + KG, 44.6 - KG); KCX = -11; }
    else { var kx = (x + 133.8 + KOFF[row]) % KP; cx = cover(kx, fx, KG, KP - KG); KCX = x - kx + KP / 2; }
    return cx * cz;
  }

  /* 每一張都重用同一批緩衝區，不重新配置 */
  var B_lum = new Float32Array(NX * NY), B_lum2 = new Float32Array(NX * NY), B_dep = new Float32Array(NX * NY), B_cls = new Uint8Array(NX * NY), B_mat = new Uint8Array(NX * NY), B_id = new Int16Array(NX * NY), B_kcov = new Float32Array(NX * NY);
  var B_kind = new Uint8Array(COLS * ROWS), B_code = new Uint16Array(COLS * ROWS), B_obj = new Uint8Array(COLS * ROWS), B_pre = new Uint8Array(COLS * ROWS);
  /* 算一張，回傳每一格的字碼 c、顏色層 k（0 桌面 d、1 w、2 a、3 h、5 l、6 m、7 n）、是不是筆電的一部分 o。回傳的是共用的緩衝區，下一張會蓋掉。 */
  function cells(st) {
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
    var FX0 = s / SX, FZ0 = RA * s / SY / Math.max(0.25, Uz), fx = FX0, fz = FZ0;   // 一個取樣點在桌面上大約多寬、多深（mm），越遠越大
    var n = NX * NY, lum = B_lum, dep = B_dep, cls = B_cls, mat = B_mat, id = B_id, kcov = B_kcov;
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
    /* 這一點的鍵盤面底下，有沒有改過（而且已經講到）的零件。主機板與右風扇各往內縮一點，中間才空得出一欄不染色的鍵。 */
    function under(x, z) {
      var best = null;
      for (var q = 0; q < S.length; q++) {
        var b = S[q]; if (!b.ch || !lit[b.ch] || b.tex === "pipe") continue;
        if (x >= b.x0 && x <= (b.ch === "board" ? Math.min(b.x1, 47) : b.x1) && x >= (b.ch === "fan" ? 77 : -999) && z >= b.z0 && z <= b.z1 && (!best || b.y1 > best.y1)) best = b;
      }
      return best;
    }
    /* 從鍵盤面透出來的時候，零件只留大塊的明暗（細的紋理在這個大小只會變成雜點） */
    function xlum(p, x, z) {
      var u, w, r;
      switch (p.tex) {
        case "fan": u = x - p.cx; w = z - p.cz; r = Math.sqrt(u * u + w * w);     // 風扇是一個圓；葉片轉的時候，上面的鍵跟著一明一暗
          return r > 31 ? 0.14 : r < 9 ? 1 : 0.3 + 0.7 * sstep(0.3, 0.7, 0.5 + 0.5 * Math.sin(Math.atan2(w, u) * 5 + p.dir * (st.t || 0) * 5 + r * 0.09 * p.dir));
        case "pcb": return 0.2;
        case "plate": return 1;
        case "chip": return 0.86;
        default: return 0.95;
      }
    }
    /* 表面的花紋：回傳這一點有多亮（還沒乘上受光）。 */
    function tex(p, x, y, z, nx, ny, nz) {
      var u, w, r, e, v;
      MAT = p.mat;
      switch (p.tex) {
        case "keys":
          if (ny < 0.5) return 0.98;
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
          return -(0.025 + 0.4 * Math.exp(-(e - 44) * (e - 44) / 1500) + 0.2 * Math.exp(-(e + 44) * (e + 44) / 300));   // 負值＝不吃主光
        case "wall": return 0.98;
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
          if (r > 32.5) return 0.3;                                                   // 外殼暗，圓才跳得出來
          if (r > 27.5) return 0.78 + 0.22 * Math.max(0, -(u * L0 + w * L2) / (r * lh));  // 開口的一圈亮邊
          MAT = 7;
          if (r < 7) return 0.82; if (r < 9.5) return 0.1;
          return 0.04 + 0.9 * sstep(0.3, 0.7, 0.5 + 0.5 * Math.sin(Math.atan2(w, u) * 5 + p.dir * (st.t || 0) * 5 + r * 0.09 * p.dir));
        case "pcb":
          if (ny < 0.5) return 0.5;
          u = Math.floor((x + 200) / 7); w = Math.floor((z + 200) / 7); r = hash(u, w);
          e = Math.abs((x + 200) % 7 - 3.5) < 1.6 && Math.abs((z + 200) % 7 - 3.5) < 1.6;
          return r < 0.2 && e ? 0.74 : 0.5 + 0.05 * ((u + w) & 1);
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
      if (d > 0) d *= 1 - (isCh(p) ? 0.3 : 0.78) * shadow(x, y, z, nx, ny, nz);
      var pool = 0.16 + 1.0 * Math.exp(-((x + 60) * (x + 60) + (z + 70) * (z + 70)) / 24000);
      if (MAT === 1 || MAT === 5) k *= 0.84 + 0.32 * (0.6 * vn(x / 26 + 40, z / 5 + 40) + 0.4 * vn(x / 7 + 90, z / 8 + 90));   // 金屬與鋁箔袋表面緩慢的明暗起伏
      if (isCh(p) && pool < 0.75) pool = 0.75;      // 講到的零件自己帶一點光，不會因為離光圈遠就暗掉
      var v = k * ((isCh(p) ? 0.22 : 0.1) + 1.15 * d * pool);
      if (p.part === "deck" && ny > 0.5) v *= 0.55 + 0.45 * sstep(98, 70, z);   // 轉軸附近暗一點：螢幕擋住了一部分的光
      return v;
    }

    var res_o, res_t, res_g, res_gt, pn0, pn1, pn2, gn0, gn1, gn2, sr, sc, i, j, list, p, g, ok, v, FS = 1;
    /* 打一個取樣點（第 sr 列、第 sc 欄的取樣格）：結果寫進 lum、dep、cls、mat、id、kcov */
    function samp(sr, sc) {
        i = sr * NX + sc;
        var cr = (sr / SY) | 0, sy = -((sr + 0.5) / SY - 0.5 - st.oy) * RA * s, cc = sc >> 1, sx = ((sc + 0.5) / SX - 0.5 - st.ox) * s;
        var ox = ex, oy = ey, oz = ez, dx = Fx * D + Rx * sx + Ux * sy, dy = Fy * D + Uy * sy, dz = Fz * D + Rz * sx + Uz * sy, dl = Math.sqrt(dx * dx + dy * dy + dz * dz);
        dx /= dl; dy /= dl; dz /= dl;
        kcov[i] = -1;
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
          fx = FS * FX0 * res_gt / D; fz = FS * FZ0 * res_gt / D;
          hx = ox + dx * res_gt; hy = oy + dy * res_gt; hz = oz + dz * res_gt;
          var up = null, kc = 0, zone = 0;
          if (g.part === "deck" && gn1 > 0.5 && E < 1) {
            if (hz > 2 && hz < 94 && Math.abs(hx) < 136) {                // 鍵盤井：鍵帽整顆同一個亮度（照鍵帽中心的受光），鍵縫全黑；底下是改過的零件，整顆變冰藍
              zone = 1; kc = (hz < 4 || hz > 92 || Math.abs(hx) > 133.8) ? 0 : keys(hx, hz, fx, fz);
              up = kc > 0 ? under(KCX, KCZ) : null;
            } else up = under(hx, hz);                                    // 鍵盤井以外的金屬面：底下是改過的零件（加深的那條電池）就直接透出冰藍
          }
          if (zone) {
            kcov[i] = kc; mat[i] = 3; dep[i] = res_gt; id[i] = -g.ix;
            if (up) { lum[i] = up.tex === "fan" && xlum(up, hx, hz) < 0.2 ? 0.3 : 0.74; cls[i] = 2; }     // 風扇只亮圓的那一塊，外殼的四個角暗一階
            else { v = 0.16 + Math.exp(-((KCX + 60) * (KCX + 60) + (KCZ + 70) * (KCZ + 70)) / 24000); lum[i] = 0.5 * (0.1 + 1.15 * L1 * v) * (0.55 + 0.45 * sstep(98, 70, KCZ)); cls[i] = 1; }
          } else if (up) {
            lum[i] = 0.74; mat[i] = 3; cls[i] = 2; dep[i] = res_gt; id[i] = -g.ix;
          } else {
            GL = 0; v = shade(g, hx, hy, hz, gn0, gn1, gn2); cls[i] = 1; mat[i] = MAT; dep[i] = res_gt; id[i] = -g.ix;
            if (GL) {                                // 螢幕是黑玻璃：照出鍵盤（冰藍的鍵也照得到）
              var dn = dx * gn0 + dy * gn1 + dz * gn2, rx = dx - 2 * dn * gn0, ry = dy - 2 * dn * gn1, rz = dz - 2 * dn * gn2, bt = 1e9, bp = null, b0 = 0, b1 = 0, b2 = 0, qx, qz, v2 = 0, cy = 0;
              for (j = S.length - 2; j < S.length - 1; j++) { if (hit(S[j], hx, hy, hz, rx, ry, rz, H) && H.t < bt) { bt = H.t; bp = S[j]; b0 = H.nx; b1 = H.ny; b2 = H.nz; } }   // 只照得到鍵盤面（倒數第二個方塊）
              if (bp) {
                qx = hx + rx * bt; qz = hz + rz * bt; fx = FX0 * (res_gt + bt) / D; fz = FZ0 * (res_gt + bt) / D * 1.6;
                v2 = shade(bp, qx, hy + ry * bt, qz, b0, b1, b2);
                MAT = 2;
                v2 *= 0.5 * (1 - E);
                if (cy && v2 > v) cls[i] = 2;
                v += v2;
              }
            }
            lum[i] = v;
          }
        } else if (p) {
          fx = FS * FX0 * res_t / D; fz = FS * FZ0 * res_t / D;
          hx = ox + dx * res_t; hy = oy + dy * res_t; hz = oz + dz * res_t;
          lum[i] = shade(p, hx, hy, hz, pn0, pn1, pn2); cls[i] = isCh(p) ? 2 : 1; mat[i] = MAT; dep[i] = res_t; id[i] = p.ix;
        } else if (res_t > 1e8) { lum[i] = 0; cls[i] = 0; mat[i] = 0; dep[i] = 1e9; id[i] = 0; }
        else {                                     // 桌面：只留筆電周圍一圈光，往外很快暗掉
          hx = ox + dx * res_t; hz = oz + dz * res_t;
          var rr = (hx * hx + (hz + 20) * (hz + 20)) / 62500;
          v = (0.26 * Math.exp(-rr * 1.9) + 0.006) * (1 - sstep(fade - 46, fade - 4, cc));   // 往右長長地淡掉，說明底下沒有點
          if (v > 0.015) {
            v *= 1 - 0.92 * shadow(hx, 0, hz, 0, 1, 0);
            var ax0 = Math.max(Math.abs(hx) - 150, 0), az0 = Math.max(Math.abs(hz) - 100, 0);   // 機身貼著桌面的地方更暗
            v *= 0.2 + 0.8 * sstep(0, 30, Math.sqrt(ax0 * ax0 + az0 * az0));
          }
          lum[i] = v; cls[i] = 0; mat[i] = 0; dep[i] = res_t; id[i] = 0;
        }
    }
    /* 先每一格只打一點（左上那個取樣點，紋理用整格的大小去平均）；這一格跟上下左右的格子是同一個零件，就把這一點抄給其餘三點；
       不是同一個零件（輪廓）才把其餘三點補打。光線數大約是全打的三分之一，畫面一樣。 */
    var r, c, i0, a0;
    FS = 2;
    for (r = 0; r < ROWS; r++) for (c = 0; c < COLS; c++) samp(r * SY, c * SX);
    FS = 1;
    for (r = 0; r < ROWS; r++) for (c = 0; c < COLS; c++) {
      i0 = r * SY * NX + c * SX; a0 = id[i0];
      if ((c > 0 && id[i0 - SX] !== a0) || (c < COLS - 1 && id[i0 + SX] !== a0) || (r > 0 && id[i0 - SY * NX] !== a0) || (r < ROWS - 1 && id[i0 + SY * NX] !== a0)) {
        samp(r * SY, c * SX + 1); samp(r * SY + 1, c * SX); samp(r * SY + 1, c * SX + 1);
      } else {
        for (j = 1; j < 4; j++) { i = i0 + (j >> 1) * NX + (j & 1); lum[i] = lum[i0]; dep[i] = dep[i0]; cls[i] = cls[i0]; mat[i] = mat[i0]; id[i] = a0; kcov[i] = kcov[i0]; }
      }
    }
    // 零件交界：比較遠的那一點壓暗，前後才分得開
    var lum2 = B_lum2;
    for (sr = 0; sr < NY; sr++) for (sc = 0; sc < NX; sc++) {
      i = sr * NX + sc; v = lum[i];
      if (id[i] !== 0) {
        if ((sc > 0 && id[i - 1] !== id[i] && dep[i] > dep[i - 1] + 2.5) || (sc < NX - 1 && id[i + 1] !== id[i] && dep[i] > dep[i + 1] + 2.5) ||
            (sr > 0 && id[i - NX] !== id[i] && dep[i] > dep[i - NX] + 2.5) || (sr < NY - 1 && id[i + NX] !== id[i] && dep[i] > dep[i + NX] + 2.5)) v *= cls[i] === 2 ? 0.62 : 0.3;
      }
      lum2[i] = v;
    }
    // 上一代主機板的範圍：一圈點線，畫在零件上方（跟引線一樣是標註，一格一個字，隔一格畫一個）
    function proj(x, y, z) { var w = D / ((x - ex) * Fx + (y - ey) * Fy + (z - ez) * Fz); return [(st.ox + ((x - ex) * Rx + (z - ez) * Rz) * w / s + 0.5) * SX, (st.oy - ((x - ex) * Ux + (y - ey) * Uy + (z - ez) * Uz) * w / (RA * s) + 0.5) * SY]; }
    var GH = {};
    if (lit.board) {
      var gy = E < 1 ? Math.max(18.2, 3 + 8 * yk * E + 1) : 3 + 8 * yk + 1, G = GHOST, seg = [[G[0], G[3], G[1], G[3]], [G[1], G[3], G[1], G[2]], [G[1], G[2], G[0], G[2]], [G[0], G[2], G[0], G[3]]], gone = 0, gn = 0;
      for (j = 0; j < 4; j++) {                    // 沿著框走：經過的格子清空（在畫面上刻出一道細溝），每隔一格點一個「•」；不管邊是橫的、直的、斜的，都是同一種點線
        var q0 = proj(seg[j][0], gy, seg[j][1]), q1 = proj(seg[j][2], gy, seg[j][3]);
        var px0 = q0[0] / SX * CW, py0 = q0[1] / SY * CH, px1 = q1[0] / SX * CW, py1 = q1[1] / SY * CH, len = Math.sqrt((px1 - px0) * (px1 - px0) + (py1 - py0) * (py1 - py0));
        for (; gone <= len; gone += 8.5, gn++) {
          if (E < 0.5 && gone > 52 && gone < len - 52) continue;      // 外殼在的時候只留四個角（鍵盤面上已經有很多東西）
          var qc = Math.round((px0 + (px1 - px0) * gone / len) / CW - 0.5), qr = Math.round((py0 + (py1 - py0) * gone / len) / CH - 0.5);
          if (qc >= 0 && qc < COLS && qr >= 0 && qr < ROWS && GH[qr * COLS + qc] !== "\u2022") GH[qr * COLS + qc] = gn & 1 ? " " : "\u2022";
        }
        gone -= len;
      }
    }
    // 每一格：幾個取樣點的亮度 → 一個字、一個顏色（顏色另外分深淺：白三階、冰藍兩階，暗的地方用「暗色的密字」而不是「亮色的疏字」）
    var kind = B_kind, code = B_code, obj = B_obj, pre = B_pre, V = [0, 0, 0, 0, 0, 0], NS = SX * SY, ac0 = COLS, ac1 = -1, ar0 = ROWS, ar1 = -1;
    for (r = 0; r < ROWS; r++) for (c = 0; c < COLS; c++) {
      var cnt = [0, 0, 0, 0], mc = [0, 0, 0, 0, 0, 0, 0, 0], mx = 0, mn = 9, sum = 0, mm = 0, sil = 0; i0 = r * SY * NX + c * SX;
      for (j = 0; j < NS; j++) { i = (r * SY + (j >> 1)) * NX + c * SX + (j & 1); cnt[cls[i]]++; if (id[i] !== id[i0]) sil = 1; if (++mc[mat[i]] > mc[mm] || (mc[mat[i]] === mc[mm] && mat[i] > mm)) mm = mat[i]; }
      var k = cnt[2] >= 2 ? 2 : cnt[1] >= 2 ? 1 : cnt[0] === NS ? 0 : cnt[2] ? 2 : cnt[1] ? 1 : 0;
      for (j = 0; j < NS; j++) {
        i = (r * SY + (j >> 1)) * NX + c * SX + (j & 1);
        v = lum2[i]; v = v <= 0 ? 0 : v >= 1 ? 1 : v;
        V[j] = v; sum += v; if (v > mx) mx = v; if (v < mn) mn = v;
      }
      var avg = sum / NS, cb = 1, kd = k;
      var ch = null, lev = avg, kn = 0, ks = 0, kl = 0;
      for (j = 0; j < NS; j++) { i = (r * SY + (j >> 1)) * NX + c * SX + (j & 1); if (kcov[i] >= 0) { kn++; ks += kcov[i]; kl += V[j]; } }
      if (kn * 2 >= NS) { if (ks / kn < 0.5) { code[r * COLS + c] = 32; kind[r * COLS + c] = k; pre[r * COLS + c] = k; continue; } avg = lev = kl / kn; }   // 鍵盤：這一格過半是鍵帽才有字，否則留黑
      else if (sil && k !== 0 && cnt[k] < NS) {             // 輪廓：不另外描字。這一格裡東西佔幾成，字就淡幾成（顏色的深淺照東西本身）
        var s2 = 0;
        for (j = 0; j < NS; j++) { i = (r * SY + (j >> 1)) * NX + c * SX + (j & 1); if (cls[i] === k) s2 += V[j]; }
        lev = s2 / cnt[k]; avg = s2 / NS;
      }
      if (k === 1) { if (lev > 0.4) cb = 1; else if (lev > 0.16) { cb = 0.62; kd = 6; } else { cb = 0.38; kd = 7; } }
      else if (k === 2) { if (lev > 0.34) cb = 1; else { cb = 0.6; kd = 3; } }
      ch = pickFlat(avg / cb, mm, c, r);
      code[r * COLS + c] = ch.charCodeAt(0); kind[r * COLS + c] = kd; pre[r * COLS + c] = k;
      if (kd === 2) { if (c < ac0) ac0 = c; if (c > ac1) ac1 = c; if (r < ar0) ar0 = r; if (r > ar1) ar1 = r; }
    }
    // 桌面上靠近強調色的格子染一點；點線框蓋在最上面
    for (r = Math.max(0, ar0 - 2); r <= Math.min(ROWS - 1, ar1 + 2); r++) for (c = Math.max(0, ac0 - 4); c <= Math.min(COLS - 1, ac1 + 4); c++) {
      i = r * COLS + c; if (pre[i] !== 0) continue;
      var near = 0;
      for (var dr = -2; dr <= 2 && !near; dr++) for (var dc = -4; dc <= 4; dc++) { var r2 = r + dr, c2 = c + dc; if (r2 >= 0 && r2 < ROWS && c2 >= 0 && c2 < COLS && kind[r2 * COLS + c2] === 2) { near = 1; break; } }
      if (near) { kind[i] = 3; if (code[i] === 32) code[i] = 46; }
    }
    for (i = 0; i < COLS * ROWS; i++) obj[i] = pre[i] !== 0 && code[i] !== 32 ? 1 : 0;
    for (var gk in GH) { kind[gk] = 5; code[gk] = GH[gk].charCodeAt(0); obj[gk] = code[gk] !== 32 ? 1 : 0; }
    return { c: code, k: kind, o: obj };
  }
  /* 算一張，回傳七層文字（給 Node 預先算好寫進頁面、以及沒有畫布時用）。st.rows：只印出前幾列。 */
  function render(st) {
    var R = cells(st), names = ["d", "w", "a", "h", "", "l", "m", "n"], out = { d: [], w: [], a: [], h: [], l: [], m: [], n: [] }, line = {}, lim = st.rows == null ? ROWS : st.rows, r, c, nm;
    for (r = 0; r < ROWS; r++) {
      for (nm in out) line[nm] = "";
      for (c = 0; c < COLS; c++) { var kk = R.k[r * COLS + c], chh = r < lim ? String.fromCharCode(R.c[r * COLS + c]) : " "; for (nm in out) line[nm] += names[kk] === nm ? chh : " "; }
      for (nm in out) out[nm].push(line[nm]);
    }
    for (nm in out) out[nm] = out[nm].join("\n");
    return out;
  }

  /* 引線要指的點：零件上面的正中央（x、零件高度、z）。引線本身由頁面畫成細線。 */
  var ANCHOR = { board: [-1, 8, 59], fan: [102, 8, 58], batt: [96, 9, 0] };
  /* 模型上的一點落在第幾欄、第幾列（給頁面排說明用） */
  function project(st, x, y, z) {
    var a = (st.yaw || 0) * RAD, pt = (st.pitch || 0) * RAD, s = st.scale || 2.4, ca = Math.cos(a), sa = Math.sin(a), cp = Math.cos(pt), sp = Math.sin(pt), D = st.dist || 560;
    var Fx = cp * sa, Fy = -sp, Fz = cp * ca, vx = x + Fx * D, vy = y - 40 + Fy * D, vz = z + Fz * D, w = D / (vx * Fx + vy * Fy + vz * Fz);
    return [st.ox + (vx * ca - vz * sa) * w / s, st.oy - (vx * sp * sa + vy * cp + vz * sp * ca) * w / (RA * s)];
  }
  /* 引線要指的那一點（零件上面的正中央）落在第幾欄、第幾列 */
  function anchor(st, part) { var a = ANCHOR[part], E = st.open || 0; return project(st, a[0], Math.max(18, 3 + a[1] * (1 + 1.5 * E) * E), a[2]); }
  /* 給頁面用：一個亮度（0 到 1）照某種材質的字階換成字碼 */
  function pick(v, m, c, r) { return pickFlat(v, m, c, r).charCodeAt(0); }
  var api = { render: render, cells: cells, pick: pick, project: project, anchor: anchor, COLS: COLS, ROWS: ROWS, CW: CW, CH: CH };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.AS3D = api;
})(this);
