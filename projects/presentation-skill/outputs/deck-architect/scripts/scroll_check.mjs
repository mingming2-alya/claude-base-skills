#!/usr/bin/env node
/**
 * 捲動網頁的檢查（templates/scroll-page.html 做出來的頁面用這支；投影片用 check.mjs）。
 *
 *   node scroll_check.mjs page.html [--out check/] [--quick]
 *
 * 用真的瀏覽器、照真人的撥法走到底：
 *   手機 390×760：慢慢撥（每 2.5 秒）、一般撥（每 1.2 秒）、猛滑；桌機 1920×1080：滾輪一般、滾輪猛滾
 * 每一趟都查：走到底了嗎、離開每一頁時那一頁演完了嗎、頁面長度有沒有收乾淨、往回滑到頂會不會復原
 * 另外查：程式錯誤、缺檔、左右捲動、超出畫面的字、最小的字、CPU 降速 4 倍時每格的間隔
 * 截圖：每一頁演完的樣子（手機、桌機）＋ ?still=1 靜態版
 * --quick 只跑猛滑與截圖。需要 playwright。
 */
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { pathToFileURL } from 'url';

const args = process.argv.slice(2), oi = args.indexOf('--out'), file = args.find((a, i) => !a.startsWith('--') && (oi < 0 || i !== oi + 1));
if (!file || !fs.existsSync(file)) { console.error('用法：node scroll_check.mjs page.html [--out check/] [--quick]'); process.exit(2); }
const out = path.resolve(oi >= 0 ? args[oi + 1] : path.join(path.dirname(file), 'check'));
const quick = args.includes('--quick');
const req = createRequire(import.meta.url);
let chromium;
for (const m of ['playwright', process.env.NODE_PATH && path.join(process.env.NODE_PATH, 'playwright')].filter(Boolean)) { try { ({ chromium } = req(m)); break; } catch { /* 試下一個 */ } }
if (!chromium) { console.error('找不到 playwright，沒有檢查。請先安裝，或照 references/scroll-page.md 第 7 節手動走三趟。'); process.exit(2); }
const exe = [process.env.CHROMIUM_PATH, '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  ...[process.env.PROGRAMFILES, process.env['PROGRAMFILES(X86)'], process.env.LOCALAPPDATA].filter(Boolean).flatMap(d => [path.join(d, 'Google/Chrome/Application/chrome.exe'), path.join(d, 'Microsoft/Edge/Application/msedge.exe')])].filter(Boolean).find(p => fs.existsSync(p));
const url = pathToFileURL(path.resolve(file)).href;
fs.mkdirSync(out, { recursive: true });

const errors = [], warnings = [], lines = [];
const sleep = ms => new Promise(r => setTimeout(r, ms));
const report = p => p.evaluate(() => ({ ...Flow.report(), y: scrollY, H: innerHeight, max: document.documentElement.scrollHeight - innerHeight }));
const browser = await chromium.launch({ executablePath: exe });

async function open(phone, name, query = '') {
  const ctx = await browser.newContext(phone ? { viewport: { width: 390, height: 760 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true } : { viewport: { width: 1920, height: 1080 } });
  const p = await ctx.newPage();
  p.on('pageerror', e => errors.push(`${name}：程式錯誤 ${e.message}`));
  p.on('requestfailed', r => { if (!/fonts\.(googleapis|gstatic)/.test(r.url())) errors.push(`${name}：缺檔 ${r.url()}`); });
  await p.goto(url + query);
  await p.waitForTimeout(500);
  if (!await p.evaluate(() => typeof Flow === 'object' && !!Flow.report)) { console.error('這一頁沒有用 templates/scroll-page.html 的共用程式（找不到 Flow.report），不能用這支檢查。'); process.exit(2); }
  return { ctx, p, cdp: await ctx.newCDPSession(p) };
}
/* 一次撥動：手指按下、滑過去、放開。放開後的慣性由瀏覽器自己算。ms 越短撥得越用力 */
async function swipe(s, d, ms) {
  const y0 = d > 0 ? 640 : 120, n = Math.max(3, Math.round(ms / 16)), at = y => [{ x: 195, y: Math.round(y) }];
  await s.cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: at(y0) });
  for (let i = 1; i <= n; i++) { await s.cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: at(y0 - d * i / n) }); await sleep(12); }
  await s.cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
}

