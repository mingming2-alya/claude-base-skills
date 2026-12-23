"""審閱頁：v5.5.0 補的三塊。直接讀 repo 裡的檔案。用法：python3 build_gaps.py <輸出檔> <示範頁網址>"""
import re,sys,base64,io,pathlib,markdown
from PIL import Image
P=pathlib.Path(__file__).resolve().parents[2];D=P/'deck-architect';E=P/'examples/scroll-page-demo';OUT,DEMO=sys.argv[1:3]
def img(f,w=1100):
    im=Image.open(E/f).convert('RGB');im.thumbnail((w,1600));b=io.BytesIO();im.save(b,'JPEG',quality=82);return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
def md(t):
    t=re.sub(r'^# .*\n','',t,count=1)
    h=markdown.markdown(re.sub(r'(?m)^(?![-\s|>#]|\d+\.)(.+)\n(- |\||\d+\. )',r'\1\n\n\2',t),extensions=['tables','fenced_code','sane_lists'])
    h=h.replace('<table>','<table class="stack">');h=re.sub(r'<(/?)h3',r'<\1h4',h);h=re.sub(r'<(/?)h2',r'<\1h3',h)
    for m,c in (('她說','a'),('使用者要求','a'),('使用者指出過漏掉','a'),('使用者要求看示意','a'),('一張','c'),('還沒驗證','d')): h=h.replace(f'〔{m}〕',f'<span class="tag {c}">{m}</span>')
    return h
def cut(f,a,b):
    t=(D/f).read_text();i=t.index(a);return t[i:t.index(b,i+1)]
G='references/grill.md'
flow='## 表單的排法（grill.md 第一節第 5 條）\n\n'+re.sub(r'(?m)^     ','',cut(G,'     1. **第一張表單問完','   - **小份可以合併'))+'\n'+cut(G,'**小份可以合併關卡','   - **合法回退**')+'\n\n## 起手表單問什麼（grill.md Round 0）\n\n'+cut(G,'1. **既有輸入物與起手狀態**','### 節點群 A')+'\n\n## 配色怎麼給使用者選（samples.md）\n\n'+cut('references/samples.md','**不要用色塊、色碼或文字問配色**','依 `styles/color-system.md`')
art=cut('styles/illustration.md','## 8. 產品自己有插畫','## 9. 動效')+'\n\n## 用色規則改的地方（color-system.md）\n\n'+'\n'.join(l.strip() for l in (D/'styles/color-system.md').read_text().split('\n') if '不放公司品牌色' in l or '產品原色放行' in l or '套在真的頁面上' in l).replace('2. ','- ').replace('4. ','- ')
A=[('scroll','捲動網頁','第一個畫面就是完整的一頁，往下滑看下一層。',
 f'<a class="go" href="{DEMO}">打開示範頁，用手機滑滑看</a><div class="ph">'+''.join(f'<figure><img src="{img(f"phone-0{i}-{n}.jpg",520)}" alt="{c}"><figcaption>{c}</figcaption></figure>' for i,n,c in [(1,'first','自己演完'),(2,'sprout','一格一格數'),(3,'care','一步一步'),(4,'last','自己演完')])+'</div>',
 ['新的規則檔：頁型、釘住與步驟、帶路換頁、加速、檢查，多半是你在作品集那七版講過的話；不是你講的都標「一張」。','起手模板：共用程式抽出來了，示範題目換成中性的「陽台種番茄」，沒有你的產品內容。','檢查程式：照真人的撥法（慢、一般、猛滑）走到底再滑回來。五趟都沒有漏演、沒有卡住。'],
 ['檢查程式是我加的，原本只要求寫檢查方式。','抽程式時抓到一個舊問題：很用力連續滑時，會衝過還沒演完的頁。模板已修，作品集沒有動。'],(D/'references/scroll-page.md').read_text()),
('flow','開工流程','能用文字回答的一次問完，要看圖才能選的等有圖再問。',
 '<div class="pics">'+''.join(f'<figure><img src="{img(f"palette-{k}.jpg",900)}" alt="{c}"><figcaption>{c}</figcaption></figure>' for k,c in [('a','同一個畫面，配色一'),('b','配色二'),('c','配色三')])+'</div>',
 ['第一張表單問完所有文字能回答的事；配色和風格留到有圖的時候。','主題是產品時，先確認「最大的特色是什麼」，不能只看一個程式庫；送出頁面清單前再回頭查一次。','配色一律拿真的頁面換色截圖來選，像上面這樣，不給色塊。','形式（投影片、捲動網頁）和受眾改成可以複選。'],
 ['內容頁 3 張以內，或只做一份捲動網頁時，可以少填一兩張表單，但同意還是要拿到。','選了兩種受眾時，預設先做一份合在一起的。','趕時間的快速模式原本會跳過配色，現在也要選；每期都做的報告沿用上一期。'],flow),
('art','產品自己有插畫','直接用產品的圖，拆成零件，照原樣拼回來。','',
 ['插畫原本只有「AI 生圖」和「程式畫」兩條路，加上第三條，而且排第一。','主角拆成眼睛、手、配件，停著也會動；場景就是整頁。','同一個畫面主角只出現一次；角色講的話要對得上牠的位置；兩個角色都要開口。','產品圖裡原本就有的紫色放行。我們自己選的底色、標題、強調色仍然不用紫。'],
 ['「不放公司品牌色」那條加了例外：主題就是那個產品時，配色可以從它的插畫裡挑。','投影片用產品插畫還沒做過，標成還沒驗證，下一份會驗到。'],art)]
