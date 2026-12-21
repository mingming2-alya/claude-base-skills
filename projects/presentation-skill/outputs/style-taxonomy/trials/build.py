#!/usr/bin/env python3
"""把各張招牌頁片段組成 index.html。wk.html 由 gen_wk.py 產生，cs.html 由 gen_cs.py 產生（字型取子集包在頁面裡），px.html 由 gen_px.py 產生，as.html 由 gen_as.py（算圖在 as3d_tonal.js，字的形狀表由 glyph_table.py 量出）、tm.html 由 gen_tm.py 產生（兩者共用 chargrid.py），hd.html 由 gen_hd.py 產生，hb.html 由 gen_hb.py 產生（字型分塊在 hbfont.py），p8.html 由 gen_p8.py 產生，av.html 由 gen_av.py 產生（字型分塊在 fsfont.py），cv.html 由 gen_cv.py 產生，kp.html 由 gen_kp.py 產生，wb.html 由 gen_wb.py 產生（字型分塊在 hbfont.py），gb.html 由 gen_gb.py 產生，ak.html 由 gen_ak.py 產生（字型分塊在 akfont.py），
ex.html 由 gen_ex.py 產生，px0.html 是重做前的截圖。執行：python3 build.py"""
import pathlib

HERE = pathlib.Path(__file__).parent

# 選配外掛的載入方式：cdn（播放時連網載入，檔案小）或 inline（包進檔案，離線也能播）。
# python3 build.py          → index.html（cdn）
# python3 build.py --inline → index-offline.html（inline，約多 0.6 MB）
PLUGIN_CDN = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"
PLUGIN_FILE = "vendor/three-r128.min.js"
EXTRA = {
    "kp": '<button type="button" id="kp-next">換到下一頁</button>',
    "cv": '<button type="button" id="cv-next">換到下一頁</button>',
    "ak": '<button type="button" id="ak-next">換到下一頁</button>',
    "gb": '<button type="button" id="gb-next">換到下一頁</button>',
    "wb": '<button type="button" id="wb-next">換到下一頁</button>',
    "av": '<button type="button" id="av-next">換到下一頁</button>',
    "p8": '<button type="button" id="p8-next">換到下一頁</button>',
    "hb": '<button type="button" id="hb-next">換到下一頁</button>',
    "ap": '<button type="button" id="ap-next">換到下一頁</button>',
    "wk": '<button type="button" id="wk-next">換到下一頁</button>',
    "cs": '<button type="button" id="cs-next">換到下一頁</button>',
    "as": '<button type="button" id="as-next">換到下一頁</button>',
    "ex3": '<button type="button" id="ex3-toggle" hidden>合起來／拆開</button><span class="st" id="ex3-status">外掛載入中；載入前顯示的是基本做法。</span>',
}

