#!/usr/bin/env python3
"""Draw every image in assets/ for the profile README.

    python3 scripts/build.py

Edit the text in the CONTENT section below, then run the script again.
The activity card uses live GitHub numbers when GITHUB_TOKEN is set
(the daily workflow sets it). Without a token it reuses scripts/stats.json.
"""

import datetime as dt
import json
import os
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
STATS_FILE = ROOT / "scripts" / "stats.json"
USER = "Adham-Kiwan"

# ----------------------------------------------------------------- palette
BG_TOP, BG_BOTTOM = "#0e0e15", "#09090e"
PANEL, PANEL_EDGE = "#13131c", "#25253a"
TEXT, MUTED, DIM = "#f4f4f8", "#a3a3b8", "#62627a"
ORANGE, AMBER, VIOLET = "#ff6a1f", "#ffb224", "#7c5cff"
MINT, PINK, SKY, LIME = "#34d399", "#f472b6", "#38bdf8", "#c6f432"

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, 'Helvetica Neue', Arial, sans-serif"
MONO = "'SF Mono', 'JetBrains Mono', 'Cascadia Code', Menlo, Consolas, monospace"

# ----------------------------------------------------------------- content
CONTACTS = [
    # key, label, value, href, colour, text colour
    ("email", "EMAIL", "adhamkiwan@outlook.com", "mailto:adhamkiwan@outlook.com", VIOLET, "#ffffff"),
    ("linkedin", "LINKEDIN", "in/adhamk1", "https://linkedin.com/in/adhamk1", "#3b82f6", "#ffffff"),
    ("portfolio", "PORTFOLIO", "adham.vip", "https://adham.vip", AMBER, "#1d1405"),
    ("youtube", "YOUTUBE", "Watch the channel", "https://youtube.com/channel/UCBrRRcEdvIzONgjImZLwEWg", "#ff4d6d", "#ffffff"),
]

WHAT_I_DO = [
    (VIOLET, "APIs that hold up", "ASP.NET Core and Node services with JWT auth, validation and Swagger docs."),
    (AMBER, "Interfaces people use", "React and TypeScript front ends, from data-heavy tables to dashboards."),
    (MINT, "Systems that talk", "RabbitMQ messaging with an outbox, retries and dead-letter queues."),
    (PINK, "Data done right", "SQL Server, PostgreSQL and MongoDB: clean schemas, fast queries, caching."),
    (SKY, "Real time and AI", "WebRTC streams, vector search and LLM features that admit doubt."),
    (ORANGE, "Ship it", "Docker Compose stacks, GitHub Actions and code the next person can read."),
]

LAYERS = [  # top of the stack first
    ("Interface", "Typed React components and predictable state.", "REACT · TYPESCRIPT · REDUX · TAILWIND"),
    ("API", "Thin controllers, validated input, clear contracts.", "ASP.NET CORE · NODE.JS · JWT · SWAGGER"),
    ("Messaging", "Outbox, idempotent consumers, retries, dead letters.", "RABBITMQ · WEBSOCKET · WEBRTC"),
    ("Data", "Clean schemas, indexed queries, a cache where it pays.", "SQL SERVER · POSTGRESQL · MONGODB · REDIS"),
    ("Delivery", "Containerised, reproducible and documented.", "DOCKER · GITHUB ACTIONS · NGINX"),
]

PROJECTS = [
    dict(key="wasalnaha", label="OPEN SOURCE · API", title="Wasalnaha",
         desc="E-commerce REST API for products, stores and users, with a JWT-secured admin, soft delete, search and Swagger docs.",
         stack=".NET 10 · EF Core · PostgreSQL · JWT", link="VIEW CODE",
         bg=VIOLET, fg="#ffffff", accent="#ffffff"),
    dict(key="devdock", label="FULL STACK", title="Devdock",
         desc="A journal for developers: tag and search what you learn while you code, with JWT refresh tokens and analytics.",
         stack="React · Node.js · MySQL · Redis", link="VIEW CODE",
         bg=None, fg=TEXT, accent=AMBER),
    dict(key="product-search", label="TWO JAVA SERVICES", title="Image Product Search",
         desc="Snap a product, get its price. Reads product details from a photo, searches online and caches prices in MongoDB.",
         stack="Java · MongoDB · REST", link="VIEW CODE",
         bg=None, fg=TEXT, accent=MINT),
    dict(key="delta-xi", label="CLIENT WORK · LIVE", title="Delta XI",
         desc="Marketing site for a physics and AI education brand: particle hero, blog and booking, fully static.",
         stack="Next.js 16 · TypeScript · Tailwind v4", link="VISIT SITE",
         bg=PINK, fg="#2a0d1c", accent="#2a0d1c"),
]

STACK = [
    (VIOLET, "LANGUAGES", ["C#*", "TypeScript*", "JavaScript", "Java", "Python", "SQL", "C++"]),
    (ORANGE, "BACKEND", ["ASP.NET Core*", "Node.js*", "Express", "Prisma", "REST", "JWT", "Swagger"]),
    (AMBER, "FRONTEND", ["React*", "Next.js", "Redux", "Tailwind CSS", "Vite", "Vue"]),
    (MINT, "DATA", ["SQL Server*", "PostgreSQL*", "MySQL", "MongoDB", "Redis", "SQLite", "pgvector"]),
    (PINK, "MESSAGING & REAL TIME", ["RabbitMQ*", "WebSocket", "WebRTC"]),
    (SKY, "DELIVERY & TOOLS", ["Docker*", "GitHub Actions", "Nginx", "Git", "Postman", "Figma"]),
]

