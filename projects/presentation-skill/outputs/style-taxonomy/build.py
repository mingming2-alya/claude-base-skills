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
         "已經照這個做。", "顧問報告：它看狀態，顧問報告做論證。"),
        ("顧問報告", ["counsel"], "原本是獨立一款", "財經雜誌的圖表頁",
         "一張圖證明一句話。",
         "一張大比例圖當主角，差距直接標在圖上。",
         "已經照這個做。", "日常工作款：它做論證，日常工作款看狀態。"),
        ("工程藍圖", [], "建議新增", "工程圖紙",
         "每條線都追得到來源；圖框裡有圖號、版次、審核。",
         "圖框與標題欄、節點線路、尺寸標註，版次表當變更紀錄。",
         "還沒有圖。", "素描：藍圖是定案的規格，素描是還在想的構想。"),
        ("素描", ["sketch"], "原本是插畫場景的畫風", "設計手稿",
         "看得到結構線，知道東西是怎麼想出來的。",
         "三視圖、拆解圖、尺寸標註，一張紙只畫一個東西。",
         "已接近，但仍套共用的標題與總結。", "工程藍圖：素描是構想，藍圖是定案。"),
    ]),
    ("舞台與銀幕", "有人在看的演出：揭曉、對戲、連續動作、現場", [
        ("Apple 發表", ["apple"], "原本是獨立一款", "產品發表會",
         "一次只揭曉一件事。",
         "暗場、一個發光的主角、極少的字。",
         "已經照這個做。", "霓虹：Apple 一頁一個主角，霓虹是很多招牌並排。"),
        ("皮影戲", ["shadow"], "原本是插畫場景的畫風", "戲台",
         "角色與衝突：誰對上誰。",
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
         "分層橫帶，人物畫得多大代表地位多高。",
         "一層一個階段，負責的人畫大，名字框在王名圈裡。",
         "橫帶有了，但每帶左邊仍是共用條列，人物大小沒用上。", "漢畫像石拓片：埃及講分層與誰負責，漢拓講一路經過哪些站。"),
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
         "已接近。", "兒童手繪：岩畫講一群人，兒童手繪講一個人眼中的世界。"),
        ("書卷刻本", ["scroll"], "原本是獨立一款", "古籍刻本",
         "正文、夾註、眉批三層：原文與解讀並列。",
         "直排大字正文，雙行小字夾註，天頭眉批，朱筆圈點。",
         "版框與直排有了；左半仍是橫排標題加條列，註解層次沒用上。", "黑白水墨：刻本的主角是文字，水墨的主角是畫面。"),
    ]),
    ("畫作", "整頁是一幅畫", [
        ("黑白水墨", ["ink-mono"], "原本是水彩水墨的變體", "山水長卷",
         "留白與遠近：近的清楚，遠的朦朧。",
         "長卷由近到遠，大片留白，題款與一方朱印。",
         "畫的是地圖路線，留白與遠近沒用上。", "彩色水彩：水墨靠留白，水彩靠顏色交融。"),
        ("彩色水彩", ["ink-watercolor"], "原本是水彩水墨的變體", "旅行速寫本",
         "暈染：顏色互相滲開，邊界是柔的。",
         "速寫本跨頁，色塊交融表示過渡，手寫旁註。",
         "與水墨是同一張地圖，只換了顏料。", "黑白水墨：水彩有顏色與手寫的生活感。"),
        ("梵谷筆觸（含厚油彩）", ["vangogh", "ink-oil"], "原本是插畫場景的畫風；厚油彩原本是水彩水墨的變體", "厚塗油畫",
         "筆觸有方向，整片畫面在流動。",
         "筆觸的流向把視線捲到唯一的焦點。",
         "畫只當背景，字寫在一塊壓暗的板上，流向沒有帶視線。", "吶喊：梵谷是往上的能量，吶喊是壓下來的不安。"),
        ("吶喊", ["scream"], "原本是插畫場景的畫風", "表現主義油畫",
         "扭曲的世界對著一張臉：主觀的感受。",
         "一個主角面對壓力，波動的線條就是壓力來源。",
         "已接近；木牌上仍是共用條列。", "梵谷筆觸：吶喊講痛點，梵谷講願景。"),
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
         "燈有亮有暗。",
         "一面招牌牆，亮的是重點或已啟用，暗的是還沒開。",
         "套紙黏土版的三人站位，只把線條換成燈管。", "Apple 發表：霓虹是很多招牌並排的街景，Apple 只有一個主角。"),
        ("摩登金", ["deco"], "原本是獨立一款", "裝飾藝術的劇院與獎座",
         "加冕：一頁只榮耀一個名字。",
         "中軸對稱、放射光芒、階梯台座分名次。",
         "已經照這個做。", "書卷刻本：摩登金是慶賀，刻本是研讀。"),
    ]),
    ("手作與玩具", "用手做出來、拿來玩的", [
        ("紙黏土", ["clay"], "原本是插畫場景的畫風", "定格動畫的微縮場景",
         "把抽象的事捏成摸得到的小東西。",
         "一個微縮的小世界，內容各住在自己的角落。",
         "已接近。", "兒童手繪：黏土是立體的小世界，兒童畫是平面的一張紙。"),
        ("兒童手繪", ["crayon"], "原本是插畫場景的畫風", "小孩的蠟筆畫",
         "最重要的畫最大，不管比例。",
         "一張圖畫紙，重要的畫最大，歪歪的手寫標籤。",
         "沒用到「重要的畫最大」。", "手繪：兒童畫是孩子眼中的結果，手繪是大人的思考過程。"),
        ("手繪", ["hand"], "原本是插畫場景的畫風", "開會時的視覺筆記",
         "邊想邊畫：箭頭、圈起來、打星號。",
         "一頁筆記，想法之間用箭頭連，重點圈起來。",
         "套紙黏土版的三人站位。", "兒童手繪：手繪有箭頭與推理，兒童畫沒有。"),
        ("積木構成", ["blocks-2d", "blocks-wood", "blocks-plastic"], "原本是獨立一款（2D 幾何、3D 霧面木、3D 亮面塑膠三種材質）", "積木與包浩斯構成",
         "拼起來、拆開來：誰疊在誰上面。",
         "積木本身就是圖：堆疊是層級，咬合是依賴，缺一塊是缺口。",
         "積木只是右邊的插圖，下面仍是三欄色塊文字。", "8bit 像素：積木講結構，8bit 講闖關的進度。"),
        ("8bit 像素", ["pixel"], "原本是插畫場景的畫風", "老遊戲的畫面",
         "闖關：有血條、分數、關卡。",
         "關卡地圖當流程，血條與分數當指標，對話框當說明。",
         "有台階與對話框，還沒有分數與進度。", "積木構成：8bit 會往前走，積木是靜止的結構。"),
    ]),
]

