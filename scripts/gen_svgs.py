"""Generate animated Landscape SVG assets for the anky06-ky GitHub profile README.

Usage (from the repo root):
    python scripts/gen_svgs.py            # writes into ./assets
    python scripts/gen_svgs.py <out_dir>  # writes somewhere else

Generates:
    header.svg, footer.svg                        widescreen cosmic night-landscape banner & footer
    divider.svg                                   dual-pulse animated horizon divider
    terminal.svg, neural-net.svg                  landscape 2-column About Me companion panels
    paper-card.svg, sam-card.svg, olp-card.svg    2-column research cards + wide competition ribbon
    stack-languages.svg, stack-aiml.svg,
    stack-tools.svg                               3-column animated Tech Stack Bento cards
    projects/<repo>.svg                           3x2 widescreen Featured Project cards

Every generated SVG is validated for well-formed XML before saving.
The 3D contribution calendar & snake SVGs are built daily via .github/workflows/snake.yml.
"""
import os
import random
import sys
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(os.path.join(OUT, "projects"), exist_ok=True)
random.seed(42)

# Signature cosmic violet palette + subtle cyber accents
BG0, BG1, BG2 = "#0b0818", "#161030", "#0d1117"
P1, P2, P3, P4 = "#6a4fc7", "#8e6fd1", "#b39ddb", "#d1c4e9"
CYAN, PINK, MINT = "#67e8f9", "#f472b6", "#50fa7b"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"

BORDER_DEF = f"""<linearGradient id="border" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox">
    <stop offset="0" stop-color="{P1}"/><stop offset=".35" stop-color="{P4}"/>
    <stop offset=".55" stop-color="{CYAN}" stop-opacity=".75"/><stop offset=".75" stop-color="{P2}"/><stop offset="1" stop-color="{P1}"/>
    <animateTransform attributeName="gradientTransform" type="rotate" values="0 .5 .5;360 .5 .5" dur="7s" repeatCount="indefinite"/>
  </linearGradient>"""

SHINE_DEF = """<linearGradient id="shine" x1="0" x2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset=".5" stop-color="#fff" stop-opacity=".075"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>"""

# Subtle rise without hiding elements on initial paint (keeps text 100% crisp from frame 0)
IN_CSS = (
    ".in { animation: in .5s ease-out }\n"
    "  @keyframes in { from { opacity:.85; transform:translateY(4px) } to { opacity:1; transform:translateY(0) } }"
)


def write(name, svg):
    # Strictly validate XML so GitHub never fails to render any SVG
    ET.fromstring(svg.encode("utf-8"))
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)


def twinkles(n, x0, x1, y0, y1, colors=(P4, "#ffffff", P3)):
    out = []
    for _ in range(n):
        cx = random.randint(x0, x1)
        cy = random.randint(y0, y1)
        r = random.choice([0.9, 1.2, 1.5, 1.9])
        dur = random.uniform(2.0, 4.4)
        begin = -random.uniform(0, dur)
        col = random.choice(colors)
        out.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}">'
            f'<animate attributeName="opacity" values="0.15;1;0.15" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
            "</circle>"
        )
    return "".join(out)


def shooting_star(x0, y0, dx, dy, dur, begin, stroke_w=1.8):
    # Animated meteor streaking cleanly across the night sky
    x1, y1 = x0 + dx, y0 + dy
    return (
        f'<g opacity="0">'
        f'<line x1="0" y1="0" x2="-62" y2="-20" stroke="url(#meteor)" stroke-width="{stroke_w}" stroke-linecap="round"/>'
        f'<circle cx="0" cy="0" r="2.2" fill="#ffffff" filter="url(#softglow)"/>'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="{x0} {y0};{x1} {y1};{x1} {y1}" keyTimes="0;0.22;1" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;1;0.9;0;0" keyTimes="0;0.04;0.18;0.24;1" '
        f'dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
        "</g>"
    )


