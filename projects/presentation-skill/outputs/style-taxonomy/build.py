#!/usr/bin/env python3
"""產生風格分類牆 index.html。資料在 SHELVES；改完執行 python3 build.py。"""
import html
import pathlib

# 每一筆：名稱、圖檔（可多張）、原本的位置、原本的媒材、天生講法、該長的骨架、現有圖、最容易撞誰與怎麼分
SHELVES = [
    ("工作文件", "紙上談事：狀態、論證、規格、構想", [
        ("日常工作款", ["workday"], "原本是獨立一款", "工作看板",
         "一眼掃完狀態，有問題的那一格自己跳出來。",
         "便當格狀態卡，例外用顏色頂出來。",
         "已經照這個做。", "8bit 像素：日常工作款是正經的看板，8bit 把進度變成遊戲。"),
        ("顧問報告", ["counsel"], "原本是獨立一款", "財經雜誌的圖表頁",
         "一張圖證明一句話。",
         "一張大比例圖當主角，差距直接標在圖上。",
         "已經照這個做。", "日常工作款：它做論證，日常工作款看狀態。"),
        ("拆解製圖", ["sketch"], "素描（原本是插畫場景的畫風）與新增的工程藍圖合併成一款", "設計手稿與工程圖紙",
         "把一個東西拆開，或把很多元件接起來，每個零件都標得清清楚楚。",
         "一個主體拆解或接線，引線標註每個零件，圖框標題欄記版次。畫法可換：鉛筆手稿、藍圖線稿、3D 拆解模型、ASCII 字元圖。",
         "只有鉛筆手稿一種，仍套共用的標題與總結。", "積木構成：製圖是精確的零件與接線，積木是概略的層級。"),
    ]),
    ("舞台與銀幕", "有人在看的演出：揭曉、對戲、連續動作、現場", [
        ("Apple 發表", ["apple"], "原本是獨立一款", "產品發表會",
         "一次只揭曉一件事。",
         "暗場、一個發光的主角、極少的字。",
         "已經照這個做。", "年輕潮流：Apple 是安靜的揭曉，潮流是大聲的口號。"),
        ("皮影戲", ["shadow"], "原本是插畫場景的畫風", "戲台",
         "廟口的一齣戲：主角遇到對手，有衝突、有轉折。",
         "一幕一景，角色從兩側進場對戲，幕起幕落換場。",
         "三個戲偶排排站，上面仍是三點條列，沒有戲。", "復古卡通：皮影戲講角色關係，卡通講接下來發生什麼。"),
        ("復古卡通", ["retro-cartoon"], "原本是插畫場景的畫風", "1930 年代的動畫片",
         "連續動作：一格接一格。",
         "片頭卡開場，膠片格連播，圓形收場。",
         "有膠片格，但上方又重複了一排時間條列。", "皮影戲：卡通講過程，皮影戲講角色。"),
        ("攝影雜誌", ["photo"], "原本是獨立一款", "電影劇照與紀實攝影",
         "一張照片就說完，字只是字幕。",
         "滿版照片、寬銀幕黑邊、片名卡、字幕條。",
         "方向對。照片是程式模擬的，換成真照片才成立。", "畫作類：照片的力量是「真的發生過」。"),
    ]),
    ("古文明的壁面與書頁", "刻在牆上、寫在書裡的講法", [
        ("埃及壁畫", ["egypt"], "原本是插畫場景的畫風", "墓室壁畫",
         "一層一層的階層：人物畫得多大，代表地位多高。",
         "一層一個層級，負責的人畫大，名字框在王名圈裡。",
         "橫帶有了，但每帶左邊仍是共用條列，人物大小沒用上。", "積木構成：埃及講人的階層與誰負責，積木講東西怎麼疊。"),
        ("漢畫像石拓片", ["han"], "原本是插畫場景的畫風", "石刻拓片",
         "黑白剪影的車馬出行，一路向前。",
         "一條不斷開的橫向長卷，站名寫在榜題裡。",
         "已接近，四格可以連成不斷的一條。", "埃及壁畫：漢拓是一條路，埃及是一層層。"),
        ("瑪雅抄本", ["maya"], "原本是插畫場景的畫風", "摺頁曆書",
         "它本來就是曆書：週期與計數。",
         "摺頁曆表，一格一期，用點槓數字計數。",
         "四欄有了，但當成一般分欄用，曆表的感覺不強。", "在地懷舊：瑪雅是循環的週期表，懷舊是一張張撕掉的日子。"),
        ("山洞岩畫", ["cave"], "原本是插畫場景的畫風", "岩壁",
         "沒有框的群像：一群人一起做一件事。",
         "散點分布、圍著一個中心，手印當成員簽名。",
         "已接近。", "紙黏土：岩畫是一群人一起做一件事，黏土是一個一個介紹。"),
        ("書卷刻本", ["scroll"], "原本是獨立一款", "古籍刻本",
         "正文、夾註、眉批三層：原文與解讀並列。",
         "直排大字正文，雙行小字夾註，天頭眉批，朱筆圈點。",
         "版框與直排有了；左半仍是橫排標題加條列，註解層次沒用上。", "黑白水墨：刻本的主角是文字，水墨的主角是畫面。"),
    ]),
    ("畫作", "整頁是一幅畫", [
        ("黑白水墨", ["ink-mono"], "原本是水彩水墨的變體", "山水長卷",
         "留白與遠近：近的清楚，遠的朦朧。",
         "長卷由近到遠，大片留白，題款與一方朱印。",
         "畫的是地圖路線，留白與遠近沒用上。", "梵谷筆觸：水墨是靜的留白，梵谷是動的筆觸。"),
        ("彩色水彩", ["ink-watercolor"], "原本是水彩水墨的變體", "旅行速寫本",
         "暈染：顏色互相滲開，邊界是柔的。",
         "速寫本跨頁，色塊交融表示過渡，手寫旁註。",
         "與水墨是同一張地圖，只換了顏料。", "浮世繪：水彩是隨手的旅行速寫，浮世繪是成套的名所版畫。"),
        ("梵谷筆觸（含厚油彩）", ["vangogh", "ink-oil"], "原本是插畫場景的畫風；厚油彩原本是水彩水墨的變體", "厚塗油畫",
         "筆觸有方向，整片畫面在流動。",
         "筆觸的流向把視線捲到唯一的焦點。",
         "畫只當背景，字寫在一塊壓暗的板上，流向沒有帶視線。", "吶喊：梵谷是往上的能量，吶喊是壓下來的不安。"),
        ("吶喊", ["scream"], "原本是插畫場景的畫風", "表現主義油畫",
         "把一個痛點喊出來：扭曲的世界對著一張臉。",
         "一個主角面對壓力，波動的線條就是壓力來源，全頁只講這一個痛點。",
         "已接近；木牌上仍是共用條列。", "梵谷筆觸：吶喊喊出痛點，梵谷畫出願景。"),
        ("浮世繪", ["ukiyoe"], "原本是插畫場景的畫風", "木刻版畫的名所系列",
         "一頁一景，同一個主題看很多次。",
         "大前景、小主體的斜向構圖，直式題簽寫景名，系列編號。",
         "版畫被一塊題箋蓋掉一半。", "黑白水墨：浮世繪是平塗硬邊與系列，水墨是暈開的留白。"),
    ]),
    ("印刷與街頭", "印出來、掛出來給路人看的", [
        ("孔版小誌", ["riso"], "原本是獨立一款", "孔版印刷的小誌",
         "兩個色版疊印，重疊的地方變成第三色。",
         "小誌跨頁拼貼，兩色各代表一件事，重疊處就是交集。",
         "排成大字海報，跟年輕潮流撞在一起。", "年輕潮流：小誌是翻著看的拼貼，潮流是一眼喊出來的口號。"),
        ("年輕潮流", ["trend"], "原本是獨立一款", "街頭海報與貼紙",
         "一句口號喊出來。",
         "口號佔滿版面，貼紙與爆炸標補充。",
         "方向對，口號還可以更大。", "孔版小誌：潮流是對外喊，小誌是自己人翻。"),
        ("在地懷舊", ["heritage"], "原本是獨立一款", "老招牌與撕頁日曆",
         "日子一張一張撕掉：時間摸得到。",
         "撕頁日曆當時間軸，招牌字當標題，票根當佐證。",
         "日曆只當右邊的裝飾，年表仍是一般卡片。", "瑪雅抄本：懷舊是直線流逝的年代，瑪雅是循環的週期。"),
        ("霓虹", ["neon"], "原本是插畫場景的畫風", "夜市與酒吧的招牌",
         "燈有亮有暗：開了沒，一眼就知道。",
         "一面招牌牆，亮的是已啟用，暗的是還沒開，閃的是要注意。",
         "套紙黏土版的三人站位，只把線條換成燈管。", "8bit 像素：霓虹看開與關，8bit 看闖到第幾關。"),
        ("摩登金", ["deco"], "原本是獨立一款", "裝飾藝術的劇院與獎座",
         "加冕：一頁只榮耀一個名字。",
         "中軸對稱、放射光芒、階梯台座分名次。",
         "已經照這個做。", "書卷刻本：摩登金是慶賀，刻本是研讀。"),
    ]),
    ("手作與玩具", "用手做出來、拿來玩的", [
        ("紙黏土", ["clay"], "原本是插畫場景的畫風", "定格動畫的微縮場景",
         "捏出一個個有表情的小角色與小物件。",
         "一個微縮的小世界，角色各站在自己的位置，一個一個介紹。",
         "已接近。", "山洞岩畫：黏土把每個角色介紹清楚，岩畫看的是整群人。"),
        ("兒童手繪", ["crayon"], "原本是插畫場景的畫風", "小孩的蠟筆畫",
         "用孩子的話只講一件事：最重要的畫最大，不管比例。",
         "一張圖畫紙，重要的畫最大，歪歪的手寫標籤。",
         "沒用到「重要的畫最大」。", "Apple 發表：兩款都只講一件事；兒童畫天真直白，Apple 是舞台揭曉。"),
        ("手繪", ["hand"], "原本是插畫場景的畫風", "開會時的視覺筆記",
         "邊想邊畫：箭頭、圈起來、打星號。",
         "一頁筆記，想法之間用箭頭連，重點圈起來。",
         "套紙黏土版的三人站位。", "孔版小誌：手繪是一個人的推理過程，小誌是拼貼好的成品。"),
        ("積木構成", ["blocks-2d", "blocks-wood", "blocks-plastic"], "原本是獨立一款（2D 幾何、3D 霧面木、3D 亮面塑膠三種材質）", "積木與包浩斯構成",
         "拼起來、拆開來：誰疊在誰上面。",
         "積木本身就是圖：堆疊是層級，咬合是依賴，缺一塊是缺口。",
         "積木只是右邊的插圖，下面仍是三欄色塊文字。", "拆解製圖：積木是概略的層級，製圖是精確的零件。"),
        ("8bit 像素", ["pixel"], "原本是插畫場景的畫風", "老遊戲的畫面",
         "闖關：有血條、分數、關卡。",
         "關卡地圖當流程，血條與分數當指標，對話框當說明。",
         "有台階與對話框，還沒有分數與進度。", "日常工作款：8bit 把進度變成闖關，日常工作款是正經的看板。"),
    ]),
]

