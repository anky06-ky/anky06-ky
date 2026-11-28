"""Generate animated SVG assets for the anky06-ky profile README.

Usage (from the repo root):
    python scripts/gen_svgs.py            # writes into ./assets
    python scripts/gen_svgs.py <out_dir>  # writes somewhere else

Generates: neural-net.svg, divider.svg, paper-card.svg, sam-card.svg, olp-card.svg.
header.svg and footer.svg are NOT generated here: they were downloaded from
capsule-render.vercel.app, with the "&" in the header subtitle escaped as "&amp;"
by hand so the SVG stays valid XML.

To change a card, edit its text in the card(...) calls near the bottom, re-run,
and commit the updated SVGs.
"""
import os
import random
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(OUT, exist_ok=True)
random.seed(6)

P1, P2, P3, P4 = "#6a4fc7", "#8e6fd1", "#b39ddb", "#d1c4e9"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"


def write(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)


# ---------------------------------------------------------------- neural net
W, H = 380, 270
layers = [3, 5, 5, 2]
xs = [45, 145, 235, 335]
nodes = []
for li, n in enumerate(layers):
    gap = 200 / (n - 1) if n > 1 else 0
    top = 125 - 200 / 2 if n > 1 else 125
    if n < 5:
        gap = 52
        top = 125 - gap * (n - 1) / 2
    nodes.append([(xs[li], round(top + i * gap)) for i in range(n)])

edges = []
for li in range(len(layers) - 1):
    for a in nodes[li]:
        for b in nodes[li + 1]:
            edges.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}"/>')

pulses = []
for k in range(9):
    path = [random.choice(layer) for layer in nodes]
    d = "M" + " L".join(f"{x} {y}" for x, y in path)
    begin = round(k * 0.45, 2)
    pulses.append(
        f'<path d="{d}" class="trail" style="animation-delay:{begin}s"/>'
        f'<circle r="4" fill="{P4}" opacity="0" filter="url(#glow)">'
        f'<animateMotion dur="3.2s" begin="{begin}s" repeatCount="indefinite" path="{d}"/>'
        f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.85;1" dur="3.2s" begin="{begin}s" repeatCount="indefinite"/>'
        f"</circle>"
    )

node_svg = []
for li, layer in enumerate(nodes):
    for i, (x, y) in enumerate(layer):
        delay = round((li * 0.5 + i * 0.17) % 2.4, 2)
        node_svg.append(
            f'<circle cx="{x}" cy="{y}" r="11" class="node" style="animation-delay:{delay}s"/>'
        )

labels = ["input", "hidden", "hidden", "output"]
label_svg = "".join(
    f'<text x="{x}" y="262" text-anchor="middle">{t}</text>' for x, t in zip(xs, labels)
)