# ---------------------------------------------------------------- 1. Widescreen Cosmic Landscape Header (1200x300)
def header():
    W, H = 1200, 300
    stars = twinkles(48, 20, W - 20, 14, 195, colors=(P4, "#ffffff", P3, CYAN))

    # Rising ambient firefly particles along the landscape horizon
    particles = []
    for _ in range(28):
        x = random.randint(24, W - 24)
        drift = x + random.randint(-28, 28)
        r = random.choice([1.0, 1.4, 1.8, 2.2])
        dur = random.uniform(6.5, 12.5)
        begin = -random.uniform(0, dur)
        col = random.choice([P4, P3, CYAN])
        t = f'dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"'
        particles.append(
            f'<circle cx="{x}" cy="{H + 8}" r="{r}" fill="{col}">'
            f'<animate attributeName="cy" values="{H + 8};75" {t}/>'
            f'<animate attributeName="cx" values="{x};{drift};{x}" {t}/>'
            f'<animate attributeName="opacity" values="0;.85;.75;0" keyTimes="0;.2;.8;1" {t}/>'
            "</circle>"
        )

    # Undulating aurora borealis ribbons in the upper cosmic sky
    aurora1 = [
        "M-40 120 Q 260 35 560 95 T 1240 65 L1240 155 Q 920 120 600 155 T -40 175 Z",
        "M-40 95 Q 280 125 590 60 T 1240 105 L1240 175 Q 900 155 580 120 T -40 160 Z",
        "M-40 135 Q 250 55 540 115 T 1240 75 L1240 165 Q 910 135 570 165 T -40 185 Z",
    ]
    aurora2 = [
        "M-40 75 Q 340 130 680 55 T 1240 95 L1240 140 Q 860 105 540 145 T -40 125 Z",
        "M-40 105 Q 320 45 650 110 T 1240 60 L1240 125 Q 880 145 560 95 T -40 145 Z",
        "M-40 85 Q 360 115 690 70 T 1240 115 L1240 155 Q 870 115 550 130 T -40 135 Z",
    ]

    # Subtle glowing mist/water reflection waves at the bottom foreground
    wave1 = [
        "M0 300 L0 264 Q 300 248 600 266 T 1200 258 L1200 300 Z",
        "M0 300 L0 256 Q 300 272 600 256 T 1200 268 L1200 300 Z",
        "M0 300 L0 268 Q 300 254 600 262 T 1200 254 L1200 300 Z",
    ]
    wave2 = [
        "M0 300 L0 276 Q 300 288 600 274 T 1200 280 L1200 300 Z",
        "M0 300 L0 282 Q 300 268 600 282 T 1200 272 L1200 300 Z",
        "M0 300 L0 272 Q 300 284 600 270 T 1200 284 L1200 300 Z",
    ]

    def morph_path(vals, fill, dur, begin, opacity):
        loop = ";".join(vals + vals[:1])
        return (
            f'<path d="{vals[0]}" fill="{fill}" opacity="{opacity}">'
            f'<animate attributeName="d" values="{loop}" dur="{dur}" begin="{begin}" repeatCount="indefinite"/>'
            "</path>"
        )

    # Subtle constellation on left sky with travelling light pulse
    const_path = "M72 86 L138 56 L204 82 L176 134 L104 128 Z"
    const_nodes = [(72, 86), (138, 56), (204, 82), (176, 134), (104, 128)]
    const_svg = (
        f'<path d="{const_path}" fill="none" stroke="{P3}" stroke-width="1" stroke-opacity=".28"/>'
        + "".join(
            f'<circle cx="{cx}" cy="{cy}" r="2.6" fill="{P4}" opacity=".75">'
            f'<animate attributeName="r" values="2.2;3.6;2.2" dur="3.4s" begin="{i * 0.5:.1f}s" repeatCount="indefinite"/>'
            "</circle>"
            for i, (cx, cy) in enumerate(const_nodes)
        )
        + f'<circle r="3" fill="{CYAN}" filter="url(#softglow)">'
        f'<animateMotion dur="7s" repeatCount="indefinite" path="{const_path}"/>'
        "</circle>"
    )

    # Celestial moon + orbiting AI ring on the right landscape sky
    moon_x, moon_y = 1048, 92
    moon_svg = f"""
    <g transform="translate({moon_x},{moon_y})">
      <circle cx="0" cy="0" r="68" fill="url(#moonGlow)"/>
      <ellipse cx="0" cy="0" rx="54" ry="18" fill="none" stroke="{P3}" stroke-width="1.2" stroke-opacity=".45" transform="rotate(-18)"/>
      <ellipse cx="0" cy="0" rx="40" ry="13" fill="none" stroke="{CYAN}" stroke-width="1" stroke-opacity=".4" stroke-dasharray="4 4" transform="rotate(22)">
        <animateTransform attributeName="transform" type="rotate" values="22;382" dur="22s" repeatCount="indefinite"/>
      </ellipse>
      <circle cx="0" cy="0" r="24" fill="url(#moonBody)"/>
      <circle cx="8" cy="-6" r="19" fill="#171033" opacity=".42"/>
      <g transform="rotate(-18)">
        <circle r="3.4" fill="{CYAN}" filter="url(#softglow)">
          <animateMotion dur="8s" repeatCount="indefinite" path="M-54 0 A 54 18 0 1 0 54 0 A 54 18 0 1 0 -54 0"/>
        </circle>
        <circle r="2.4" fill="{P4}">
          <animateMotion dur="8s" begin="-4s" repeatCount="indefinite" path="M-54 0 A 54 18 0 1 0 54 0 A 54 18 0 1 0 -54 0"/>
        </circle>
      </g>
    </g>"""

    # Layered cosmic mountain landscape silhouettes (far -> mid -> near)
    mountains = f"""
    <path d="M0 265 L0 218 L95 162 L185 202 L290 144 L410 198 L535 152 L650 196 L790 138 L915 188 L1040 146 L1145 190 L1200 172 L1200 265 Z"
          fill="url(#mtnFar)" opacity=".85"/>
    <path d="M0 280 L0 232 L120 186 L245 224 L375 174 L510 222 L665 178 L820 220 L955 168 L1090 214 L1200 194 L1200 280 Z"
          fill="url(#mtnMid)" opacity=".92"/>
    <path d="M0 300 L0 252 L160 218 L310 248 L480 214 L640 248 L815 212 L995 246 L1130 222 L1200 238 L1200 300 Z"
          fill="#0f0b22"/>
    <path d="M0 252 L160 218 L310 248 L480 214 L640 248 L815 212 L995 246 L1130 222 L1200 238"
          fill="none" stroke="{P3}" stroke-width="1.2" stroke-opacity=".35"/>"""

    meteors = (
        shooting_star(340, 26, 230, 76, 7.5, 0.8, 1.8)
        + shooting_star(830, 18, 210, 70, 9.2, 3.6, 1.5)
        + shooting_star(560, 38, 190, 62, 11.0, 6.4, 1.3)
    )

    name_w, gap, hand_w = 345, 16, 48
    name_x = round(W / 2 - (name_w + gap + hand_w) / 2)
    hand_x = name_x + name_w + gap

    write("header.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#090617"/>
    <stop offset=".48" stop-color="#19103a"/>
    <stop offset=".82" stop-color="#2c1b5e"/>
    <stop offset="1" stop-color="#0d1117"/>
  </linearGradient>
  {BORDER_DEF}
  {SHINE_DEF}
  <linearGradient id="auroraG1" x1="0" x2="1">
    <stop offset="0" stop-color="{P1}" stop-opacity="0"/>
    <stop offset=".3" stop-color="{P2}" stop-opacity=".55"/>
    <stop offset=".6" stop-color="{CYAN}" stop-opacity=".42"/>
    <stop offset=".85" stop-color="{P3}" stop-opacity=".48"/>
    <stop offset="1" stop-color="{P1}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="auroraG2" x1="0" x2="1">
    <stop offset="0" stop-color="{PINK}" stop-opacity="0"/>
    <stop offset=".35" stop-color="{P1}" stop-opacity=".48"/>
    <stop offset=".7" stop-color="{PINK}" stop-opacity=".3"/>
    <stop offset="1" stop-color="{P3}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="mtnFar" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#2a1c5a"/><stop offset="1" stop-color="#130d2b"/>
  </linearGradient>
  <linearGradient id="mtnMid" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1d1342"/><stop offset="1" stop-color="#0f0a21"/>
  </linearGradient>
  <linearGradient id="wave" x1="0" x2="1">
    <stop offset="0" stop-color="{P1}"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".75"/><stop offset="1" stop-color="{P3}"/>
  </linearGradient>
  <linearGradient id="meteor" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#ffffff" stop-opacity="1"/>
    <stop offset="1" stop-color="{P3}" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="moonGlow">
    <stop offset="0" stop-color="{P3}" stop-opacity=".42"/>
    <stop offset=".55" stop-color="{P1}" stop-opacity=".16"/>
    <stop offset="1" stop-color="{P1}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="moonBody" cx="35%" cy="35%" r="70%">
    <stop offset="0" stop-color="#ffffff"/><stop offset=".6" stop-color="{P4}"/><stop offset="1" stop-color="{P2}"/>
  </radialGradient>
  <radialGradient id="horizonGlow" cx="50%" cy="100%" r="65%">
    <stop offset="0" stop-color="{P2}" stop-opacity=".45"/><stop offset="1" stop-color="{P1}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="shimmer" x1="0" x2="1" gradientUnits="objectBoundingBox">
    <stop offset="0" stop-color="#ffffff"/><stop offset=".38" stop-color="#ffffff"/>
    <stop offset=".5" stop-color="{P4}"/>
    <stop offset=".62" stop-color="#ffffff"/><stop offset="1" stop-color="#ffffff"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="4s" repeatCount="indefinite"/>
  </linearGradient>
  <filter id="glow" x="-20%" y="-50%" width="140%" height="200%">
    <feGaussianBlur stdDeviation="7"/>
  </filter>
  <filter id="softglow" x="-100%" y="-100%" width="300%" height="300%">
    <feGaussianBlur stdDeviation="2.5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18"/></clipPath>
</defs>
<style>
  .pill {{ font:700 11px {MONO}; fill:{P4}; letter-spacing:1.4px }}
  .name {{ font:800 54px {FONT}; fill:url(#shimmer) }}
  .halo {{ font:800 54px {FONT}; fill:{P1}; opacity:.75 }}
  .hand {{ font-size:48px; transform-box:fill-box; transform-origin:70% 85%; animation:wave 2.6s ease-in-out infinite }}
  @keyframes wave {{ 0%,60%,100% {{transform:rotate(0)}} 10% {{transform:rotate(16deg)}} 20% {{transform:rotate(-8deg)}}
                    30% {{transform:rotate(16deg)}} 40% {{transform:rotate(-4deg)}} 50% {{transform:rotate(10deg)}} }}
  .sub  {{ font:500 18.5px {FONT}; fill:#e6edf3 }}
  .mono {{ font:600 12.5px {MONO}; fill:{P4}; letter-spacing:2.4px }}
  {IN_CSS}
</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18" fill="url(#sky)"/>
<g clip-path="url(#clip)">
  <rect x="0" y="90" width="{W}" height="180" fill="url(#horizonGlow)"/>
  {stars}
  {morph_path(aurora1, "url(#auroraG1)", "15s", "0s", ".65")}
  {morph_path(aurora2, "url(#auroraG2)", "12s", "-4s", ".55")}
  {const_svg}
  {moon_svg}
  {meteors}
  {mountains}
  {''.join(particles)}
  {morph_path(wave1, "url(#wave)", "13s", "0s", ".32")}
  {morph_path(wave2, "url(#wave)", "10s", "-4s", ".24")}
  <rect x="-320" y="0" width="240" height="{H}" fill="url(#shine)" transform="skewX(-20)">
    <animate attributeName="x" values="-320;1600" dur="7s" repeatCount="indefinite"/>
  </rect>
</g>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18" fill="none" stroke="url(#border)" stroke-width="2.5"/>

<!-- Live status pill -->
<g class="in">
  <rect x="422" y="24" width="356" height="26" rx="13" fill="#120c28" fill-opacity=".86" stroke="{P2}" stroke-opacity=".65" stroke-width="1"/>
  <circle cx="442" cy="37" r="4" fill="{MINT}">
    <animate attributeName="opacity" values="1;.35;1" dur="1.8s" repeatCount="indefinite"/>
  </circle>
  <circle cx="442" cy="37" r="4" fill="none" stroke="{MINT}" stroke-width="1.5">
    <animate attributeName="r" values="4;10" dur="1.8s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values=".8;0" dur="1.8s" repeatCount="indefinite"/>
  </circle>
  <text x="456" y="41" class="pill">OPEN TO AI RESEARCH &amp; INTERNSHIPS</text>
</g>

<!-- Hero Name -->
<g class="in">
  <text x="{name_x}" y="120" class="halo" textLength="{name_w}" lengthAdjust="spacing" filter="url(#glow)">Hi, I'm An Kỳ</text>
  <text x="{name_x}" y="120" class="name" textLength="{name_w}" lengthAdjust="spacing">Hi, I'm An Kỳ</text>
  <text x="{hand_x}" y="118" class="hand">👋</text>
</g>
<g class="in">
  <text x="{W / 2:.0f}" y="160" text-anchor="middle" class="sub">AI &amp; Machine Learning Student @ Van Lang University · Ho Chi Minh City</text>
</g>
<g class="in">
  <rect x="266" y="180" width="668" height="30" rx="15" fill="#0d0a1e" fill-opacity=".78" stroke="{P2}" stroke-opacity=".48" stroke-width="1"/>
  <text x="{W / 2:.0f}" y="199" text-anchor="middle" class="mono">COMPUTER VISION  ✦  NLP  ✦  GENERATIVE AI  ✦  BIOMEDICAL AI</text>
</g>
</svg>
""")


# ---------------------------------------------------------------- 2. Dual-Pulse Horizon Divider (1200x18)
def divider():
    W, H = 1200, 18
    write("divider.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="g1" x1="0" x2="1" y1="0" y2="0" gradientUnits="objectBoundingBox">
    <stop offset="0" stop-color="{P1}" stop-opacity="0"/>
    <stop offset=".4" stop-color="{P2}"/>
    <stop offset=".5" stop-color="{P4}"/>
    <stop offset=".6" stop-color="{CYAN}" stop-opacity=".8"/>
    <stop offset="1" stop-color="{P1}" stop-opacity="0"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="3.6s" repeatCount="indefinite"/>
  </linearGradient>
  <linearGradient id="g2" x1="0" x2="1" y1="0" y2="0" gradientUnits="objectBoundingBox">
    <stop offset="0" stop-color="{P1}" stop-opacity="0"/>
    <stop offset=".45" stop-color="{P3}"/>
    <stop offset=".55" stop-color="{P4}"/>
    <stop offset="1" stop-color="{P1}" stop-opacity="0"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="1 0;-1 0" dur="4.8s" repeatCount="indefinite"/>
  </linearGradient>
</defs>
<rect x="0" y="8" width="{W}" height="2" rx="1" fill="{P2}" opacity=".18"/>
<rect x="0" y="7" width="{W}" height="4" rx="2" fill="url(#g1)"/>
<rect x="0" y="8" width="{W}" height="2" rx="1" fill="url(#g2)" opacity=".85"/>
<g transform="translate({W // 2}, 9)">
  <polygon points="0,-6 6,0 0,6 -6,0" fill="{P4}">
    <animate attributeName="opacity" values=".5;1;.5" dur="2.2s" repeatCount="indefinite"/>
    <animateTransform attributeName="transform" type="scale" values=".85;1.18;.85" dur="2.2s" repeatCount="indefinite"/>
  </polygon>
</g>
</svg>
""")


# ---------------------------------------------------------------- 3. About Me Landscape Left: Terminal (690x340)
KW, NM, STR, SLF, TXT, OUTC = "#ff79c6", "#bd93f9", "#f1fa8c", "#8be9fd", "#c9d1d9", "#50fa7b"
TERMINAL_LINES = [
    [("class ", KW), ("AnKy", NM), (":", TXT)],
    [("    def ", KW), ("__init__", NM), ("(", TXT), ("self", SLF), ("):", TXT)],
    [("        self", SLF), (".role      = ", TXT), ('"AI & ML Student @ Van Lang Univ."', STR)],
    [("        self", SLF), (".location  = ", TXT), ('"Ho Chi Minh City, Vietnam"', STR)],
    [("        self", SLF), (".interests = [", TXT), ('"CV"', STR), (", ", TXT), ('"NLP"', STR), (", ", TXT),
     ('"GenAI"', STR), (", ", TXT), ('"Biomedical AI"', STR), ("]", TXT)],
    [("        self", SLF), (".learning  = [", TXT), ('"LLM Agents"', STR), (", ", TXT), ('"Multimodal"', STR),
     (", ", TXT), ('"MLOps"', STR), ("]", TXT)],
    [("        self", SLF), (".motto     = ", TXT), ('"Turn research into real products."', STR)],
    [],
    [("    def ", KW), ("say_hi", NM), ("(", TXT), ("self", SLF), ("):", TXT)],
    [("        print", SLF), ("(", TXT), ('"Let\'s build something cool together! 🚀"', STR), (")", TXT)],
    [],
    [(">>> ", P2), ("AnKy", NM), ("().", TXT), ("say_hi", NM), ("()", TXT)],
    [("Let's build something cool together! 🚀", OUTC)],
    [(">>> ", P2)],
]
OUTPUT_LINE = 12


def terminal():
    W, H, LH, TOP = 690, 340, 20, 64
    T, HOLD_END, FADE_END = 15.0, 14.0, 14.6
    CHAR_W = 8.1

    clips, texts = [], []
    t = 0.08
    for i, segs in enumerate(TERMINAL_LINES):
        y = TOP + i * LH
        n = sum(len(s) for s, _ in segs)
        if n == 0:
            continue
        assert n <= 76, f"Terminal line {i} too long ({n} chars)"
        if i == OUTPUT_LINE:
            t += 0.25
            dur = 0.05
        else:
            dur = 0.12 + n * 0.011
        a, b = t / T, (t + dur) / T
        t += dur + 0.10
        width = n * CHAR_W + 24
        if i == len(TERMINAL_LINES) - 1:
            width += 28
        clips.append(
            f'<clipPath id="l{i}"><rect x="18" y="{y - 15}" width="0" height="{LH}">'
            f'<animate attributeName="width" values="0;0;{width:.0f};{width:.0f}" keyTimes="0;{a:.4f};{b:.4f};1" dur="{T}s" repeatCount="indefinite"/>'
            "</rect></clipPath>"
        )
        spans = "".join(f'<tspan fill="{color}">{escape(s)}</tspan>' for s, color in segs)
        if i == len(TERMINAL_LINES) - 1:
            spans += (
                f'<tspan fill="{P3}">▋<animate attributeName="fill-opacity" values="1;0" dur="0.9s" '
                'calcMode="discrete" repeatCount="indefinite"/></tspan>'
            )
        texts.append(f'<text x="24" y="{y}" class="code" clip-path="url(#l{i})">{spans}</text>')
    assert t < HOLD_END, f"typing ({t:.2f}s) exceeds hold window ({HOLD_END}s)"

    write("terminal.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  {BORDER_DEF}
  {SHINE_DEF}
  <clipPath id="win"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14"/></clipPath>
  {''.join(clips)}
</defs>
<style>
  .code  {{ font:500 12.8px {MONO}; white-space:pre }}
  .title {{ font:600 11.5px {MONO}; fill:#8b949e }}
  .live  {{ font:700 10px {MONO}; fill:{MINT}; letter-spacing:1px }}
</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="#0d1117"/>
<g clip-path="url(#win)">
  <rect x="0" y="0" width="{W}" height="38" fill="#161b22"/>
  <rect x="0" y="38" width="{W}" height="1" fill="#30363d"/>
  <rect x="-220" y="39" width="160" height="{H - 39}" fill="url(#shine)" transform="skewX(-18)">
    <animate attributeName="x" values="-220;960" dur="8s" repeatCount="indefinite"/>
  </rect>
</g>
<circle cx="22" cy="19" r="5.5" fill="#ff5f56"/><circle cx="40" cy="19" r="5.5" fill="#ffbd2e"/><circle cx="58" cy="19" r="5.5" fill="#27c93f"/>
<text x="{W / 2:.0f}" y="23" text-anchor="middle" class="title">anky@vlu: ~/profile — python3</text>
<circle cx="{W - 58}" cy="19" r="3.5" fill="{MINT}">
  <animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/>
</circle>
<text x="{W - 48}" y="22.5" class="live">LIVE</text>
<g>
  <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{HOLD_END / T:.4f};{FADE_END / T:.4f};1" dur="{T}s" repeatCount="indefinite"/>
  {''.join(texts)}
</g>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="none" stroke="url(#border)" stroke-width="2"/>
</svg>
""")


# ---------------------------------------------------------------- 4. About Me Landscape Right: Neural Net + Highlights (490x340)
def neural_net():
    W, H = 490, 340
    layers = [3, 5, 5, 2]
    xs = [68, 186, 304, 422]
    nodes = []
    for li, n in enumerate(layers):
        span = 148
        if n < 5:
            gap = 42
            top = 132 - gap * (n - 1) / 2
        else:
            gap = span / (n - 1)
            top = 132 - span / 2
        nodes.append([(xs[li], round(top + i * gap)) for i in range(n)])

    edges = []
    for li in range(len(layers) - 1):
        for a in nodes[li]:
            for b in nodes[li + 1]:
                edges.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}"/>')

    pulses = []
    for k in range(12):
        path = [random.choice(layer) for layer in nodes]
        d = "M" + " L".join(f"{x} {y}" for x, y in path)
        begin = round(k * 0.36, 2)
        col = CYAN if k % 3 == 0 else P4
        pulses.append(
            f'<path d="{d}" class="trail" stroke="{col}" style="animation-delay:{begin}s"/>'
            f'<circle r="3.8" fill="{col}" opacity="0" filter="url(#glow)">'
            f'<animateMotion dur="3.0s" begin="{begin}s" repeatCount="indefinite" path="{d}"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.85;1" dur="3.0s" begin="{begin}s" repeatCount="indefinite"/>'
            "</circle>"
        )

    node_svg = []
    for li, layer in enumerate(nodes):
        for i, (x, y) in enumerate(layer):
            delay = round((li * 0.45 + i * 0.19) % 2.4, 2)
            node_svg.append(
                f'<circle cx="{x}" cy="{y}" r="10.5" class="node" style="animation-delay:{delay}s"/>'
            )

    labels = ["INPUT", "HIDDEN", "HIDDEN", "OUTPUT"]
    label_svg = "".join(
        f'<text x="{x}" y="232" text-anchor="middle" class="lbl">{t}</text>' for x, t in zip(xs, labels)
    )

    # Bottom integrated highlight chips inside the same card
    chips = [
        (22, 254, 218, "📄 2 Papers · ISRSD & ICEEIS '26", P1),
        (250, 254, 218, "🔬 NCKHSV Researcher @ VLU", "#3b2f63"),
        (22, 292, 218, "🏆 OLP AI 2025 · Team Crucial", "#3b2f63"),
        (250, 292, 218, "🤝 Open to Internships & AI", P1),
    ]
    chips_svg = "".join(
        f'<rect x="{cx}" y="{cy}" width="{cw}" height="28" rx="9" fill="{bg}" fill-opacity=".42" stroke="{P2}" stroke-opacity=".55" stroke-width="1"/>'
        f'<text x="{cx + cw / 2:.0f}" y="{cy + 18}" text-anchor="middle" class="chip">{escape(txt)}</text>'
        for cx, cy, cw, txt, bg in chips
    )

    write("neural-net.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#161030"/><stop offset="1" stop-color="#0d1117"/>
  </linearGradient>
  {BORDER_DEF}
  {SHINE_DEF}
  <filter id="glow" x="-200%" y="-200%" width="500%" height="500%">
    <feGaussianBlur stdDeviation="2.8" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <radialGradient id="ng" cx="35%" cy="35%" r="70%">
    <stop offset="0" stop-color="{P4}"/><stop offset="1" stop-color="{P1}"/>
  </radialGradient>
  <clipPath id="clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14"/></clipPath>
</defs>
<style>
  .hdr   {{ font:700 11px {MONO}; fill:{P3}; letter-spacing:1.6px }}
  .edges line {{ stroke:{P2}; stroke-width:1; opacity:.22 }}
  .trail {{ fill:none; stroke-width:1.8; stroke-dasharray:460; stroke-dashoffset:460;
           opacity:0; animation:trail 3.0s linear infinite }}
  @keyframes trail {{ 0% {{stroke-dashoffset:460; opacity:0}} 12% {{opacity:.6}}
                      85% {{opacity:.25}} 100% {{stroke-dashoffset:0; opacity:0}} }}
  .node {{ fill:url(#ng); stroke:{P4}; stroke-width:1.4; transform-box:fill-box; transform-origin:center;
          animation:pulse 2.4s ease-in-out infinite }}
  @keyframes pulse {{ 0%,100% {{transform:scale(1); opacity:.85}} 50% {{transform:scale(1.18); opacity:1}} }}
  .lbl  {{ font:600 10px {MONO}; fill:{P2}; letter-spacing:1.2px }}
  .chip {{ font:600 11.2px {FONT}; fill:#e6edf3 }}
</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="url(#bg)"/>
<g clip-path="url(#clip)">
  {twinkles(14, 16, W - 16, 16, 230)}
  <rect x="-240" y="0" width="160" height="{H}" fill="url(#shine)" transform="skewX(-18)">
    <animate attributeName="x" values="-240;760" dur="6.5s" repeatCount="indefinite"/>
  </rect>
</g>
<text x="24" y="26" class="hdr">✦ NEURAL PROFILE · FORWARD PASS</text>
<g class="edges">{''.join(edges)}</g>
{''.join(pulses)}
{''.join(node_svg)}
{label_svg}
<line x1="22" y1="242" x2="{W - 22}" y2="242" stroke="{P2}" stroke-opacity=".22" stroke-width="1"/>
{chips_svg}
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="none" stroke="url(#border)" stroke-width="2"/>
</svg>
""")


# ---------------------------------------------------------------- 5. Publications (2 side-by-side 590x252 cards) + OLP Wide Ribbon (1200x126)
def publication_card(filename, tag_text, title_lines, summary_line, authors_svg, badges, motif_svg, delay_offset=0.0, clickable=False):
    W, H = 590, 252
    pills, x = [], 26
    for label, bg, fg in badges:
        w = len(label) * 6.9 + 20
        pills.append(
            f'<rect x="{x:.0f}" y="206" width="{w:.0f}" height="24" rx="12" fill="{bg}"/>'
            f'<text x="{x + w / 2:.0f}" y="222" text-anchor="middle" class="pill" fill="{fg}">{escape(label)}</text>'
        )
        x += w + 8

    titles_svg = "".join(
        f'<text x="26" y="{84 + idx * 24}" class="t">{escape(line)}</text>' for idx, line in enumerate(title_lines)
    )
    arrow_svg = f'<text x="{W - 24}" y="38" text-anchor="end" class="go">↗</text>' if clickable else ""
    tag_w = len(tag_text) * 7.2 + 34

    write(filename, f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#171133"/><stop offset="1" stop-color="#0d1117"/>
  </linearGradient>
  {BORDER_DEF}
  {SHINE_DEF}
  <clipPath id="clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="16"/></clipPath>
</defs>
<style>
  .tag  {{ font:700 10.5px {MONO}; fill:#ffffff; letter-spacing:1.3px }}
  .t    {{ font:700 17.5px {FONT}; fill:#ffffff }}
  .sub  {{ font:400 13px {FONT}; fill:#b1bac4 }}
  .s    {{ font:400 12px {FONT}; fill:#9ea7b3 }}
  .me   {{ font:700 12px {FONT}; fill:{P4} }}
  .pill {{ font:700 10.5px {MONO} }}
  .go   {{ font:700 18px {FONT}; fill:{P3}; animation:bob 2s ease-in-out infinite }}
  @keyframes bob {{ 0%,100% {{transform:translate(0,0)}} 50% {{transform:translate(3px,-3px)}} }}
  {IN_CSS}
</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="16" fill="url(#bg)"/>
<g clip-path="url(#clip)">
  {twinkles(14, 340, W - 16, 16, H - 16)}
  {motif_svg}
  <rect x="-260" y="0" width="180" height="{H}" fill="url(#shine)" transform="skewX(-20)">
    <animate attributeName="x" values="-260;900" dur="5.2s" begin="{delay_offset:.1f}s" repeatCount="indefinite"/>
  </rect>
</g>
<g class="in">
  <rect x="26" y="22" width="{tag_w:.0f}" height="24" rx="12" fill="{P1}"/>
  <text x="40" y="38" class="tag">{escape(tag_text)}</text>
  {arrow_svg}
</g>
<g class="in" style="animation-delay:.18s">
  {titles_svg}
</g>
<g class="in" style="animation-delay:.32s">
  <text x="26" y="138" class="sub">{escape(summary_line)}</text>
</g>
<g class="in" style="animation-delay:.46s">
  {authors_svg}
</g>
<g class="in" style="animation-delay:.6s">
  {''.join(pills)}
</g>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="16" fill="none" stroke="url(#border)" stroke-width="2.2"/>
</svg>
""")


def publications_and_olp():
    # Motif 1: animated single-cell cluster constellation on right edge
    cluster_pts = [(505, 92, P3), (534, 78, CYAN), (546, 108, P4), (516, 122, P2), (558, 86, P3)]
    cluster_motif = (
        '<g opacity=".38">'
        '<line x1="505" y1="92" x2="534" y2="78" stroke="#8e6fd1" stroke-width="1"/>'
        '<line x1="534" y1="78" x2="546" y2="108" stroke="#67e8f9" stroke-width="1"/>'
        '<line x1="505" y1="92" x2="516" y2="122" stroke="#8e6fd1" stroke-width="1"/>'
        '<line x1="516" y1="122" x2="546" y2="108" stroke="#b39ddb" stroke-width="1"/>'
        '<line x1="534" y1="78" x2="558" y2="86" stroke="#b39ddb" stroke-width="1"/>'
        + "".join(
            f'<circle cx="{cx}" cy="{cy}" r="5.5" fill="{col}">'
            f'<animate attributeName="r" values="4.5;7.2;4.5" dur="3.2s" begin="{i * 0.45:.1f}s" repeatCount="indefinite"/>'
            "</circle>"
            for i, (cx, cy, col) in enumerate(cluster_pts)
        )
        + "</g>"
    )

    publication_card(
        "paper-card.svg",
        "📄 PUBLICATION · arXiv · ISRSD 2026",
        [
            "When Does Deep Representation Learning",
            "Help Single-Cell Clustering?",
        ],
        "Benchmark of 9 pipelines on 10 scRNA-seq datasets (PCA vs AE/VAE/scVI)",
        (
            '<text x="26" y="164" class="s">Nguyen Thanh Phong, Truong Viet Vu, Nguyen Ha Thu, '
            '<tspan class="me">Tran An Ky</tspan>,</text>'
            '<text x="26" y="182" class="s">Tran Hoang Thong, Le Pham Thuy Hien, Nguyen Thai Anh · Morocco</text>'
        ),
        [
            ("arXiv:2607.25288", "#B31B1B", "#ffffff"),
            ("ISRSD 2026", P1, "#ffffff"),
            ("cs.LG · q-bio.GN", "#3b2f63", P4),
        ],
        cluster_motif,
        delay_offset=0.0,
        clickable=True,
    )

    # Motif 2: pulsing boundary-guided segmentation rings on right edge
    sam_motif = f"""
    <g transform="translate(532, 102)" opacity=".42">
      <circle cx="0" cy="0" r="16" fill="none" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="5 4">
        <animateTransform attributeName="transform" type="rotate" values="0;360" dur="12s" repeatCount="indefinite"/>
      </circle>
      <circle cx="0" cy="0" r="28" fill="none" stroke="{P3}" stroke-width="1.4" stroke-dasharray="8 5">
        <animateTransform attributeName="transform" type="rotate" values="360;0" dur="16s" repeatCount="indefinite"/>
      </circle>
      <circle cx="0" cy="0" r="18" fill="none" stroke="{P4}" stroke-width="1.5">
        <animate attributeName="r" values="14;42" dur="3.4s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values=".8;0" dur="3.4s" repeatCount="indefinite"/>
      </circle>
      <circle cx="0" cy="0" r="5" fill="{P4}"/>
    </g>"""

    publication_card(
        "sam-card.svg",
        "📄 PUBLICATION · ICEEIS 2026 · 2ND AUTHOR",
        [
            "Boundary-Guided LoRA Adaptation of SAM",
            "for Cross-Dataset Polyp Segmentation",
        ],
        "Robust medical imaging adaptation · Presented at ICEEIS 2026, HCMC",
        (
            '<text x="26" y="164" class="s">Nguyen Thanh Phong, <tspan class="me">Tran An Ky</tspan>, '
            'Nguyen Nguyen Khoi, Nguyen Thi Xuan Huong,</text>'
            '<text x="26" y="182" class="s">Ngo Phuc Nhan, Vo Nguyen Quoc Bao, Ngo Hoang Tu, Nguyen Thai Anh</text>'
        ),
        [
            ("ICEEIS 2026", P1, "#ffffff"),
            ("Paper No. 181", "#4b388c", "#ffffff"),
            ("SAM + LoRA", "#3b2f63", P4),
            ("Medical AI", "#1f3a52", CYAN),
        ],
        sam_motif,
        delay_offset=1.8,
        clickable=False,
    )

    # Wide Landscape Competition Ribbon (1200x126)
    W, H = 1200, 126
    write("olp-card.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#171133"/><stop offset="1" stop-color="#0d1117"/>
  </linearGradient>
  {BORDER_DEF}
  {SHINE_DEF}
  <clipPath id="clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="16"/></clipPath>
</defs>
<style>
  .tag  {{ font:700 10.5px {MONO}; fill:#ffffff; letter-spacing:1.4px }}
  .t    {{ font:700 19.5px {FONT}; fill:#ffffff }}
  .s    {{ font:400 13.5px {FONT}; fill:#c9d1d9 }}
  .m    {{ font:600 12px {MONO}; fill:{P3} }}
  .me   {{ font:700 12px {MONO}; fill:{P4} }}
  {IN_CSS}
</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="16" fill="url(#bg)"/>
<g clip-path="url(#clip)">
  {twinkles(18, 860, W - 18, 14, H - 14)}
  <rect x="-280" y="0" width="220" height="{H}" fill="url(#shine)" transform="skewX(-20)">
    <animate attributeName="x" values="-280;1550" dur="5.5s" repeatCount="indefinite"/>
  </rect>
</g>
<!-- Animated Trophy Medallion -->
<g transform="translate(64, 63)">
  <circle cx="0" cy="0" r="30" fill="none" stroke="{P3}" stroke-width="2">
    <animate attributeName="r" values="28;42" dur="2.8s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values=".75;0" dur="2.8s" repeatCount="indefinite"/>
  </circle>
  <circle cx="0" cy="0" r="30" fill="{P1}" fill-opacity=".34" stroke="{P2}" stroke-width="1.6"/>
  <text x="0" y="10" text-anchor="middle" font-size="28">🏆</text>
</g>
<g class="in" style="animation-delay:.12s">
  <text x="118" y="46" class="t">Vietnam Student Artificial Intelligence Olympiad 2025 — Southern Region</text>
  <text x="118" y="72" class="s">Olympic Trí tuệ nhân tạo sinh viên Việt Nam · Vietnam Association for Information Processing (VAIP)</text>
  <text x="118" y="98" class="m">👥 Team <tspan class="me">Crucial</tspan> · Van Lang University · Nguyen Thanh Phong, <tspan class="me">Tran An Ky</tspan>, Nguyen Ha Thu</text>
</g>
<g class="in" style="animation-delay:.3s">
  <rect x="978" y="47" width="194" height="32" rx="16" fill="{P1}" fill-opacity=".85"/>
  <text x="1075" y="67" text-anchor="middle" class="tag">🏅 OLP AI · 2025</text>
</g>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="16" fill="none" stroke="url(#border)" stroke-width="2.2"/>
</svg>
""")


# ---------------------------------------------------------------- 6. Tech Stack 3-Column Animated Bento Cards (390x172 each)
def tech_stack_cards():
    W, H = 390, 172
    cards_spec = [
        (
            "stack-languages.svg",
            "💻 LANGUAGES",
            CYAN,
            [
                ("Python", "#3776AB"), ("TypeScript", "#3178C6"), ("JavaScript", "#b59b12"),
                ("C#", "#68217A"), ("PHP", "#6c78af"), ("HTML / CSS", "#c9512c"),
            ],
            "bars",
            0.0,
            "PRIMARY · PYTHON & TYPESCRIPT",
        ),
        (
            "stack-aiml.svg",
            "🧠 AI & MACHINE LEARNING",
            P3,
            [
                ("PyTorch", "#d64527"), ("TensorFlow", "#cc6b18"), ("Scikit-learn", "#c77d24"),
                ("OpenCV", "#5C3EE8"), ("LLM Agents", P1), ("Multimodal", "#7c3aed"),
            ],
            "wave",
            0.9,
            "FOCUS · CV · NLP · BIOMEDICAL AI",
        ),
        (
            "stack-tools.svg",
            "⚙️ TOOLS & PLATFORMS",
            PINK,
            [
                ("Git & GitHub", "#30363d"), ("Docker", "#1d70b8"), ("Linux", "#8c6d1f"),
                ("VS Code", "#0066b8"), ("Node.js", "#2f7d32"), ("React", "#1b7a94"), ("MySQL", "#2b5c82"),
            ],
            "orbit",
            1.8,
            "WORKFLOW · CONTAINERS · MLOPS",
        ),
    ]

    for fname, title, accent, items, anim_kind, delay, foot_txt in cards_spec:
        # Layout pills in clean 2-3 rows inside 390x172
        pills_svg = []
        x, y = 22, 66
        for idx, (label, bg) in enumerate(items):
            pw = len(label) * 7.4 + 28
            if x + pw > W - 20:
                x = 22
                y += 32
            pills_svg.append(
                f'<rect x="{x:.0f}" y="{y}" width="{pw:.0f}" height="24" rx="12" fill="{bg}" fill-opacity=".35" stroke="{bg}" stroke-width="1.2"/>'
                f'<circle cx="{x + 11:.0f}" cy="{y + 12}" r="3" fill="{accent}">'
                f'<animate attributeName="opacity" values=".4;1;.4" dur="2.4s" begin="{idx * 0.28:.2f}s" repeatCount="indefinite"/>'
                "</circle>"
                f'<text x="{x + 20:.0f}" y="{y + 16}" class="chip">{escape(label)}</text>'
            )
            x += pw + 8

        # Top-right custom mini animation per category
        if anim_kind == "bars":
            mini_anim = "".join(
                f'<rect x="{W - 58 + b * 9}" y="22" width="5" height="16" rx="2.5" fill="{accent}" opacity=".85">'
                f'<animate attributeName="height" values="6;18;9;16;6" dur="{1.4 + b * 0.25:.2f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="y" values="32;20;29;22;32" dur="{1.4 + b * 0.25:.2f}s" repeatCount="indefinite"/>'
                "</rect>"
                for b in range(4)
            )
        elif anim_kind == "wave":
            mini_anim = (
                f'<path d="M{W - 76} 30 L{W - 64} 30 L{W - 58} 19 L{W - 50} 41 L{W - 42} 25 L{W - 36} 30 L{W - 22} 30" '
                f'fill="none" stroke="{accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
                'stroke-dasharray="90" stroke-dashoffset="90">'
                '<animate attributeName="stroke-dashoffset" values="90;0;0;-90" keyTimes="0;.45;.7;1" dur="2.6s" repeatCount="indefinite"/>'
                "</path>"
            )
        else:
            mini_anim = (
                f'<g transform="translate({W - 36}, 30)">'
                f'<circle cx="0" cy="0" r="11" fill="none" stroke="{accent}" stroke-width="1.6" stroke-dasharray="5 4">'
                '<animateTransform attributeName="transform" type="rotate" values="0;360" dur="8s" repeatCount="indefinite"/>'
                "</circle>"
                f'<circle cx="0" cy="0" r="4" fill="{accent}">'
                '<animate attributeName="r" values="3;5;3" dur="2s" repeatCount="indefinite"/>'
                "</circle></g>"
            )

        write(fname, f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#161030"/><stop offset="1" stop-color="#0d1117"/>
  </linearGradient>
  {BORDER_DEF}
  {SHINE_DEF}
  <clipPath id="clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14"/></clipPath>
</defs>
<style>
  .hdr  {{ font:700 12px {MONO}; fill:{P4}; letter-spacing:1.4px }}
  .chip {{ font:600 11.5px {FONT}; fill:#e6edf3 }}
  .foot {{ font:600 10px {MONO}; fill:#8b949e; letter-spacing:1.2px }}
  {IN_CSS}
</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="url(#bg)"/>
<g clip-path="url(#clip)">
  {twinkles(8, 220, W - 14, 14, H - 14)}
  <rect x="-220" y="0" width="140" height="{H}" fill="url(#shine)" transform="skewX(-20)">
    <animate attributeName="x" values="-220;620" dur="5.6s" begin="{delay:.1f}s" repeatCount="indefinite"/>
  </rect>
</g>
<text x="22" y="34" class="hdr">{escape(title)}</text>
{mini_anim}
<line x1="22" y1="48" x2="{W - 22}" y2="48" stroke="{P2}" stroke-opacity=".22" stroke-width="1"/>
<g class="in" style="animation-delay:.15s">
  {''.join(pills_svg)}
</g>
<line x1="22" y1="136" x2="{W - 22}" y2="136" stroke="{P2}" stroke-opacity=".16" stroke-width="1"/>
<text x="22" y="155" class="foot">{escape(foot_txt)}</text>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="none" stroke="url(#border)" stroke-width="2"/>
</svg>
""")


# ---------------------------------------------------------------- 7. Featured Projects: 3x2 Widescreen Landscape Grid (390x182 each)
PY = ("Python", "#3776AB", "#ffffff")
PROJECTS = [
    ("ConveyorVision", "ConveyorVision", "👁️",
     ["Product classification on a conveyor", "belt using supervised ML & OpenCV"],
     [PY, ("OpenCV", "#5C3EE8", "#ffffff")]),
    ("UFM-Rec", "UFM-Rec", "🛒",
     ["Recommender system for new products", "on e-commerce platforms"],
     [PY, ("RecSys", P1, "#ffffff")]),
    ("Lumibeauty_bot", "Lumibeauty_bot", "💄",
     ["AI chatbot providing personalized", "cosmetics & skincare advice"],
     [PY, ("Chatbot", "#9333ea", "#ffffff")]),
    ("CSaCLAB", "REDLINE (CSaCLAB)", "🛡️",
     ["Programmable safety layer for", "autonomous DeFi agents on Solana"],
     [("TypeScript", "#3178C6", "#ffffff"), ("Solana", "#9945FF", "#ffffff")]),
    ("AutoQuiz", "AutoQuiz", "📝",
     ["Automatically turns any study", "content into multiple-choice quizzes"],
     [("JavaScript", "#F7DF1E", "#000000")]),
    ("rain-latency-optimization", "rain-latency-opt", "🌧️",
     ["Constrained rainfall forecasting", "under strict inference latency"],
     [("Jupyter", "#F37626", "#ffffff"), ("ML", P1, "#ffffff")]),
]


def project_card(idx, repo, title, icon, desc, stack):
    W, H = 390, 182
    pills, x = [], 24
    for label, bg, fg in stack:
        w = len(label) * 7.0 + 20
        pills.append(
            f'<rect x="{x:.0f}" y="144" width="{w:.0f}" height="22" rx="11" fill="{bg}"/>'
            f'<text x="{x + w / 2:.0f}" y="159" text-anchor="middle" class="pill" fill="{fg}">{escape(label)}</text>'
        )
        x += w + 8
    desc_svg = "".join(
        f'<text x="24" y="{108 + k * 19}" class="d">{escape(line)}</text>' for k, line in enumerate(desc)
    )
    write(f"projects/{repo.lower()}.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#161030"/><stop offset="1" stop-color="#0d1117"/>
  </linearGradient>
  {BORDER_DEF}
  {SHINE_DEF}
  <clipPath id="clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14"/></clipPath>
</defs>
<style>
  .t    {{ font:700 17px {FONT}; fill:#ffffff }}
  .r    {{ font:600 11px {MONO}; fill:{P3} }}
  .d    {{ font:400 13px {FONT}; fill:#c9d1d9 }}
  .pill {{ font:700 10.5px {MONO} }}
  .go   {{ font:700 17px {FONT}; fill:{P3}; animation:bob 2s ease-in-out infinite }}
  @keyframes bob {{ 0%,100% {{transform:translate(0,0)}} 50% {{transform:translate(3px,-3px)}} }}
  {IN_CSS}
</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="url(#bg)"/>
<g clip-path="url(#clip)">
  {twinkles(8, 220, W - 14, 14, 125)}
  <rect x="-240" y="0" width="150" height="{H}" fill="url(#shine)" transform="skewX(-20)">
    <animate attributeName="x" values="-240;650" dur="5.2s" begin="{idx * 0.75:.2f}s" repeatCount="indefinite"/>
  </rect>
</g>
<g class="in">
  <circle cx="48" cy="52" r="22" fill="none" stroke="{P3}" stroke-width="1.8">
    <animate attributeName="r" values="22;33" dur="2.6s" begin="{idx * 0.4:.1f}s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values=".75;0" dur="2.6s" begin="{idx * 0.4:.1f}s" repeatCount="indefinite"/>
  </circle>
  <circle cx="48" cy="52" r="22" fill="{P1}" fill-opacity=".32" stroke="{P2}" stroke-width="1.5"/>
  <text x="48" y="60" text-anchor="middle" font-size="22">{icon}</text>
  <text x="82" y="48" class="t">{escape(title)}</text>
  <text x="82" y="68" class="r">anky06-ky/{escape(repo)}</text>
  <text x="{W - 22}" y="38" text-anchor="end" class="go">↗</text>
</g>
<g class="in" style="animation-delay:.22s">{desc_svg}</g>
<g class="in" style="animation-delay:.4s">{''.join(pills)}</g>
<!-- Live activity pulse indicator -->
<circle cx="{W - 24}" cy="155" r="3.5" fill="{MINT}">
  <animate attributeName="opacity" values=".3;1;.3" dur="2.2s" begin="{idx * 0.3:.1f}s" repeatCount="indefinite"/>
</circle>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="14" fill="none" stroke="url(#border)" stroke-width="2"/>
</svg>
""")


# ---------------------------------------------------------------- 8. Scenic Cosmic Horizon Footer (1200x180)
def footer():
    W, H = 1200, 180
    wave1 = [
        "M0 0 L0 44 Q 300 76 600 46 T 1200 54 L1200 0 Z",
        "M0 0 L0 60 Q 300 38 600 62 T 1200 42 L1200 0 Z",
        "M0 0 L0 48 Q 300 66 600 38 T 1200 64 L1200 0 Z",
    ]
    wave2 = [
        "M0 0 L0 28 Q 300 54 600 32 T 1200 36 L1200 0 Z",
        "M0 0 L0 38 Q 300 20 600 40 T 1200 28 L1200 0 Z",
        "M0 0 L0 24 Q 300 44 600 22 T 1200 44 L1200 0 Z",
    ]

    def wave(vals, dur, begin, opacity):
        loop = ";".join(vals + vals[:1])
        return (
            f'<path d="{vals[0]}" fill="url(#wave)" opacity="{opacity}">'
            f'<animate attributeName="d" values="{loop}" dur="{dur}" begin="{begin}" repeatCount="indefinite"/>'
            "</path>"
        )

    write("footer.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#140d2b"/>
  </linearGradient>
  {BORDER_DEF}
  <linearGradient id="wave" x1="0" x2="1">
    <stop offset="0" stop-color="{P3}"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".7"/><stop offset="1" stop-color="{P1}"/>
  </linearGradient>
  <linearGradient id="meteor" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#ffffff" stop-opacity="1"/><stop offset="1" stop-color="{P3}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="shimmer" x1="0" x2="1" gradientUnits="objectBoundingBox">
    <stop offset="0" stop-color="{P3}"/><stop offset=".4" stop-color="{P3}"/>
    <stop offset=".5" stop-color="#ffffff"/>
    <stop offset=".6" stop-color="{P3}"/><stop offset="1" stop-color="{P3}"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="4s" repeatCount="indefinite"/>
  </linearGradient>
  <filter id="softglow" x="-100%" y="-100%" width="300%" height="300%">
    <feGaussianBlur stdDeviation="2.5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18"/></clipPath>
</defs>
<style>
  .big  {{ font:800 32px {FONT}; fill:url(#shimmer) }}
  .mono {{ font:600 12.5px {MONO}; fill:{P3}; letter-spacing:2.4px }}
  .beat {{ display:inline-block; transform-box:fill-box; transform-origin:center; animation:beat 1.4s ease-in-out infinite }}
  @keyframes beat {{ 0%,40%,100% {{transform:scale(1)}} 20% {{transform:scale(1.38)}} }}
</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18" fill="url(#bg)"/>
<g clip-path="url(#clip)">
  {wave(wave1, "14s", "0s", .34)}
  {wave(wave2, "11s", "-5s", .28)}
  {twinkles(12, 40, 340, 62, 162)}{twinkles(12, 860, 1160, 62, 162)}
  {shooting_star(190, 72, 180, 52, 8.5, 1.5, 1.4)}
  <path d="M0 180 L0 156 L140 132 L290 158 L470 136 L660 160 L860 134 L1030 156 L1200 138 L1200 180 Z"
        fill="#0b0818" opacity=".68"/>
</g>
<text x="{W / 2:.0f}" y="110" text-anchor="middle" class="big">Thanks for visiting ✨</text>
<text x="448" y="146" text-anchor="end" class="mono">MADE WITH</text>
<g transform="translate(462, 141)">
  <path d="M0 5 C-6 0 -8 -4 -4 -6 C-1.5 -7.2 0 -4.5 0 -3.2 C0 -4.5 1.5 -7.2 4 -6 C8 -4 6 0 0 5 Z" fill="#ff6b9d">
    <animateTransform attributeName="transform" type="scale" values="1;1.32;1;1.22;1" keyTimes="0;.18;.36;.52;1" dur="1.5s" repeatCount="indefinite"/>
  </path>
</g>
<text x="476" y="146" text-anchor="start" class="mono">IN HO CHI MINH CITY · ALWAYS BUILDING</text>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18" fill="none" stroke="url(#border)" stroke-width="2"/>
</svg>
""")


header()
divider()
terminal()
neural_net()
publications_and_olp()
tech_stack_cards()
for i, p in enumerate(PROJECTS):
    project_card(i, *p)
footer()

print("Generated & XML-validated SVGs:")
print("  assets:", sorted(f for f in os.listdir(OUT) if f.endswith(".svg")))
print("  projects:", sorted(os.listdir(os.path.join(OUT, "projects"))))
