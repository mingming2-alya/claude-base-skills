/* 拆解製圖・ASCII 字元圖：筆電拆解的字元畫（第五版，格點畫法）。瀏覽器與 Node 共用。內容為虛構。
 *
 * 畫法：零件是對齊格點的方塊，用字元畫自己的斜投影畫出來。
 *   u ＝往右幾欄（1 欄 = 3 mm）　v ＝往上幾列（1 列 = 6 mm）　w ＝往後幾排（1 排 = 10 mm）
 *   往後 1 排 ＝ 畫面上往左 1 欄、往上 1 列，所以深度方向的稜線剛好是一列一個「\」。
 *   （往左斜是為了讓右邊乾淨：側面都在左邊，引線往右拉不會穿過別的零件。）
 *   欄 = OX + u − w；高度 y = v + w 的橫線，是第 R0 − y 列的「_」（底線在那一列的下緣）。
 * 方塊的畫法照字元畫的老規矩（下面是寬 7、高 2、深 2 的樣子）：
 *       _______
 *      |\      \
 *      | \______\
 *      \ |      |
 *       \|______|
 * 由後往前、由下往上一個一個蓋上去（後畫的蓋掉先畫的），所以被擋住的線不會露出來。
 *
 * 圖層（一格只屬於一層，各層各自一個 <pre>，顏色與粗細在頁面的 CSS 裡）：
 *   cold 沿用零件的外形線（灰、粗）　faint 沿用零件的細節（灰、細）
 *   line 改過零件的外形線（深紅、粗）　hot 改過零件的細節與填色（紅、細）
 *   ink 還沒講到的零件的外形線（墨、粗）　inkd 還沒講到的細節、引線（墨、細）
 *   coldi、linei 是同色的細線：面與面之間的稜線用細的，只有輪廓用粗的（製圖的規矩）
 *
 * 狀態 st：
 *   l1 內部零件離底蓋幾列（0 合著，7 拆開）　l2 鍵盤面離底蓋幾列（0 合著，31 拆開）
 *   bd 主機板前緣退後幾排（0 上一代，2 這一代）　bt 電池後緣加深幾排（0 上一代，2 這一代）
 *   pull 電池往前拉開幾排（0 合著，3 拆開）　fan 第二顆風扇在不在　lit 哪些零件已經講到（變紅）　lead 每條引線畫出幾格　rows 只印出前幾列（列印進場用）
 */
