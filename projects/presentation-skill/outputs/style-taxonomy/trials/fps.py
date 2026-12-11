"""招牌頁試作的順暢度量測：在 index.html 的實際版面裡，量某一張的播放動態與換頁每秒幾格、最長一格多久。

用法：python3 fps.py <試作代號，例如 ap> [播放量測開始秒 播放量測秒數 換頁量測秒數]
      預設 3.4 6.8 3.3（Apple 發表款光繞圈的那一段、換頁含畫線）。每張都會用 CPU 原速與降速 4 倍各量一次。
需要：python 的 playwright 套件與 /usr/bin/google-chrome。
注意：這個環境沒有顯示卡，合成也由 CPU 做，數字會比有顯示卡的電腦差；拿來比「改之前／改之後」，不要當絕對值。
看時間花在哪：用 Chrome 的追蹤（browser.start_tracing），找 RasterTask（每格在重畫像素）、
ProxyMain::BeginMainFrame（主執行緒）、SoftwareRenderer::DoDrawQuad（合成，有顯示卡時交給顯示卡）。
"""
import asyncio
import pathlib
import sys

from playwright.async_api import async_playwright

HERE = pathlib.Path(__file__).parent
JS = """(win)=>new Promise(res=>{const d=[];let last=performance.now(),t0=last;function f(now){d.push(now-last);last=now;
if(now-t0<win)requestAnimationFrame(f);else{d.shift();d.sort((a,b)=>a-b);const n=d.length;
res({fps:Math.round(n/(win/1000)),p95:d[Math.floor(n*.95)].toFixed(0),max:d[n-1].toFixed(0)})}}requestAnimationFrame(f)})"""


async def run(key, rate, at, win, turn):
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await br.new_page(viewport={"width": 1440, "height": 900})
        cdp = await pg.context.new_cdp_session(pg)
        await pg.goto("file://" + str((HERE / "index.html").resolve()))
        await pg.wait_for_timeout(1500)
        await pg.evaluate(f"document.querySelector('#t-{key} .shell').scrollIntoView({{block:'center'}})")
        await pg.wait_for_timeout(1500)
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": rate})
        await pg.click(f"#play-{key}")
        await pg.wait_for_timeout(int(at * 1000))
        r1 = await pg.evaluate(JS, int(win * 1000))
        await pg.wait_for_timeout(3000)
        r2 = None
        if await pg.query_selector(f"#{key}-next"):
            await pg.evaluate(f"document.getElementById('{key}-next').click()")
            r2 = await pg.evaluate(JS, int(turn * 1000))
        await br.close()
        return r1, r2


async def main():
    key = sys.argv[1]
    at, win, turn = (float(x) for x in (sys.argv[2:5] if len(sys.argv) >= 5 else (3.4, 6.8, 3.3)))
    for rate in (1, 4):
        r1, r2 = await run(key, rate, at, win, turn)
        line = f"CPU÷{rate}  播放：每秒 {r1['fps']} 格，95% 的格在 {r1['p95']}ms 內，最長 {r1['max']}ms"
        if r2:
            line += f"｜換頁：每秒 {r2['fps']} 格，最長 {r2['max']}ms"
        print(line)


asyncio.run(main())
