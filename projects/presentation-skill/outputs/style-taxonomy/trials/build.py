#!/usr/bin/env python3
"""把三張招牌頁試作（px.html、sp.html、bk.html）組成 index.html。執行：python3 build.py"""
import pathlib

HERE = pathlib.Path(__file__).parent

TRIALS = [
    ("px", "8bit 像素", "狀態與進度 × 熱鬧玩心",
     "原本的媒材是老遊戲的畫面。關卡地圖當流程，心與分數當指標，對話框提出要你決定的事。"),
    ("sp", "皮影戲", "人與角色 × 熱鬧玩心",
     "原本的媒材是廟口戲台。橫批是標題，兩側對聯是雙方的立場，布幕演這一幕，燈籠是幕次。"),
    ("bk", "書卷刻本", "文本與想法 × 莊重典雅",
     "原本的媒材是古籍刻本。大字是原文，雙行小字是字義，上方紅字是讀法，由右往左讀。"),
]

HEAD = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>招牌頁試作三款</title>
<meta name="claude:search" content="簡報風格庫的招牌頁試作。三款風格各一張 16:9 簡報頁：8bit 像素的遊戲畫面、皮影戲的廟口戲台、書卷刻本的古籍版面，骨架都從原本的媒材長出來。每張可以按鈕播放進場動態。像一份風格樣張。">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;700;900&family=Noto+Serif+TC:wght@700;900&family=Press+Start+2P&display=swap" rel="stylesheet">
<style>
/* 版面：手機單欄；每款一段，說明在上、16:9 舞台在下，舞台依寬度等比縮放 */
:root{--bg:#F2F4F6;--card:#FFFFFF;--ink:#14181D;--sub:#4A5562;--line:#D5DBE2;--accent:#0B5C7A;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#12161B;--card:#1B2129;--ink:#ECEFF2;--sub:#A9B4C0;--line:#2E3742;--accent:#6CC4E3;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#12161B;--card:#1B2129;--ink:#ECEFF2;--sub:#A9B4C0;--line:#2E3742;--accent:#6CC4E3;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:400 16px/1.65 "Noto Sans TC",system-ui,-apple-system,"PingFang TC","Microsoft JhengHei",sans-serif}
main{max-width:1280px;margin:0 auto;padding:24px 16px 64px}
h1,h2{text-wrap:balance;margin:0}
h1{font-size:28px;font-weight:900;line-height:1.3}
.lead{margin:10px 0 0;color:var(--sub);max-width:42em}
.t{margin-top:36px;padding-top:20px;border-top:2px solid var(--ink)}
.t h2{font-size:23px;font-weight:900}
.t h2 small{font-size:14px;font-weight:700;color:var(--accent);margin-left:10px}
.t p{margin:6px 0 12px;color:var(--sub);max-width:42em}
.shell{position:relative;aspect-ratio:16/9;width:100%;overflow:hidden;background:#000;border-radius:6px}
.scale{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0}
.bar{display:flex;gap:10px;margin-top:10px}
.bar button{font:inherit;font-weight:700;font-size:15px;padding:8px 16px;border:1px solid var(--accent);border-radius:999px;background:var(--accent);color:var(--bg);cursor:pointer}
.bar button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style>
</head>
<body>
<main>
<h1>招牌頁試作：三款的骨架都從原本的媒材長出來</h1>
<p class="lead">每張是一頁 16:9 簡報，內容是虛構的示範。畫面先顯示完成的樣子，按「播放動態」看進場順序。手機橫放看比較清楚。</p>
"""

SECTION = """
<section class="t" id="t-{key}">
  <h2>{name}<small>{tags}</small></h2>
  <p>{how}</p>
  <div class="shell"><div class="scale">
{body}
  </div></div>
  <div class="bar"><button type="button" id="play-{key}" data-play="t-{key}">播放動態</button></div>
</section>
"""

TAIL = """
<script>
(function(){
  function fit(){
    document.querySelectorAll('.shell').forEach(function(s){
      s.querySelector('.scale').style.transform = 'scale(' + (s.clientWidth / 1920) + ')';
    });
  }
  fit();
  window.addEventListener('resize', fit);
  if (window.ResizeObserver) { var ro = new ResizeObserver(fit); document.querySelectorAll('.shell').forEach(function(s){ ro.observe(s); }); }
  document.querySelectorAll('[data-play]').forEach(function(b){
    b.addEventListener('click', function(){
      var sc = document.getElementById(b.dataset.play).querySelector('.scale');
      sc.classList.remove('play');
      void sc.offsetWidth;
      sc.classList.add('play');
    });
  });
})();
</script>
</main>
</body>
</html>
"""

def main():
    parts = [HEAD]
    for key, name, tags, how in TRIALS:
        body = (HERE / f"{key}.html").read_text(encoding="utf-8")
        parts.append(SECTION.format(key=key, name=name, tags=tags, how=how, body=body))
    parts.append(TAIL)
    (HERE / "index.html").write_text("".join(parts), encoding="utf-8")
    print("built", len(TRIALS))

if __name__ == "__main__":
    main()
