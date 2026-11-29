"""Generate animated SVG assets for the anky06-ky profile README.

Usage (from the repo root):
    python scripts/gen_svgs.py            # writes into ./assets
    python scripts/gen_svgs.py <out_dir>  # writes somewhere else

Generates:
    header.svg, footer.svg                        animated banner and footer
    terminal.svg                                  "About me" snippet typed out line by line
    neural-net.svg, divider.svg                   small animated decorations
    paper-card.svg, sam-card.svg, olp-card.svg    achievement cards
    projects/<repo>.svg                           featured-project cards

To change any text, edit it below, re-run, and commit the updated SVGs.
The 3D contribution calendar is not generated here: the GitHub Actions
workflow builds it daily (see .github/workflows/snake.yml).
"""
import os
import random
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(os.path.join(OUT, "projects"), exist_ok=True)
random.seed(6)

P1, P2, P3, P4 = "#6a4fc7", "#8e6fd1", "#b39ddb", "#d1c4e9"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"

# Shared snippets ------------------------------------------------------------
BORDER_DEF = f"""<linearGradient id="border" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox">
    <stop offset="0" stop-color="{P1}"/><stop offset=".5" stop-color="{P4}"/><stop offset="1" stop-color="{P1}"/>
    <animateTransform attributeName="gradientTransform" type="rotate" values="0 .5 .5;360 .5 .5" dur="6s" repeatCount="indefinite"/>
  </linearGradient>"""
SHINE_DEF = """<linearGradient id="shine" x1="0" x2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>"""
# Fade-and-rise entrance. "both" keeps elements hidden during their delay;
# renderers without CSS animation simply show everything.
IN_CSS = (".in { animation: in .9s ease-out both }\n"
          "  @keyframes in { from { opacity:0; transform:translateY(8px) } to { opacity:1; transform:translateY(0) } }")


def write(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)


def twinkles(n, x0, x1, y0, y1):
    return "".join(
        f'<circle cx="{random.randint(x0, x1)}" cy="{random.randint(y0, y1)}" r="{random.choice([1, 1.3, 1.7])}" fill="{P4}">'
        f'<animate attributeName="opacity" values="0;1;0" dur="{random.uniform(2, 4):.1f}s" begin="{random.uniform(0, 3):.1f}s" repeatCount="indefinite"/></circle>'
        for _ in range(n)
    )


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