/* 一趟走到底，再撥回頂 */
async function walk(name, { phone, every, size, ms }) {
  const s = await open(phone, name), t0 = Date.now(); let r, stuck = 0, last = -1, peak = 1;
  const step = d => phone ? swipe(s, d, ms) : s.p.mouse.wheel(0, d);
  if (!phone) await s.p.mouse.move(960, 540);
  for (;;) {
    const t = Date.now(); await step(size); await sleep(Math.max(0, every - (Date.now() - t))); r = await report(s.p); peak = Math.max(peak, r.spd);
    if (r.y >= r.max - 2 && r.pages.at(-1).done) break;
    stuck = Math.abs(r.y - last) < 2 ? stuck + 1 : 0; last = r.y;
    if (stuck * every > 25000 || Date.now() - t0 > 240000) { errors.push(`${name}：卡在「${r.cur}」（走到第 ${r.pages.find(q => q.id === r.cur)?.n} 步）`); break; }
  }
  const sec = ((Date.now() - t0) / 1000).toFixed(0), bad = r.exits.filter(e => !e[1]).map(e => e[0]);
  if (bad.length) errors.push(`${name}：沒演完就離開的頁：${[...new Set(bad)].join('、')}`);
  await sleep(1500); r = await report(s.p);
  const left = r.pages.slice(0, -1).filter(q => q.extra > r.H * 1.6);
  if (left.length) warnings.push(`${name}：停手後沒有收掉多出來的長度：${left.map(q => `${q.id} ${q.extra}px`).join('、')}`);
  let n = 0; while ((r = await report(s.p)).y > 0 && n++ < 200) { await step(phone ? -500 : -1400); await sleep(90); }
  await sleep(2500); r = await report(s.p);
  if (r.y > 0) errors.push(`${name}：往回滑回不到頂（停在 ${r.cur}）`);
  const dirty = r.pages.slice(1).filter(q => q.n || q.val > .01);
  if (dirty.length) errors.push(`${name}：往回滑之後沒有復原：${dirty.map(q => q.id).join('、')}`);
  lines.push(`| ${name} | ${sec} 秒 | ${bad.length ? '有' : '沒有'} | ${peak > 1 ? `有（${peak} 倍）` : '沒有'} |`);
  console.error(lines.at(-1)); await s.ctx.close();
}