write("neural-net.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <filter id="glow" x="-200%" y="-200%" width="500%" height="500%">
    <feGaussianBlur stdDeviation="3" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <radialGradient id="ng" cx="35%" cy="35%" r="70%">
    <stop offset="0" stop-color="{P3}"/><stop offset="1" stop-color="{P1}"/>
  </radialGradient>
</defs>
<style>
  .edges line {{ stroke:{P2}; stroke-width:1; opacity:.22 }}
  .trail {{ fill:none; stroke:{P3}; stroke-width:2; stroke-dasharray:420; stroke-dashoffset:420;
           opacity:.0; animation:trail 3.2s linear infinite }}
  @keyframes trail {{ 0% {{stroke-dashoffset:420; opacity:.0}} 10% {{opacity:.55}}
                      85% {{opacity:.25}} 100% {{stroke-dashoffset:0; opacity:0}} }}
  .node {{ fill:url(#ng); stroke:{P4}; stroke-width:1.5; transform-box:fill-box; transform-origin:center;
          animation:pulse 2.4s ease-in-out infinite }}
  @keyframes pulse {{ 0%,100% {{transform:scale(1); opacity:.85}} 50% {{transform:scale(1.18); opacity:1}} }}
  text {{ font:600 11px {MONO}; fill:{P2}; letter-spacing:1px }}
</style>
<g class="edges">{''.join(edges)}</g>
{''.join(pulses)}
{''.join(node_svg)}
{label_svg}
</svg>
""")

# ---------------------------------------------------------------- divider
write("divider.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="14" viewBox="0 0 900 14">
<defs>
  <linearGradient id="g" x1="0" x2="1" y1="0" y2="0" gradientUnits="objectBoundingBox">
    <stop offset="0" stop-color="{P1}" stop-opacity="0"/>
    <stop offset=".35" stop-color="{P1}"/>
    <stop offset=".5" stop-color="{P4}"/>
    <stop offset=".65" stop-color="{P1}"/>
    <stop offset="1" stop-color="{P1}" stop-opacity="0"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="3.5s" repeatCount="indefinite"/>
  </linearGradient>
</defs>
<rect x="0" y="6" width="900" height="2" rx="1" fill="{P2}" opacity=".18"/>
<rect x="0" y="5" width="900" height="4" rx="2" fill="url(#g)"/>
</svg>
""")


# ---------------------------------------------------------------- cards
def card(name, height, accent_label, accent_icon, body):
    stars = "".join(
        f'<circle cx="{random.randint(560, 870)}" cy="{random.randint(14, height - 14)}" r="{random.choice([1, 1.3, 1.7])}" fill="{P4}">'
        f'<animate attributeName="opacity" values="0;1;0" dur="{random.uniform(2, 4):.1f}s" begin="{random.uniform(0, 3):.1f}s" repeatCount="indefinite"/></circle>'
        for _ in range(16)
    )
    write(name, f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{height}" viewBox="0 0 880 {height}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#15102a"/><stop offset="1" stop-color="#0d1117"/>
  </linearGradient>
  <linearGradient id="border" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox">
    <stop offset="0" stop-color="{P1}"/><stop offset=".5" stop-color="{P4}"/><stop offset="1" stop-color="{P1}"/>
    <animateTransform attributeName="gradientTransform" type="rotate" values="0 .5 .5;360 .5 .5" dur="6s" repeatCount="indefinite"/>
  </linearGradient>
  <linearGradient id="shine" x1="0" x2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="clip"><rect x="2" y="2" width="876" height="{height - 4}" rx="16"/></clipPath>
</defs>
<style>
  .t  {{ font:700 19px {FONT}; fill:#ffffff }}
  .s  {{ font:400 13.5px {FONT}; fill:#c9d1d9 }}
  .me {{ font:700 13.5px {FONT}; fill:{P4} }}
  .m  {{ font:600 12px {MONO}; fill:{P3} }}
  .tag {{ font:700 11px {MONO}; fill:#ffffff; letter-spacing:1.5px }}
  .in {{ }}
  @keyframes in {{ from {{opacity:0; transform:translateY(8px)}} to {{opacity:1; transform:translateY(0)}} }}
</style>
<rect x="2" y="2" width="876" height="{height - 4}" rx="16" fill="url(#bg)" stroke="url(#border)" stroke-width="2.5"/>
<g clip-path="url(#clip)">
  {stars}
  <rect x="-300" y="0" width="220" height="{height}" fill="url(#shine)" transform="skewX(-20)">
    <animate attributeName="x" values="-300;1200" dur="4.5s" repeatCount="indefinite"/>
  </rect>
</g>
<g class="in">
  <rect x="28" y="24" width="{len(accent_label) * 8.6 + 44:.0f}" height="26" rx="13" fill="{P1}"/>
  <text x="44" y="42" class="tag">{accent_icon}  {accent_label}</text>
</g>
{body}
</svg>
""")


TITLE1 = "When Does Deep Representation Learning Help Single-Cell Clustering?"
TITLE2 = "A Sensitivity-Aware Diagnostic Benchmark for Biomedical AI Pipelines"
card("paper-card.svg", 214, "PUBLICATION · arXiv", "📄", f"""
<g class="in" style="animation-delay:.2s">
  <text x="30" y="84" class="t">{TITLE1}</text>
  <text x="30" y="110" class="t">{TITLE2}</text>
</g>
<g class="in" style="animation-delay:.45s">
  <text x="30" y="140" class="s">Nguyen Thanh Phong, Truong Viet Vu, Nguyen Ha Thu, <tspan class="me">Tran An Ky</tspan>, Tran Hoang Thong, Le Pham Thuy Hien, Nguyen Thai Anh</text>
</g>
<g class="in" style="animation-delay:.7s">
  <text x="30" y="182" class="m">🎤 Presented at ISRSD 2026 · Ibn Tofail University, Morocco   │   arXiv:2607.25288 · cs.LG · q-bio.GN</text>
</g>
""")

card("sam-card.svg", 226, "PUBLICATION · ICEEIS 2026", "📄", f"""
<g class="in">
  <text x="30" y="84" class="t">Boundary-Guided LoRA Adaptation of SAM for Robust</text>
  <text x="30" y="110" class="t">Cross-Dataset Polyp Segmentation</text>
</g>
<g class="in">
  <text x="30" y="140" class="s">Nguyen Thanh Phong, <tspan class="me">Tran An Ky</tspan>, Nguyen Nguyen Khoi, Nguyen Thi Xuan Huong, Ngo Phuc Nhan,</text>
  <text x="30" y="160" class="s">Vo Nguyen Quoc Bao, Ngo Hoang Tu, Nguyen Thai Anh</text>
</g>
<g class="in">
  <text x="30" y="196" class="m">🎤 Presented at ICEEIS 2026 · Ho Chi Minh City, Nov 26–27, 2026 · Paper No. 181</text>
</g>
""")

card("olp-card.svg", 176, "COMPETITION", "🏆", f"""
<g class="in" style="animation-delay:.2s">
  <text x="30" y="86" class="t">Vietnam Student Artificial Intelligence Olympiad 2025 — Southern Region</text>
</g>
<g class="in" style="animation-delay:.45s">
  <text x="30" y="114" class="s">Olympic Trí tuệ nhân tạo sinh viên Việt Nam · Vietnam Association for Information Processing (VAIP)</text>
</g>
<g class="in" style="animation-delay:.7s">
  <text x="30" y="148" class="m">👥 Team <tspan class="me">Crucial</tspan> · Van Lang University · Nguyen Thanh Phong, Tran An Ky, Nguyen Ha Thu</text>
</g>
""")

print("ok:", sorted(os.listdir(OUT)))
