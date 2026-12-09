import subprocess, json, base64, pathlib, sys, asyncio, html
import os
T=os.path.dirname(os.path.abspath(__file__))
states=json.loads(sys.argv[1])
js="const A=require(%s);const S=%s;const t0=Date.now();const o=S.map(s=>A.render(s));console.error('ms',(Date.now()-t0)/S.length);process.stdout.write(JSON.stringify(o));"%(json.dumps(T+'/as3d_tonal.js'),json.dumps(states))
pr=subprocess.run(['node','-e',js],capture_output=True,text=True); print(pr.stderr.strip()[:300])
outs=json.loads(pr.stdout)
b=base64.b64encode(open(T+'/vendor/jetbrains-mono-latin-700-normal.woff2','rb').read()).decode()
body=''
for o in outs:
    body+='<div class=st>'+''.join(f'<pre class={k}>{html.escape(o[k])}</pre>' for k in 'dhwa')+'</div>'
pathlib.Path('/tmp/shot/tonal.html').write_text(f'''<meta charset=utf-8><style>@font-face{{font-family:J;src:url(data:font/woff2;base64,{b})}}
body{{margin:0;background:#000}}.st{{position:relative;width:1920px;height:1088px;background:#070808;margin-bottom:8px;overflow:hidden}}
pre{{position:absolute;inset:0;margin:0;font:700 13.3333px/16px J;white-space:pre}}
.w{{color:#ECE8DF}}.a{{color:#6FE9F5;text-shadow:0 0 7px rgba(80,220,240,.6)}}.h{{color:#2E94A6}}.d{{color:#7C7A75}}</style>{body}''')
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await br.new_page(viewport={'width':1920,'height':1088})
        await pg.goto('file:///tmp/shot/tonal.html'); await pg.wait_for_timeout(600)
        for i,e in enumerate(await pg.query_selector_all('.st')): await e.screenshot(path=f'/tmp/shot/tonal{i}.png')
        await br.close()
asyncio.run(main())