/* 慢慢走到每一頁演完，截圖，順便量字 */
async function shots(phone) {
  const tag = phone ? 'phone' : 'desktop', name = phone ? '手機截圖' : '桌機截圖', s = await open(phone, name); let r = await report(s.p); const ids = r.pages.map(p => p.id);
  if (!phone) await s.p.mouse.move(960, 540);
  for (const [i, id] of ids.entries()) {
    for (let k = 0; k < 400; k++) { r = await report(s.p); const q = r.pages[i]; if (r.cur === id && q.since > (q.steps ? 1100 : 500) || r.pages[i + 1] && r.y >= r.pages[i + 1].top - 2) break; if (r.y < r.max - 1) phone ? await swipe(s, 110, 160) : await s.p.mouse.wheel(0, 160); await sleep(140); }
    /* 慣性停了才拍，不然會拍到捲到一半的畫面 */
    for (let y = -1, k = 0; k < 12; k++) { r = await report(s.p); if (r.y === y) break; y = r.y; await sleep(90); }
    if (r.cur === id) await s.p.screenshot({ path: path.join(out, `${tag}-${String(i + 1).padStart(2, '0')}-${id}.jpg`), type: 'jpeg', quality: 82 });
    const m = await s.p.evaluate(id => { const v = document.getElementById(id).querySelector('.pg-view'), b = v.getBoundingClientRect(), o = []; let min = 1e9, mt = '';
      const w = document.createTreeWalker(v, NodeFilter.SHOW_TEXT); while (w.nextNode()) { const t = w.currentNode, e = t.parentElement; if (!t.data.trim() || !e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
        const g = document.createRange(); g.selectNodeContents(t); const q = g.getBoundingClientRect(); if (!q.width) continue; const f = parseFloat(getComputedStyle(e).fontSize); if (f < min) { min = f; mt = t.data.trim().slice(0, 12); }
        if (q.left < b.left - 1 || q.right > b.right + 1 || q.top < b.top - f * .25 || q.bottom > b.bottom + f * .25) o.push(t.data.trim().slice(0, 12)); }
      return { min, mt, o, side: document.documentElement.scrollWidth > innerWidth + 1 }; }, id);
    if (m.o.length) errors.push(`${name}「${id}」：字超出畫面：${m.o.join('、')}`);
    if (m.side) errors.push(`${name}「${id}」：可以左右捲動`);
    if (phone && m.min < 14) warnings.push(`手機「${id}」最小的字 ${m.min.toFixed(1)}px（${m.mt}），看看跟旁邊的圖比會不會太小`);
  }
  await s.ctx.close();
  const st = await open(phone, name, '?still=1'); await st.p.screenshot({ path: path.join(out, `still-${tag}.jpg`), type: 'jpeg', quality: 80, fullPage: true }); await st.ctx.close();
}

/* CPU 降速 4 倍，一般速度撥到底，量每格間隔 */
async function frames() {
  const s = await open(true, '降速'); await s.cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await s.p.evaluate(() => { window.__f = []; let l = 0; const f = t => { if (l) __f.push(t - l); l = t; requestAnimationFrame(f); }; requestAnimationFrame(f); });
  const t0 = Date.now(); let r; do { await swipe(s, 420, 200); await sleep(500); r = await report(s.p); } while (r.y < r.max - 2 && Date.now() - t0 < 90000);
  const f = (await s.p.evaluate(() => __f)).sort((a, b) => a - b), q = p => f[Math.floor(f.length * p)].toFixed(1);
  lines.push('', `CPU 降速 4 倍，每格間隔：中位數 ${q(.5)} 毫秒，最慢的 5% 是 ${q(.95)} 毫秒。`);
  if (q(.5) > 20) warnings.push(`CPU 降速 4 倍時中位數每格 ${q(.5)} 毫秒，超過 16.7。這台檢查的電腦慢也會這樣，先在原速重看一次`);
  await s.ctx.close();
}

lines.push('| 撥法 | 走到底 | 有沒有沒演完就離開 | 加速過 |', '|---|---|---|---|');
if (!quick) {
  await walk('手機慢慢撥', { phone: true, every: 2500, size: 380, ms: 260 });
  await walk('手機一般撥', { phone: true, every: 1200, size: 420, ms: 200 });
}
await walk('手機猛滑', { phone: true, every: 160, size: 500, ms: 60 });
if (!quick) await walk('桌機滾輪', { phone: false, every: 700, size: 480 });
await walk('桌機猛滾', { phone: false, every: 60, size: 900 });
await shots(true); await shots(false);
if (!quick) await frames();
await browser.close();
const md = [`# 捲動檢查：${path.basename(file)}`, '', ...lines, '', `錯誤 ${errors.length}、提醒 ${warnings.length}`, ...errors.map(e => `- [錯誤] ${e}`), ...warnings.map(w => `- [提醒] ${w}`), '', '沒有檢查到的：iPhone 的 Safari、動態好不好看。截圖要自己看過。', ''].join('\n');
fs.writeFileSync(path.join(out, 'scroll-report.md'), md); console.log(md);
process.exit(errors.length ? 1 : 0);
