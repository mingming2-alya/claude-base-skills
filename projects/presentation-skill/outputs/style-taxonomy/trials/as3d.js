/* 拆解製圖・ASCII 字元圖：筆電拆解的字元畫（格點畫法，第三輪）。瀏覽器與 Node 共用。內容為虛構。
 *
 * 畫法：零件是對齊格點的方塊，用字元畫自己的斜投影畫出來。
 *   u ＝往右幾欄（1 欄 = 3 mm）　v ＝往上幾列（1 列 = 6 mm）　w ＝往後幾排（1 排 = 10 mm）
 *   往後 1 排 ＝ 畫面上往左 1 欄、往上 1 列，所以深度方向的稜線剛好是一列一個「\」。
 *   （往左斜是為了讓右邊乾淨：側面都在左邊，引線往右拉不會穿過別的零件。）
 *   欄 = OX + u − w；高度 y = v + w 的橫線，是第 R0 − y 列的「_」（底線在那一列的下緣）。
 * 方塊三個面各一種深淺：上面留白（或畫零件自己的細節）、正面用「=」、左側面用「#」。
 *        ________
 *       |\       \
 *       |#\_______\
 *       \##|=======|
 *        \#|=======|
 * 由後往前、由下往上一個一個蓋上去（後畫的蓋掉先畫的），所以被擋住的線不會露出來。
 *
 * 圖層（一格只屬於一層，各層各自一個 <pre>，顏色與粗細在頁面的 CSS 裡）：
 *   cold 沿用零件的輪廓與側面（灰、粗）　coldi 沿用零件面與面之間的稜線（灰、細）　faint 沿用零件的細節與正面（淡灰、細）
 *   line 改過零件的輪廓與側面（深紅、粗）　linei 改過零件的稜線（深紅、細）　hot 改過零件的細節與正面（紅）
 *   ink 還沒講到的零件的輪廓與側面（墨、粗）　inkd 還沒講到的稜線與細節、黑色引線（墨、細）
 *   lead 灰色引線
 *
 * 狀態 st：
 *   lb 後排零件（風扇、主機板）離電池的平面幾列（0 貼著，5 拆開）　l2 鍵盤面離內部零件幾列（0 貼著，28 拆開）
 *   bs 主機板縮了幾步（0 上一代，3 這一代）　fan 第二顆風扇在不在（出現時浮在它的位置上方 5 列）
 *   bt 電池後緣加深幾排（0 上一代，2 這一代）
 *   lit 哪些零件已經講到（變紅）　lead 每條引線畫出幾格　rows 只印出前幾列（列印進場用）
 * 沒改的東西少畫：鍵盤面只畫前半，螢幕與底蓋不畫。
 */