# ----------------------------------------------------------------- helpers
STYLE = f"""
  .s {{ font-family: {SANS}; }}
  .m {{ font-family: {MONO}; }}
  .fu {{ animation: fu .9s cubic-bezier(.22,1,.36,1) both; }}
  .d1 {{ animation-delay: .08s; }} .d2 {{ animation-delay: .18s; }} .d3 {{ animation-delay: .28s; }}
  .d4 {{ animation-delay: .38s; }} .d5 {{ animation-delay: .48s; }} .d6 {{ animation-delay: .58s; }}
  .d7 {{ animation-delay: .68s; }} .d8 {{ animation-delay: .78s; }}
  @keyframes fu {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
  .flow {{ stroke-dasharray: 5 6; animation: flow 1.1s linear infinite; }}
  @keyframes flow {{ to {{ stroke-dashoffset: -11; }} }}
  .blink {{ animation: blink 1.1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  .pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
  @keyframes pulse {{ 50% {{ opacity: .35; }} }}
  .float {{ animation: float 5s ease-in-out infinite; }}
  @keyframes float {{ 50% {{ transform: translateY(-5px); }} }}
  .grow {{ animation: grow 1s cubic-bezier(.22,1,.36,1) both; transform-box: fill-box; transform-origin: bottom; }}
  @keyframes grow {{ from {{ transform: scaleY(0); }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
"""
if os.environ.get("NO_MOTION"):  # static render, for screenshots
    STYLE += "  * { animation: none !important; }\n"


def esc(s):
    return escape(str(s), {'"': "&quot;"})


def tw(s, size, mono=False, bold=False):
    """Rough text width, good enough to size pills and place neighbours."""
    if mono:
        return len(s) * size * 0.6
    w = 0.0
    for ch in s:
        if ch in "il.,:;|!'ftjI ":
            w += 0.29
        elif ch in "mwMW@":
            w += 0.86
        elif ch.isupper() or ch.isdigit():
            w += 0.64
        else:
            w += 0.53
    return w * size * (1.07 if bold else 1.0)


def wrap(s, n):
    lines, cur = [], ""
    for word in s.split():
        if cur and len(cur) + 1 + len(word) > n:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        lines.append(cur)
    return lines


def T(x, y, s, size=14, fill=TEXT, weight=400, mono=False, anchor="start", ls=None, cls="", op=None):
    attrs = f'x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}"'
    if weight != 400:
        attrs += f' font-weight="{weight}"'
    if anchor != "start":
        attrs += f' text-anchor="{anchor}"'
    if ls is not None:
        attrs += f' letter-spacing="{ls}"'
    if op is not None:
        attrs += f' fill-opacity="{op}"'
    klass = ("m" if mono else "s") + (f" {cls}" if cls else "")
    return f'<text class="{klass}" {attrs}>{esc(s)}</text>'


def svg(w, h, body, defs="", title=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{esc(title)}">\n<title>{esc(title)}</title>\n<style>{STYLE}</style>\n'
        f"<defs>{defs}</defs>\n{body}\n</svg>\n"
    )


def frame(w, h, body, glows=(), top_bg=BG_TOP, bottom_bg=BG_BOTTOM, grid=True, title="", extra_defs="", stripe=False):
    """A dark card: gradient, faint grid, coloured glows, rounded border."""
    defs = (
        f'<clipPath id="fr"><rect width="{w}" height="{h}" rx="18"/></clipPath>'
        f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top_bg}"/>'
        f'<stop offset="1" stop-color="{bottom_bg}"/></linearGradient>'
        '<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">'
        '<path d="M32 0H0V32" fill="none" stroke="#ffffff" stroke-opacity="0.035"/></pattern>'
        '<linearGradient id="stripe" x1="0" x2="1"><stop offset="0" stop-color="#7c5cff"/>'
        '<stop offset=".3" stop-color="#f472b6"/><stop offset=".55" stop-color="#ff6a1f"/>'
        '<stop offset=".8" stop-color="#ffb224"/><stop offset="1" stop-color="#34d399"/></linearGradient>'
        f'<linearGradient id="hot" x1="0" x2="1"><stop offset="0" stop-color="{ORANGE}"/>'
        f'<stop offset="1" stop-color="{AMBER}"/></linearGradient>'
    )
    parts = [f'<rect width="{w}" height="{h}" fill="url(#bg)"/>']
    if grid:
        parts.append(f'<rect width="{w}" height="{h}" fill="url(#grid)"/>')
    for i, (cx, cy, r, color, op) in enumerate(glows):
        defs += (
            f'<radialGradient id="g{i}"><stop offset="0" stop-color="{color}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
        )
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#g{i})"/>')
    if stripe:
        parts.append(f'<rect width="{w}" height="4" fill="url(#stripe)"/>')
    parts.append(body)
    inner = f'<g clip-path="url(#fr)">{"".join(parts)}</g>'
    border = f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="17.5" fill="none" stroke="{PANEL_EDGE}"/>'
    return svg(w, h, inner + border, defs + extra_defs, title)


def header(num, name, right=None, w=900, color=ORANGE, y=46):
    out = [
        T(40, y, num, 11.5, color, 700, mono=True, ls=2),
        T(40 + tw(num, 11.5, mono=True) + 6, y, f"/ {name}", 11.5, MUTED, 500, mono=True, ls=2),
        f'<rect x="40" y="{y + 12}" width="26" height="2" rx="1" fill="{color}"/>',
    ]
    if right:
        out.append(T(w - 40, y, right, 11.5, DIM, mono=True, anchor="end"))
    return "".join(out)


def iso_slab(cx, cy, a, t, top, left, right, edge="#2b2b3a", cls=""):
    """An isometric slab whose top face is centred on (cx, cy), half width a."""
    b = a * 0.5
    g = [
        f'<path d="M{cx - a} {cy} L{cx} {cy + b} L{cx} {cy + b + t} L{cx - a} {cy + t} Z" fill="{left}" stroke="{edge}"/>',
        f'<path d="M{cx} {cy + b} L{cx + a} {cy} L{cx + a} {cy + t} L{cx} {cy + b + t} Z" fill="{right}" stroke="{edge}"/>',
        f'<path d="M{cx} {cy - b} L{cx + a} {cy} L{cx} {cy + b} L{cx - a} {cy} Z" fill="{top}" stroke="{edge}"/>',
    ]
    return f'<g class="{cls}">{"".join(g)}</g>' if cls else "".join(g)


def arrow_marker(mid, color):
    return (
        f'<marker id="{mid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M0 1L9 5L0 9z" fill="{color}"/></marker>'
    )


