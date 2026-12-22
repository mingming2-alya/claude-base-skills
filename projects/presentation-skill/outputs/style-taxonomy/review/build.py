import re,html,base64,io,pathlib,markdown
from PIL import Image
P=pathlib.Path(__file__).resolve().parents[2]
S=P/'deck-architect/styles';T=P/'style-taxonomy/trials'
def img(f):
    im=Image.open(T/f).convert('RGB');im.thumbnail((1200,900));b=io.BytesIO();im.save(b,'JPEG',quality=82);return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
def md(t):
    t=re.sub(r'^# .*\n','',t,count=1)
    h=markdown.markdown(re.sub(r'(?m)^(?![-\s|>#]|\d+\.)(.+)\n(- |\|)',r'\1\n\n\2',t),extensions=['tables','fenced_code','sane_lists'])
    h=re.sub(r'<blockquote>.*?</blockquote>',lambda m:re.sub(r'\n(?=<strong>)','<br>',m[0]),h,flags=re.S)
    h=h.replace('<table>','<table class="stack">')
    h=re.sub(r'<h3','<h4',h).replace('</h3>','</h4>').replace('<h2','<h3').replace('</h2>','</h3>')
    for m,c in (('她說','a'),('兩張','b'),('一張','c'),('還沒驗證','d')): h=h.replace(f'〔{m}〕',f'<span class="tag {c}">{m}</span>')
    return h