(function (root) {
  "use strict";
  var COLS = 145, ROWS = 60, CW = 8, CH = 16;
  var OX = 23, R0 = 58;
  var COLD = 1, FAINT = 2, LINE = 3, HOT = 4, INK = 5, INKD = 6, COLDI = 7, LINEI = 8;
  var NAMES = ["", "cold", "faint", "line", "hot", "ink", "inkd", "coldi", "linei"];
  var INNER = [0, COLDI, 0, LINEI, 0, INKD, 0, 0, 0];   // 外形線的層 → 同色的細線層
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

  /* 方塊。o = {u0,u1,v0,v1,w0,w1, L 外形線的層, F 細節的層, top(u,w) 上面的花紋, front 正面的字, side 側面的字} */
  function box(o) {
    var cl = col(o.u0, o.w0), cr = col(o.u1, o.w0), yb = o.v0 + o.w0, yt = o.v1 + o.w0;
    var D = o.w1 - o.w0, H = o.v1 - o.v0, W = o.u1 - o.u0, L = o.L, F = o.F || L, k, c, y, m, s;
    // 清空：正面、上面、左側面
    for (y = yb; y < yt; y++) for (c = cl; c <= cr; c++) put(c, row(y), " ");
    for (k = 0; k < D; k++) for (c = cl - k; c <= cr - k; c++) put(c, row(yt + k), " ");
    if (H > 0) for (y = yb; y < yt + D; y++) for (m = 1; m <= D; m++) {
      if ((m >= Math.max(1, y - yt + 1) && m <= Math.min(D - 1, y - yb)) || (m === y - yb + 1) || (m === D && y >= yb + D)) put(cl - m, row(y), " ");
    }
    // 面
    if (o.top) for (k = 1; k < D; k++) for (c = 1; c < W; c++) { s = o.top(o.u0 + c, o.w0 + k); if (s && s !== " ") put(cl - k + c, row(yt + k), s, F); }
    if (o.front) for (y = yb + 1; y < yt; y++) for (c = cl + 1; c < cr; c++) put(c, row(y), o.front, F);
    if (o.side && H > 0) for (y = yb; y < yt + D; y++) for (m = Math.max(1, y - yt + 1); m <= Math.min(D - 1, y - yb); m++) put(cl - m, row(y), o.side, F);
    // 線：輪廓粗，面與面之間的稜線細
    var I = H > 0 ? (INNER[L] || L) : L;
    if (H > 0) {
      for (c = cl + 1; c < cr; c++) put(c, row(yb), "_", L);
      for (y = yb; y < yt; y++) { put(cl, row(y), "|", I); put(cr, row(y), "|", L); }
      for (k = 0; k < D; k++) put(cl - 1 - k, row(yb + k), "\\", L);
      for (y = yb + D; y < yt + D; y++) put(cl - D, row(y), "|", L);
    }
    for (c = cl + 1; c < cr; c++) put(c, row(yt), "_", I);
    for (k = 0; k < D; k++) { put(cl - k, row(yt + k), "\\", I); put(cr - k, row(yt + k), "\\", L); }
    for (c = cl - D + 1; c <= cr - D; c++) put(c, row(yt + D), "_", L);
  }
  /* 貼在面上的平行四邊形（不清空底下）。 */
  function flat(u0, u1, w0, w1, v, L, fill, F) {
    var cl = col(u0, w0), cr = col(u1, w0), yt = v + w0, D = w1 - w0, k, c;
    if (fill) for (k = 1; k < D; k++) for (c = cl - k + 1; c < cr - k; c++) put(c, row(yt + k), fill, F || L);
    for (c = cl + 1; c < cr; c++) put(c, row(yt), "_", L);
    for (k = 0; k < D; k++) { put(cl - k, row(yt + k), "\\", L); put(cr - k, row(yt + k), "\\", L); }
    for (c = cl - D + 1; c <= cr - D; c++) put(c, row(yt + D), "_", L);
  }
  /* 寫在面上的一串字，從 (u, w) 那一格往右。「~」是擦掉那一格。 */
  function text(u, v, w, s, l) { for (var i = 0; i < s.length; i++) put(col(u, w) + i, row(v + w), s[i] === "~" ? " " : s[i], l); }

  /* 鍵盤每一排的鍵的邊界（u），由前排到後排；每排深 2。 */
  var KEYS = [
    [8, 15, 21, 28, 62, 69, 76, 81, 87, 92],
    [8, 21, 27, 33, 39, 45, 51, 57, 63, 69, 75, 81, 92],
    [8, 18, 24, 30, 36, 42, 48, 54, 60, 66, 72, 78, 92],
    [8, 17, 23, 29, 35, 41, 47, 53, 59, 65, 71, 77, 83, 92],
    [8, 14, 20, 26, 32, 38, 44, 50, 56, 62, 68, 74, 80, 86, 92]
  ];
  var KW0 = 8;

  /* 風扇：圓在這種畫法下是一個往左上斜的橢圓。這一塊是手排的，寫的時候不斜，畫的時候每往後一排左移一欄。
     由後排到前排，寬 23（外殼的內側）。 */
  var FAN = [
    "        _______        ",
    "     .-'       '-.     ",
    "   .'             '.   ",
    "  (                 )  ",
    "   '.             .'   ",
    "     '-._______.-'     "
  ];
  var BLADE = [
    "                       ",
    "           \\ |         ",
    "           \\|          ",
    "      -----o-----      ",
    "          |\\           ",
    "         | \\           "
  ];
  function fan(u0, v, ring, blade) {
    for (var j = 0; j < FAN.length; j++) {
      var w = 18 - j;
      for (var i = 0; i < 23; i++) {
        if (BLADE[j][i] !== " ") put(col(u0 + 1 + i, w), row(v + w), BLADE[j][i], blade);
        else if (FAN[j][i] !== " ") put(col(u0 + 1 + i, w), row(v + w), FAN[j][i], ring);
      }
    }
  }

  /* 引線：從零件上的一點拉到右邊，停在右邊那一則說明的高度。路徑是一格一格的；遇到外形線就讓它（不蓋掉）。
     每條引線只走空的地方：主機板的從後緣往上，走內部零件與鍵盤面之間的空隙。 */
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
    screen: path(96, 3, [["_", 48]]),
    deck: path(108, 13, [["_", 36]]),
    board: path(70, 31, [["/", 3], ["_", 52], ["/", 8], ["_", 11]]),
    fan: path(105, 37, [["_", 14], ["/", 5], ["_", 20]]),
    batt: path(111, 44, [["_", 33]]),
    base: path(118, 56, [["_", 26]])
  };
  var OLD = { screen: 1, deck: 1, base: 1 };
  function leader(p, n) {
    var cells = LEAD[p];
    for (var i = 0; i < cells.length && i < n; i++) {
      var g = get(cells[i][0], cells[i][1]);
      if (g === "|" || g === "/" || g === "\\") continue;
      put(cells[i][0], cells[i][1], cells[i][2], OLD[p] ? FAINT : INKD);
    }
  }

  function draw(st) {
    var c, k, j, i, u, v, w;
    clear();
    var lit = st.lit || {}, lead = st.lead || {};
    function LL(p) { return lit[p] ? LINE : INK; }
    function FF(p) { return lit[p] ? HOT : INKD; }

    /* ── 底蓋（沿用）：薄板，從上面看是空的 ── */
    box({ u0: 0, u1: 100, v0: 0, v1: 1, w0: 0, w1: 20, L: COLD, F: FAINT });

    /* ── 內部零件：同一個平面，高 1。前半是電池，後半由左到右是風扇、主機板、風扇 ── */
    v = 1 + st.l1;
    var bw = 9 + (st.bd || 0);            // 主機板的前緣（上一代 9，這一代 11）
    var tw = 7 + (st.bt || 0);            // 電池的後緣（上一代 7，這一代 9）
    // 左風扇（沿用）
    box({ u0: 4, u1: 28, v0: v, v1: v + 1, w0: 11, w1: 19, L: COLD, F: FAINT });
    fan(4, v + 1, COLD, FAINT);
    text(6, v + 1, 12, "+", FAINT); text(26, v + 1, 12, "+", FAINT);
    // 主機板
    box({ u0: 31, u1: 69, v0: v, v1: v + 1, w0: bw, w1: 19, L: LL("board"), F: FF("board") });
    flat(45, 55, 15, 18, v + 1, FF("board"), "#");
    text(34, v + 1, 14, "[::::::::::]", FF("board"));
    text(34, v + 1, 13, "[::::::::::]", FF("board"));
    text(53, v + 1, 14, "[========o]", FF("board"));
    text(53, v + 1, 13, "[]  []  [#]", FF("board"));
    text(35, v + 1, 16, "[##]", FF("board"));
    if (bw <= 11) { text(33, v + 1, 12, "+", FF("board")); text(67, v + 1, 12, "+", FF("board")); }
    text(33, v + 1, 18, "+", FF("board"));
    text(60, v + 1, 16, "[##]", FF("board"));
    // 右風扇（這一代新增）
    if (st.fan) {
      box({ u0: 72, u1: 96, v0: v, v1: v + 1, w0: 11, w1: 19, L: LL("fan"), F: FF("fan") });
      fan(72, v + 1, LL("fan"), FF("fan"));
      text(74, v + 1, 12, "+", FF("fan"));
    }
    // 導熱管：左邊沿用，右邊新增
    for (u = 25; u < 45; u++) put(col(u, 17), row(v + 1 + 17), "=", FAINT);
    if (st.fan) for (u = 56; u < 76; u++) put(col(u, 17), row(v + 1 + 17), "=", FF("fan"));
    // 主機板退後空出來的那一段：上一代的前緣用虛線留著
    if (st.bd >= 1) {
      c = col(31, 9); k = col(69, 9);
      put(c, row(v + 9), "|", FF("board")); put(k, row(v + 9), "|", FF("board"));
      for (u = c + 2; u < k - 1; u += 2) put(u, row(v + 9), "_", FF("board"));
      if (st.bd >= 2) {
        put(c, row(v + 10), "\\", FF("board")); put(k, row(v + 10), "\\", FF("board"));
        for (u = c + 2; u < k - 1; u += 2) put(u, row(v + 10), "_", FF("board"));
        for (u = 0; u < 10; u++) put(c + 15 + u, row(v + 9), "  -20 mm  "[u], LL("board"));
      }
    }
    // 電池：拆開時往前拉 pull 排；後面多出來的兩排用「#」填滿
    var pw = st.pull || 0;
    box({ u0: 4, u1: 96, v0: v, v1: v + 1, w0: 1 - pw, w1: tw - pw, L: LL("batt"), F: FF("batt"),
      top: function (u, w) { return w + pw >= 7 ? "#" : (u === 27 || u === 50 || u === 73) ? "\\" : " "; } });
    if (tw >= 9) text(43, v + 1, 8 - pw, "~+20 mm~", LL("batt"));
    text(36, v + 1, 4 - pw, tw >= 9 ? "72 Wh" : "54 Wh", FF("batt"));

    /* ── 鍵盤面（沿用） ── */
    v = 1 + st.l2;
    box({ u0: 0, u1: 100, v0: v, v1: v + 1, w0: 0, w1: 20, L: COLD, F: FAINT });
    for (j = 0; j < KEYS.length; j++) {
      w = KW0 + 2 * j;
      var b = KEYS[j];
      for (u = b[0] + 1; u < b[b.length - 1]; u++) put(col(u, w), row(v + 1 + w), "_", FAINT);
      for (i = 0; i < b.length; i++) for (k = 0; k < 2; k++) put(col(b[i], w + k), row(v + 1 + w + k), "\\", FAINT);
    }
    w = KW0 + 2 * KEYS.length;
    for (u = 9; u <= 92; u++) put(col(u, w), row(v + 1 + w), "_", FAINT);
    flat(37, 63, 2, 6, v + 1, FAINT);
    for (w = 13; w <= 17; w++) { text(3, v + 1, w, ": :", FAINT); text(95, v + 1, w, ": :", FAINT); }
    text(10, v + 1, 19, "[======]", FAINT); text(82, v + 1, 19, "[======]", FAINT);

    /* ── 螢幕（沿用）：立在鍵盤面的後緣，只畫下半截，上緣是斷開線 ── */
    var S = st.s == null ? 5 : st.s, yb = v + 1 + 20, cl = col(0, 20), cr = col(100, 20);
    for (j = 0; j < S; j++) { for (c = cl; c <= cr; c++) put(c, row(yb + j), " "); put(cl, row(yb + j), "|", COLD); put(cr, row(yb + j), "|", COLD); }
    for (c = cl + 1; c < cr; c++) put(c, row(yb), "_", COLD);
    for (c = cl + 4; c < cr - 3; c++) put(c, row(yb + 1), "_", FAINT);
    for (j = 1; j < S; j++) { put(cl + 3, row(yb + j), "|", FAINT); put(cr - 3, row(yb + j), "|", FAINT); }
    for (c = cl; c <= cr; c++) { i = (c - cl) % 20; put(c, row(yb + S - 1), i === 9 ? "/" : i === 10 ? "\\" : "_", COLD); }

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

  var api = { render: render, plain: plain, COLS: COLS, ROWS: ROWS, CW: CW, CH: CH, LEAD: LEAD };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.AS3D = api;
})(this);
