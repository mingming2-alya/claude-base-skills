"""畫示範用的場景：一張 3840×2160 的長景，三頁各看其中一塊。全部是程式畫的，沒有外部素材。"""
import math, random
from pathlib import Path
A = Path(__file__).resolve().parent / "assets"
random.seed(7)
o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3840 2160">',
     '<defs><linearGradient id="s" x2="0" y2="1"><stop stop-color="#c9e2df"/><stop offset="1" stop-color="#fbe8cb"/></linearGradient>'
     '<linearGradient id="d" x2="0" y2="1"><stop stop-color="#6b4632"/><stop offset="1" stop-color="#3c261b"/></linearGradient></defs>',
     '<rect width="3840" height="920" fill="url(#s)"/><circle cx="3420" cy="230" r="110" fill="#fff3d6"/>']
x = -20
while x < 3840:                                                   # 遠處的房子
    w, h = random.randint(90, 220), random.randint(90, 250)
    o.append(f'<rect x="{x}" y="{920-h-60}" width="{w}" height="{h+60}" fill="{random.choice(["#b7cfc9","#a9c5bf","#c4d6cd"])}"/>')
    x += w + random.randint(0, 40)
o += [f'<rect x="{i}" y="640" width="16" height="280" rx="8" fill="#5f8078"/>' for i in range(40, 3840, 150)]
o += ['<rect y="616" width="3840" height="34" rx="17" fill="#4e6d66"/>',
      '<rect y="910" width="3840" height="1250" fill="#e3cda9"/><rect y="910" width="3840" height="26" fill="#cbb088"/>']
o += [f'<path d="M0 {y}H3840" stroke="#d3b98f" stroke-width="6"/>' for y in range(1130, 2160, 206)]
o += [f'<path d="M{i} {y}v206" stroke="#d3b98f" stroke-width="6"/>' for r, y in enumerate(range(1130, 2160, 206)) for i in range(60 + 190 * (r % 2), 3840, 380)]
# 剖開的盆子：盆壁、土、根
o += ['<path d="M806 960H1874L1812 1900H868Z" fill="#c4613e"/><path d="M866 990H1814L1758 1840H922Z" fill="url(#d)"/>',
      '<rect x="776" y="876" width="1128" height="112" rx="26" fill="#d9764f"/><rect x="776" y="876" width="1128" height="34" rx="17" fill="#e88c65"/>']
o += [f'<ellipse cx="{random.randint(960,1720)}" cy="{random.randint(1060,1790)}" rx="{(r:=random.randint(7,20))}" ry="{r*.7:.0f}" fill="{random.choice(["#8a6248","#7c5540","#a07a5c"])}"/>' for _ in range(48)]
def root(x, y, a, w, n):
    p = f'M{x:.0f} {y:.0f}'
    for _ in range(n):
        a += random.uniform(-.28, .28); nx, ny = x + math.cos(a) * 62, y + math.sin(a) * 62
        if not 960 < nx < 1720 or ny > 1770: break
        p += f'Q{(x+nx)/2+random.uniform(-14,14):.0f} {(y+ny)/2:.0f} {nx:.0f} {ny:.0f}'; x, y = nx, ny
        if w > 9 and random.random() < .42: root(x, y, a + random.choice([-1, 1]) * random.uniform(.6, 1), w * .55, n - 2)
    o.append(f'<path d="{p}" fill="none" stroke="#f0d9b4" stroke-width="{w:.0f}" stroke-linecap="round"/>')
for a in (1.57, 1.1, 2.05): root(1340, 985, a, 24, 12)
# 右邊：桌子和一碗番茄
o += ['<rect x="2060" y="800" width="1700" height="54" rx="16" fill="#a86f44"/><rect x="2060" y="800" width="1700" height="18" rx="9" fill="#c08a5b"/>',
      '<rect x="2180" y="854" width="50" height="1306" fill="#8f5c37"/><rect x="3590" y="854" width="50" height="1306" fill="#8f5c37"/>']
def tomato(x, y, r):
    o.append(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.9:.0f}" fill="#d8452f"/><ellipse cx="{x-r*.35:.0f}" cy="{y-r*.4:.0f}" rx="{r*.22:.0f}" ry="{r*.14:.0f}" fill="#f28b72"/>'
             f'<path d="M{x} {y-r*.86:.0f}l{r*.4:.0f} -{r*.12:.0f} -{r*.3:.0f} {r*.24:.0f}zm0 0l-{r*.4:.0f} -{r*.12:.0f} {r*.3:.0f} {r*.24:.0f}z" fill="#3f7a45"/>')
for x, y, r in [(3010, 520, 84), (3180, 500, 92), (3345, 530, 80), (2925, 600, 82), (3095, 590, 96), (3270, 600, 92), (3430, 610, 78)]: tomato(x, y, r)
o += ['<path d="M2800 610H3560C3550 740 3440 802 3330 802H3030C2920 802 2810 740 2800 610Z" fill="#fdf6e8"/><path d="M2800 610H3560C3558 628 3555 644 3550 660H2810C2805 644 2802 628 2800 610Z" fill="#e9dcc4"/></svg>']
(A / "world.svg").write_text("".join(o))

# 番茄苗：單獨一層，停著的時候可以輕輕晃
l = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -100 760 800"><path d="M380 700C372 520 392 330 380 90" fill="none" stroke="#3f7a45" stroke-width="24" stroke-linecap="round"/>']
def leaf(x, y, a, s): l.append(f'<g transform="translate({x} {y}) rotate({a}) scale({s})"><path d="M0 0C50 -78 170 -92 236 -8C170 60 60 62 0 0Z" fill="#4f9455"/><path d="M8 0C80 -18 150 -18 214 -8" fill="none" stroke="#3a7441" stroke-width="7"/></g>')
for x, y, a, s in [(382, 560, 12, 1), (380, 520, 168, 1), (386, 400, -14, 1.05), (384, 360, 196, 1.05), (386, 240, -30, .9), (384, 210, 212, .9), (380, 100, -62, .72), (380, 104, 242, .72)]: leaf(x, y, a, s)
for x, y, r in [(540, 460, 40), (236, 440, 44), (520, 306, 34)]:
    l.append(f'<path d="M{x} {y-r-34}v40" stroke="#3f7a45" stroke-width="9"/><circle cx="{x}" cy="{y}" r="{r}" fill="#d8452f"/><circle cx="{x-r*.35:.0f}" cy="{y-r*.35:.0f}" r="{r*.18:.0f}" fill="#f28b72"/>')
(A / "plant.svg").write_text("".join(l) + "</svg>")