# ----------------------------------------------------------------- cards
def hero():
    w, h = 900, 430
    b = []
    b.append(T(40, 40, "adham-kiwan / README.md", 12, DIM, mono=True))
    b.append(T(860, 40, "adham.vip ↗", 12, MUTED, mono=True, anchor="end"))
    b.append(T(40, 104, "SOFTWARE ENGINEER · PEOPLE365 HCM", 12, ORANGE, 600, mono=True, ls=2.5, cls="fu d1"))
    b.append(
        f'<text class="s fu d2" x="38" y="176" font-size="66" font-weight="800" letter-spacing="-2.2" fill="{TEXT}">'
        f'Adham Kiwan<tspan fill="{ORANGE}">.</tspan></text>'
    )
    b.append(T(40, 218, "I build full-stack products end to end: .NET APIs,", 17.5, MUTED, cls="fu d3"))
    b.append(T(40, 243, "React interfaces and the messaging in between.", 17.5, MUTED, cls="fu d3"))
    b.append(
        f'<g class="fu d4"><text class="m" x="40" y="290" font-size="12.5" fill="{DIM}">'
        f'<tspan fill="{MINT}">❯</tspan> building HR software real teams use every day'
        f'<tspan class="blink" fill="{ORANGE}"> ▍</tspan></text></g>'
    )

    # IDE window
    x0, y0, ww, wh = 530, 66, 334, 228
    ide = [
        f'<rect x="{x0}" y="{y0}" width="{ww}" height="{wh}" rx="12" fill="#101017" stroke="#2c2c3e"/>',
        f'<path d="M{x0} {y0 + 30}H{x0 + ww}" stroke="#23232f"/>',
        f'<circle cx="{x0 + 18}" cy="{y0 + 15}" r="5.5" fill="#ff5f57"/>',
        f'<circle cx="{x0 + 36}" cy="{y0 + 15}" r="5.5" fill="#febc2e"/>',
        f'<circle cx="{x0 + 54}" cy="{y0 + 15}" r="5.5" fill="#28c840"/>',
        f'<rect x="{x0 + 76}" y="{y0 + 6}" width="104" height="24" rx="6" fill="#181822"/>',
        T(x0 + 88, y0 + 22, "Engineer.cs", 11.5, MUTED, mono=True),
        f'<circle cx="{x0 + 168}" cy="{y0 + 18}" r="3" fill="{ORANGE}"/>',
        T(x0 + ww - 14, y0 + 21, "C# 12", 10.5, DIM, mono=True, anchor="end"),
    ]
    kw, ty, st, fn, pl = "#c792ea", "#7dd3fc", "#fbbf77", "#86efac", "#d6d6e4"
    code = [
        [("var", kw), (" adham = ", pl), ("new", kw), (" ", pl), ("Engineer", ty)],
        [("{", pl)],
        [("    Role  = ", pl), ('"Software Engineer"', st), (",", pl)],
        [("    Team  = ", pl), ('"People365 HCM"', st), (",", pl)],
        [("    Stack = [", pl), ('".NET"', st), (", ", pl), ('"React"', st), (", ", pl), ('"SQL"', st), ("],", pl)],
        [("    Based = ", pl), ('"Beirut"', st), (",", pl)],
        [("};", pl)],
        [("adham.", pl), ("Ship", fn), ("();", pl)],
    ]
    for i, line in enumerate(code):
        y = y0 + 58 + i * 20
        ide.append(T(x0 + 26, y, str(i + 1), 11.5, "#45455a", mono=True, anchor="end"))
        spans = "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for s, c in line)
        if i == len(code) - 1:
            spans += f'<tspan class="blink" fill="{ORANGE}">▍</tspan>'
        ide.append(f'<text class="m" x="{x0 + 40}" y="{y}" font-size="12" xml:space="preserve">{spans}</text>')
    b.append(f'<g class="fu d3">{"".join(ide)}</g>')

    # info strip
    b.append(f'<path d="M0 330H{w}" stroke="#ffffff" stroke-opacity=".08"/>')
    cols = [("ROLE", "Software Engineer"), ("FOCUS", "Full-stack products"),
            ("PRIMARY STACK", ".NET · React · SQL"), ("BASED IN", "Beirut, Lebanon")]
    for i, (k, v) in enumerate(cols):
        x = 40 + i * 215
        if i:
            b.append(f'<path d="M{x - 20} 330V{h}" stroke="#ffffff" stroke-opacity=".08"/>')
        b.append(T(x, 366, k, 10.5, DIM, 600, mono=True, ls=2, cls=f"fu d{5 + i // 2}"))
        b.append(T(x, 394, v, 16, TEXT, 600, cls=f"fu d{5 + i // 2}"))
    glows = [(700, 170, 260, ORANGE, 0.16), (80, 60, 240, VIOLET, 0.10)]
    return frame(w, h, "".join(b), glows, stripe=True,
                 title="Adham Kiwan, software engineer at People365 HCM in Beirut. Builds full-stack products end to end: .NET APIs, React interfaces and the messaging in between.")