# 每款三個標籤：最會講什麼、給人的感覺、用在什麼場合（第一版，待使用者確認）
TAGS = {
    "日常工作款": ("狀態與進度", "嚴謹專業", "進度匯報"),
    "顧問報告": ("數字與論證", "嚴謹專業", "提案決策"),
    "拆解製圖": ("結構與組成", "嚴謹專業", "技術說明"),
    "Apple 發表": ("一個主張", "俐落現代", "產品發表"),
    "皮影戲": ("人與角色", "熱鬧玩心", "提案決策"),
    "復古卡通": ("流程與步驟", "熱鬧玩心", "教學分享"),
    "攝影雜誌": ("現場與地方", "強烈震撼", "成果回顧"),
    "埃及壁畫": ("結構與組成", "古老神秘", "技術說明"),
    "漢畫像石拓片": ("流程與步驟", "古老神秘", "教學分享"),
    "瑪雅抄本": ("時間與歷程", "古老神秘", "進度匯報"),
    "山洞岩畫": ("人與角色", "古老神秘", "成果回顧"),
    "書卷刻本": ("文本與想法", "莊重典雅", "人文故事"),
    "黑白水墨": ("感受與理念", "莊重典雅", "人文故事"),
    "彩色水彩": ("現場與地方", "溫暖親切", "人文故事"),
    "梵谷筆觸（含厚油彩）": ("感受與理念", "強烈震撼", "人文故事"),
    "吶喊": ("一個主張", "強烈震撼", "提案決策"),
    "浮世繪": ("現場與地方", "莊重典雅", "人文故事"),
    "孔版小誌": ("文本與想法", "熱鬧玩心", "宣傳招募"),
    "年輕潮流": ("一個主張", "熱鬧玩心", "宣傳招募"),
    "在地懷舊": ("時間與歷程", "溫暖親切", "成果回顧"),
    "霓虹": ("狀態與進度", "俐落現代", "產品發表"),
    "摩登金": ("人與角色", "莊重典雅", "活動典禮"),
    "紙黏土": ("人與角色", "溫暖親切", "教學分享"),
    "兒童手繪": ("一個主張", "溫暖親切", "教學分享"),
    "手繪": ("文本與想法", "溫暖親切", "教學分享"),
    "積木構成": ("結構與組成", "俐落現代", "技術說明"),
    "8bit 像素": ("狀態與進度", "熱鬧玩心", "進度匯報"),
}
VIEWS = [
    ("occ", "報告類型", ["進度匯報", "成果回顧", "提案決策", "技術說明", "產品發表", "教學分享", "活動典禮", "宣傳招募", "人文故事"]),
    ("tell", "最會講什麼", ["狀態與進度", "數字與論證", "結構與組成", "流程與步驟", "時間與歷程", "人與角色", "一個主張", "現場與地方", "感受與理念", "文本與想法"]),
    ("feel", "給人的感覺", ["嚴謹專業", "俐落現代", "莊重典雅", "古老神秘", "溫暖親切", "熱鬧玩心", "強烈震撼"]),
]
IDX = {"tell": 0, "feel": 1, "occ": 2}