ill=(S/'illustration.md').read_text(); i=ill.index('## 6. 手繪'); j=ill.index('## 8. 動效')
A=[('common','共用規則','所有風格都要守的規則，收成一份；五份風格檔引用它，不重抄。',[],['新增的檔案，把散在各張定案頁心得裡的共用規則收在一起。','每條都附檢查方法，並標出是你直接講過的，還是只有畫面撐著。','最後一節列出跟技能舊說法打架的地方，以哪邊為準。'],(S/'common.md').read_text()),
('workday','日常工作款','便當格本身就是圖。',[('workday-v2-float.jpg','專案進度總覽'),('workday-verify-v1-static.jpg','部門 KPI 月報')],['拿掉圓環、迷你直條、寫死的左右欄與固定色碼。','加上「大小有意思用面積，沒意思就等寬」。','一頁要放很多塊的內容，都推薦這一款。'],(S/'workday.md').read_text()),
('counsel','顧問報告','一頁一個論證，整頁就是那張圖。',[('counsel-v9-static.jpg','年度成果與次年規劃'),('consult-verify-v6-static.jpg','研發工時組成')],['拿掉四層結構、紙面卡片、左文右圖、一頁多區。','深淺兩版都列為做過：圖和背景明暗相反。','「高級」拆成四條可以檢查的規則。'],(S/'counsel.md').read_text()),
('apple','Apple 發表','暗場一個發光的主角，正在做它的事。',[('apple-v2-static.jpg','測試 Agent 上線'),('apple-verify-static.jpg','第一季成果')],['最大的字改成看頁型：發表頁是產品名，揭曉頁是數字。','加上「光就是進度」。','淺色舞台、便當格、前後對比都標成還沒驗證。'],(S/'apple.md').read_text()),
('hand','手繪與 8bit','同一個檔案（插畫場景）裡的兩節。',[('hand-v2-static.jpg','黑板：新人上手地圖'),('whiteboard-v1-static.jpg','白板：人和 Agent 分工'),('8bit-v4-static.jpg','8bit：APP 上架'),('8bit-verify-v2-static.jpg','8bit：報到五關')],['手繪改成先選媒材；8bit 改成內容變成遊戲畫面。','兩種都不需要生圖，也不用原本的回彈動態。','其餘十三種畫風的規則沒有動，下面只列這兩節。'],ill[i:j]),
('ascii','ASCII 字元畫','每個字是一顆墨點，也是一顆粒子。',[('ascii-v4-static.jpg','筆電第二代改了什麼'),('ascii-verify-v3c-static.jpg','一次部署的六站')],['全新的檔案，風格清單裡也補上了。','強調色不給預設，每份都問。','標成規劃中：動態還是單頁專用的程式，每份都要另外寫。'],(S/'ascii.md').read_text())]
o=['''<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>五份風格檔改寫</title><meta name="claude:search" content="簡報技能五份風格檔改寫後的審閱頁：共用規則、日常工作款、顧問報告、Apple 發表、手繪與 8bit、ASCII 字元畫。每一份有定案頁截圖、這次改了什麼與全文，用上方頁籤切換。"><style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#070f26);--ink:light-dark(#14203c,#e9edf7);--sub:light-dark(#4b5670,#aeb8d0);--ln:light-dark(#d5dae6,#2a3556);--band:#0b1f4b;--p:light-dark(#f1f3f8,#101b3a);--ac:light-dark(#c20d4f,#ff6b9d)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.7 "PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif;overflow-x:clip}
header{background:var(--band);color:#fff;padding:28px 16px 0}.w{max-width:1080px;margin:auto}h1{font-size:32px;line-height:1.2;margin:0 0 14px}
nav{display:flex;gap:4px;overflow-x:auto}nav button{flex:none;font:inherit;min-height:46px;padding:0 14px;border:0;border-radius:8px 8px 0 0;background:none;color:#c9d3ea}nav button[aria-selected=true]{background:var(--bg);color:var(--ink);font-weight:700}nav button:focus-visible{outline:2px solid #fff;outline-offset:-4px}
main{padding:24px 16px 72px}h2{font-size:28px;line-height:1.25;margin:0}.lead{font-size:18px;margin:4px 0 18px;color:var(--sub)}
.pics{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:16px}figure{margin:0}img{width:100%;display:block;border-radius:8px}figcaption{font-size:14px;color:var(--sub);margin-top:4px}
.chg{background:var(--p);border-radius:10px;padding:14px 18px;margin:22px 0}.chg b{display:block}.chg ul{margin:4px 0 0;padding-left:1.2em}
h3{font-size:21px;margin:34px 0 8px}h4{font-size:17px}blockquote{margin:0;color:var(--sub)}table{border-collapse:collapse;width:100%;margin:10px 0}th,td{text-align:start;vertical-align:top;padding:9px 10px;border-bottom:1px solid var(--ln)}th{font-size:14px;color:var(--sub)}
code{font-size:.88em;background:var(--p);padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}pre{overflow-x:auto;background:var(--p);padding:12px;border-radius:8px}pre code{padding:0;background:none}
.tag{display:inline-block;font-size:13px;line-height:1.5;padding:0 7px;border-radius:99px;border:1px solid var(--ln);margin:0 2px;white-space:nowrap}.a{background:var(--ac);border-color:var(--ac);color:light-dark(#fff,#1a0510)}.d{border-style:dashed;color:var(--ac)}
@media(max-width:600px){.stack thead{display:none}.stack tr{display:block;padding:12px 0;border-bottom:1px solid var(--ln)}.stack td{display:block;border:0;padding:2px 0}.stack td:not(:first-child)::before{content:attr(data-l) "　";font-size:13px;color:var(--sub)}.stack td:empty{display:none}}
</style></head><body><header><div class="w"><h1>五份風格檔改寫</h1><nav role="tablist">''']
for k,n,*_ in A:o.append(f'<button role="tab" data-k="{k}" aria-selected="false">{n}</button>')
o.append('</nav></div></header><main class="w">')
for k,n,l,ps,ch,t in A:
    o.append(f'<section id="{k}" role="tabpanel"><h2>{n}</h2><p class="lead">{l}</p>')
    if ps:o.append('<div class="pics">'+''.join(f'<figure><img src="{img(f)}" alt="{c}"><figcaption>{c}</figcaption></figure>' for f,c in ps)+'</div>')
    o.append('<div class="chg"><b>這次改了什麼</b><ul>'+''.join(f'<li>{c}</li>' for c in ch)+'</ul></div>'+md(t)+'</section>')
o.append('''</main><script>{
for(const t of document.querySelectorAll('table.stack')){const h=[...t.rows[0].cells].map(c=>c.textContent);for(const r of [...t.rows].slice(1))[...r.cells].forEach((c,i)=>{c.dataset.l=h[i]==='#'?'':h[i]})}
const B=[...document.querySelectorAll('nav button')];
const show=k=>{if(!B.some(b=>b.dataset.k===k))k='common';for(const b of B){const on=b.dataset.k===k;b.setAttribute('aria-selected',on);document.getElementById(b.dataset.k).hidden=!on}};
for(const b of B)b.onclick=()=>{history.replaceState(null,'','#'+b.dataset.k);show(b.dataset.k);b.scrollIntoView({inline:'center',block:'nearest'});scrollTo(0,0)};
addEventListener('hashchange',()=>show(location.hash.slice(1)));show(location.hash.slice(1));}</script></body></html>''')
pathlib.Path('/tmp/style-review.html').write_text('\n'.join(o))