def about():
    w, h = 900, 404
    b = [header("01", "ABOUT", "$ whoami")]
    lines = ["Full-stack engineer focused on", "business software and APIs"]
    for i, ln in enumerate(lines):
        b.append(T(40, 112 + i * 34, ln, 28, TEXT, 700, cls="fu d1", ls=-0.6))
    b.append(T(40, 180, "that hold up in production.", 28, "url(#hot)", 700, cls="fu d2", ls=-0.6))
    para = ("At People365 HCM I build HR and human-capital software that real teams use every day. "
            "I work across the stack: C# and ASP.NET Core on the server, React and TypeScript in the "
            "browser, and the SQL underneath. Outside work I build event-driven systems and AI tools, "
            "and I'm going deeper into system design and cloud architecture.")
    for i, ln in enumerate(wrap(para, 69)):
        b.append(T(40, 222 + i * 23, ln, 14.5, MUTED, cls="fu d3"))

    px, py, pw, ph = 560, 72, 300, 252
    b.append(f'<g class="fu d4"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="14" fill="{PANEL}" stroke="{PANEL_EDGE}"/>')
    b.append(T(px + 20, py + 30, "CURRENT SIGNAL", 10.5, ORANGE, 700, mono=True, ls=2))
    b.append(f'<circle class="pulse" cx="{px + pw - 22}" cy="{py + 26}" r="4" fill="{ORANGE}"/>')
    rows = [("BUILDING", "HR & HCM software at People365", VIOLET),
            ("SHIPPING", "Event-driven .NET with RabbitMQ", AMBER),
            ("EXPLORING", "AI that says “I'm not sure”", MINT),
            ("LEARNING", "System design & cloud", SKY)]
    for i, (k, v, c) in enumerate(rows):
        y = py + 64 + i * 48
        if i:
            b.append(f'<path d="M{px + 20} {y - 22}H{px + pw - 20}" stroke="#ffffff" stroke-opacity=".06"/>')
        b.append(f'<rect x="{px + 20}" y="{y - 8}" width="6" height="6" rx="1.5" fill="{c}"/>')
        b.append(T(px + 34, y - 1, k, 9.5, DIM, 600, mono=True, ls=1.8))
        b.append(T(px + 20, y + 19, v, 14, TEXT, 500))
    b.append("</g>")

    b.append(f'<path d="M0 352H{w}" stroke="#ffffff" stroke-opacity=".08"/>')
    steps = ["Model", "Build", "Ship", "Measure"]
    for i, s in enumerate(steps):
        x = 40 + i * 150
        b.append(T(x, 384, f"0{i + 1}", 11, ORANGE, 700, mono=True, cls=f"fu d{5 + i}"))
        b.append(T(x + 26, 384, s, 14.5, TEXT, 600, cls=f"fu d{5 + i}"))
        if i < 3:
            b.append(T(x + 112, 384, "→", 13, DIM, cls=f"fu d{5 + i}"))
    b.append(f'<g class="fu d8"><rect x="752" y="366" width="108" height="26" rx="13" fill="{ORANGE}"/>'
             + T(806, 383.5, "↺  REPEAT", 11, "#1d0b02", 800, mono=True, anchor="middle", ls=1.5) + "</g>")
    glows = [(860, 40, 260, ORANGE, 0.10), (300, 400, 260, VIOLET, 0.08)]
    return frame(w, h, "".join(b), glows,
                 title="About: full-stack engineer focused on business software and APIs that hold up in production. Builds HR and human-capital software at People365 HCM with C#, ASP.NET Core, React, TypeScript and SQL.")