# 次要類型：這個成員也用得上的報告類型（主要類型在 TAGS 第三欄）
SECOND = {
    "日常工作款": ["提案決策"], "8bit 像素": ["教學分享"], "瑪雅抄本": ["教學分享"],
    "攝影雜誌": ["活動典禮"], "在地懷舊": ["人文故事", "活動典禮"], "山洞岩畫": ["活動典禮"],
    "顧問報告": ["成果回顧"], "吶喊": ["人文故事"], "皮影戲": ["教學分享", "活動典禮"],
    "拆解製圖": ["產品發表", "教學分享"], "積木構成": ["教學分享"], "埃及壁畫": ["教學分享"],
    "Apple 發表": ["提案決策"], "霓虹": ["宣傳招募", "進度匯報"],
    "紙黏土": ["產品發表"], "手繪": ["技術說明"], "兒童手繪": ["宣傳招募"], "復古卡通": ["活動典禮"],
    "漢畫像石拓片": ["進度匯報", "技術說明"],
    "摩登金": ["成果回顧"], "年輕潮流": ["產品發表"], "孔版小誌": ["教學分享"],
    "書卷刻本": ["教學分享"], "黑白水墨": ["成果回顧"], "彩色水彩": ["成果回顧"], "浮世繪": ["產品發表"],
    "梵谷筆觸（含厚油彩）": ["提案決策"],
}
# 每種報告類型的目的與例子
TYPE_DESC = {
    "進度匯報": "讓人知道走到哪、卡在哪。週報、例會、專案追蹤。",
    "成果回顧": "讓人記得做成了什麼。年度、季度、結案、週年。",
    "提案決策": "讓人做決定。方案比較、預算、策略、議題討論。",
    "技術說明": "讓懂的人查得到細節。架構審查、設計提案、事故複盤。",
    "產品發表": "讓人想用。新品、工具、功能介紹。",
    "教學分享": "讓人學會。訓練、新人引導、經驗分享、科普。",
    "活動典禮": "讓場子有氣氛。開場、頒獎、尾牙。",
    "宣傳招募": "讓人想加入。行銷、社群、校園招募。",
    "人文故事": "讓人有感受。文化講座、品牌故事、旅遊。",
}