o=['''<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>技能補的三塊</title><meta name="claude:search" content="簡報技能 v5.5.0 補上的三塊規則的審閱頁：捲動網頁、開工流程、產品自己有插畫。每塊有改了什麼、模型先決定的事與全文，用上方頁籤切換。"><style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#070f26);--ink:light-dark(#14203c,#e9edf7);--sub:light-dark(#4b5670,#aeb8d0);--ln:light-dark(#d5dae6,#2a3556);--band:#0b1f4b;--p:light-dark(#f1f3f8,#101b3a);--ac:light-dark(#c20d4f,#ff6b9d)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.7 "PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif;overflow-x:clip}
header{background:var(--band);color:#fff;padding:28px 16px 0}.w{max-width:1080px;margin:auto}h1{font-size:32px;line-height:1.2;margin:0 0 14px}
nav{display:flex;gap:4px;overflow-x:auto}nav button{flex:none;font:inherit;min-height:46px;padding:0 13px;border:0;border-radius:8px 8px 0 0;background:none;color:#c9d3ea}nav button[aria-selected=true]{background:var(--bg);color:var(--ink);font-weight:700}nav button:focus-visible{outline:2px solid #fff;outline-offset:-4px}
main{padding:24px 16px 72px}h2{font-size:28px;line-height:1.25;margin:0}.lead{font-size:19px;margin:4px 0 18px;color:var(--sub)}
.go{display:block;text-align:center;background:var(--ac);color:light-dark(#fff,#1a0510);font-weight:700;font-size:19px;text-decoration:none;padding:14px 18px;border-radius:10px;margin:0 0 18px}.go:focus-visible{outline:3px solid var(--ink);outline-offset:3px}
.ph{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.pics{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:14px}@media(max-width:600px){.ph{grid-template-columns:1fr 1fr}}
figure{margin:0}img{width:100%;display:block;border-radius:8px}figcaption{font-size:15px;color:var(--sub);margin-top:4px}
.chg{background:var(--p);border-radius:10px;padding:14px 18px;margin:18px 0}.chg.me{background:none;border:1px solid var(--ln)}.chg b{display:block;font-size:19px}.chg ul{margin:4px 0 0;padding-left:1.2em}.chg li{margin:5px 0}
.full{font-size:22px;margin:40px 0 0;padding-top:20px;border-top:1px solid var(--ln)}h3{font-size:21px;margin:34px 0 8px}h4{font-size:18px}blockquote{margin:0;color:var(--sub)}table{border-collapse:collapse;width:100%;margin:10px 0}th,td{text-align:start;vertical-align:top;padding:9px 10px;border-bottom:1px solid var(--ln)}th{font-size:15px;color:var(--sub)}li{margin:4px 0}
code{font-size:.88em;background:var(--p);padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}pre{overflow-x:auto;background:var(--p);padding:12px;border-radius:8px}pre code{padding:0;background:none}
.tag{display:inline-block;font-size:13px;line-height:1.5;padding:0 7px;border-radius:99px;border:1px solid var(--ln);margin:0 2px;white-space:nowrap}.a{background:var(--ac);border-color:var(--ac);color:light-dark(#fff,#1a0510)}.d{border-style:dashed;color:var(--ac)}
@media(max-width:600px){.stack thead{display:none}.stack tr{display:block;padding:12px 0;border-bottom:1px solid var(--ln)}.stack td{display:block;border:0;padding:2px 0}.stack td:not(:first-child)::before{content:attr(data-l) "　";font-size:14px;color:var(--sub)}.stack td:empty{display:none}}
</style></head><body><header><div class="w"><h1>技能補的三塊</h1><nav role="tablist">''']
o+=[f'<button role="tab" data-k="{k}" aria-selected="false">{n}</button>' for k,n,*_ in A]
o.append('</nav></div></header><main class="w">')
li=lambda l:''.join(f'<li>{x}</li>' for x in l)
for k,n,l,pic,ch,me,t in A:o.append(f'<section id="{k}" role="tabpanel"><h2>{n}</h2><p class="lead">{l}</p>{pic}<div class="chg"><b>改了什麼</b><ul>{li(ch)}</ul></div><div class="chg me"><b>我先決定的，等你看過才算數</b><ul>{li(me)}</ul></div><h2 class="full">規則全文</h2>{md(t)}</section>')
o.append('''</main><script>{
for(const t of document.querySelectorAll('table.stack')){const h=[...t.rows[0].cells].map(c=>c.textContent);for(const r of [...t.rows].slice(1))[...r.cells].forEach((c,i)=>{c.dataset.l=h[i]==='#'?'':h[i]})}
const B=[...document.querySelectorAll('nav button')];
const show=k=>{if(!B.some(b=>b.dataset.k===k))k='scroll';for(const b of B){const on=b.dataset.k===k;b.setAttribute('aria-selected',on);document.getElementById(b.dataset.k).hidden=!on}};
for(const b of B)b.onclick=()=>{history.replaceState(null,'','#'+b.dataset.k);show(b.dataset.k);scrollTo(0,0)};
addEventListener('hashchange',()=>show(location.hash.slice(1)));show(location.hash.slice(1));}</script></body></html>''')
pathlib.Path(OUT).write_text('\n'.join(o))