TRIALS = [
    ("kp", "日常工作款・驗證頁：部門 KPI 月報（便當格，深色）", "材料：數字、架構與組成｜中規中矩｜場面一般",
     "第六張驗證頁，題目是虛構資訊部的 11 月 KPI。第一頁六個指標單位都不同，大小不能互相比，所以六格一樣大，每格用自己的單位畫滿。按「換到下一頁」會點進沒達標的「工單解決時間」：這一頁的格子大小有意思，寬是每件花幾小時、高是件數，面積就是花掉的時間。橘色在兩頁都只代表超過目標的那一段。按到一半再按一次會從當下折回去。"),
    ("cv", "顧問報告・驗證頁：今年研發工時花在哪幾類（瀑布，深色版，第六版：金沙色的地）", "材料：數字、架構與組成｜中規中矩｜場面正式",
     "第五張驗證頁第三版：第一版的平鋪長條太沒新意、字太小；第二版改成往下走的瀑布，但字跟圖比起來還是像螞蟻。第三版把字砍到只剩必要的：每一階只寫一個大百分比（金色 120px），地板只寫名稱（56px），小時數和「每格多少小時」都拿掉；標題放大到 88px、結論那一行 48px。題目是虛構研發部今年的 50,000 小時花在哪六類。最左一柱是全部，右邊每一柱從上一柱的底往下掉一階，掉的高度就是那一類的比例。按「播放動態」看整塊先出現，再從寫程式開始一階一階往下掉，每掉一階字才跟著出現。按「換到下一頁」看換頁：鏡頭往「會議」那一階推進去，會議撐開成整頁，再照順序掉出它自己的四類（每階隔 1.5 秒）；最後一階「會議記錄」是斜線，表示明年要交給 AI 的規劃。再按一次倒著走回來。第四版（她選留瀑布、暗色塊拿掉）：每一階底下原本的暗色塊擦掉，只留一階一階的亮塊，分隔細線只畫到那一階的底。第五版（她說深色版醜、顧問的高級感不見了）：改回招牌頁的淺色版：象牙紙、深邃藍紫的地、金色數字、宋體標題、頁首金色小方塊與一條深色細線；字級回到招牌頁的層級。第六版：這張要驗的是深色版，第五版改成淺色是我理解錯了；改回深色：背景深邃藍紫，瀑布的地改成沙金漸層、象牙色亮邊，字照第五版的層級、改成象牙白，地上的總數用深藍紫。"),
    ("ak", "ASCII 字元畫・驗證頁：一次部署的六站（流程圖＋時鐘，淺色）", "材料：流程步驟、數字、時間與時程｜帶點創意｜場面一般",
     "第四張驗證頁：ASCII 招牌頁做過「立體物件＋大字」，這一張換成沒做過的兩種：流程圖（第一頁）和資料圖表（第二頁），而且是淺色紙。題目是一次部署從 commit 到上線經過的六站（虛構）。第三版：每一站先畫成實心的大造型、再一格一格換成字，碰到紙的那一圈描深色外框，手機寬度下也認得出來：推送是筆電（螢幕上一個往上的箭頭）、建置是封好膠帶的紙箱、測試是夾板上三個大勾、預備環境是場記板（上線前先試拍一次）、審核是沙漏、上線是火箭；管線串起六站，「>」一直往右流。墨藍只代表一個意思：卡最久的一站（審核，28 分鐘）。第二頁是一個正面掛在紙上的圓時鐘：錶框左上亮、右下有厚度和影子，一分鐘一個刻度、五分鐘一條粗線，12／3／6／9，時針和分針停在 10:51；從 12 點開始每站一塊扇形，審核那一塊就佔掉快一半，最後 9 分是空的。按「播放動態」看字從塵點聚成六樣東西，一包改動沿管線走，走到哪一站，那一站才閃過、說明才出現；走到審核停最久，沙漏一格一格染成墨藍。按「換到下一頁」看換頁：換頁一開始六站先縮小收到兩側排隊，時鐘在中間出現、指著 10:00，接著第 1 站到第 6 站照順序一站一站飛進自己的扇形（每站隔 1.5 秒），分針跟著走到那一站結束的時間；再按一次流回來。"),
    ("gb", "8bit 像素・驗證頁：新人報到五關（關卡地圖）", "材料：流程步驟、人物與團隊、時間與時程｜創意為主｜場面輕鬆",
     "第三張驗證頁：8bit 第一張只做過「產品＋分數＋深色」，這一張換成沒做過的三件事：內容是流程不是產品、沒有分數、淺色。原本的媒材是老掌機遊戲的世界地圖：整頁只有四個顏色（第一版四個綠太單調，第二版換成淡薄荷底、深藏青字、紅褐色的樹和磚、米白視窗），路從左上的大門出發，經過五個關卡點走到城堡。題目是新人報到第一週要過的五關（虛構的「山雀科技」軟體研發部）；每一關的視窗寫三層：關卡名稱、要做的事、找誰・要多久。按「播放動態」看小人沿路走，走到哪一關，那一關才過關、視窗才打開；走到城堡，導師的對話框才開。按「換到下一頁」看換頁：小人走回 1-4，名稱反白表示選中，九條橫帶左右交錯關上，打開就是 1-4 關卡裡面：四塊招牌像階梯往右上，小人一階一階跳上去，最上面那隻 bug 被踩扁。再按一次照原路退回。"),
    ("wb", "手繪・驗證頁：白板＋白板筆（分工比較）", "材料：流程步驟、人物與團隊、時間與時程｜帶點創意｜場面一般",
     "第二張驗證頁：換一種媒材、換一種內容，看手繪的心得站不站得住。原本的媒材是會議室的白板：有人拿黑色白板筆畫泳道，邊畫邊講「這一步誰做」，重要的地方換紅筆圈起來。題目接著前幾張的故事：一套電源驗證裡，工程師和測試 Agent 各做哪幾步（虛構的「山雀科技」驗證實驗室）。上面兩條泳道，六步照順序排過去，寫在做的人那一道；紅圈的兩步只有人能決定。底下的尺一格是 1 小時，號碼照真正的時間落在尺上：人做的四步擠在白天，Agent 那一段橫跨整個晚上。按「播放動態」看邊畫邊講。按「換到下一頁」看換頁：板擦把白板擦掉，留下淡淡的殘影，只有 ③ 留下來，移到左上角變成下一頁「量測那 19 小時」的開頭；按到一半再按一次會從當下折回去。"),
    ("av", "Apple 發表・驗證頁：成果揭曉（單一大數字）", "材料：數字、時間與時程、架構與組成｜帶點創意｜場面正式",
     "第一張驗證頁：拿 Apple 發表款的做法做另一種頁面，看規則站不站得住。題目接著招牌頁的故事：測試 Agent 上線第一季（虛構的「山雀科技」驗證實驗室）。主角是一個數字：這一季省下的工程師工時。每一套跑完的驗證是一格光，13 週排成 13 欄；一格平均省 19.5 小時，64 格加起來就是 1,248。按「播放動態」看一道光由左往右掃過 13 週，掃到哪一週，那一週的格子才亮，大數字跟著累加，到位時綻開光暈。按「換到下一頁」看換頁：同樣那 64 格飛到四個組的列裡，格子的寬是那一套省下的小時，所以每一列的長度就是那一組省下的時數；按到一半再按一次會從當下折回去。"),
    ("p8", "8bit 像素・產品推廣（第一批）", "材料：產品與工具、數字、流程步驟｜創意為主｜場面輕鬆",
     "原本的媒材是一款 RPG 手機遊戲：開機畫面、PRESS START、選單、狀態視窗、對話框。題目是員工訓練 APP 上架的推廣（虛構的「山雀科技」組織發展部的人力活化 APP）。地下關卡的磚牆前立著一台像素手機，開機後跳出 PRESS START，三個功能是遊戲選單的三顆按鈕；游標一格一格往下，每到一項，右邊的狀態視窗才寫出它做什麼，試點成績像街機分數一樣跳上去。換頁是選單點進去：游標跳到「接任務」，整頁往那顆按鈕推近，按鈕的框撐開成下一頁「任務看板」。"),
    ("hb", "手繪・黑板粉筆（第一批）", "材料：時間與時程、人物與團隊、流程步驟｜帶點創意｜場面輕鬆",
     "原本的媒材是報到那天，有人在黑板上邊畫邊講的樓層圖。題目是新人上手地圖（虛構的「山雀科技」軟體研發部 3 樓，給新進的軟體工程師）。整面黑板就是 3 樓：走廊上的虛線是走的順序，六站各寫在自己的房間裡（號碼與時間、要做的事、找誰、要用的系統）；底下的尺一格是一週，號碼照真正的天數落在尺上；轉正面談用磚紅圈起來。按「播放動態」看邊畫邊講：先寫標題、畫牆，再從入口一站一站走。按「換到下一頁」看換頁：板擦把黑板擦掉，只留下你的座位區，座位區推開變成第一週五天的安排；按到一半再按一次會從當下折回去。"),
    ("ap", "Apple 發表（第一批）", "材料：產品與工具、數字｜帶點創意｜場面正式",
     "原本的媒材是產品發表會的主題演講：暗場、一個發光的主角、一句話、左右對稱的細線標註。題目是內部 AI 工具上線發表（虛構的「測試 Agent」：一句話交代，它自己指揮 6 台儀器跑完一套電源驗證）。螢幕邊緣那道光從正上方出發繞一圈，就是這次驗證從開始跑到結束；光走到哪，螢幕裡的時間軸就走到哪，舞台也只被這道光照亮。按「播放動態」看指令打出來、光繞一圈、6 台儀器依序跑完。按「換到下一頁」看換頁：鏡頭推進螢幕，螢幕裡長出那份報告；按到一半再按一次會從當下折回去。"),
    ("wk", "日常工作款（第一批）", "材料：數字、時間與時程｜中規中矩｜場面一般",
     "原本的媒材是部門週會的進度儀表板（便當格）。題目是每週專案進度總覽。這一版便當格本身就是圖：每一格是一個專案，格子的面積是人天，整格是一條進度條，深綠由左往右填到完成度，進度走過哪個字，那個字就反白。亮綠是本週做的；點線是今天該到的進度，落在點線左邊的補上紅斜線。頁首那條細線是整體的進度條。按「播放動態」看格子落下、填到上週、補上本週，最後只亮要拍板的那一格。按「換到下一頁」看換頁：六個格子變形成甘特圖，每格的點線移到「今天」連成一直線；按到一半再按一次會從當下折回去。"),
    ("cs", "顧問報告（第一批）", "材料：數字、時間與時程｜中規中矩｜場面正式",
     "原本的媒材是顧問公司的報告頁：一頁一張圖，圖就是論證。題目是年度成果與次年規劃。這一版整頁就是那張圖：頁面的寬度是時間（2025 年底到 2027 年底），底邊是 0%，往上是流程自動化率。實心的地是已經做到的，疊在上面的斜線層是明年要墊上去的；每一次墊高的數字與名稱站在那一階的起點，定義與來源寫在地裡面。按「播放動態」看地由左到右一階一階升起來。按「換到下一頁」看換頁：鏡頭沿著時間推進 2027 年，三層拉開；按到一半再按一次會從當下折回去。"),
    ("as", "ASCII 字元畫（第四版，濃淡畫法）", "材料：架構與組成、數字｜帶點創意｜場面一般",
     "深色底，字當墨點，用疏密與深淺做出光影。每個字是一顆粒子：捲到這一頁時，筆電從滿頁的塵點聚攏出來。冰藍的鍵底下是第二代改過的零件。風扇在轉、整台慢慢擺動，可以用手拖著轉；游標移到哪裡，光就偏向哪裡。按「播放動態」會重新聚攏、變形成內部（白色點線框是上一代主機板的範圍）、三個零件依序亮起、再變形回來。按「換到下一頁」看換頁：這一頁的字流過去，組成下一頁的三個大數字。建議用電腦看。"),
    ("px", "8bit 像素（標竿頁）", "材料：時間與時程、流程步驟、數字｜創意為主｜場面輕鬆",
     "照像素畫的講究重做，並依獨立審查的意見修過：整頁同一種像素格、限定色盤、像素字；結果跟著主角走到才出現。"),
    ("tm", "終端機畫面（照標竿重做）", "材料：流程步驟、數字｜帶點創意｜場面輕鬆",
     "原本的媒材是終端機的分割畫面。左欄是問題、右欄是解法，四格各跑一行指令，底下是輸出，最後一列反白的是結論；最底下是狀態列。指令一個字一個字打，輸出一行一行印。已依獨立審查的意見修過。"),
    ("hd", "手繪・視覺筆記（較早的試作）", "材料：文字與觀點、人物與團隊、流程步驟｜帶點創意｜場面輕鬆",
     "原本的媒材是開會時的視覺筆記。主圖像是九天排成一排的格子，被拿掉的天用紅筆打叉，剩下五天。每一組上下對齊：聽到的話、被拿掉的天、做的決定與待辦。線與數字是手畫的，字是手寫的；先寫字再畫框，最後才劃螢光筆、圈目標。已依獨立審查的意見重做。"),
    ("px0", "8bit 像素（重做前）", "只供比較，靜止截圖",
     "第一版。同一個題目，可以跟最上面那張對照。"),
    ("ex3", "拆解製圖：3D 拆解模型＋選配外掛", "外掛：瀏覽器裡的真 3D（three.js）｜沒載入時退回下一張的平面等角圖",
     "同一頁內容接上選配外掛。模型可以拖曳轉動，按鈕可以合起來再拆開。沒有網路或開不了 3D 時，顯示的就是基本做法。還沒有照標竿重做。"),
    ("ex", "拆解製圖：3D 拆解模型", "材料：架構與組成、流程步驟｜帶點創意｜場面一般",
     "原本的媒材是產品的拆解圖。一個東西一層一層浮開，每層拉一條引線標出名稱與規格。還沒有照標竿重做。"),
    ("sp", "皮影戲", "材料：人物與團隊、文字與觀點｜創意為主｜場面輕鬆",
     "原本的媒材是廟口戲台。橫批是標題，兩側對聯是雙方的立場，布幕演這一幕，燈籠是幕次。還沒有照標竿重做。"),
    ("bk", "書卷刻本", "材料：文字與觀點｜創意為主｜場面正式",
     "原本的媒材是古籍刻本。大字是原文，雙行小字是字義，上方紅字是讀法，由右往左讀。還沒有照標竿重做。"),
]