HEAD = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>風格分類牆</title>
<meta name="claude:search" content="簡報風格庫的分類牆。把 27 款簡報風格逐一列出：現有的意象圖、它原本的媒材、天生擅長怎麼講事情、骨架該長什麼樣、現有圖哪裡沒發揮、最容易跟哪一款撞。用來討論每款風格的獨特性格，預設按常見的報告類型分組，像一份逐款檢討的風格圖鑑。">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>
/* 版面：手機單欄往下捲；上方切換分組方式，每款一張卡：圖在上、標籤與五行說明在下 */
:root{--bg:#F2F4F6;--card:#FFFFFF;--ink:#14181D;--sub:#4A5562;--line:#D5DBE2;--accent:#0B5C7A;--gap:#9A5B00;--gapbg:#FFF1D6;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#12161B;--card:#1B2129;--ink:#ECEFF2;--sub:#A9B4C0;--line:#2E3742;--accent:#6CC4E3;--gap:#F2B95C;--gapbg:#3A2C10;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#12161B;--card:#1B2129;--ink:#ECEFF2;--sub:#A9B4C0;--line:#2E3742;--accent:#6CC4E3;--gap:#F2B95C;--gapbg:#3A2C10;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:400 16px/1.65 "Noto Sans TC",system-ui,-apple-system,"PingFang TC","Microsoft JhengHei",sans-serif}
main{max-width:1180px;margin:0 auto;padding:24px 16px 64px}
h1,h2,h3{text-wrap:balance;margin:0}
img{max-width:100%;height:auto;display:block}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
.top h1{font-size:28px;font-weight:900;line-height:1.3}
.top p{margin:10px 0 0;color:var(--sub);max-width:42em}
.find{margin:20px 0 0;padding:16px;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:8px}
.find b{display:block;font-size:17px;margin-bottom:6px}
.find ul{margin:0;padding-left:1.2em}
.switch{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0;position:sticky;top:0;z-index:5;background:var(--bg);padding:10px 0}
.switch button{font:inherit;font-weight:700;font-size:14.5px;padding:7px 13px;border:1px solid var(--line);border-radius:999px;background:var(--card);color:var(--accent);cursor:pointer}
.switch button[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:var(--bg)}
.switch button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px;padding:0;list-style:none}
.tags li{font-size:12.5px;font-weight:700;line-height:1;padding:5px 8px;border-radius:999px;border:1px solid var(--line);color:var(--sub)}
.shelf .also{font-size:14.5px}
.shelf h2 small{font-size:14px;font-weight:500;color:var(--sub);margin-left:8px}
.shelf{margin-top:40px;padding-top:20px;border-top:2px solid var(--ink)}
.shelf h2{font-size:23px;font-weight:900;line-height:1.3}
.shelf h2 i{font-style:normal;color:var(--accent);margin-right:8px}
.shelf>p{margin:4px 0 0;color:var(--sub)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;margin-top:16px;align-items:start}
.c{background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden}
.c .pics{display:grid;gap:1px;background:var(--line)}
.c .none{padding:28px 16px;border-bottom:1.5px dashed var(--line);color:var(--sub);text-align:center}
.c .body{padding:12px 14px 14px}
.c h3{font-size:19px;font-weight:900}
.c .from{font-size:13px;color:var(--sub);margin:2px 0 10px}
.c dl{margin:0;display:grid;gap:8px}
.c dt{font-size:12.5px;font-weight:700;color:var(--accent);line-height:1.2}
.c dd{margin:2px 0 0;font-size:15px;line-height:1.55}
.c .now dt{color:var(--gap)}
.c .now dd{background:var(--gapbg);border-radius:6px;padding:6px 8px}
</style>
</head>
<body>
<main>
<header class="top">
  <h1>風格分類牆：9 種報告類型，27 個成員</h1>
  <p>每張卡是一款。上面是 repo 裡現有的意象圖，下面寫它原本的媒材天生擅長怎麼講事情、骨架該長什麼樣、現有圖哪裡還沒發揮、最容易跟誰撞。最上層是常見的報告類型；同一類型底下的成員，畫法與骨架各有各的。每個成員另有兩個標籤：最會講什麼、給人的感覺。</p>
  <div class="find">
    <b>這一版依你的決定改了什麼</b>
    <ul>
      <li>每個成員掛一個主要類型，再掛一到兩個次要類型；每種類型底下另外列出「也用得上」的次要成員。</li>
      <li>重新分配了五個成員的主要類型：瑪雅抄本改到進度匯報（曆表做時程），山洞岩畫改到成果回顧（團隊群像），皮影戲改到提案決策（兩方立場的議題），埃及壁畫改到技術說明（分層與權責），霓虹改到產品發表（新服務開張）。</li>
      <li>重新分配後，主要成員最多的類型是 5 個、最少的是活動典禮 1 個；加上次要成員，每種類型至少有 4 個可以選。</li>
      <li>技術說明、產品發表、教學分享三類用「目的」分開：讓懂的人查得到細節、讓人想用、讓人學會。</li>
    </ul>
  </div>
  <div class="switch" role="group" aria-label="分組方式">