# ---------------------------------------------------------------- achievement cards
def card(name, height, accent_label, accent_icon, body):
    stars = twinkles(16, 560, 870, 14, height - 14)
    write(name, f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{height}" viewBox="0 0 880 {height}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#15102a"/><stop offset="1" stop-color="#0d1117"/>
  </linearGradient>
  {BORDER_DEF}
  {SHINE_DEF}
  <clipPath id="clip"><rect x="2" y="2" width="876" height="{height - 4}" rx="16"/></clipPath>
</defs>
<style>
  .t  {{ font:700 19px {FONT}; fill:#ffffff }}
  .s  {{ font:400 13.5px {FONT}; fill:#c9d1d9 }}
  .me {{ font:700 13.5px {FONT}; fill:{P4} }}
  .m  {{ font:600 12px {MONO}; fill:{P3} }}
  .tag {{ font:700 11px {MONO}; fill:#ffffff; letter-spacing:1.5px }}
  {IN_CSS}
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
<g class="in" style="animation-delay:.2s">
  <text x="30" y="84" class="t">Boundary-Guided LoRA Adaptation of SAM for Robust</text>
  <text x="30" y="110" class="t">Cross-Dataset Polyp Segmentation</text>
</g>
<g class="in" style="animation-delay:.45s">
  <text x="30" y="140" class="s">Nguyen Thanh Phong, <tspan class="me">Tran An Ky</tspan>, Nguyen Nguyen Khoi, Nguyen Thi Xuan Huong, Ngo Phuc Nhan,</text>
  <text x="30" y="160" class="s">Vo Nguyen Quoc Bao, Ngo Hoang Tu, Nguyen Thai Anh</text>
</g>
<g class="in" style="animation-delay:.7s">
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


# ---------------------------------------------------------------- header
def header():
    W, H = 880, 250
    particles = []
    for _ in range(30):
        x = random.randint(16, W - 16)
        drift = x + random.randint(-24, 24)
        r = random.choice([1, 1.4, 1.8, 2.3])
        dur = random.uniform(6, 12)
        begin = -random.uniform(0, dur)
        timing = f'dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"'
        particles.append(
            f'<circle cx="{x}" cy="{H + 10}" r="{r}" fill="{P4}">'
            f'<animate attributeName="cy" values="{H + 10};-10" {timing}/>'
            f'<animate attributeName="cx" values="{x};{drift};{x}" {timing}/>'
            f'<animate attributeName="opacity" values="0;.9;.9;0" keyTimes="0;.15;.8;1" {timing}/>'
            "</circle>"
        )
    wave1 = ["M0 250 L0 200 Q 220 170 440 200 T 880 195 L880 250 Z",
             "M0 250 L0 186 Q 220 214 440 190 T 880 206 L880 250 Z",
             "M0 250 L0 206 Q 220 182 440 186 T 880 190 L880 250 Z"]
    wave2 = ["M0 250 L0 214 Q 220 236 440 212 T 880 218 L880 250 Z",
             "M0 250 L0 222 Q 220 198 440 220 T 880 210 L880 250 Z",
             "M0 250 L0 208 Q 220 226 440 206 T 880 224 L880 250 Z"]

    def wave(vals, dur, begin, opacity):
        loop = ";".join(vals + vals[:1])
        return (f'<path d="{vals[0]}" fill="url(#wave)" opacity="{opacity}">'
                f'<animate attributeName="d" values="{loop}" dur="{dur}" begin="{begin}" repeatCount="indefinite"/></path>')

    # Name width is pinned with textLength so the waving hand lands right after
    # it whatever font the viewer has.
    name_w, gap, hand_w = 305, 16, 48
    name_x = round(W / 2 - (name_w + gap + hand_w) / 2)
    hand_x = name_x + name_w + gap
    write("header.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#1a1235"/><stop offset="1" stop-color="#0d1117"/>
  </linearGradient>
  {BORDER_DEF}
  {SHINE_DEF}
  <linearGradient id="wave" x1="0" x2="1">
    <stop offset="0" stop-color="{P1}"/><stop offset="1" stop-color="{P3}"/>
  </linearGradient>
  <linearGradient id="shimmer" x1="0" x2="1" gradientUnits="objectBoundingBox">
    <stop offset="0" stop-color="#ffffff"/><stop offset=".38" stop-color="#ffffff"/>
    <stop offset=".5" stop-color="{P3}"/>
    <stop offset=".62" stop-color="#ffffff"/><stop offset="1" stop-color="#ffffff"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="4s" repeatCount="indefinite"/>
  </linearGradient>
  <radialGradient id="orb">
    <stop offset="0" stop-color="{P1}" stop-opacity=".45"/><stop offset="1" stop-color="{P1}" stop-opacity="0"/>
  </radialGradient>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="1" fill="{P2}" opacity=".16"/>
  </pattern>
  <filter id="glow" x="-20%" y="-50%" width="140%" height="200%">
    <feGaussianBlur stdDeviation="8"/>
  </filter>
  <clipPath id="clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18"/></clipPath>
</defs>
<style>
  .name {{ font:800 48px {FONT}; fill:url(#shimmer) }}
  .halo {{ font:800 48px {FONT}; fill:{P1}; opacity:.7 }}
  .hand {{ font-size:44px; transform-box:fill-box; transform-origin:70% 85%; animation:wave 2.6s ease-in-out infinite }}
  @keyframes wave {{ 0%,60%,100% {{transform:rotate(0)}} 10% {{transform:rotate(16deg)}} 20% {{transform:rotate(-8deg)}}
                    30% {{transform:rotate(16deg)}} 40% {{transform:rotate(-4deg)}} 50% {{transform:rotate(10deg)}} }}
  .sub  {{ font:500 18px {FONT}; fill:#c9d1d9 }}
  .mono {{ font:600 12.5px {MONO}; fill:{P3}; letter-spacing:2.5px }}
  {IN_CSS}
</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18" fill="url(#bg)"/>
<g clip-path="url(#clip)">
  <rect width="{W}" height="{H}" fill="url(#dots)"/>
  <circle cx="170" cy="70" r="150" fill="url(#orb)">
    <animate attributeName="cx" values="170;280;170" dur="16s" repeatCount="indefinite"/>
    <animate attributeName="cy" values="70;120;70" dur="11s" repeatCount="indefinite"/>
  </circle>
  <circle cx="720" cy="170" r="170" fill="url(#orb)">
    <animate attributeName="cx" values="720;600;720" dur="18s" repeatCount="indefinite"/>
    <animate attributeName="cy" values="170;110;170" dur="13s" repeatCount="indefinite"/>
  </circle>
  {''.join(particles)}
  {wave(wave1, "14s", "0s", .45)}
  {wave(wave2, "11s", "-5s", .35)}
  <rect x="-300" y="0" width="220" height="{H}" fill="url(#shine)" transform="skewX(-20)">
    <animate attributeName="x" values="-300;1300" dur="6s" repeatCount="indefinite"/>
  </rect>
</g>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18" fill="none" stroke="url(#border)" stroke-width="2.5"/>
<g class="in" style="animation-delay:.1s">
  <text x="{name_x}" y="106" class="halo" textLength="{name_w}" lengthAdjust="spacing" filter="url(#glow)">Hi, I'm An Kỳ</text>
  <text x="{name_x}" y="106" class="name" textLength="{name_w}" lengthAdjust="spacing">Hi, I'm An Kỳ</text>
  <text x="{hand_x}" y="104" class="hand">👋</text>
</g>
<g class="in" style="animation-delay:.35s">
  <text x="{W / 2:.0f}" y="146" text-anchor="middle" class="sub">AI &amp; Machine Learning Student · Ho Chi Minh City</text>
</g>
<g class="in" style="animation-delay:.6s">
  <text x="{W / 2:.0f}" y="178" text-anchor="middle" class="mono">COMPUTER VISION · NLP · GENERATIVE AI · BIOMEDICAL AI</text>
</g>
</svg>
""")


# ---------------------------------------------------------------- footer
def footer():
    W, H = 880, 170
    wave1 = ["M0 0 L0 40 Q 220 70 440 45 T 880 50 L880 0 Z",
             "M0 0 L0 58 Q 220 40 440 60 T 880 40 L880 0 Z",
             "M0 0 L0 46 Q 220 62 440 36 T 880 62 L880 0 Z"]
    wave2 = ["M0 0 L0 26 Q 220 50 440 30 T 880 34 L880 0 Z",
             "M0 0 L0 36 Q 220 18 440 38 T 880 26 L880 0 Z",
             "M0 0 L0 22 Q 220 40 440 20 T 880 42 L880 0 Z"]

    def wave(vals, dur, begin, opacity):
        loop = ";".join(vals + vals[:1])
        return (f'<path d="{vals[0]}" fill="url(#wave)" opacity="{opacity}">'
                f'<animate attributeName="d" values="{loop}" dur="{dur}" begin="{begin}" repeatCount="indefinite"/></path>')

    write("footer.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="wave" x1="0" x2="1">
    <stop offset="0" stop-color="{P3}"/><stop offset="1" stop-color="{P1}"/>
  </linearGradient>
  <linearGradient id="shimmer" x1="0" x2="1" gradientUnits="objectBoundingBox">
    <stop offset="0" stop-color="{P2}"/><stop offset=".4" stop-color="{P2}"/>
    <stop offset=".5" stop-color="{P4}"/>
    <stop offset=".6" stop-color="{P2}"/><stop offset="1" stop-color="{P2}"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="4s" repeatCount="indefinite"/>
  </linearGradient>
</defs>
<style>
  .big  {{ font:800 30px {FONT}; fill:url(#shimmer) }}
  .mono {{ font:600 12px {MONO}; fill:{P2}; letter-spacing:2.5px }}
  .beat {{ transform-box:fill-box; transform-origin:center; animation:beat 1.4s ease-in-out infinite }}
  @keyframes beat {{ 0%,40%,100% {{transform:scale(1)}} 20% {{transform:scale(1.35)}} }}
</style>
{wave(wave1, "14s", "0s", .32)}
{wave(wave2, "11s", "-5s", .32)}
{twinkles(7, 60, 240, 78, 155)}{twinkles(7, 640, 820, 78, 155)}
<text x="{W / 2:.0f}" y="112" text-anchor="middle" class="big">Thanks for visiting ✨</text>
<text x="{W / 2:.0f}" y="146" text-anchor="middle" class="mono">MADE WITH <tspan fill="#ff6b9d">♥</tspan> IN HO CHI MINH CITY</text>
</svg>
""")


# ---------------------------------------------------------------- about-me terminal
KW, NM, STR, SLF, TXT, OUTC = "#ff79c6", "#bd93f9", "#f1fa8c", "#8be9fd", "#c9d1d9", "#50fa7b"
TERMINAL_LINES = [
    [("class ", KW), ("AnKy", NM), (":", TXT)],
    [("    def ", KW), ("__init__", NM), ("(", TXT), ("self", SLF), ("):", TXT)],
    [("        self", SLF), (".role      = ", TXT), ('"AI & Machine Learning Student @ Van Lang University"', STR)],
    [("        self", SLF), (".location  = ", TXT), ('"Ho Chi Minh City, Vietnam"', STR)],
    [("        self", SLF), (".interests = [", TXT), ('"Computer Vision"', STR), (", ", TXT), ('"NLP"', STR), (", ", TXT),
     ('"Generative AI"', STR), (", ", TXT), ('"Biomedical AI"', STR), ("]", TXT)],
    [("        self", SLF), (".learning  = [", TXT), ('"LLM agents"', STR), (", ", TXT), ('"Multimodal models"', STR),
     (", ", TXT), ('"MLOps"', STR), ("]", TXT)],
    [("        self", SLF), (".motto     = ", TXT), ('"Turn research into things people actually use."', STR)],
    [],
    [("    def ", KW), ("say_hi", NM), ("(", TXT), ("self", SLF), ("):", TXT)],
    [("        print", SLF), ("(", TXT), ('"Thanks for dropping by — let\'s build something cool together! 🚀"', STR), (")", TXT)],
    [],
    [(">>> ", P2), ("AnKy", NM), ("().", TXT), ("say_hi", NM), ("()", TXT)],
    [("Thanks for dropping by — let's build something cool together! 🚀", OUTC)],
    [(">>> ", P2)],
]
OUTPUT_LINE = 12  # printed at once instead of typed


def terminal():
    W, LH, TOP = 880, 22, 74
    H = TOP + (len(TERMINAL_LINES) - 1) * LH + 26
    T, HOLD_END, FADE_END = 16.0, 15.0, 15.6
    CHAR_W = 8.6  # upper bound for a 14px monospace glyph, so reveals never cut text short

    clips, texts = [], []
    t = 0.6
    for i, segs in enumerate(TERMINAL_LINES):
        y = TOP + i * LH
        n = sum(len(s) for s, _ in segs)
        if n == 0:
            continue
        if i == OUTPUT_LINE:
            t += 0.25
            dur = 0.05
        else:
            dur = 0.12 + n * 0.011
        a, b = t / T, (t + dur) / T
        t += dur + 0.12
        width = n * CHAR_W + 24
        if i == len(TERMINAL_LINES) - 1:
            width += 30  # room for the cursor
        clips.append(
            f'<clipPath id="l{i}"><rect x="20" y="{y - 17}" width="0" height="{LH}">'
            f'<animate attributeName="width" values="0;0;{width:.0f};{width:.0f}" keyTimes="0;{a:.4f};{b:.4f};1" dur="{T}s" repeatCount="indefinite"/>'
            "</rect></clipPath>"
        )
        spans = "".join(f'<tspan fill="{color}">{escape(s)}</tspan>' for s, color in segs)
        if i == len(TERMINAL_LINES) - 1:
            spans += (f'<tspan fill="{P3}">▋<animate attributeName="fill-opacity" values="1;0" dur="1s" '
                      'calcMode="discrete" repeatCount="indefinite"/></tspan>')
        texts.append(f'<text x="30" y="{y}" class="code" clip-path="url(#l{i})">{spans}</text>')
    assert t < HOLD_END, "typing runs past the hold window; shorten the lines or raise T"

    write("terminal.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  {BORDER_DEF}
  <clipPath id="win"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14"/></clipPath>
  {''.join(clips)}
</defs>
<style>
  .code  {{ font:500 14px {MONO}; white-space:pre }}
  .title {{ font:600 12px {MONO}; fill:#8b949e }}
</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="#0d1117"/>
<g clip-path="url(#win)">
  <rect x="0" y="0" width="{W}" height="40" fill="#161b22"/>
  <rect x="0" y="40" width="{W}" height="1" fill="#30363d"/>
</g>
<circle cx="24" cy="20" r="6" fill="#ff5f56"/><circle cx="44" cy="20" r="6" fill="#ffbd2e"/><circle cx="64" cy="20" r="6" fill="#27c93f"/>
<text x="{W / 2:.0f}" y="24" text-anchor="middle" class="title">anky@vlu: ~/profile — python3</text>
<g>
  <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{HOLD_END / T:.4f};{FADE_END / T:.4f};1" dur="{T}s" repeatCount="indefinite"/>
  {''.join(texts)}
</g>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="none" stroke="url(#border)" stroke-width="2"/>
</svg>
""")


# ---------------------------------------------------------------- featured-project cards
PY = ("Python", "#3776AB", "#ffffff")
PROJECTS = [
    ("ConveyorVision", "ConveyorVision", "👁️",
     ["Product classification on a conveyor belt", "using supervised machine learning"],
     [PY, ("OpenCV", "#5C3EE8", "#ffffff")]),
    ("UFM-Rec", "UFM-Rec", "🛒",
     ["Recommender system for new products", "on e-commerce platforms"], [PY]),
    ("Lumibeauty_bot", "Lumibeauty_bot", "💄",
     ["AI chatbot that gives cosmetics", "& skincare advice"], [PY]),
    ("CSaCLAB", "REDLINE (CSaCLAB)", "🛡️",
     ["Programmable safety layer for autonomous", "DeFi agents on Solana"],
     [("TypeScript", "#3178C6", "#ffffff"), ("Solana", "#9945FF", "#ffffff")]),
    ("AutoQuiz", "AutoQuiz", "📝",
     ["Turns any content into", "multiple-choice quizzes"], [("JavaScript", "#F7DF1E", "#000000")]),
    ("rain-latency-optimization", "rain-latency-optimization", "🌧️",
     ["Optimization course project —", "latency optimization"], [("Jupyter", "#F37626", "#ffffff")]),
]


def project_card(idx, repo, title, icon, desc, stack):
    W, H = 440, 180
    pills, x = [], 28
    for label, bg, fg in stack:
        w = len(label) * 7.2 + 22
        pills.append(
            f'<rect x="{x}" y="142" width="{w:.0f}" height="22" rx="11" fill="{bg}"/>'
            f'<text x="{x + w / 2:.0f}" y="157" text-anchor="middle" class="pill" fill="{fg}">{label}</text>'
        )
        x += w + 8
    desc_svg = "".join(
        f'<text x="28" y="{110 + k * 19}" class="d">{escape(line)}</text>' for k, line in enumerate(desc)
    )
    write(f"projects/{repo.lower()}.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#15102a"/><stop offset="1" stop-color="#0d1117"/>
  </linearGradient>
  {BORDER_DEF}
  {SHINE_DEF}
  <clipPath id="clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14"/></clipPath>
</defs>
<style>
  .t    {{ font:700 18px {FONT}; fill:#ffffff }}
  .r    {{ font:600 11.5px {MONO}; fill:{P3} }}
  .d    {{ font:400 13.5px {FONT}; fill:#c9d1d9 }}
  .pill {{ font:700 11px {MONO} }}
  .go   {{ font:700 18px {FONT}; fill:{P3}; animation:bob 2s ease-in-out infinite }}
  @keyframes bob {{ 0%,100% {{transform:translate(0,0)}} 50% {{transform:translate(3px,-3px)}} }}
  {IN_CSS}
</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="url(#bg)" stroke="url(#border)" stroke-width="2"/>
<g clip-path="url(#clip)">
  {twinkles(8, 250, 425, 12, 120)}
  <rect x="-300" y="0" width="160" height="{H}" fill="url(#shine)" transform="skewX(-20)">
    <animate attributeName="x" values="-300;700" dur="5s" begin="{idx * 0.8:.1f}s" repeatCount="indefinite"/>
  </rect>
</g>
<g class="in">
  <circle cx="54" cy="56" r="25" fill="none" stroke="{P3}" stroke-width="2">
    <animate attributeName="r" values="25;36" dur="2.6s" begin="{idx * 0.4:.1f}s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values=".7;0" dur="2.6s" begin="{idx * 0.4:.1f}s" repeatCount="indefinite"/>
  </circle>
  <circle cx="54" cy="56" r="25" fill="{P1}" fill-opacity=".3" stroke="{P2}" stroke-width="1.5"/>
  <text x="54" y="65" text-anchor="middle" font-size="24">{icon}</text>
  <text x="94" y="52" class="t">{escape(title)}</text>
  <text x="94" y="74" class="r">anky06-ky/{escape(repo)}</text>
  <text x="{W - 26}" y="40" text-anchor="end" class="go">↗</text>
</g>
<g class="in" style="animation-delay:.25s">{desc_svg}</g>
<g class="in" style="animation-delay:.45s">{''.join(pills)}</g>
</svg>
""")


header()
footer()
terminal()
for i, p in enumerate(PROJECTS):
    project_card(i, *p)

print("ok:", sorted(os.listdir(OUT)), sorted(os.listdir(os.path.join(OUT, "projects"))))