HEAD = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>招牌頁試作</title>
<meta name="claude:search" content="簡報風格庫的招牌頁試作。每個風格成員各一張 16:9 簡報頁，例如 Apple 發表會的暗場發光螢幕、日常工作款的週進度便當格、顧問報告的瀑布圖、3D 拆解模型、ASCII 字元圖、終端機畫面、8bit 像素的遊戲畫面、皮影戲的廟口戲台、書卷刻本的古籍版面，骨架都從原本的媒材長出來。每張可以按鈕播放進場動態。像一份風格樣張。">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;700;900&family=Noto+Serif+TC:wght@700;900&family=Press+Start+2P&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
/* 版面：手機單欄；每款一段，說明在上、16:9 舞台在下，舞台依寬度等比縮放 */
:root{--bg:#F2F4F6;--card:#FFFFFF;--ink:#14181D;--sub:#4A5562;--line:#D5DBE2;--accent:#0B5C7A;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#12161B;--card:#1B2129;--ink:#ECEFF2;--sub:#A9B4C0;--line:#2E3742;--accent:#6CC4E3;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#12161B;--card:#1B2129;--ink:#ECEFF2;--sub:#A9B4C0;--line:#2E3742;--accent:#6CC4E3;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:400 16px/1.65 "Noto Sans TC",system-ui,-apple-system,"PingFang TC","Microsoft JhengHei",sans-serif}
main{max-width:1280px;margin:0 auto;padding:24px 16px 64px}
h1,h2{text-wrap:balance;margin:0}
h1{font-size:28px;font-weight:900;line-height:1.3}
.lead{margin:10px 0 0;color:var(--sub);max-width:42em}
.trial{margin-top:36px;padding-top:20px;border-top:2px solid var(--ink)}
.trial h2{font-size:23px;font-weight:900}
.trial h2 small{font-size:14px;font-weight:700;color:var(--accent);margin-left:10px}
.trial>p{margin:6px 0 12px;color:var(--sub);max-width:42em}
.shell{position:relative;aspect-ratio:16/9;width:100%;overflow:hidden;background:#000;border-radius:6px}
.scale{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0}
.ctl{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-top:10px}
.ctl .st{font-size:14.5px;color:var(--sub)}
.ctl button{font:inherit;font-weight:700;font-size:15px;padding:8px 16px;border:1px solid var(--accent);border-radius:999px;background:var(--accent);color:var(--bg);cursor:pointer}
.ctl button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style>
</head>
<body>
<main>
<h1>招牌頁試作：每一張的骨架都從原本的媒材長出來</h1>
<p class="lead">每張是一頁 16:9 簡報，內容是虛構的示範。畫面先顯示完成的樣子，按「播放動態」看進場順序。手機橫放看比較清楚。前面幾張是照標竿做法做的，後面標了「還沒有照標竿重做」的是先前的版本。</p>
"""

SECTION = """
<section class="trial" id="t-{key}">
  <h2>{name}<small>{tags}</small></h2>
  <p>{how}</p>
  <div class="shell"><div class="scale">
{body}
  </div></div>
  <div class="ctl"><button type="button" id="play-{key}" data-play="t-{key}">播放動態</button>{extra}</div>
</section>
"""

TAIL = """
<script>
(function(){
  function fit(){
    document.querySelectorAll('.shell').forEach(function(s){
      s.querySelector('.scale').style.transform = 'scale(' + (s.clientWidth / 1920) + ')';
    });
  }
  fit();
  window.addEventListener('resize', fit);
  if (window.ResizeObserver) { var ro = new ResizeObserver(fit); document.querySelectorAll('.shell').forEach(function(s){ ro.observe(s); }); }
  document.querySelectorAll('[data-play]').forEach(function(b){
    b.addEventListener('click', function(){
      var sc = document.getElementById(b.dataset.play).querySelector('.scale');
      sc.classList.remove('play');
      void sc.offsetWidth;
      sc.classList.add('play');
    });
  });
})();
</script>
</main>
</body>
</html>
"""

def main():
    import sys
    inline = "--inline" in sys.argv
    parts = [HEAD]
    for key, name, tags, how in TRIALS:
        body = (HERE / f"{key}.html").read_text(encoding="utf-8")
        parts.append(SECTION.format(key=key, name=name, tags=tags, how=how, body=body, extra=EXTRA.get(key, "")))
    if inline:
        lib = (HERE / PLUGIN_FILE).read_text(encoding="utf-8")
        assert "</script" not in lib
        plugin = "<script>\n" + lib + "\n</script>\n<script>window.__ex3init && window.__ex3init();</script>\n"
    else:
        plugin = f'<script src="{PLUGIN_CDN}" async onload="window.__ex3init && window.__ex3init()" onerror="window.__ex3fail && window.__ex3fail()"></script>\n'
    parts.append(TAIL.replace("</main>", plugin + "</main>"))
    out = "index-offline.html" if inline else "index.html"
    (HERE / out).write_text("".join(parts), encoding="utf-8")
    print("built", len(TRIALS), out)

if __name__ == "__main__":
    main()
