"""Draws out/stack.svg: the tech stack as rows of chips in the same dark style as the desk scene.

Run: python generator/stack.py [outdir]
"""
import os
import sys

STACK = [
    ("Frontend", [("Next.js", "#ffffff"), ("React", "#61dafb"), ("TypeScript", "#3178c6"), ("Tailwind", "#38bdf8")]),
    ("Mobile", [("Flutter", "#42a5f5"), ("React Native", "#61dafb")]),
    ("Backend", [("Node.js", "#5fa04e"), ("NestJS", "#e0234e"), ("Express", "#c9d1d9"), ("Laravel", "#ff2d20"), ("FastAPI", "#009688"), ("Django", "#44b78b")]),
    ("Data", [("PostgreSQL", "#4169e1"), ("MongoDB", "#47a248"), ("MySQL", "#4479a1"), ("Redis", "#ff4438"), ("pgvector", "#8b9bd8")]),
    ("AI", [("OpenAI API", "#e6edf3"), ("Anthropic API", "#d97757"), ("RAG", "#c084fc")]),
    ("Cloud", [("AWS", "#ff9900"), ("Supabase", "#3ecf8e")]),
    ("Payments", [("Stripe", "#635bff")]),
    ("Design", [("Figma", "#a259ff")]),
]

FONT = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
W, PAD, ROW, LABEL_W = 720, 22, 44, 112
CH = 7.4  # approximate width of one character at 13px


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build():
    rows, y = [], PAD + 34
    for i, (label, items) in enumerate(STACK):
        x = PAD + LABEL_W
        chips = []
        for name, col in items:
            w = round(sum(9.2 if c.isupper() else 4.2 if c in " .il" else 7.3 for c in name) + 34)
            chips.append(f'<g transform="translate({x} {y - 15})"><rect width="{w}" height="28" rx="14" fill="#161b22" stroke="#30363d"/>'
                         f'<circle cx="15" cy="14" r="4.5" fill="{col}"/>'
                         f'<text x="26" y="18.5" font-size="13" fill="#e6edf3">{esc(name)}</text></g>')
            x += w + 8
        rows.append(f'<g class="r" style="animation-delay:{i * .12:.2f}s">'
                    f'<text x="{PAD + 4}" y="{y + 4}" font-size="13" font-weight="600" fill="#8b949e">{esc(label)}</text>{"".join(chips)}</g>')
        y += ROW
    h = y - ROW + 15 + PAD + 4
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" font-family="{FONT}">'
            '<title>Tech stack: ' + esc("; ".join(f"{l}: " + ", ".join(n for n, _ in it) for l, it in STACK)) + '</title>'
            '<style>.r{opacity:0;animation:in .5s ease-out forwards}@keyframes in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}'
            '@media (prefers-reduced-motion:reduce){.r{animation:none;opacity:1}}</style>'
            f'<rect width="{W}" height="{h}" rx="16" fill="#0d1117"/><rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="15.5" fill="none" stroke="#30363d"/>'
            f'<text x="{PAD + 4}" y="{PAD + 8}" font-size="15" font-weight="700" fill="#e6edf3">What I use</text>'
            + "".join(rows) + '</svg>')


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "stack.svg"), "w", encoding="utf-8") as f:
        f.write(build())
    print("wrote", os.path.join(out, "stack.svg"))