__SWITCH__
  </div>
</header>
"""

def esc(s):
    return html.escape(s, quote=True)

def card(first, name, imgs, origin, medium, native, skeleton, now, clash):
    t = TAGS[name]
    lazy = "" if first else ' loading="lazy"'
    if imgs:
        pics = '<div class="pics">' + "".join(
            f'<img src="img/{i}.jpg" alt="{esc(name)}現有的意象圖" width="960" height="540"{lazy}>' for i in imgs) + "</div>"
    else:
        pics = '<div class="none">還沒有圖</div>'
    return f"""    <article class="c" data-tell="{esc(t[0])}" data-feel="{esc(t[1])}" data-occ="{esc(t[2])}">
      {pics}
      <div class="body">
        <h3>{esc(name)}</h3>
        <p class="from">{esc(origin)}</p>
        <ul class="tags"><li>主要：{esc(t[2])}</li><li>次要：{esc("、".join(SECOND[name]))}</li><li>講：{esc(t[0])}</li><li>感覺：{esc(t[1])}</li></ul>
        <dl>
          <div><dt>原本的媒材</dt><dd>{esc(medium)}</dd></div>
          <div><dt>天生擅長的講法</dt><dd>{esc(native)}</dd></div>
          <div><dt>骨架該長的樣子</dt><dd>{esc(skeleton)}</dd></div>
          <div class="now"><dt>現有的圖</dt><dd>{esc(now)}</dd></div>
          <div><dt>最容易撞誰，怎麼分</dt><dd>{esc(clash)}</dd></div>
        </dl>
      </div>
    </article>
