"""Draws out/stack.svg: the tools Ahmar uses, as rows of real logos on a transparent background.

Logos live in generator/icons/ (Devicon, MIT, and Simple Icons, CC0).
Run: python generator/stack.py [outdir]
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.join(HERE, "icons")

# (label, [(icon file, name shown under it)]), laid out in two columns
LEFT = [
    ("Frontend", [("react", "React"), ("nextjs", "Next.js"), ("typescript", "TypeScript"), ("tailwindcss", "Tailwind")]),
    ("Backend", [("nodejs", "Node.js"), ("nestjs", "NestJS"), ("express", "Express"), ("laravel", "Laravel"), ("fastapi", "FastAPI"), ("django", "Django")]),
    ("Data", [("postgresql", "PostgreSQL"), ("mongodb", "MongoDB"), ("mysql", "MySQL"), ("redis", "Redis")]),
    ("Cloud", [("amazonwebservices", "AWS"), ("azure", "Azure"), ("supabase", "Supabase"), ("firebase", "Firebase")]),
]
RIGHT = [
    ("Mobile", [("flutter", "Flutter"), ("react", "React Native")]),
    ("AI", [("claude", "Claude"), (None, "OpenAI")]),
    ("Payments", [("stripe", "Stripe"), ("paypal", "PayPal"), ("wise", "Wise")]),
    ("Design", [("figma", "Figma")]),
]

FONT = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
W = 800
COL_X = (22, 470)
ICON, STEP = 34, 68          # logo size, distance between logos
BLOCK = 98                   # height of one category


# fills that vanish on GitHub's dark theme, and what to show instead there
DARK = {"#000000": "#e6edf3", "#0a0a0a": "#e6edf3", "#252f3e": "#e6edf3", "#092e20": "#44b78b",
        "#002991": "#009cde", "#00618a": "#4fa3d1"}


def icon(name, idx, x, y):
    with open(os.path.join(ICONS, name + ".svg"), encoding="utf-8") as f:
        src = f.read()
    vb = re.search(r'viewBox="([^"]+)"', src).group(1)
    body = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", src, flags=re.S)
    hexm = re.search(r'data-hex="(#[0-9A-Fa-f]{6})"', src)
    if hexm:  # Simple Icons: one path, colour from its data
        body = body.replace("<path ", f'<path fill="{hexm.group(1)}" ', 1)
    root_fill = re.search(r'<svg[^>]*\sfill="(#[0-9a-fA-F]{3,6})"', src)
    p = f"i{idx}-"
    body = re.sub(r'id="([^"]+)"', lambda m: f'id="{p}{m.group(1)}"', body)
    body = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{p}{m.group(1)})", body)
    body = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{p}{m.group(1)}"', body)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    body = re.sub(r'fill="(#[0-9a-fA-F]{3,6})"', lambda m: f'fill="{m.group(1).lower()}"', body)
    g_fill = f' fill="{root_fill.group(1).lower()}"' if root_fill else ""
    return (f'<svg x="{x}" y="{y}" width="{ICON}" height="{ICON}" viewBox="{vb}" overflow="visible">'
            f'<g{g_fill}>{body}</g></svg>')


def block(label, items, x0, y0, n0):
    out = [f'<text x="{x0}" y="{y0}" class="lb">{label.upper()}</text>']
    for k, (ic, name) in enumerate(items):
        cx = x0 + k * STEP + ICON / 2
        iy = y0 + 14
        if ic:
            out.append(icon(ic, n0 + k, cx - ICON / 2, iy))
        else:  # no free logo available: show the name as a wordmark
            out.append(f'<text x="{cx}" y="{iy + ICON / 2 + 6}" text-anchor="middle" class="wm">{name}</text>')
        out.append(f'<text x="{cx}" y="{iy + ICON + 17}" text-anchor="middle" class="nm">{name}</text>')
    return "".join(out)


def build():
    parts, n = [], 0
    for col, x0 in zip((LEFT, RIGHT), COL_X):
        for r, (label, items) in enumerate(col):
            y0 = 14 + r * BLOCK
            parts.append(f'<g class="r" style="animation-delay:{(r * 2 + (x0 > 0)) * .1:.1f}s">'
                         + block(label, items, x0 + 4, y0, n) + "</g>")
            n += len(items)
    h = 14 + max(len(LEFT), len(RIGHT)) * BLOCK - 22
    dark = "".join(f'[fill="{c}"]{{fill:{v}}}' for c, v in DARK.items())
    every = "; ".join(f"{l}: " + ", ".join(nm for _, nm in it) for l, it in LEFT + RIGHT)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" font-family="{FONT}">'
            f'<title>Tools I use. {every}</title>'
            '<style>.lb{font-size:11px;font-weight:600;letter-spacing:1.4px;fill:#8b949e}'
            '.nm{font-size:11px;fill:#8b949e}.wm{font-size:14px;font-weight:700;fill:#24292f}'
            '.r{opacity:0;animation:in .5s ease-out forwards}'
            '@keyframes in{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:none}}'
            f'@media (prefers-color-scheme:dark){{{dark}.wm{{fill:#e6edf3}}}}'
            '@media (prefers-reduced-motion:reduce){.r{animation:none;opacity:1}}</style>'
            + "".join(parts) + "</svg>")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "out")
    os.makedirs(out, exist_ok=True)
    svg = build()
    with open(os.path.join(out, "stack.svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", os.path.join(out, "stack.svg"))