(function (root) {
  "use strict";
  var COLS = 145, ROWS = 60, CW = 8, CH = 16;
  var OX = 23, R0 = 60;
  var COLD = 1, FAINT = 2, LINE = 3, HOT = 4, INK = 5, INKD = 6, COLDI = 7, LINEI = 8, LEADG = 9;
  var NAMES = ["", "cold", "faint", "line", "hot", "ink", "inkd", "coldi", "linei", "lead"];
  var INNER = [0, COLDI, 0, LINEI, 0, INKD];   // 輪廓的層 → 同色的細線層
  var ch, ly;

  function clear() { ch = new Array(COLS * ROWS); ly = new Uint8Array(COLS * ROWS); for (var i = 0; i < ch.length; i++) ch[i] = " "; }
  function put(c, r, s, l) {
    if (c < 0 || c >= COLS || r < 0 || r >= ROWS) return;
    var i = r * COLS + c;
    if (s === " ") { ch[i] = " "; ly[i] = 0; } else { ch[i] = s; ly[i] = l; }
  }
  function get(c, r) { return (c < 0 || c >= COLS || r < 0 || r >= ROWS) ? " " : ch[r * COLS + c]; }
  function row(y) { return R0 - y; }
  function col(u, w) { return OX + u - w; }

  /* 方塊。o = {u0,u1,v0,v1,w0,w1, L 輪廓的層, F 細節的層, top(u,w) 上面的花紋, noback 不畫後緣（給截斷的零件）} */
  function box(o) {
    var cl = col(o.u0, o.w0), cr = col(o.u1, o.w0), yb = o.v0 + o.w0, yt = o.v1 + o.w0;
    var D = o.w1 - o.w0, H = o.v1 - o.v0, W = o.u1 - o.u0, L = o.L, F = o.F, I = INNER[L] || L, k, c, y, m, s;
    // 清空：正面、上面、左側面
    for (y = yb; y < yt; y++) for (c = cl; c <= cr; c++) put(c, row(y), " ");
    for (k = 0; k < D; k++) for (c = cl - k; c <= cr - k; c++) put(c, row(yt + k), " ");
    for (y = yb; y < yt + D; y++) for (m = 1; m <= D; m++) {
      if ((m >= Math.max(1, y - yt + 1) && m <= Math.min(D - 1, y - yb)) || (m === y - yb + 1) || (m === D && y >= yb + D)) put(cl - m, row(y), " ");
    }
    // 面：上面的花紋、正面「=」、左側面「#」
    if (o.top) for (k = 1; k < D; k++) for (c = 1; c < W; c++) { s = o.top(o.u0 + c, o.w0 + k); if (s && s !== " ") put(cl - k + c, row(yt + k), s, F); }
    for (y = yb; y < yt; y++) for (c = cl + 1; c < cr; c++) put(c, row(y), "=", F);
    for (y = yb; y < yt + D; y++) for (m = Math.max(1, y - yt + 1); m <= Math.min(D - 1, y - yb); m++) put(cl - m, row(y), "#", L);
    // 線：輪廓粗，面與面之間的稜線細
    for (y = yb; y < yt; y++) { put(cl, row(y), "|", I); put(cr, row(y), "|", L); }
    for (k = 0; k < D; k++) put(cl - 1 - k, row(yb + k), "\\", L);
    for (y = yb + D; y < yt + D; y++) put(cl - D, row(y), "|", L);
    for (c = cl + 1; c < cr; c++) put(c, row(yt), "_", I);
    for (k = 0; k < D; k++) { put(cl - k, row(yt + k), "\\", I); put(cr - k, row(yt + k), "\\", L); }
    if (!o.noback) for (c = cl - D + 1; c <= cr - D; c++) put(c, row(yt + D), "_", L);
  }
  /* 貼在面上的平行四邊形（不清空底下）。 */
  function flat(u0, u1, w0, w1, v, L, fill, F) {
    var cl = col(u0, w0), cr = col(u1, w0), yt = v + w0, D = w1 - w0, k, c;
    if (fill) for (k = 1; k < D; k++) for (c = cl - k + 1; c < cr - k; c++) put(c, row(yt + k), fill, F || L);
    for (c = cl + 1; c < cr; c++) put(c, row(yt), "_", L);
    for (k = 0; k < D; k++) { put(cl - k, row(yt + k), "\\", L); put(cr - k, row(yt + k), "\\", L); }
    for (c = cl - D + 1; c <= cr - D; c++) put(c, row(yt + D), "_", L);
  }
  /* 寫在面上的一串字，從 (u, w) 那一格往右。「~」是擦掉那一格，空白不動。 */
  function text(u, v, w, s, l) { for (var i = 0; i < s.length; i++) if (s[i] !== " ") put(col(u, w) + i, row(v + w), s[i] === "~" ? " " : s[i], l); }

  /* 鍵盤每一排的鍵的邊界（u），由前排到後排；每排深 2。只畫得到前三排，後面截斷。 */
  var KEYS = [
    [8, 15, 21, 28, 62, 69, 76, 81, 87, 92],
    [8, 21, 27, 33, 39, 45, 51, 57, 63, 69, 75, 81, 92],
    [8, 18, 24, 30, 36, 42, 48, 54, 60, 66, 72, 78, 92]
  ];
  var KW0 = 8, CUT = 14;

  /* 風扇（離心扇）：外圈是一個往左上斜的橢圓，裡面一圈彎葉片，中間是軸。手排的；寫的時候不斜，
     畫的時候每往後一排左移一欄。由後排到前排，寬 23（外殼的內側）。「b」是葉片：左邊那顆畫「(」，右邊那顆畫「)」，兩顆對轉。 */
  var FAN = [
    "        _______        ",
    "     .-' b b b '-.     ",
    "   .' b b b b b b '.   ",
    "  ( b b b (o) b b b )  ",
    "   '. b b b b b b .'   ",
    "     '-._b_b_b_.-'     "
  ];
  function fan(u0, v, ring, blade, glyph) {
    for (var j = 0; j < FAN.length; j++) {
      var w = 18 - j;
      for (var i = 0; i < 23; i++) {
        var s = FAN[j][i];
        if (s === " ") continue;
        if (s === "b") put(col(u0 + 1 + i, w), row(v + w), glyph, blade);
        else if (j === 3 && i >= 10 && i <= 12) put(col(u0 + 1 + i, w), row(v + w), s, blade);
        else put(col(u0 + 1 + i, w), row(v + w), s, ring);
      }
    }
  }

  /* 引線：從零件面上的一點拉到右邊，停在右邊那一則說明的高度。路徑是一格一格的；遇到線就讓它（不蓋掉）。
     每條引線只走空的地方：主機板的從後緣往上，走內部零件與鍵盤面之間的空隙；其餘四條都是一條橫線。 */
  function path(c, r, segs) {
    var out = [[c, r, "o"]], i, j;
    c++;
    for (i = 0; i < segs.length; i++) for (j = 0; j < segs[i][1]; j++) {
      if (segs[i][0] === "_") { out.push([c, r, "_"]); c++; }
      else if (segs[i][0] === "/") { out.push([c, r, "/"]); c++; r--; }
      else { r++; out.push([c, r, "\\"]); c++; }
    }
    return out;
  }
  var LEAD = {
    deck: path(108, 19, [["_", 30]]),
    board: path(63, 35, [["/", 8], ["_", 67]]),
    fan: path(96, 36, [["_", 42]]),
    batt: path(103, 52, [["_", 35]])
  };
  var OLD = { deck: 1 };
  function leader(p, n) {
    var cells = LEAD[p];
    for (var i = 0; i < cells.length && i < n; i++) {
      var g = get(cells[i][0], cells[i][1]);
      if (g === "|" || g === "/" || g === "\\") continue;
      put(cells[i][0], cells[i][1], cells[i][2], OLD[p] ? LEADG : INKD);
    }
  }
  /* 導熱管：一排「~」，躺在零件的上面；只畫在空的格子上，不蓋掉輪廓與側面。 */
  function pipe(u0, u1, v, l) {
    for (var u = u0; u <= u1; u++) { var g = get(col(u, 17), row(v + 17)); if (g === " ") put(col(u, 17), row(v + 17), "~", l); }
  }

  var FLOAT = 5;                          // 第二顆風扇浮在它的位置上方幾列

  function draw(st) {
    var c, k, j, i, u, v, w;
    clear();
    var lit = st.lit || {}, lead = st.lead || {};
    function LL(p) { return lit[p] ? LINE : INK; }
    function FF(p) { return lit[p] ? HOT : INKD; }

    /* ── 內部零件，高 2。前半是電池；後半由左到右是風扇、主機板、風扇，拆開時整排抬高 lb 列 ── */
    v = st.lb || 0;
    var bs = st.bs || 0;
    var bu = [97, 87, 77, 67][bs];        // 主機板的右緣（上一代 97，這一代 67）
    var bw = [9, 10, 11, 11][bs];         // 主機板的前緣（上一代 9，這一代 11）
    var tw = 7 + (st.bt || 0);            // 電池的後緣（上一代 7，這一代 9）

    // 主機板縮小空出來的位置：上一代的範圍用虛線留在原地（零件底面那一層）
    if (bs > 0) {
      var gl = col(33, 9), gr = col(97, 9);
      for (k = 0; k < bw - 9; k++) put(gl - k, row(v + 9 + k), "\\", FF("board"));
      for (k = 0; k < 10; k++) put(gr - k, row(v + 9 + k), "\\", FF("board"));
      for (c = gl + 2; c < gr; c += 2) put(c, row(v + 9), "_", FF("board"));
      for (c = col(bu, 19) + 2; c <= col(97, 19); c += 2) put(c, row(v + 19), "_", FF("board"));
    }
    // 左風扇（沿用）
    box({ u0: 3, u1: 27, v0: v, v1: v + 2, w0: 11, w1: 19, L: COLD, F: FAINT });
    fan(3, v + 2, COLD, FAINT, "(");
    text(5, v + 2, 12, "+", FAINT); text(25, v + 2, 12, "+", FAINT);
    // 主機板
    box({ u0: 33, u1: bu, v0: v, v1: v + 2, w0: bw, w1: 19, L: LL("board"), F: FF("board") });
    flat(45, 55, 15, 18, v + 2, FF("board"), "#");
    text(35, v + 2, 14, "[::::::]", FF("board"));
    text(35, v + 2, 13, "[::::::]", FF("board"));
    text(55, v + 2, 14, "[=====o]", FF("board"));
    text(55, v + 2, 13, "[] [] [#]", FF("board"));
    text(37, v + 2, 16, "[##]", FF("board"));
    text(60, v + 2, 16, "[##]", FF("board"));
    text(35, v + 2, 18, "+", FF("board")); text(bu - 2, v + 2, 18, "+", FF("board"));
    text(35, v + 2, bw + 1, "+", FF("board")); text(bu - 2, v + 2, bw + 1, "+", FF("board"));
    for (u = 70; u + 8 < bu; u += 10) { text(u, v + 2, 16, "[##]", FF("board")); text(u, v + 2, 14, "[::::]", FF("board")); text(u, v + 2, 13, "[] [#]", FF("board")); }
    pipe(24, 44, v + 2, FAINT);           // 左邊的導熱管（沿用）
    // 右風扇（這一代新增）：浮在主機板讓出來的位置上方，兩條點線對到落點
    if (st.fan) {
      pipe(56, 65, v + 2, FF("fan"));     // 主機板這一頭的導熱管
      for (j = 1; j < FLOAT; j++) { put(col(73, 11), row(v + 11) - j, ":", FF("fan")); put(col(97, 11), row(v + 11) - j, ":", FF("fan")); }
      var vf = v + FLOAT;
      box({ u0: 73, u1: 97, v0: vf, v1: vf + 2, w0: 11, w1: 19, L: LL("fan"), F: FF("fan") });
      fan(73, vf + 2, LL("fan"), FF("fan"), ")");
      text(75, vf + 2, 12, "+", FF("fan")); text(95, vf + 2, 12, "+", FF("fan"));
      pipe(67, 77, vf + 2, FF("fan"));    // 風扇這一頭的導熱管
    }
    // 電池：後面多出來的兩排畫斜線
    box({ u0: 4, u1: 96, v0: 0, v1: 2, w0: 1, w1: tw, L: LL("batt"), F: FF("batt"),
      top: function (u, w) { return w >= 7 ? "/" : (u === 27 || u === 50 || u === 73) ? "\\" : " "; } });
    for (u = 27; u < 96; u += 23) put(col(u, 1), row(2 + 1), "\\", FF("batt"));

    /* ── 鍵盤面（沿用）：只畫前半，後面截斷 ── */
    v = 2 + (st.lb || 0) + (st.l2 || 0);
    box({ u0: 0, u1: 100, v0: v, v1: v + 1, w0: 0, w1: CUT, L: COLD, F: FAINT, noback: 1 });
    for (j = 0; j < KEYS.length; j++) {
      w = KW0 + 2 * j;
      var b = KEYS[j];
      for (u = b[0] + 1; u < b[b.length - 1]; u++) put(col(u, w), row(v + 1 + w), "_", FAINT);
      for (i = 0; i < b.length; i++) for (k = 0; k < 2; k++) put(col(b[i], w + k), row(v + 1 + w + k), "\\", FAINT);
    }
    flat(37, 63, 2, 6, v + 1, FAINT);
    // 截斷線：一條直線，中間一道折
    var br = row(v + 1 + CUT), b0 = col(0, CUT), b1 = col(100, CUT);
    for (c = b0 + 1; c <= b1; c++) put(c, br, "_", COLD);
    put(b0 + 48, br, "/", COLD); put(b0 + 49, br, "\\", COLD); put(b0 + 50, br, "/", COLD);

    /* ── 引線 ── */
    for (var p in LEAD) if (lead[p]) leader(p, lead[p]);
  }

  function render(st) {
    draw(st);
    var out = {}, n, r, c, i, s, lim = st.rows == null ? ROWS : st.rows;
    for (n = 1; n < NAMES.length; n++) {
      s = "";
      for (r = 0; r < ROWS; r++) {
        for (c = 0; c < COLS; c++) { i = r * COLS + c; s += (ly[i] === n && r < lim) ? ch[i] : " "; }
        if (r < ROWS - 1) s += "\n";
      }
      out[NAMES[n]] = s;
    }
    return out;
  }
  function plain(st) { draw(st); var s = ""; for (var r = 0; r < ROWS; r++) s += ch.slice(r * COLS, (r + 1) * COLS).join("").replace(/\s+$/, "") + "\n"; return s; }

  var api = { render: render, plain: plain, COLS: COLS, ROWS: ROWS, CW: CW, CH: CH, LEAD: LEAD, NAMES: NAMES.slice(1) };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.AS3D = api;
})(this);
