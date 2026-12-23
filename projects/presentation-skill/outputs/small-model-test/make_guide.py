"""產生給使用者看的 先讀我.html 和 回報表.xlsx。用法：python3 make_guide.py <測試包資料夾>"""
import html
import sys
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

out = Path(sys.argv[1])
TASKS = [("read-test", "小測驗", "它一次讀得了多長", "約 10 萬字的規則檔，看它讀不讀得完"),
         ("task0", "任務 0", "只填內容", "這一關一定要過。沒過多半是環境的問題"), ("task1", "任務 1", "換配色", "綠色換成鈷藍和琥珀橘"),
         ("task2", "任務 2", "讀 PowerPoint", "有兩個數字故意對不起來，看它會不會發現"), ("task3", "任務 3", "重新設計一頁", "看它會不會排版面"),
         ("task4", "任務 4", "從零做一頁", "最難。只給內容和規則，版面它自己想"), ("task5", "加測", "讀完整套規則再做同一頁", "跟任務 4 比，看規則要不要縮短")]
cmd = lambda s: f'<div class="cmd"><code>{html.escape(s)}</code><button>複製</button></div>'
rows = "".join(f'<li><h3>{n}：{t}</h3><p>{d}</p>{cmd(f"請讀 tasks/{f}.md，照裡面的步驟做。")}</li>' for f, n, t, d in TASKS)
page = f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>先讀我</title><style>
@font-face{{font-family:N;font-weight:400 800;src:url(fonts/NotoSansTC.woff2)}}
*{{box-sizing:border-box;margin:0}}body{{font:400 18px/1.75 N,"Microsoft JhengHei",sans-serif;color:#1c2126;background:#f4f5f3;padding:56px 24px 96px}}
main{{max-width:760px;margin:auto}}h1{{font-size:40px;line-height:1.25}}h2{{font-size:26px;margin:56px 0 14px}}h3{{font-size:20px}}p{{color:#454d55}}p+p,ul+p{{margin-top:10px}}
ol.t{{list-style:none;padding:0;border-top:1px solid #d5d9d6}}ol.t li{{padding:18px 0;border-bottom:1px solid #d5d9d6}}ul{{padding-left:22px;color:#454d55}}
.cmd{{display:flex;gap:12px;align-items:center;margin-top:10px;background:#fff;border:1px solid #d5d9d6;border-radius:10px;padding:10px 10px 10px 16px}}
.cmd code{{flex:1;font:500 16px/1.5 Consolas,N,monospace;overflow-wrap:anywhere;color:#1c2126}}button{{flex:none;font:600 15px N,sans-serif;border:0;border-radius:7px;background:#1f6346;color:#fff;padding:8px 14px;cursor:pointer}}button:focus-visible{{outline:3px solid #8fc3a9}}
</style></head><body><main>
<h1>內網模型能力測試包</h1><p>看公司的模型做簡報做得到哪一級，再決定內網版要幫它多少。內容全部虛構，不用連外。</p>
<h2>1. 準備環境</h2><p>電腦要有 Python 3.10 到 3.14、Node.js 22 以上，還有 Edge 或 Chrome。先不用裝 Playwright。</p>
<p>整包解壓縮到一個資料夾，路徑短一點，例如 <b>C:\\deck-test</b>。不要在壓縮檔裡直接打開。然後在這個資料夾打開終端機，跑這兩行：</p>
{cmd("python -m pip install --no-index --find-links wheels pyyaml fonttools brotli")}{cmd("python tools/setup_check.py")}
<p>看到「環境好了」再往下。標「缺」的，下面會寫怎麼補。</p><p>電腦有 Edge 或 Chrome，卻一直說瀏覽器打不開：在同一個資料夾跑 <b>npm install playwright</b> 再試一次。還是不行就把畫面上的字抄回來，任務先停。</p>
<h2>2. 一個一個丟給模型</h2><p>讓代理工具的工作資料夾是這個資料夾。<b>每一個都開新的對話</b>，貼一句話就好。</p>
<ol class="t">{rows}</ol>
<p>模型自己會跑評分，輪數和時間自動記下來，你不用計時。你也不要幫它改，改了就測不準。</p><p>評分跑到第 6 輪還沒過，就讓它停，換下一個。沒過也是有用的結果。</p>
<h2>3. 帶回來</h2><p>打開 <b>回報表.xlsx</b>，填模型名稱、好不好看、卡在哪，存檔關掉。再跑這一行：</p>{cmd("python tools/collect.py")}
<p>會多出一個 <b>帶回來.zip</b>，把它帶出來就好。裡面有每一輪的檔案、截圖和檢查報告，沒有公司的資料。能不能帶出來，先照公司規定。</p>
<h2>時間不夠的話</h2><p>先做小測驗、任務 0、任務 3、任務 4。這四個最能看出要幫它多少。</p>
</main><script>document.querySelectorAll('button').forEach(b=>b.onclick=()=>{{const c=b.previousElementSibling,r=document.createRange();r.selectNodeContents(c);const s=getSelection();s.removeAllRanges();s.addRange(r);let ok=false;try{{ok=document.execCommand('copy')}}catch(e){{}}b.textContent=ok?'好了':'請按 Ctrl+C';if(ok)s.removeAllRanges();setTimeout(()=>b.textContent='複製',1600)}})</script></body></html>'''
(out / "先讀我.html").write_text(page, encoding="utf-8")

wb = Workbook(); ws = wb.active; ws.title = "回報"
F = lambda **k: Font(name="Microsoft JhengHei", size=k.pop("size", 12), **k)
line = Side(style="thin", color="D5D9D6"); fill = PatternFill("solid", fgColor="FFF8E1")
ws["A1"] = "模型完整名稱"; ws["A1"].font = F(bold=True); ws["B1"].fill = fill; ws.merge_cells("B1:C1")
ws["A2"] = "黃色格子要填。輪數和時間程式會自己記。"; ws["A2"].font = F(color="5B6170", size=11)
for j, t in enumerate(["做的事", "好不好看（1 到 5）", "卡在哪，或你的感想（一句話）"], 1):
    c = ws.cell(4, j, t); c.font = F(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F6346")
dv = DataValidation(type="whole", operator="between", formula1="1", formula2="5", allow_blank=True, showErrorMessage=True, error="請填 1 到 5"); ws.add_data_validation(dv)
for i, (f, n, t, _) in enumerate(TASKS, 5):
    look = f in ("task1", "task3", "task4", "task5")
    ws.cell(i, 1, f"{n}：{t}").font = F()
    c = ws.cell(i, 2, None if look else "—"); c.font = F(color=None if look else "9AA0A6"); c.alignment = Alignment(horizontal="center", vertical="center")
    if look: c.fill = fill; dv.add(c)
    ws.cell(i, 3).fill = fill
for r in ws.iter_rows(min_row=4, max_row=11, max_col=3):
    for c in r: c.border = Border(bottom=line); c.alignment = Alignment(horizontal=c.alignment.horizontal, vertical="center", wrap_text=True)
for i in range(4, 12): ws.row_dimensions[i].height = 34
ws.row_dimensions[1].height = 30
for k, w in zip("ABC", (36, 22, 58)): ws.column_dimensions[k].width = w
for r in range(1, 12):
    for k in "BC":
        if not ws[f"{k}{r}"].value and not isinstance(ws[f"{k}{r}"], type(None)):
            try: ws[f"{k}{r}"].font = F()
            except AttributeError: pass
ws.freeze_panes = "A5"; ws.sheet_view.showGridLines = False
wb.save(out / "回報表.xlsx")