HEAD = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>風格分類牆</title>
<meta name="claude:search" content="簡報風格庫的分類牆。把 28 款簡報風格逐一列出：現有的意象圖、它原本的媒材、天生擅長怎麼講事情、骨架該長什麼樣、現有圖哪裡沒發揮、最容易跟哪一款撞。分成六個書架，用來討論每款風格的獨特性格，像一份逐款檢討的風格圖鑑。">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>
/* 版面：手機單欄往下捲；六個書架，每款一張卡：圖在上、四行說明在下 */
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
.toc{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0;padding:0;list-style:none}
.toc a{display:block;padding:6px 12px;border:1px solid var(--line);border-radius:999px;background:var(--card);color:var(--accent);text-decoration:none;font-weight:700;font-size:14.5px}
.toc a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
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
  <h1>風格分類牆：28 款逐一檢視，每款的骨架從它原本的媒材長出來</h1>
  <p>每張卡是一款。上面是 repo 裡現有的意象圖，下面寫它原本的媒材天生擅長怎麼講事情、骨架該長什麼樣、現有圖哪裡還沒發揮、最容易跟誰撞。</p>
  <div class="find">
    <b>逐款看完後的三件事</b>
    <ul>
      <li>現有圖大多共用同一套「標題、總結、條列」文字層，只換了畫法，所以各款的性格出不來。</li>
      <li>28 款裡，已經照自己媒材在講的有 5 款（日常工作款、顧問報告、Apple 發表、摩登金、攝影雜誌）；其餘都要重畫招牌頁。</li>
      <li>不再分「款」與「畫風」兩層：每一個長相都有自己的骨架。六個書架只是方便找。</li>
    </ul>
  </div>
  <ul class="toc">
__TOC__
  </ul>
</header>
"""

def esc(s):
    return html.escape(s, quote=True)

def card(first, name, imgs, origin, medium, native, skeleton, now, clash):
    lazy = "" if first else ' loading="lazy"'
    if imgs:
        pics = '<div class="pics">' + "".join(
            f'<img src="img/{i}.jpg" alt="{esc(name)}現有的意象圖" width="960" height="540"{lazy}>' for i in imgs) + "</div>"
    else:
        pics = '<div class="none">還沒有圖</div>'
    return f"""    <article class="c">
      {pics}
      <div class="body">
        <h3>{esc(name)}</h3>
        <p class="from">{esc(origin)}</p>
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

def main():
    out = []
    toc = []
    n = 0
    for si, (title, sub, items) in enumerate(SHELVES, 1):
        toc.append(f'    <li><a href="#shelf-{si}">{esc(title)}（{len(items)}）</a></li>')
        out.append(f'<section class="shelf" id="shelf-{si}">\n  <h2><i>{si}</i>{esc(title)}</h2>\n  <p>{esc(sub)}</p>\n  <div class="cards">\n')
        for it in items:
            out.append(card(n < 2, *it))
            n += 1
        out.append("  </div>\n</section>\n")
    doc = HEAD.replace("__TOC__", "\n".join(toc)) + "".join(out) + "</main>\n</body>\n</html>\n"
    pathlib.Path(__file__).with_name("index.html").write_text(doc, encoding="utf-8")
    print("entries", n)

if __name__ == "__main__":
    main()