def what_i_do():
    w, h = 900, 410
    b = [header("02", "WHAT I DO", "full stack, end to end", color=VIOLET)]
    tw_, th, gap = 264, 150, 14
    for i, (c, title, desc) in enumerate(WHAT_I_DO):
        x = 40 + (i % 3) * (tw_ + gap)
        y = 76 + (i // 3) * (th + gap)
        g = [f'<rect x="{x}" y="{y}" width="{tw_}" height="{th}" rx="14" fill="{PANEL}" stroke="{PANEL_EDGE}"/>',
             f'<circle cx="{x + tw_ - 10}" cy="{y + 10}" r="80" fill="url(#t{i})" clip-path="url(#tc{i})"/>',
             f'<rect x="{x + 20}" y="{y + 20}" width="30" height="30" rx="8" fill="{c}"/>',
             T(x + 35, y + 40, f"0{i + 1}", 11.5, "#14141c", 800, mono=True, anchor="middle"),
             T(x + 20, y + 80, title, 17, TEXT, 700)]
        for j, ln in enumerate(wrap(desc, 36)):
            g.append(T(x + 20, y + 104 + j * 18, ln, 12.5, MUTED))
        b.append(f'<g class="fu d{i + 1}">{"".join(g)}</g>')
    defs = "".join(
        f'<radialGradient id="t{i}"><stop offset="0" stop-color="{c}" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
        for i, (c, _, _) in enumerate(WHAT_I_DO))
    defs += "".join(
        f'<clipPath id="tc{i}"><rect x="{40 + (i % 3) * (tw_ + gap)}" y="{76 + (i // 3) * (th + gap)}" '
        f'width="{tw_}" height="{th}" rx="14"/></clipPath>' for i in range(len(WHAT_I_DO)))
    # clip tiles' glows to their tiles by drawing them under a mask-free approach: glows sit in the corner
    return frame(w, h, "".join(b), [(100, 30, 260, VIOLET, 0.10)], extra_defs=defs,
                 title="What I do: " + "; ".join(f"{t}: {d}" for _, t, d in WHAT_I_DO))


def layers():
    w, h = 900, 466
    b = [header("03", "HOW I BUILD", "layered, contract first")]
    cx, base, rise, t = 210, 338, 36, 20
    widths = [150, 128, 106, 84, 62]  # bottom to top
    # glow under the stack
    b.append(f'<ellipse cx="{cx}" cy="{base + 92}" rx="190" ry="34" fill="url(#under)"/>')
    stack = []
    for i, a in enumerate(widths):
        cy = base - i * rise
        top_layer = i == len(widths) - 1
        if top_layer:
            stack.append(iso_slab(cx, cy, a, t, "#ff7a2f", "#d9521a", "#a83d12", edge="#ff9a5c"))
        else:
            stack.append(iso_slab(cx, cy, a, t, "#1d1d28", "#15151d", "#101016"))
    b.append(f'<g class="fu d1">{"".join(stack[:-1])}</g>')
    b.append(f'<g class="float">{stack[-1]}</g>')

    for k, (name, desc, meta) in enumerate(LAYERS):
        i = len(widths) - 1 - k  # slab index for this row
        sy = base - i * rise
        sx = cx + widths[i]
        ry = 112 + k * 72
        col = ORANGE if k == 0 else "#3a3a4e"
        b.append(f'<path d="M{sx + 4} {sy} L{sx + 40} {sy} L436 {ry - 6}" fill="none" stroke="{col}" stroke-width="1.2"/>')
        b.append(f'<circle cx="{sx + 4}" cy="{sy}" r="3" fill="{col}"/>')
        b.append(f'<g class="fu d{k + 2}">'
                 + T(450, ry, name, 19, ORANGE if k == 0 else TEXT, 700)
                 + T(450, ry + 21, desc, 13.5, MUTED)
                 + T(450, ry + 40, meta, 10, DIM, 600, mono=True, ls=1.4)
                 + "</g>")
    defs = (f'<radialGradient id="under"><stop offset="0" stop-color="{ORANGE}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>')
    return frame(w, h, "".join(b), [(210, 200, 230, ORANGE, 0.07)], extra_defs=defs,
                 title="How I build, as a layered stack. " + " ".join(f"{n}: {d} ({m.title()})." for n, d, m in LAYERS))


def baggage():
    w, h = 900, 506
    b = []
    # orange card
    b.append(f'<rect width="{w}" height="{h}" fill="url(#ob)"/>')
    b.append(f'<rect width="{w}" height="{h}" fill="url(#grid)"/>')
    for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        b.append(f'<circle cx="{36 + i * 18}" cy="34" r="5.5" fill="{c}" stroke="#00000022"/>')
    # icon: suitcase
    b.append('<circle cx="70" cy="100" r="31" fill="#fff6ee"/>')
    b.append(f'<rect x="52" y="90" width="36" height="26" rx="5" fill="{ORANGE}"/>'
             f'<path d="M63 90v-6a3 3 0 0 1 3-3h8a3 3 0 0 1 3 3v6" fill="none" stroke="{ORANGE}" stroke-width="3"/>'
             '<path d="M52 100h36" stroke="#fff6ee" stroke-width="2"/>')
    b.append(T(116, 100, "Baggage Recovery", 31, "#ffffff", 800, ls=-0.6, cls="fu d1"))
    b.append(T(117, 126, "SKYBOOK + BAGTRACE · .NET 10 · RABBITMQ 4 · SQL SERVER", 11.5, "#ffffff", 600, mono=True, ls=1.6, op=0.85, cls="fu d2"))
    b.append(f'<g class="fu d1"><rect x="688" y="72" width="172" height="32" rx="16" fill="#2a1004" fill-opacity=".85"/>'
             f'<rect x="706" y="84" width="8" height="8" rx="1.5" fill="{AMBER}"/>'
             + T(722, 92.5, "FEATURED PROJECT", 11, "#ffffff", 700, mono=True, ls=1.5) + "</g>")
    b.append('<path d="M28 150H872" stroke="#ffffff" stroke-opacity=".35"/>')

    # light frame + dark board
    b.append('<rect x="28" y="168" width="844" height="272" rx="16" fill="#fff4ec"/>')
    b.append(f'<circle cx="440" cy="180" r="3.5" fill="{ORANGE}"/><circle cx="460" cy="180" r="3.5" fill="{ORANGE}"/>')
    b.append('<rect x="40" y="192" width="820" height="236" rx="10" fill="#0f0f16"/>')
    b.append(T(60, 220, "MESSAGE ROUTE MAP", 10.5, ORANGE, 700, mono=True, ls=2))

    def app_box(x, name, sub, db):
        g = [f'<rect x="{x}" y="236" width="108" height="176" rx="10" fill="#16161f" stroke="{ORANGE}" stroke-opacity=".7"/>',
             T(x + 54, 266, name, 15.5, TEXT, 700, anchor="middle"),
             T(x + 54, 283, sub, 9.5, DIM, mono=True, anchor="middle")]
        # database cylinder
        cx_, top = x + 54, 330
        g.append(f'<path d="M{cx_ - 34} {top}v34a34 8 0 0 0 68 0v-34" fill="#1d1d29" stroke="#3b3b52"/>'
                 f'<ellipse cx="{cx_}" cy="{top}" rx="34" ry="8" fill="#26263a" stroke="#3b3b52"/>')
        g.append(T(cx_, top + 26, db, 10, MUTED, 600, mono=True, anchor="middle"))
        return "".join(g)

    b.append(app_box(60, "SkyBook", "passengers", "SkyBookDb"))
    b.append(app_box(472, "BagTrace", "airport staff", "BagTraceDb"))

    def hexagon(x1, x2, y, label, color):
        hh = 17
        return (f'<path d="M{x1} {y} L{x1 + 12} {y - hh} H{x2 - 12} L{x2} {y} L{x2 - 12} {y + hh} H{x1 + 12} Z" '
                f'fill="#1a1410" stroke="{color}"/>' + T((x1 + x2) / 2, y + 3.5, label, 10, TEXT, 600, mono=True, anchor="middle"))

    def queue(x1, x2, y, label, color):
        return (f'<rect x="{x1}" y="{y - 16}" width="{x2 - x1}" height="32" rx="6" fill="#121219" stroke="{color}"/>'
                f'<path d="M{x1 + 8} {y - 16}V{y + 16}M{x2 - 8} {y - 16}V{y + 16}" stroke="{color}" stroke-opacity=".5"/>'
                + T((x1 + x2) / 2, y + 3.5, label, 10, TEXT, 600, mono=True, anchor="middle"))

    top_y, bot_y = 300, 372
    b.append('<g class="fu d3">')
    b.append(hexagon(194, 304, top_y, "skybook.events", ORANGE))
    b.append(queue(330, 446, top_y, "bagtrace.inbox", ORANGE))
    b.append(hexagon(336, 446, bot_y, "bagtrace.events", AMBER))
    b.append(queue(194, 310, bot_y, "skybook.inbox", AMBER))
    for x1, x2 in [(168, 192), (304, 328), (446, 470)]:
        b.append(f'<path class="flow" d="M{x1} {top_y}H{x2}" stroke="{ORANGE}" stroke-width="1.6" marker-end="url(#ao)"/>')
    for x1, x2 in [(472, 448), (336, 312), (194, 170)]:
        b.append(f'<path class="flow" d="M{x1} {bot_y}H{x2}" stroke="{AMBER}" stroke-width="1.6" marker-end="url(#aa)"/>')
    b.append(T(181, top_y - 24, "outbox", 9, ORANGE, mono=True, anchor="middle"))
    b.append(T(459, bot_y - 24, "outbox", 9, AMBER, mono=True, anchor="middle"))
    b.append(T(320, 340, "no direct calls · separate databases", 9.5, DIM, mono=True, anchor="middle"))
    b.append("</g>")

    b.append('<path d="M604 206V414" stroke="#ffffff" stroke-opacity=".08"/>')
    b.append(T(624, 220, "WHAT I BUILT", 10.5, ORANGE, 700, mono=True, ls=2))
    built = [("TRANSACTIONAL OUTBOX", "Saved with the data, sent after"),
             ("IDEMPOTENT CONSUMER", "Duplicate messages skipped"),
             ("DELAYED RETRY", "3 retries, 10 seconds apart"),
             ("DEAD-LETTER QUEUE", "Poison messages set aside"),
             ("DURABLE QUEUES", "Offline app catches up later")]
    for i, (k, v) in enumerate(built):
        y = 248 + i * 36
        b.append(f'<g class="fu d{i + 3}">' + T(624, y, k, 9.5, DIM, 600, mono=True, ls=1.4)
                 + T(624, y + 17, v, 13.5, TEXT, 600) + "</g>")

    b.append(f'<rect x="40" y="462" width="9" height="9" rx="1.5" fill="#2a1004"/>')
    b.append(T(58, 471, "THE HARD PART", 11, "#2a1004", 800, mono=True, ls=1.6))
    b.append(T(176, 471.5, "Two apps that never call each other: every change travels as a message.", 14, "#ffffff", 700))
    defs = (f'<linearGradient id="ob" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff7d33"/>'
            f'<stop offset="1" stop-color="#e5461f"/></linearGradient>'
            + arrow_marker("ao", ORANGE) + arrow_marker("aa", AMBER))
    return frame(w, h, "".join(b), grid=False, extra_defs=defs,
                 title="Featured project, Baggage Recovery: SkyBook, the passenger app, and BagTrace, the airport staff app, built with .NET 10, RabbitMQ 4 and SQL Server. Each app has its own database and they never call each other; every change travels as a RabbitMQ message through an outbox, an exchange and the other app's inbox queue. Built: transactional outbox, idempotent consumer, delayed retry, dead-letter queue and durable queues.")


def blindassist():
    w, h = 900, 452
    b = []
    b.append(T(40, 52, "FEATURED · ACCESSIBILITY · AI", 11.5, LIME, 700, mono=True, ls=2, cls="fu d1"))
    b.append(f'<g class="fu d1"><rect x="760" y="34" width="100" height="28" rx="14" fill="none" stroke="{LIME}" stroke-opacity=".7"/>'
             f'<circle class="pulse" cx="778" cy="48" r="4" fill="{LIME}"/>'
             + T(820, 52, "EN · FR", 11, LIME, 700, mono=True, anchor="middle", ls=1.5) + "</g>")
    b.append(T(40, 96, "BlindAssist", 32, TEXT, 800, ls=-0.8, cls="fu d2"))
    b.append(T(40, 124, "A voice assistant with eyes for blind users. Point an iPhone, ask out loud, hear the answer.", 15, MUTED, cls="fu d2"))

    boxes = [("Camera", "iPhone · WebRTC"), ("Frames", "1 frame / sec"), ("Vision", "YOLO · CLIP"),
             ("Memory", "pgvector search"), ("Answer", "Claude · Gemini"), ("Voice", "checked, spoken")]
    bw, gap, x0, y0, bh = 122, 16, 44, 158, 56
    for i, (t_, s_) in enumerate(boxes):
        x = x0 + i * (bw + gap)
        hot = t_ == "Answer"
        stroke = LIME if hot else "#2e3527"
        fill = "#1b2210" if hot else "#11140f"
        b.append(f'<g class="fu d{i + 2}"><rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="10" fill="{fill}" stroke="{stroke}"/>'
                 + T(x + 14, y0 + 25, t_, 14, LIME if hot else TEXT, 700)
                 + T(x + 14, y0 + 43, s_, 9.5, DIM, mono=True) + "</g>")
        if i < len(boxes) - 1:
            xa = x + bw
            b.append(f'<path class="flow" d="M{xa + 1} {y0 + bh / 2}H{xa + gap - 2}" stroke="{LIME}" stroke-width="1.6"/>')
            b.append(f'<circle cx="{xa}" cy="{y0 + bh / 2}" r="2.5" fill="{LIME}"/>')
    m_cx = x0 + 3 * (bw + gap) + bw / 2
    v_cx = x0 + 5 * (bw + gap) + bw / 2
    yb = y0 + bh
    b.append(f'<path class="flow" d="M{m_cx} {yb + 2} C{m_cx} {yb + 46} {v_cx} {yb + 46} {v_cx} {yb + 2}" fill="none" stroke="{LIME}" stroke-opacity=".6" stroke-width="1.3" marker-end="url(#al)"/>')
    b.append(T((m_cx + v_cx) / 2, yb + 58, "weak evidence → “I'm not sure”, no AI call", 10, DIM, mono=True, anchor="middle"))

    stats = [("34/40", "answers graded correct"), ("0", "invented facts"),
             ("24/24", "safety prompts passed"), ("1.5 s", "median server time")]
    sw = (820 - 3 * 14) / 4
    for i, (n, lbl) in enumerate(stats):
        x = 40 + i * (sw + 14)
        b.append(f'<g class="fu d{i + 4}"><rect x="{x:.1f}" y="292" width="{sw:.1f}" height="92" rx="12" fill="#12150f" stroke="#272e20"/>'
                 + T(x + 18, 336, n, 30, LIME if i == 1 else TEXT, 800, ls=-0.5)
                 + T(x + 18, 362, lbl, 12, MUTED) + "</g>")
    b.append(T(40, 414, "REACT NATIVE · NODE 22 · EXPRESS 5 · FASTAPI · POSTGRES 16 · PGVECTOR · DOCKER", 10, DIM, 600, mono=True, ls=1.2))
    b.append(T(40, 434, "no face recognition · heads blurred · frames deleted after 60 minutes", 10, LIME, mono=True, op=0.75))
    defs = arrow_marker("al", LIME)
    glows = [(820, 40, 280, LIME, 0.13), (60, 420, 240, LIME, 0.05)]
    return frame(w, h, "".join(b), glows, top_bg="#0d100b", bottom_bg="#09090e", extra_defs=defs,
                 title="Featured project, BlindAssist: a voice assistant with eyes for blind users, in English and French. Pipeline: iPhone camera over WebRTC, one frame per second, vision with YOLO and CLIP, pgvector memory search, an answer from Claude or Gemini, then a checked, spoken reply. Weak evidence gives \"I'm not sure\" without calling the AI. Results: 34 of 40 answers graded correct, 0 invented facts, 24 of 24 safety prompts passed, 1.5 second median server time.")


def project_tile(p):
    w, h = 440, 252
    solid = p["bg"] is not None
    b = []
    if solid:
        b.append(f'<rect width="{w}" height="{h}" fill="{p["bg"]}"/>')
        b.append(f'<circle cx="{w - 30}" cy="20" r="150" fill="#ffffff" fill-opacity=".08"/>')
    lw = tw(p["label"], 10, mono=True) + p["label"].count(" ") * 0 + len(p["label"]) * 1.5 + 26
    if solid:
        b.append(f'<rect x="28" y="28" width="{lw:.0f}" height="24" rx="12" fill="#ffffff" fill-opacity=".22"/>')
        b.append(T(41, 44, p["label"], 10, p["fg"], 800, mono=True, ls=1.5))
    else:
        b.append(f'<rect x="28" y="28" width="{lw:.0f}" height="24" rx="12" fill="{p["accent"]}"/>')
        b.append(T(41, 44, p["label"], 10, "#14141c", 800, mono=True, ls=1.5))
    b.append(T(28, 100, p["title"], 29, p["fg"], 800, ls=-0.6, cls="fu d1"))
    desc_fill = p["fg"] if solid else MUTED
    for i, ln in enumerate(wrap(p["desc"], 50)):
        b.append(T(28, 132 + i * 21, ln, 14, desc_fill, op=0.88 if solid else None, cls="fu d2"))
    b.append(f'<path d="M28 196H{w - 28}" stroke="{p["fg"] if solid else "#ffffff"}" stroke-opacity="{".25" if solid else ".08"}"/>')
    b.append(T(28, 224, p["stack"], 11.5, p["fg"] if solid else p["accent"], 600, mono=True, op=0.9 if solid else None))
    b.append(T(w - 28, 224, f'{p["link"]} ↗', 11, p["accent"], 800, mono=True, anchor="end", ls=1.8))
    glows = [] if solid else [(w - 20, 10, 200, p["accent"], 0.16)]
    return frame(w, h, "".join(b), glows, grid=not solid,
                 title=f'{p["title"]}: {p["desc"]} Built with {p["stack"]}.')


def activity(stats):
    w, h = 900, 300
    b = [header("04", "ACTIVITY", f'updated {stats["updated"]}', color=AMBER)]
    b.append(T(40, 92, "LAST 12 MONTHS ON GITHUB", 10.5, DIM, 600, mono=True, ls=2))
    b.append(T(38, 152, f'{stats["total"]:,}', 60, TEXT, 800, ls=-2, cls="fu d1"))
    b.append(T(40, 178, "contributions", 15, MUTED, cls="fu d1"))
    chip = f'{stats["commits"]:,} commits · {stats["repos"]} public repos'
    cw = tw(chip, 11, mono=True) + 30
    b.append(f'<g class="fu d2"><rect x="40" y="194" width="{cw:.0f}" height="26" rx="13" fill="none" stroke="{AMBER}" stroke-opacity=".7"/>'
             + T(55, 211, chip, 11, AMBER, 600, mono=True) + "</g>")
    trio = [(str(stats["active_days"]), "active days"),
            (f'{stats["longest_streak"]}d', "longest streak"),
            (str(stats["best_day_count"]), f'best day · {stats["best_day"]}')]
    for i, (n, lbl) in enumerate(trio):
        x = 40 + i * 128
        b.append(T(x, 262, n, 22, TEXT, 700, cls=f"fu d{3 + i}"))
        b.append(T(x, 281, lbl, 10, DIM, mono=True, cls=f"fu d{3 + i}"))

    months = stats["months"]
    cx0, cx1, top, bottom = 470, 860, 92, 246
    bw = 22
    step = (cx1 - cx0 - bw) / (len(months) - 1)
    peak = max(m["count"] for m in months) or 1
    best = max(range(len(months)), key=lambda i: months[i]["count"])
    b.append(f'<path d="M{cx0} {bottom + .5}H{cx1}" stroke="#ffffff" stroke-opacity=".1"/>')
    for i, m in enumerate(months):
        x = cx0 + i * step
        # square-root scale so one busy month doesn't flatten the rest; labels keep the real counts
        hh = max(3, (bottom - top) * (m["count"] / peak) ** 0.5)
        fill = "url(#bar)" if i != best else MINT
        b.append(f'<rect class="grow" style="animation-delay:{.05 * i:.2f}s" x="{x:.1f}" y="{bottom - hh:.1f}" width="{bw}" height="{hh:.1f}" rx="4" fill="{fill}"/>')
        if m["count"]:
            b.append(T(x + bw / 2, bottom - hh - 7, str(m["count"]), 9.5, MINT if i == best else DIM, 600, mono=True, anchor="middle"))
        b.append(T(x + bw / 2, bottom + 20, m["label"], 10, DIM, mono=True, anchor="middle"))
    defs = (f'<linearGradient id="bar" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{ORANGE}"/>'
            f'<stop offset="1" stop-color="{AMBER}"/></linearGradient>')
    return frame(w, h, "".join(b), [(700, 60, 280, AMBER, 0.08)], extra_defs=defs,
                 title=f'Activity: {stats["total"]} contributions on GitHub in the last 12 months, {stats["commits"]} commits, {stats["active_days"]} active days, longest streak {stats["longest_streak"]} days. Updated {stats["updated"]}.')


def stack():
    w = 900
    x_pills, x_max, row_gap, pill_h = 250, 860, 14, 28
    rows, y = [], 92
    for color, label, items in STACK:
        x, line = x_pills, 0
        pills = []
        for raw in items:
            primary = raw.endswith("*")
            name = raw.rstrip("*")
            pw = tw(name, 12.5, bold=primary) + 26
            if x + pw > x_max:
                x, line = x_pills, line + 1
            py = y + line * (pill_h + 8)
            fill = f'fill="{color}" fill-opacity=".16" stroke="{color}" stroke-opacity=".75"' if primary else f'fill="#15151f" stroke="{PANEL_EDGE}"'
            pills.append(f'<rect x="{x:.0f}" y="{py - 19}" width="{pw:.0f}" height="{pill_h}" rx="8" {fill}/>'
                         + T(x + 13, py, name, 12.5, TEXT, 700 if primary else 500))
            x += pw + 8
        rows.append((y, color, label, "".join(pills)))
        y += (line + 1) * (pill_h + 8) + row_gap
    h = y + 40
    b = [header("05", "STACK", "highlighted = first choice", color=MINT)]
    for i, (ry, color, label, pills) in enumerate(rows):
        b.append(f'<g class="fu d{min(i + 1, 8)}"><rect x="40" y="{ry - 13}" width="8" height="8" rx="2" fill="{color}"/>'
                 + T(58, ry - 5, label, 10.5, MUTED, 600, mono=True, ls=1.8) + pills + "</g>")
    b.append(f'<path d="M40 {h - 44}H{w - 40}" stroke="#ffffff" stroke-opacity=".06"/>')
    b.append(T(40, h - 20, "C# ON THE SERVER · TYPESCRIPT IN THE BROWSER · SQL UNDERNEATH", 10, DIM, 600, mono=True, ls=1.6))
    alt = "Stack. " + " ".join(f'{l.title()}: {", ".join(i.rstrip("*") for i in it)}.' for _, l, it in STACK)
    return frame(w, h, "".join(b), [(860, 40, 240, MINT, 0.08)], title=alt)


def connect():
    w, h = 900, 270
    b = [header("06", "CONNECT", "model → build → ship → repeat")]
    b.append(T(40, 136, "Let's build something", 42, TEXT, 800, ls=-1.4, cls="fu d1"))
    b.append(T(40, 186, "that holds up.", 42, "url(#hot)", 800, ls=-1.4, cls="fu d2"))
    b.append(T(40, 226, "Happy to talk about .NET, React, event-driven systems or your next idea.", 15, MUTED, cls="fu d3"))
    # isometric pillars
    pil = []
    for i, (x, height, hot) in enumerate([(700, 60, False), (770, 104, True), (830, 46, False)]):
        top_y = 210 - height
        for k in range(height // 12):
            pass
        a, t = 26, height
        if hot:
            pil.append(f'<g class="float">{iso_slab(x, top_y, a, t, "#ff7a2f", "#d9521a", "#a83d12", edge="#ff9a5c")}</g>')
        else:
            pil.append(iso_slab(x, top_y, a, t, "#1d1d28", "#15151d", "#101016"))
    b.append(f'<ellipse cx="770" cy="236" rx="120" ry="22" fill="url(#under)"/>')
    b.append("".join(pil))
    defs = (f'<radialGradient id="under"><stop offset="0" stop-color="{ORANGE}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>')
    return frame(w, h, "".join(b), [(780, 120, 240, ORANGE, 0.1)], extra_defs=defs,
                 title="Connect: let's build something that holds up. Happy to talk about .NET, React, event-driven systems or your next idea.")


def contact_tile(key, label, value, color, fg):
    w, h = 440, 128
    b = [f'<rect width="{w}" height="{h}" fill="{color}"/>',
         f'<circle cx="{w - 40}" cy="{h}" r="120" fill="#ffffff" fill-opacity=".09"/>',
         T(30, 44, label, 12, fg, 700, mono=True, ls=3.5, op=0.8),
         T(30, 92, value, 25, fg, 700, ls=-0.4),
         f'<path d="M{w - 64} 52 L{w - 34} 22 M{w - 58} 22 H{w - 34} V46" fill="none" stroke="{fg}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>']
    return frame(w, h, "".join(b), grid=False, title=f"{label.title()}: {value}")


# ----------------------------------------------------------------- stats
QUERY = """query($login:String!){user(login:$login){
  repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
  contributionsCollection{totalCommitContributions
    contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch_stats(token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-readme-builder"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)["data"]["user"]
    cc = data["contributionsCollection"]
    days = [(d["date"], d["contributionCount"])
            for wk in cc["contributionCalendar"]["weeks"] for d in wk["contributionDays"]]
    days.sort()
    longest = cur = 0
    for _, c in days:
        cur = cur + 1 if c else 0
        longest = max(longest, cur)
    best_date, best_count = max(days, key=lambda d: d[1])
    by_month = {}
    for date, c in days:
        by_month[date[:7]] = by_month.get(date[:7], 0) + c
    keys = sorted(by_month)[-12:]
    return {
        "total": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "repos": data["repositories"]["totalCount"],
        "active_days": sum(1 for _, c in days if c),
        "longest_streak": longest,
        "best_day_count": best_count,
        "best_day": dt.date.fromisoformat(best_date).strftime("%b %-d"),
        "months": [{"label": dt.date.fromisoformat(k + "-01").strftime("%b")[0], "count": by_month[k]} for k in keys],
        "updated": dt.date.today().isoformat(),
    }


def load_stats():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        try:
            stats = fetch_stats(token)
            STATS_FILE.write_text(json.dumps(stats, indent=2) + "\n")
            return stats
        except Exception as exc:  # keep the last good numbers
            print(f"stats fetch failed, reusing {STATS_FILE.name}: {exc}")
    return json.loads(STATS_FILE.read_text())


# ----------------------------------------------------------------- main
def main():
    ASSETS.mkdir(exist_ok=True)
    out = {
        "hero.svg": hero(),
        "about.svg": about(),
        "what-i-do.svg": what_i_do(),
        "how-i-build.svg": layers(),
        "project-baggage-recovery.svg": baggage(),
        "project-blindassist.svg": blindassist(),
        "activity.svg": activity(load_stats()),
        "stack.svg": stack(),
        "connect.svg": connect(),
    }
    for p in PROJECTS:
        out[f'project-{p["key"]}.svg'] = project_tile(p)
    for key, label, value, _href, color, fg in CONTACTS:
        out[f"contact-{key}.svg"] = contact_tile(key, label, value, color, fg)
    for name, content in out.items():
        (ASSETS / name).write_text(content)
    print(f"wrote {len(out)} images to {ASSETS.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