"""

SCRIPT = """<script>
(function(){
  var VIEWS = __VIEWS__, DESC = __DESC__, ALSO = __ALSO__;
  var wall = document.getElementById('wall');
  var cards = Array.prototype.slice.call(wall.querySelectorAll('.c'));
  cards.forEach(function(c, i){ c.dataset.i = i; });
  function show(key){
    wall.textContent = '';
    if (key === 'flat') {
      var g = document.createElement('div'); g.className = 'cards'; g.style.marginTop = '24px';
      cards.slice().sort(function(a,b){return a.dataset.i-b.dataset.i;}).forEach(function(c){ g.appendChild(c); });
      wall.appendChild(g);
    } else {
      VIEWS[key].forEach(function(name, n){
        var mine = cards.filter(function(c){ return c.dataset[key] === name; });
        if (!mine.length) return;
        var sec = document.createElement('section'); sec.className = 'shelf';
        var h = document.createElement('h2');
        var i = document.createElement('i'); i.textContent = n + 1;
        var sm = document.createElement('small'); sm.textContent = (key === 'occ' ? '主要成員 ' : '') + mine.length + ' 個';
        h.appendChild(i); h.appendChild(document.createTextNode(name)); h.appendChild(sm);
        sec.appendChild(h);
        if (key === 'occ') {
          var d = document.createElement('p'); d.textContent = DESC[name]; sec.appendChild(d);
          var al = document.createElement('p'); al.className = 'also'; al.textContent = '也用得上（次要）：' + ALSO[name].join('、'); sec.appendChild(al);
        }
        var g = document.createElement('div'); g.className = 'cards';
        mine.forEach(function(c){ g.appendChild(c); });
        sec.appendChild(g); wall.appendChild(sec);
      });
    }
    document.querySelectorAll('.switch button').forEach(function(b){
      b.setAttribute('aria-pressed', b.dataset.view === key ? 'true' : 'false');
    });
  }
  document.querySelectorAll('.switch button').forEach(function(b){
    b.addEventListener('click', function(){ show(b.dataset.view); });
  });
})();
</script>
"""

def main():
    import json
    items = [it for _, _, its in SHELVES for it in its]
    assert {it[0] for it in items} == set(TAGS), "TAGS 與款式清單不一致"
    sw = []
    for i, (key, label, _) in enumerate(VIEWS):
        pressed = "true" if i == 0 else "false"
        sw.append(f'    <button type="button" id="view-{key}" data-view="{key}" aria-pressed="{pressed}">按「{esc(label)}」</button>')
    sw.append('    <button type="button" id="view-flat" data-view="flat" aria-pressed="false">不分組</button>')
    out = ['<div id="wall">\n']
    n = 0
    key, _, groups = VIEWS[0]
    for gi, g in enumerate(groups, 1):
        mine = [it for it in items if TAGS[it[0]][IDX[key]] == g]
        also = "、".join(n2 for n2 in TAGS if g in SECOND[n2])
        out.append(f'<section class="shelf">\n  <h2><i>{gi}</i>{esc(g)}<small>主要成員 {len(mine)} 個</small></h2>\n  <p>{esc(TYPE_DESC[g])}</p>\n  <p class="also">也用得上（次要）：{esc(also)}</p>\n  <div class="cards">\n')
        for it in mine:
            out.append(card(n < 2, *it))
            n += 1
        out.append("  </div>\n</section>\n")
    out.append("</div>\n")
    views = {k: gs for k, _, gs in VIEWS}
    doc = (HEAD.replace("__SWITCH__", "\n".join(sw)) + "".join(out)
           + SCRIPT.replace("__VIEWS__", json.dumps(views, ensure_ascii=False))
                   .replace("__DESC__", json.dumps(TYPE_DESC, ensure_ascii=False))
                   .replace("__ALSO__", json.dumps({g: [n2 for n2 in TAGS if g in SECOND[n2]] for g in TYPE_DESC}, ensure_ascii=False))
           + "</main>\n</body>\n</html>\n")
    pathlib.Path(__file__).with_name("index.html").write_text(doc, encoding="utf-8")
    print("entries", n)

if __name__ == "__main__":
    main()
