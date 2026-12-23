"""審閱頁：v5.6.0 補的四個缺口。圖讀 examples/v56-shared-camera/film。用法：python3 build_four.py <輸出檔> <示範頁網址>"""
import base64, sys
from pathlib import Path
E = Path(__file__).resolve().parents[2] / 'examples/v56-shared-camera/film'; OUT, DEMO = sys.argv[1:3]
img = lambda i: 'data:image/jpeg;base64,' + base64.b64encode((E / f'{i}.jpg').read_bytes()).decode()
fig = lambda i, c: f'<figure><img src="{img(i)}" alt="{c}"><figcaption>{c}</figcaption></figure>'
li = lambda xs: '<ul>' + ''.join(f'<li>{x}</li>' for x in xs) + '</ul>'
def block(k, title, was, now, mine, pic=''):
    return f'<section id="{k}"><h2>{title}</h2>{pic}<div class="two"><div><h3>原本</h3><p>{was}</p></div><div><h3>現在</h3><p>{now}</p></div></div><div class="me"><h3>我先決定的，等你看過才算數</h3>{li(mine)}</div></section>'
html = f'''<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>技能補的四個缺口</title><meta name="claude:search" content="簡報技能 v5.6.0 補上四個缺口的審閱頁：同一台鏡頭換頁、角色停著的小動作、字型和圖包進檔案、只組樣張。每一項寫原本、現在、還沒定案的地方，附連續畫面和示範連結。深藍標題帶、白底。"><style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#070f26);--ink:light-dark(#14203c,#e9edf7);--sub:light-dark(#4b5670,#aeb8d0);--ln:light-dark(#d5dae6,#2a3556);--p:light-dark(#f1f3f8,#101b3a);--ac:light-dark(#c20d4f,#ff6b9d)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.7 "PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif;overflow-x:clip}}
header{{background:#0b1f4b;color:#fff;padding:30px 0 34px}}.w{{max-width:1080px;margin:auto;padding-inline:16px}}h1{{font-size:34px;line-height:1.2;margin:0 0 16px}}
h2{{font-size:28px;line-height:1.25;margin:0 0 14px}}h3{{font-size:19px;margin:0 0 4px}}p{{margin:0}}ul{{margin:4px 0 0;padding-left:1.2em}}li{{margin:5px 0}}
section{{padding:40px 0;border-bottom:1px solid var(--ln)}}section:last-child{{border:0}}
.film{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}}figure{{margin:0}}img{{width:100%;display:block;border-radius:6px}}figcaption{{font-size:15px;color:inherit;opacity:.85;margin-top:4px}}@media(max-width:640px){{.film{{grid-template-columns:1fr 1fr}}}}
.go{{display:block;text-align:center;background:#e0115f;color:#fff;font-weight:700;font-size:19px;text-decoration:none;padding:14px 18px;border-radius:10px;margin-top:20px}}.go:focus-visible{{outline:3px solid #fff;outline-offset:3px}}
.two{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:12px 32px}}.me{{background:var(--p);border-radius:10px;padding:14px 18px;margin-top:18px}}
.lim{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px 20px;margin:0 0 18px}}.lim b{{display:block;font-size:30px;line-height:1.2;color:var(--ac)}}
</style></head><body><header><div class="w"><h1>技能補的四個缺口</h1><div class="film">{fig(1,'第 1 頁')}{fig(2,'鏡頭往下走')}{fig(3,'走進盆子裡')}{fig(4,'第 2 頁')}</div><a class="go" href="{DEMO}">打開示範，左右滑換頁看看</a></div></header><main class="w">
{block('camera','同一台鏡頭的換頁','只能淡入、推進或變形。上次「潛到水底」是那份投影片自己寫的程式，換一份就要重寫。','兩頁標出場景裡的同一個點，鏡頭就從上一頁停的地方接著走，上下左右、斜的都可以。往回翻走原路，按到一半往回會從當下折回去。',['走一次預設 1.8 秒，每一頁可以改。','鏡頭在走的時候，字先讓開，快到了才出現。','檢查程式會拿兩頁的畫面比對，差太多就不過。'],f'<div class="film" style="margin-bottom:18px">{fig(4,"第 2 頁")}{fig(5,"往右上走")}{fig(6,"經過盆子")}{fig(7,"第 3 頁")}</div>')}
{block('idle','停著的時候，角色可以動一點點','插畫規則要主角停著也會動，檢查程式卻一看到就判不過，兩邊打架。','角色的小動作可以留，但要標記，而且每一個都會量。沒標的、超過上限的，一樣不過。',['上面這些數字是我從你定案的那 5 頁量出來訂的。','只給插畫風格用；其他風格用了會跳提醒。'],'<div class="lim"><div><b>2 處</b>一頁最多幾個地方在動</div><div><b>2 秒</b>一輪至少這麼久</div><div><b>48px</b>最多移動大約一個字寬</div><div><b>0 個字</b>字不能跟著動</div></div>')}
{block('embed','字型和圖自動包進檔案','字型連到外面的網站抓，連不上就會默默換成別的字。樣式裡的圖也要自己處理。','組裝時只留用到的字，跟圖一起包進同一個檔案。你那 5 頁重組後是 1.1 MB，沒有外連字型。',['抓不到字型時會列出是哪一個，並且算失敗，不會默默換字。','先從 npm 找字型，找不到才去 Google Fonts。'])}
{block('only','可以只組樣張','只做好前兩頁時，檢查會因為「章節不夠」擋下來，只能強制跳過。','可以指定只組哪幾頁，不查章節數和必現詞；選到的頁照樣檢查。',['樣張存成另一個檔案，不會蓋掉正式的那一份。'])}
<section id="small"><h2>順手補的</h2>{li(['傳給人自己看的投影片，最小 46px、內文 56–62px，手機橫放讀得到。','兩張表單合併時，先用白話列每一頁和一張草圖給你選，選完才寫詳細規格。','開頭丟出的每個問題，後面都要有一頁回答。','備註會跟著檔案出去，範本加了提醒；禁用詞連備註一起查。','封面的規格也會檢查；必現詞只對到一部分時會提醒。','自己畫的零件，名字要加前綴，免得被塗上整頁的底色。'])}</section>
<section id="test"><h2>怎麼測的</h2>{li(['你定案的 5 頁用新技能重組：靜止畫面跟定案版每一頁都一樣，換頁改用新的鏡頭。檢查 0 錯誤。','舊的回歸測試和新的三頁示範，都用解壓出來的技能包跑過，0 錯誤。','故意弄壞的版本（動太快、字在動、兩頁接不起來、字型不存在）檢查程式都抓得到。','另外修好兩個舊錯：換頁到一半往回翻，那一頁的按鈕會點不到；範本裡「最小字級」寫錯位置，照著填不會生效。'])}<div class="me"><h3>沒有驗到的</h3>{li(['iPhone 的 Safari 沒有自動測過，要請你滑示範頁看看。','從 Google Fonts 抓字型這條路，這裡的網路連不上，沒有實際跑過。','沒有派獨立審查。'])}</div></section>
</main></body></html>'''
Path(OUT).write_text(html); print(len(html) // 1024, 'KB')
