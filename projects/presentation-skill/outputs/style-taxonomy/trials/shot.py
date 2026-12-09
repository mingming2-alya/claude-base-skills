"""招牌頁試作的截圖工具：把 trials/index.html 裡某一張試作截成 1920 寬的圖，也可以按下播放後在指定的毫秒數各截一張。

用法：python3 shot.py <index.html 的絕對路徑> <試作代號，例如 as> [毫秒 毫秒 …]
輸出：/tmp/shot/<代號>.png，播放中的畫面是 /tmp/shot/<代號>-f0.png、-f1.png …（資料夾不存在會自動建立）
需要：python 的 playwright 套件與 /usr/bin/google-chrome。會印出超出舞台的元素與頁面錯誤。
"""
import os, sys, asyncio
os.makedirs('/tmp/shot', exist_ok=True)
from playwright.async_api import async_playwright
async def main(path, key, frames):
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(viewport={'width':1312,'height':1000}, device_scale_factor=1920/1248)
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://'+path, wait_until='commit'); await pg.wait_for_timeout(2500)
        el = await pg.query_selector('#t-%s .shell' % key)
        await el.scroll_into_view_if_needed(); await pg.wait_for_timeout(6000)   # 有的頁面捲到才開始進場（ASCII 的聚攏約 4 秒），等它落定
        await el.screenshot(path='/tmp/shot/%s.png' % key)
        res = await pg.evaluate("""(key) => { const out=[]; const s=document.querySelector('#t-'+key+' .shell'); const r=s.getBoundingClientRect(); s.querySelectorAll('.scale *').forEach(e=>{ const b=e.getBoundingClientRect(); if(b.width&&(b.left<r.left-1||b.right>r.right+1||b.top<r.top-1||b.bottom>r.bottom+1)) out.push(e.className+' '+e.textContent.slice(0,6)); if(e.scrollWidth>e.clientWidth+1) out.push('wide:'+e.textContent+' '+e.scrollWidth+'>'+e.clientWidth); }); return out.slice(0,20); }""", key)
        print('overflow', res); print('errors', errs)
        if frames:
            await pg.click('#play-%s' % key)
            t=0
            for i,at in enumerate(frames):
                await pg.wait_for_timeout(at-t); t=at
                await el.screenshot(path='/tmp/shot/%s-f%d.png' % (key,i))
        await br.close()
asyncio.run(main(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]))
