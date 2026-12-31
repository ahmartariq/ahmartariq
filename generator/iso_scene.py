"""Isometric 3D desk room: Ahmar at his desk in Islamabad, window onto the Margalla Hills.

Everything is placed in world coordinates (x to the lower right, y to the lower left, z up)
and projected, so boxes, walls and planes get real depth and consistent shading.
CSS keyframes only, no JavaScript, so GitHub renders it in a README.
"""
import math

from scenes import MONO, SANS, Timeline, esc, clip, ago, clock, weather_kind, phase

K = 1.25                 # world unit -> px
C, S = 0.8660254 * K, 0.5 * K
OX, OY = 400, 216
W, D, H = 240, 240, 165  # room size

PAL = {
    #        sky top    sky low    far hill   near hill  wall       floor
    "dawn":  ("#f3a27f", "#ffe3b8", "#a6979a", "#6c6774", "#ead9c6", "#b9875f"),
    "day":   ("#4f9ff0", "#cfe7ff", "#86a98a", "#4c7f55", "#f0e6d6", "#c08f63"),
    "dusk":  ("#353a7c", "#f39462", "#5f5378", "#3a3352", "#d8c2ae", "#9a6c4b"),
    "night": ("#0a1130", "#25315e", "#1e2849", "#121a33", "#4a4359", "#4e3b33"),
}


def P(x, y, z=0.0):
    return OX + (x - y) * C, OY + (x + y) * S - z * K


def pts(*p3):
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in (P(*p) for p in p3))


def poly(fill, *p3, extra=""):
    return f'<polygon points="{pts(*p3)}" fill="{fill}" {extra}/>'


def mix(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{max(0, min(255, round(x + (y - x) * t))):02x}" for x, y in zip(a, b))


def sh(c, f):
    return mix(c, "#ffffff", f) if f > 0 else mix(c, "#000000", -f)


def box(x0, y0, z0, x1, y1, z1, col, top=.12, side=-.2, extra=""):
    return (poly(sh(col, top), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), extra=extra)
            + poly(col, (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), extra=extra)
            + poly(sh(col, side), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), extra=extra))


def m_y(x0, ztop, yp):
    """Matrix for a plane y=yp facing +y: local u runs along +x from x0, v runs down from ztop."""
    ex, ey = P(x0, yp, ztop)
    return f"matrix({C:.4f} {S:.4f} 0 {K} {ex:.2f} {ey:.2f})"


def m_x(y0, ztop, xp):
    """Matrix for a plane x=xp facing +x: local u runs along -y from y0 (reads left to right)."""
    ex, ey = P(xp, y0, ztop)
    return f"matrix({C:.4f} {-S:.4f} 0 {K} {ex:.2f} {ey:.2f})"


def m_z(x0, y0, z):
    """Matrix for a horizontal plane at height z: local u along +x, v along +y."""
    ex, ey = P(x0, y0, z)
    return f"matrix({C:.4f} {S:.4f} {-C:.4f} {S:.4f} {ex:.2f} {ey:.2f})"


def cyl(cx, cy, z0, z1, r, col, top=None):
    rx, ry = r * 1.2247 * K, r * 0.7071 * K
    bx, by = P(cx, cy, z0)
    tx, ty = P(cx, cy, z1)
    body = (f'<path d="M{bx - rx:.1f} {by:.1f} A {rx:.1f} {ry:.1f} 0 0 0 {bx + rx:.1f} {by:.1f} L {tx + rx:.1f} {ty:.1f} '
            f'L {tx - rx:.1f} {ty:.1f} Z" fill="url(#cyl)"/>')
    return (f'<path d="M{bx - rx:.1f} {by:.1f} A {rx:.1f} {ry:.1f} 0 0 0 {bx + rx:.1f} {by:.1f} L {tx + rx:.1f} {ty:.1f} L {tx - rx:.1f} {ty:.1f} Z" fill="{col}"/>'
            + body.replace('url(#cyl)', 'url(#cyl)')
            + f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{top or sh(col, .15)}"/>')


def window_view(ph, kind, h, night, dim, cw=120, chh=85):
    sky1, sky2, far, near, _, _ = PAL[ph]
    haze, mid = mix(far, sky2, .45), mix(far, near, .5)
    city = mix(near, "#d9d2c6" if not night else "#2a3250", .35)
    pine = mix(near, "#0d2416", .55)
    o = [f'<rect width="{cw}" height="{chh}" fill="url(#sky)"/>']
    add = o.append
    covered = kind in ("cloudy", "rain", "storm", "fog", "snow")
    if night and not covered:
        for i, (x, y) in enumerate([(8, 8), (20, 18), (34, 6), (48, 14), (62, 5), (76, 20), (90, 9), (104, 16), (114, 6), (56, 26), (28, 28)]):
            add(f'<circle class="tw" cx="{x}" cy="{y}" r="{.5 if i % 3 else .8}" fill="#fff" style="animation-delay:-{i * .7:.1f}s"/>')
    if not night:
        t = min(max((h - 5.5) / 14.0, 0), 1)
        sx, sy = 12 + t * 96, 50 - math.sin(math.pi * t) * 38
        sc = "#fff4c2" if ph == "day" else "#ffcf8a"
        if not covered:
            add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="15" fill="{sc}" opacity=".2"/><circle cx="{sx:.1f}" cy="{sy:.1f}" r="9" fill="{sc}" opacity=".35"/><circle cx="{sx:.1f}" cy="{sy:.1f}" r="5.5" fill="{sc}"/>')
    elif not covered:
        t = min(max(((h - 19.5) % 24) / 9.5, 0), 1)
        mx, my = 14 + t * 92, 40 - math.sin(math.pi * t) * 28
        add(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="10" fill="#f3efd8" opacity=".08"/><circle cx="{mx:.1f}" cy="{my:.1f}" r="5" fill="#f3efd8"/><circle cx="{mx + 2.4:.1f}" cy="{my - 1.6:.1f}" r="4.2" fill="{sky1}"/>')
    ncl = {"clear": 1, "partly": 3, "cloudy": 5, "rain": 5, "storm": 5, "snow": 4, "fog": 2}[kind]
    ctop = {"day": "#ffffff", "dawn": "#fff1e4", "dusk": "#e6b3a6", "night": "#3d4876"}[ph]
    if kind in ("cloudy", "rain", "storm"):
        ctop = {"day": "#e3e8ee", "dawn": "#d9ccc6", "dusk": "#958499", "night": "#2d3658"}[ph]
    cbot = mix(ctop, "#5a6478", .28)
    for i in range(ncl):
        y = 6 + (i * 9) % 28
        s = .32 + (i % 3) * .1
        add(f'<g class="cw" style="animation-duration:{40 + i * 9}s;animation-delay:-{i * 13}s"><g transform="translate(-28 {y}) scale({s:.2f})">'
            f'<path d="M4 22 C 0 14 8 8 16 10 C 18 2 30 -2 38 4 C 44 -1 56 2 56 12 C 64 12 66 22 60 24 Z" fill="{ctop}"/>'
            f'<path d="M4 22 C 14 18 46 19 60 24 Z" fill="{cbot}"/></g></g>')
    if kind in ("cloudy", "rain", "storm"):
        add(f'<rect width="{cw}" height="{chh}" fill="#5d6675" opacity="{.3 if night else .22}"/>')
    add(f'<path fill="{haze}" d="M0 48 C 14 40 24 44 38 36 S 68 32 84 38 S 106 30 120 34 V 85 H 0 Z"/>')
    add(f'<path fill="{far}" d="M0 56 C 14 46 28 50 42 42 S 66 36 80 44 S 104 34 120 44 V 85 H 0 Z"/>')
    add(f'<g stroke="{mix(far, "#000000", .25)}" stroke-width=".6" fill="none" opacity=".35"><path d="M42 43 C 40 50 37 54 33 60"/><path d="M80 45 C 82 51 85 55 89 59"/><path d="M60 39 C 61 46 58 52 55 58"/><path d="M104 36 C 103 43 107 48 111 52"/></g>')
    add(f'<path fill="{mid}" d="M0 64 C 18 58 34 62 50 56 S 82 62 96 55 S 114 60 120 58 V 85 H 0 Z"/>')
    mc = "#f4f1ea" if not night else "#cfc9de"
    add(f'<g fill="{mc}" opacity="{.92 if not night else .8}"><path d="M78 61 L 83 54.5 L 88 61 Z"/><rect x="76" y="52" width=".9" height="9"/><rect x="89.1" y="52" width=".9" height="9"/>'
        '<rect x="74.4" y="55.5" width=".7" height="5.5"/><rect x="90.9" y="55.5" width=".7" height="5.5"/></g>')
    blds = [(1, 6, 6), (7, 7, 10), (15, 5, 6), (20, 8, 12), (29, 6, 8), (35, 9, 9), (45, 5, 13), (51, 7, 7), (59, 9, 9), (69, 6, 11), (76, 8, 6), (85, 7, 9), (93, 9, 7), (103, 6, 11), (110, 9, 7)]
    add(f'<g fill="{city}">' + "".join(f'<rect x="{x}" y="{chh - 5 - bh}" width="{w}" height="{bh + 5}"/>' for x, w, bh in blds) + '</g>')
    if dim:
        lights = []
        for i, (x, w, bh) in enumerate(blds):
            for r in range(int(bh // 3)):
                for c in range(int(w // 2.6)):
                    if (i * 7 + r * 3 + c * 5) % 3 == 0:
                        lights.append(f'<rect class="tw" x="{x + .8 + c * 2.6:.1f}" y="{chh - 3.5 - bh + r * 3}" width="1" height="1.3" style="animation-delay:-{(i + r + c) * .6:.1f}s"/>')
        add('<g fill="#ffd27a">' + "".join(lights) + '</g>')

    def tree(x, s):
        return (f'<g transform="translate({x} {chh + 1}) scale({s})" fill="{pine}"><rect x="-1.5" y="-6" width="3" height="8"/>'
                '<path d="M0 -60 L 10 -40 L 6 -40 L 14 -24 L 8 -24 L 16 -6 L -16 -6 L -8 -24 L -14 -24 L -6 -40 L -10 -40 Z"/></g>')
    add(tree(6, .4) + tree(14, .28) + tree(112, .38) + tree(104, .26))
    if kind in ("rain", "storm"):
        add('<g class="rainw" stroke="#bcd3ff" stroke-width=".6" stroke-linecap="round" opacity=".7">' + "".join(
            f'<line x1="{(i * 17) % cw}" y1="{(i * 23) % 100 - 15}" x2="{(i * 17) % cw - 1.6}" y2="{(i * 23) % 100 - 10}"/>'
            f'<line x1="{(i * 17) % cw + 8}" y1="{(i * 23) % 100 - 115}" x2="{(i * 17) % cw + 6.4}" y2="{(i * 23) % 100 - 110}"/>' for i in range(34)) + '</g>')
    if kind == "storm":
        add(f'<rect class="flash" width="{cw}" height="{chh}" fill="#fff"/>')
    if kind == "snow":
        add('<g class="snoww" fill="#fff">' + "".join(
            f'<circle cx="{(i * 19) % cw}" cy="{(i * 29) % chh}" r=".8"/><circle cx="{(i * 19) % cw + 6}" cy="{(i * 29) % chh - 90}" r=".8"/>' for i in range(30)) + '</g>')
    if kind == "fog":
        add(f'<rect width="{cw}" height="{chh}" fill="#ebe7e1" opacity=".42"/><g class="fogw" fill="#f6f4f0" opacity=".55"><rect x="-40" y="52" width="90" height="6" rx="3"/><rect x="40" y="66" width="110" height="5" rx="2.5"/></g>')
    return "".join(o)


def person(av):
    """Ahmar from a three-quarter rear view, seated, facing the monitor (screen up-right)."""
    skin, shade, hair = av["skin"], av["skin_shade"], av["hair"]
    jk, jk2 = av.get("jacket", "#1f1e22"), av.get("jacket_light", "#3a3840")
    jeans, jeans2 = av["pants"], av.get("pants_shade", "#7f97b4")
    gold = av.get("glasses_color", "#cfa64e")
    o = []
    add = o.append

    def limb(a, b, w, col, hi=None):
        s = f'<path d="M{a[0]:.1f} {a[1]:.1f} L {b[0]:.1f} {b[1]:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
        if hi:
            s += (f'<path d="M{a[0] - w * .18:.1f} {a[1] - w * .12:.1f} L {b[0] - w * .18:.1f} {b[1] - w * .12:.1f}" stroke="{hi}" '
                  f'stroke-width="{w * .32:.1f}" stroke-linecap="round" fill="none" opacity=".55"/>')
        return s

    def shoe(f, col):
        fx, fy = .866, -.5      # forward on screen (toward the desk)
        sx, sy = .866, .5       # across the foot
        hx, hy = f[0] - fx * 3, f[1] - fy * 3
        tx, ty = f[0] + fx * 11, f[1] + fy * 11
        w = 3.4
        return (f'<path d="M{hx - sx * w:.1f} {hy - sy * w:.1f} L {tx - sx * w * .8:.1f} {ty - sy * w * .8:.1f} '
                f'Q {tx + fx * 3:.1f} {ty + fy * 3:.1f} {tx + sx * w * .8:.1f} {ty + sy * w * .8:.1f} L {hx + sx * w:.1f} {hy + sy * w:.1f} '
                f'Q {hx - fx * 2:.1f} {hy - fy * 2:.1f} {hx - sx * w:.1f} {hy - sy * w:.1f} Z" fill="{col}"/>'
                f'<path d="M{hx + sx * w:.1f} {hy + sy * w + 1:.1f} L {tx + sx * w * .8:.1f} {ty + sy * w * .8 + 1:.1f}" stroke="#bdbdb7" stroke-width="1.4" stroke-linecap="round"/>')

    hipR, hipL = P(100, 100, 40), P(120, 100, 40)
    kneeR, kneeL = P(98, 66, 44), P(122, 66, 44)
    footR, footL = P(97, 58, 1), P(123, 60, 1)
    # soft contact shadows under both feet, then far leg, then near leg (light jeans, white sneakers)
    for f in (footR, footL):
        add(f'<ellipse cx="{f[0] + 4:.1f}" cy="{f[1] + 1:.1f}" rx="10" ry="3.6" fill="#000" opacity=".22" filter="url(#blur)"/>')
    add(limb(hipR, kneeR, 13, mix(jeans, "#000000", .12)) + limb(kneeR, footR, 10, mix(jeans, "#000000", .12)))
    add(shoe(footR, "#e4e4df"))
    add(limb(hipL, kneeL, 14, jeans, "#ffffff") + limb(kneeL, footL, 11, jeans, "#ffffff"))
    add(f'<path d="M{kneeL[0] - 3:.1f} {kneeL[1] + 8:.1f} L {footL[0] - 2:.1f} {footL[1] - 6:.1f}" stroke="{jeans2}" stroke-width="1" opacity=".8"/>')
    add(shoe(footL, "#f5f5f1"))

    # far (right) arm: elbow hidden behind the body, forearm and hand on the keyboard
    el_r, wr_r, rh = P(96, 84, 62), P(100, 46, 66), P(101, 37, 66.4)
    add(limb(el_r, wr_r, 10, jk, jk2))
    add(f'<path d="M{wr_r[0] + 1:.1f} {wr_r[1] - 1:.1f} L {rh[0]:.1f} {rh[1]:.1f}" stroke="{skin}" stroke-width="6.5" stroke-linecap="round"/>'
        f'<ellipse cx="{rh[0] + 1:.1f}" cy="{rh[1]:.1f}" rx="4.8" ry="3" fill="{skin}" transform="rotate(-36 {rh[0]:.1f} {rh[1]:.1f})"/>'
        f'<rect x="{rh[0] + 1:.1f}" y="{rh[1] - 1.8:.1f}" width="1.2" height="3.2" fill="#dfe3ea" transform="rotate(-36 {rh[0]:.1f} {rh[1]:.1f})"/>')
    # torso: black overshirt seen from the back-left, with a two-tone fill for volume
    add(f'<path d="M398 230 C 403 221 419 219 428 230 L 439 245 C 442 262 438 284 428 301 L 401 296 C 395 278 393 250 398 230 Z" fill="url(#jkt)"/>')
    add(f'<path d="M428 230 L 439 245 C 442 262 438 284 428 301 L 422 299 C 428 281 430 259 425 240 Z" fill="{mix(jk, "#000000", .35)}"/>')
    add(f'<path d="M399 244 C 409 240 423 243 435 254" stroke="{jk2}" stroke-width="1" fill="none" opacity=".8"/>')
    add(f'<path d="M412 246 C 411 262 411 280 413 297" stroke="{jk2}" stroke-width=".9" fill="none" opacity=".6"/>')
    # near (left) arm: shoulder -> elbow -> hand on keyboard, black watch on the wrist
    sh_l, el_l, wr_l, hd_l = (434, 247), P(126, 84, 62), P(124, 47, 66), P(123, 38, 66.4)
    add(limb(sh_l, el_l, 13.5, jk, jk2) + limb(el_l, wr_l, 11, jk, jk2))
    add(f'<path d="M{wr_l[0] - 4:.1f} {wr_l[1] + 5:.1f} L {wr_l[0] + 1:.1f} {wr_l[1] - 2:.1f}" stroke="{jk2}" stroke-width="9" stroke-linecap="round"/>')
    add(f'<path d="M{wr_l[0] + 1:.1f} {wr_l[1] - 1:.1f} L {hd_l[0]:.1f} {hd_l[1]:.1f}" stroke="{skin}" stroke-width="7" stroke-linecap="round"/>'
        f'<ellipse cx="{hd_l[0] + 1:.1f}" cy="{hd_l[1]:.1f}" rx="5" ry="3.2" fill="{skin}" transform="rotate(-36 {hd_l[0]:.1f} {hd_l[1]:.1f})"/>'
        f'<path d="M{hd_l[0] - 2:.1f} {hd_l[1] + 2.4:.1f} l 6 -3.4" stroke="{shade}" stroke-width=".8"/>')
    add(f'<rect x="{wr_l[0] + 1:.1f}" y="{wr_l[1] - 4.5:.1f}" width="4" height="9" rx="1.4" fill="#111" transform="rotate(-30 {wr_l[0] + 3:.1f} {wr_l[1]:.1f})"/>'
        f'<circle cx="{wr_l[0] + 3:.1f}" cy="{wr_l[1] - 1:.1f}" r="2.8" fill="#1b1b1f" stroke="#5a5a64" stroke-width=".7"/>')

    # head: back three-quarter view, warm brown skin, short faded beard along the jaw,
    # rose-gold glasses temple and lens edge, thick black hair swept up at the front
    beard = av.get("beard_color", "#211b18")
    rose = av.get("glasses_color", "#d6a38c")
    add('<g class="head"><g transform="translate(424 210) scale(1.05)">')
    add(f'<path d="M-6 9 C -4 16 2 20 9 18 L 10 22 L -5 23 Z" fill="{shade}"/>')
    add(f'<path d="M-10 21 C -4 15 9 15 15 21 L 14 27 C 8 22 -3 21 -9 27 Z" fill="{mix(jk, "#ffffff", .12)}"/>')
    add(f'<ellipse cx="1" cy="-1" rx="13.5" ry="15" fill="{skin}" transform="rotate(-12)"/>')
    add(f'<path d="M12.5 -9 C 15.5 -8 17.5 -6.5 17.8 -5.2 C 16.4 -4.4 15 -4 13.6 -3.6 Z" fill="{skin}"/>')
    add('<clipPath id="hc"><ellipse cx="1" cy="-1" rx="13.9" ry="15.4" transform="rotate(-12)"/><path d="M12.5 -9 C 15.5 -8 17.5 -6.5 17.8 -5.2 C 16.4 -4.4 15 -4 13.6 -3.6 Z"/></clipPath>')
    add('<g clip-path="url(#hc)"><path d="M8.8 -1.8 C 11.6 -0.8 14.6 0 18 1 L 22 22 L -4 22 C -2.6 18 -.6 15.2 2 13.2 C 5.2 11 7.8 8.4 8.4 5 C 8.6 2.6 8.6 0.4 8.8 -1.8 Z" fill="url(#bd)"/>'
        '<g fill="#a7a5a2"><circle cx="11" cy="11.6" r=".3"/><circle cx="13.6" cy="9" r=".28"/><circle cx="8.6" cy="11" r=".28"/><circle cx="15" cy="5.6" r=".26"/></g></g>')
    add(f'<ellipse cx="7" cy="3.5" rx="2.6" ry="4.4" fill="{skin}" transform="rotate(-8 7 3.5)"/><path d="M7.8 0.4 C 5.8 1.4 5.8 5.6 7.6 6.8" stroke="{shade}" stroke-width=".9" fill="none"/>')
    add(f'<path d="M14 -9 C 15 -16 8 -21 0 -21 C -9 -21 -15 -13 -14 -3 C -13 5 -9 11 -3 13 C -1 10 0 6 2 2 C 4 -2 6 -4 9 -5 C 11 -6 13 -7 14 -9 Z" fill="{hair}"/>')
    add(f'<path d="M1 -19.5 C 6.6 -24.6 15.6 -21.6 16.4 -14.6 C 15 -12.4 13.4 -11.2 12 -11.4 Z" fill="{hair}"/>')
    add(f'<path d="M-12.5 2 C -10.5 8 -6 12 -2.5 13 L -.5 8 C -4.5 8 -8.5 6 -10.5 1 Z" fill="{mix(hair, skin, .4)}"/>')
    add(f'<path d="M3 -3 C 4 -6 6 -7 8.6 -6 L 8 -1 C 6 -1.4 4.4 -1.6 3 -3 Z" fill="{mix(hair, skin, .38)}"/>')
    add('<g stroke="#4a3f38" stroke-width=".6" stroke-linecap="round" fill="none" opacity=".8"><path d="M-8 -16 q4 -4 9 -4"/><path d="M-3 -19 q5 -3 10 -1"/><path d="M5 -20 q4 0 8 3"/><path d="M-12 -8 q2 -5 6 -7"/><path d="M-11 0 q0 -4 2 -6"/></g>')
    add('<path d="M-13 -6 C -13 -14 -8 -19 -1 -20.5" stroke="#6d6058" stroke-width="1" fill="none" opacity=".45"/>')
    add(f'<path d="M13 -9.4 L 17.4 -9.8" stroke="{hair}" stroke-width="1.4" stroke-linecap="round"/>')
    add(f'<g fill="none" stroke-linecap="round"><path d="M8.4 -1.8 L 16.2 -5.6" stroke="{rose}" stroke-width=".85"/>'
        f'<path d="M16.4 -9.2 C 18.8 -8.8 19.4 -5 18.4 -1.6" stroke="#2c2422" stroke-width=".55"/>'
        f'<path d="M16.4 -9.6 C 18.6 -9.4 19.4 -7.6 19.4 -6" stroke="{rose}" stroke-width=".55"/></g>')
    add('</g></g>')
    return "".join(o)


def desk(data, cfg):
    av = cfg["avatar"]
    h = float(data["local_hour"])
    ph = phase(h)
    sky1, sky2, far, near, wall, floor = PAL[ph]
    kind, label = weather_kind(data["weather"]["code"])
    night = ph == "night"
    dim = ph in ("night", "dusk")
    temp = round(float(data["weather"]["temp_c"]))
    tl = Timeline(12)
    o = []
    add = o.append
    wl, wr = wall, sh(wall, -.09)
    edge = sh(wall, .35)
    T = 8  # wall and slab thickness

    # shadow on the page under the floating room
    sx0, sy0 = P(W / 2, D / 2, 0)
    add(f'<ellipse class="gs" cx="{sx0:.0f}" cy="{sy0 + 40:.0f}" rx="230" ry="38" fill="#000" opacity=".18" filter="url(#blur)"/>')
    add('<g class="float">')

    # floor slab and walls
    add(poly(sh(floor, -.3), (-T, D, -12), (W, D, -12), (W, D, 0), (-T, D, 0)))
    add(poly(sh(floor, -.45), (W, -T, -12), (W, D, -12), (W, D, 0), (W, -T, 0)))
    add(poly(floor, (0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0)))
    add(f'<g transform="{m_z(0, 0, 0)}" stroke="#000" stroke-opacity=".13" stroke-width=".8">'
        + "".join(f'<path d="M0 {j}H{W}"/>' for j in range(16, D, 16))
        + "".join(f'<path d="M{(j * 53) % W} {j * 16}V{j * 16 + 16}"/>' for j in range(D // 16)) + '</g>')
    add(poly(wl, (0, 0, 0), (0, D, 0), (0, D, H), (0, 0, H)))
    add(poly(wr, (0, 0, 0), (W, 0, 0), (W, 0, H), (0, 0, H)))
    add(poly(edge, (-T, -T, H), (W, -T, H), (W, 0, H), (0, 0, H), (0, D, H), (-T, D, H)))
    add(poly(sh(wall, -.22), (-T, D, -12), (0, D, -12), (0, D, H), (-T, D, H)))
    add(poly(sh(wall, -.32), (W, -T, -12), (W, 0, -12), (W, 0, H), (W, -T, H)))
    # baseboards and soft corner shading
    add(poly(sh(wall, -.15), (0.3, 0, 0), (0.3, D, 0), (0.3, D, 6), (0.3, 0, 6)))
    add(poly(sh(wall, -.2), (0, 0.3, 0), (W, 0.3, 0), (W, 0.3, 6), (0, 0.3, 6)))
    add(f'<path d="M{P(0, 0, 0)[0]:.1f} {P(0, 0, 0)[1]:.1f} L {P(0, 0, H)[0]:.1f} {P(0, 0, H)[1]:.1f}" stroke="#000" stroke-opacity=".12" stroke-width="6" filter="url(#blur)"/>')

    # rug and window light on the floor
    rug = mix(floor, "#b9553f", .55) if not night else mix(floor, "#6b3a40", .5)
    add(f'<g transform="{m_z(48, 70, 0.2)}"><rect width="132" height="98" rx="6" fill="{rug}"/><rect x="6" y="6" width="120" height="86" rx="4" fill="none" stroke="{sh(rug, .35)}" stroke-width="2" stroke-dasharray="6 3"/></g>')
    if not dim:
        add(poly("#fff5d6", (1, 58, 0.4), (1, 172, 0.4), (92, 214, 0.4), (92, 100, 0.4), extra='opacity=".2"'))

    # ---------- left wall: curtains, window with the live view, sill, info panel
    WY0, WZ = 175, 145
    add(f'<g transform="{m_x(WY0 + 2, WZ + 2, 0.2)}"><rect width="124" height="89" rx="2" fill="{sh(wall, -.35)}"/></g>')
    add(f'<g transform="{m_x(WY0, WZ, 0.4)}"><g clip-path="url(#win)">{window_view(ph, kind, h, night, dim)}</g>'
        '<rect width="120" height="85" fill="none" stroke="#f7f3ec" stroke-width="3.5"/><rect x="58.8" width="2.4" height="85" fill="#f7f3ec"/>'
        '<rect y="32" width="120" height="1.8" fill="#f7f3ec"/><path d="M2 2 H 118 V 6 H 6 V 83 H 2 Z" fill="#000" opacity=".12"/>'
        '<path d="M10 2 L 30 2 L 4 40 L 2 40 L 2 14 Z" fill="#fff" opacity=".08"/></g>')
    cur, cur2 = ("#c9b48f", "#a8936f") if not night else ("#5c5162", "#463d4c")
    add(f'<g transform="{m_x(WY0 + 16, WZ + 10, 0.8)}"><rect x="-4" y="-1" width="160" height="2.4" rx="1.2" fill="#6b4a33"/>'
        f'<path d="M0 0 H 16 C 13 30 15 70 11 100 H 0 Z" fill="{cur}"/><path d="M5 1 C 4 36 6 70 3 99" stroke="{cur2}" stroke-width="1.6" fill="none"/><path d="M11 1 C 10 34 12 66 8 99" stroke="{cur2}" stroke-width="1" fill="none"/>'
        f'<path d="M152 0 H 136 C 139 30 137 70 141 100 H 152 Z" fill="{cur}"/><path d="M147 1 C 148 36 146 70 149 99" stroke="{cur2}" stroke-width="1.6" fill="none"/></g>')
    add(box(0, 52, 56, 9, 178, 60, "#efe8dd", top=.1, side=-.12))
    # sill plant and lantern
    pcx, pcy = 5, 160
    add(cyl(pcx, pcy, 60, 67, 3.6, "#c9714f"))
    ptx, pty = P(pcx, pcy, 67)
    add(f'<g transform="translate({ptx:.1f} {pty:.1f})"><path d="M0 0 C -6 -6 -6 -14 -3 -18 C -1 -12 0 -6 0 0 Z" fill="#4e9a5b"/><path d="M0 0 C 4 -8 9 -11 12 -12 C 10 -6 6 -2 0 0 Z" fill="#3f8a4d"/><path d="M0 0 C 0 -8 2 -14 5 -20 C 6 -12 4 -6 0 0 Z" fill="#5fae6a"/></g>')
    lt = P(5, 66, 60)
    glowl = f'<circle cx="0" cy="-8" r="10" fill="#ffcf73" opacity=".3"/>' if dim else ""
    add(f'<g transform="translate({lt[0]:.1f} {lt[1]:.1f})">{glowl}<rect x="-4" y="-15" width="8" height="14" rx="1.5" fill="#34343a"/><rect x="-2.4" y="-13" width="4.8" height="10" rx="1" fill="{"#ffd98a" if dim else "#e9e2d2"}"/><path d="M-3 -15 L 0 -18 L 3 -15 Z" fill="#34343a"/></g>')
    # wall display with city, time and weather
    add(f'<g transform="{m_x(214, 50, 0.6)}"><rect width="66" height="26" rx="3" fill="#15171c"/><rect x="1.2" y="1.2" width="63.6" height="23.6" rx="2.2" fill="none" stroke="#2d313a" stroke-width=".8"/>'
        f'<text x="5" y="10" font-family="{SANS}" font-size="6.4" font-weight="700" fill="#f2efe8">{esc(cfg["city"])}</text>'
        f'<text x="5" y="18" font-family="{SANS}" font-size="5.4" fill="#cfd5df">{clock(h)} · {temp}°C</text>'
        f'<text x="5" y="23.6" font-family="{SANS}" font-size="4.4" fill="#8fd3a6">{esc(label)}</text></g>')

    # ---------- left wall near the corner: clock with the real time
    hh, mm = h % 12, (h % 1) * 60
    add(f'<g transform="{m_x(38, 150, 0.3)}"><circle cx="15" cy="15" r="13" fill="#2c2a2f"/><circle cx="15" cy="15" r="11" fill="#faf7f0"/>'
        + "".join(f'<line x1="{15 + 9 * math.sin(a * math.pi / 6):.2f}" y1="{15 - 9 * math.cos(a * math.pi / 6):.2f}" x2="{15 + 10.3 * math.sin(a * math.pi / 6):.2f}" y2="{15 - 10.3 * math.cos(a * math.pi / 6):.2f}" stroke="#2c2a2f" stroke-width="{1 if a % 3 == 0 else .5}"/>' for a in range(12))
        + f'<line x1="15" y1="15" x2="15" y2="9.5" stroke="#2c2a2f" stroke-width="1.4" stroke-linecap="round" transform="rotate({hh * 30 + mm * .5:.1f} 15 15)"/>'
        + f'<line x1="15" y1="15" x2="15" y2="6.6" stroke="#2c2a2f" stroke-width=".9" stroke-linecap="round" transform="rotate({mm * 6:.1f} 15 15)"/>'
        + '<line x1="15" y1="16.6" x2="15" y2="6" stroke="#d2453a" stroke-width=".45"><animateTransform attributeName="transform" type="rotate" from="0 15 15" to="360 15 15" dur="60s" repeatCount="indefinite"/></line>'
        + '<circle cx="15" cy="15" r="1" fill="#d2453a"/></g>')

    # ---------- right wall: the monitor's soft blue backlight
    bl = .55 if dim else .22
    add(f'<g transform="{m_y(50, 150, 0.4)}" filter="url(#blur)"><rect x="10" y="8" width="100" height="70" rx="8" fill="#3aa0ff" opacity="{bl}"/></g>')

    # ---------- desk: legs, drawer unit, top
    wood = "#9a6a47"
    add(box(30, 0, 0, 34, 4, 58, sh(wood, -.25)))
    add(box(150, 4, 0, 198, 60, 58, "#86593b"))
    add(f'<g transform="{m_y(150, 58, 60)}" fill="none" stroke="#5f3f2b" stroke-width="1"><rect x="3" y="4" width="42" height="22" rx="1.5"/><rect x="3" y="30" width="42" height="24" rx="1.5"/></g>'
        f'<g transform="{m_y(150, 58, 60)}" fill="#d8c3a5"><rect x="18" y="13" width="12" height="2.4" rx="1.2"/><rect x="18" y="40" width="12" height="2.4" rx="1.2"/></g>')
    add(box(30, 56, 0, 34, 60, 58, sh(wood, -.15)))
    add(box(30, 0, 58, 200, 62, 62, wood, top=.1, side=-.2))
    # desk-top contact shadows
    add(poly("#000", (60, 4, 62.1), (170, 4, 62.1), (170, 26, 62.1), (60, 26, 62.1), extra='opacity=".12" filter="url(#blur)"'))

    # monitor
    add(poly("#3aa0ff", (70, 2, 62.15), (150, 2, 62.15), (150, 26, 62.15), (70, 26, 62.15), extra=f'opacity="{bl}" filter="url(#blur)"'))
    add(box(94, 3, 62, 128, 21, 63.6, "#c9ccd2", top=.15, side=-.2))
    add(box(105, 6, 63.6, 117, 12, 74, "#b9bcc3", top=.15, side=-.2))
    add(box(56, 12, 70, 166, 17, 144, "#1c1f27", top=.18, side=-.1))
    add(f'<g transform="{m_y(56, 144, 17.05)}"><clipPath id="scr"><rect x="3" y="3" width="104" height="66" rx="1.5"/></clipPath><rect x="3" y="3" width="104" height="66" rx="1.5" fill="#0d1117"/>'
        '<g fill="#30363d"><circle cx="7.5" cy="7.5" r="1.4"/><circle cx="12" cy="7.5" r="1.4"/><circle cx="16.5" cy="7.5" r="1.4"/></g>')
    fs, cwid = 4.7, 2.83
    prompt = f'{cfg["handle"]}@{cfg["host"]}:~$ '
    cmd = "git log --oneline -5"
    maxc = int(98 / cwid)
    add(f'<g font-family="{MONO}" font-size="{fs}" clip-path="url(#scr)">')
    y0 = 17
    add(f'<g {tl.show(0)}><text x="6" y="{y0}"><tspan fill="#3fb950">{esc(prompt)}</tspan><tspan fill="#e6edf3">{esc(cmd)}</tspan></text>'
        f'<rect x="{6 + len(prompt) * cwid - .4:.1f}" y="{y0 - 4.6}" width="{len(cmd) * cwid + 3:.1f}" height="6.4" fill="#0d1117" {tl.wipe(2, 16, round(len(cmd) * cwid + 3), len(cmd))}/></g>')
    commits = data["commits"][: cfg.get("commits_to_show", 5)]
    for i, c in enumerate(commits):
        y = y0 + 8.6 + i * 8.2
        tail = f' {ago(c["hours_ago"])}'
        msg = clip(c["message"], maxc - 8 - len(tail))
        priv = c.get("private")
        add(f'<text x="6" y="{y:.1f}" {tl.show(20 + i * 5)}><tspan fill="{"#7d8590" if priv else "#d29922"}">{esc(c["sha"][:7])}</tspan>'
            f'<tspan fill="{"#a8b1bd" if priv else "#e6edf3"}"> {esc(msg)}</tspan><tspan fill="#7d8590">{esc(tail)}</tspan></text>')
    yp = y0 + 8.6 + len(commits) * 8.2 + 1.5
    add(f'<g {tl.show(20 + len(commits) * 5 + 4)}><text x="6" y="{yp:.1f}" fill="#3fb950">{esc(prompt)}</text>'
        f'<rect class="blink" x="{6 + len(prompt) * cwid:.1f}" y="{yp - 4:.1f}" width="2.6" height="5" fill="#e6edf3"/></g>')
    add('</g><rect x="3" y="3" width="104" height="66" rx="1.5" fill="url(#shine)"/><circle cx="55" cy="71.5" r=".8" fill="#3fb950"/></g>')
    # ink-style desk mat
    add(f'<g transform="{m_z(64, 20, 62.15)}"><rect width="104" height="40" rx="2.5" fill="#ecebe6"/>'
        '<path d="M58 40 L 66 30 L 72 34 L 80 24 L 88 31 L 96 26 L 104 32 V 40 Z" fill="#9b9b9b" opacity=".45"/>'
        '<path d="M70 40 L 78 33 L 84 36 L 92 29 L 104 36 V 40 Z" fill="#555" opacity=".5"/>'
        '</g>')
    # RGB keyboard: dark case, blue-grey keycaps, red escape and accent key, acrylic cover, wrist rest
    add(poly("#fff", (88, 26, 62.2), (136, 26, 62.2), (136, 41, 62.2), (88, 41, 62.2), extra='class="rgb" opacity=".6" filter="url(#blur)"'))
    add(box(90, 28, 62, 134, 39.4, 64.2, "#2a2f3a", top=.05, side=-.25))
    keys = []
    for r in range(6):
        for c in range(18):
            red = (r == 0 and c == 0) or (r == 3 and c == 11)
            col = "#d9443c" if red else ("#3a4556" if c in (0, 14) or r == 5 else "#5c6d87")
            keys.append(f'<rect x="{.6 + c * 2.4:.2f}" y="{.6 + r * 1.75:.2f}" width="2" height="1.4" rx=".3" fill="{col}"/>')
    add(f'<g transform="{m_z(90.2, 28.3, 64.25)}">' + "".join(keys) + '<rect width="43.4" height="10.8" rx=".5" fill="url(#keyrgb)" opacity=".16"/></g>')
    add(poly("#ffffff", (89.2, 27.2, 66.2), (134.8, 27.2, 66.2), (134.8, 40.2, 66.2), (89.2, 40.2, 66.2), extra='opacity=".1" stroke="#ffffff" stroke-opacity=".45" stroke-width=".5"'))
    add(poly("#ffffff", (89.2, 40.2, 62), (134.8, 40.2, 62), (134.8, 40.2, 66.2), (89.2, 40.2, 66.2), extra='opacity=".08" stroke="#ffffff" stroke-opacity=".35" stroke-width=".45"'))
    add(poly("#ffffff", (134.8, 27.2, 62), (134.8, 40.2, 62), (134.8, 40.2, 66.2), (134.8, 27.2, 66.2), extra='opacity=".05" stroke="#ffffff" stroke-opacity=".3" stroke-width=".45"'))
    add(box(91, 41, 62, 133, 46, 63.6, "#18181b", top=.08, side=-.2))
    # graphite ergonomic mouse with a thumb rest
    add(f'<g transform="{m_z(144, 30, 62.6)} scale(.85)"><path d="M2 3 C 5 -1 11 0 11 6 L 10.6 12 C 10 15 3 15 1.4 12 C 0 9 0 5 2 3 Z" fill="#26272b" transform="translate(0 1.6)"/>'
        '<path d="M2 3 C 5 -1 11 0 11 6 L 10.6 12 C 10 15 3 15 1.4 12 C 0 9 0 5 2 3 Z" fill="#4a4c52"/>'
        '<path d="M4.4 2 C 7 1 9.6 2 10 5 L 9.6 7 C 8 6 6 6 4 6.6 Z" fill="#5d6067"/><rect x="5.8" y="2.6" width="1.4" height="3" rx=".7" fill="#1c1d20"/>'
        '<path d="M1 7 C 0 10 1 13 3 14" stroke="#7b7e86" stroke-width=".8" fill="none"/></g>')
    # MacBook closed and standing upright in a slim stand
    add(box(167, 22, 62, 178, 38, 64, "#c9ccd2", top=.18, side=-.22))
    add(box(171, 10, 63.5, 173.4, 50, 100, "#4a4c53", top=.3, side=-.05))
    add(box(169.6, 24, 64, 170.8, 36, 70, "#b9bcc3", top=.1, side=-.2))
    add(box(173.6, 24, 64, 174.8, 36, 70, "#b9bcc3", top=.1, side=-.2))
    # chai cup with saucer and steam
    mcx, mcy = 188, 50
    add(f'<ellipse cx="{P(mcx, mcy, 62.2)[0]:.1f}" cy="{P(mcx, mcy, 62.2)[1]:.1f}" rx="{9 * 1.2247 * K:.1f}" ry="{9 * .7071 * K:.1f}" fill="#e9e4da"/>')
    hx, hy = P(mcx + 6, mcy + 3, 69)
    add(f'<path d="M{hx - 3:.1f} {hy - 5:.1f} c 7 -2 9 8 1 10" stroke="#f4efe6" stroke-width="2.4" fill="none"/>')
    add(cyl(mcx, mcy, 62.5, 72, 5.5, "#f4efe6", top="#c08552"))
    bandb, bandt = P(mcx, mcy, 65.6), P(mcx, mcy, 67.2)
    add(f'<rect x="{bandb[0] - 5.5 * 1.2247 * K:.1f}" y="{bandt[1]:.1f}" width="{11 * 1.2247 * K:.1f}" height="{bandb[1] - bandt[1]:.1f}" fill="#075FE4" opacity=".85"/>')
    st = P(mcx, mcy, 75)
    add(f'<g transform="translate({st[0]:.1f} {st[1]:.1f})" stroke="#fff" stroke-width="1.5" fill="none" stroke-linecap="round">'
        '<path class="st" d="M-4 0 C -8 -6 0 -10 -4 -16"/><path class="st" style="animation-delay:-1s" d="M0 1 C -4 -5 4 -9 0 -15"/><path class="st" style="animation-delay:-2s" d="M4 0 C 0 -6 8 -10 4 -16"/></g>')

    # ---------- dark shelf unit by the desk: pampas grass in a vase, headphones, books
    add(f'<ellipse cx="{P(222, 16, 0)[0]:.1f}" cy="{P(222, 16, 0)[1] + 2:.1f}" rx="26" ry="10" fill="#000" opacity=".18" filter="url(#blur)"/>')
    add(box(235, 0, 0, 238, 3, 125, "#1d1d20"))
    shelfw = "#5b4434"
    for z in (2, 44, 84, 122):
        add(box(206, 0, z, 238, 30, z + 3, shelfw, top=.12, side=-.3))
        if z == 84:
            add(cyl(220, 15, 87, 89, 4, "#1d1d20"))
            hs = P(220, 15, 89)
            add(f'<path d="M{hs[0]:.1f} {hs[1]:.1f} V {hs[1] - 16:.1f}" stroke="#1d1d20" stroke-width="1.6"/>'
                f'<path d="M{hs[0] - 9:.1f} {hs[1] - 6:.1f} C {hs[0] - 10:.1f} {hs[1] - 22:.1f} {hs[0] + 10:.1f} {hs[1] - 22:.1f} {hs[0] + 9:.1f} {hs[1] - 6:.1f}" stroke="#2b2b30" stroke-width="2.6" fill="none"/>'
                f'<rect x="{hs[0] - 12:.1f}" y="{hs[1] - 9:.1f}" width="6" height="10" rx="2.6" fill="#232327"/><rect x="{hs[0] + 6:.1f}" y="{hs[1] - 9:.1f}" width="6" height="10" rx="2.6" fill="#2e2e33"/>')
    add(cyl(222, 14, 125, 140, 4.6, "#efe5d6"))
    vt = P(222, 14, 140)
    plumes = []
    for i, (dx, dy) in enumerate([(-14, -36), (-6, -46), (2, -50), (10, -42), (16, -32), (-18, -24)]):
        x1, y1 = vt[0] + dx, vt[1] + dy
        plumes.append(f'<path d="M{vt[0]:.1f} {vt[1]:.1f} Q {vt[0] + dx * .4:.1f} {vt[1] + dy * .5:.1f} {x1:.1f} {y1:.1f}" stroke="#bda57d" stroke-width=".7" fill="none"/>'
                      f'<path class="sway" style="animation-delay:-{i * .7:.1f}s;transform-origin:{vt[0]:.1f}px {vt[1]:.1f}px" d="M{vt[0] + dx * .55:.1f} {vt[1] + dy * .55:.1f} Q {x1 - 3:.1f} {y1 + 8:.1f} {x1:.1f} {y1:.1f} Q {x1 + 4:.1f} {y1 + 9:.1f} {vt[0] + dx * .62:.1f} {vt[1] + dy * .6:.1f} Z" fill="#e8d6b0" opacity=".85"/>')
    add("".join(plumes))
    add(box(206, 27, 0, 209, 30, 125, "#1d1d20"))
    add(box(235, 27, 0, 238, 30, 125, "#1d1d20"))

    # ---------- chair base and seat, then the person, then the chair back
    add(f'<ellipse cx="{P(110, 98, 0)[0]:.1f}" cy="{P(110, 98, 0)[1]:.1f}" rx="44" ry="15" fill="#000" opacity=".2" filter="url(#blur)"/>')
    legs = []
    for i in range(5):
        a = i * 2 * math.pi / 5 + .3
        ex, ey = 110 + 22 * math.cos(a), 98 + 22 * math.sin(a)
        p0, p1 = P(110, 98, 5), P(ex, ey, 4)
        legs.append(f'<path d="M{p0[0]:.1f} {p0[1]:.1f} L {p1[0]:.1f} {p1[1]:.1f}" stroke="#2a2c33" stroke-width="3.6" stroke-linecap="round"/>')
        w0 = P(ex, ey, 0)
        legs.append(f'<ellipse cx="{w0[0]:.1f}" cy="{w0[1] - 2:.1f}" rx="3" ry="2.4" fill="#141519"/>')
    add("".join(legs))
    g0, g1 = P(110, 98, 5), P(110, 98, 32)
    add(f'<rect x="{g0[0] - 2.5:.1f}" y="{g1[1]:.1f}" width="5" height="{g0[1] - g1[1]:.1f}" fill="#9aa0aa"/>')
    add(box(92, 82, 32, 128, 116, 38, "#2b2e36", top=.12, side=-.25))
    add(person(av))
    add(box(108, 104, 38, 112, 108, 52, "#22242b"))
    add(f'<g transform="{m_y(93, 84, 111)}"><rect width="34" height="36" rx="6" fill="#1b1d22"/></g>')
    add(f'<g transform="{m_y(93, 84, 108)}"><rect width="34" height="36" rx="6" fill="url(#mesh)"/><rect width="34" height="36" rx="6" fill="none" stroke="#3a3d46" stroke-width="1.4"/></g>')

    # ---------- light: monitor glow, lamp cone, window beam with dust, night tint
    if dim:
        add('<ellipse cx="500" cy="170" rx="150" ry="110" fill="url(#glow)"/>')
    if not dim and kind in ("clear", "partly"):
        beam = [P(1, 60, 140), P(1, 170, 140), P(92, 214, 0), P(92, 100, 0)]
        add(f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in beam)}" fill="#fff8e1" opacity=".08"/>')
        for i in range(9):
            dx, dy = P(10 + i * 9, 80 + (i * 37) % 90, 30 + (i * 23) % 90)
            add(f'<circle class="dust" cx="{dx:.1f}" cy="{dy:.1f}" r=".9" fill="#fff" style="animation-delay:-{i * 1.3:.1f}s"/>')
    if night:
        add(poly("#0a0c1c", (0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0), extra='opacity=".18"'))
    add('</g>')

    style = f"""
.float{{animation:fl 7s ease-in-out infinite}}@keyframes fl{{50%{{transform:translateY(-5px)}}}}
.gs{{animation:gs 7s ease-in-out infinite;transform-origin:400px 396px}}@keyframes gs{{50%{{transform:scale(.94);opacity:.13}}}}
.tw{{animation:tw 3s ease-in-out infinite}}@keyframes tw{{50%{{opacity:.25}}}}
.cw{{animation:cw 40s linear infinite}}@keyframes cw{{from{{transform:translateX(0)}}to{{transform:translateX(160px)}}}}
.rainw{{animation:rn .55s linear infinite}}@keyframes rn{{from{{transform:translate(0,0)}}to{{transform:translate(-8px,100px)}}}}
.snoww{{animation:sn 9s linear infinite}}@keyframes sn{{from{{transform:translate(0,0)}}to{{transform:translate(-6px,90px)}}}}
.fogw{{animation:fg 24s ease-in-out infinite alternate}}@keyframes fg{{to{{transform:translateX(30px)}}}}
.flash{{opacity:0;animation:fls 7s linear infinite}}@keyframes fls{{0%,90%,94%,100%{{opacity:0}}91%,95%{{opacity:.7}}}}
.st{{opacity:0;animation:st 3s ease-out infinite}}@keyframes st{{0%{{opacity:0;transform:translateY(3px)}}40%{{opacity:.7}}100%{{opacity:0;transform:translateY(-8px)}}}}
.head{{animation:hd 6s ease-in-out infinite}}@keyframes hd{{50%{{transform:translateY(1px)}}}}
.dust{{animation:du 9s ease-in-out infinite}}@keyframes du{{0%,100%{{opacity:0;transform:translate(0,0)}}50%{{opacity:.8;transform:translate(6px,-10px)}}}}
.lampf{{animation:lf 5s ease-in-out infinite}}@keyframes lf{{50%{{opacity:.85}}}}
.rgb{{animation:rgb 6s linear infinite}}@keyframes rgb{{0%,100%{{fill:#ff3d7f}}33%{{fill:#3dffb0}}66%{{fill:#3d8bff}}}}
.sway{{animation:sw 5s ease-in-out infinite}}@keyframes sw{{50%{{transform:rotate(3deg)}}}}
.blink{{animation:bl 1s steps(1) infinite}}@keyframes bl{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.cv{{display:none}}}}
{''.join(tl.css)}"""
    bc = av.get("beard_color", "#211b18")
    defs = f"""<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky1}"/><stop offset="1" stop-color="{sky2}"/></linearGradient>
<linearGradient id="jkt" x1="0" y1="0" x2="1" y2=".4"><stop offset="0" stop-color="{av.get('jacket_light', '#3a3840')}"/><stop offset=".55" stop-color="{av.get('jacket', '#1f1e22')}"/><stop offset="1" stop-color="#121114"/></linearGradient>
<radialGradient id="bd" gradientUnits="userSpaceOnUse" cx="1" cy="-1" r="15.4"><stop offset=".62" stop-color="{bc}" stop-opacity=".08"/><stop offset=".78" stop-color="{bc}" stop-opacity=".42"/><stop offset=".93" stop-color="{bc}" stop-opacity=".85"/><stop offset="1" stop-color="{bc}" stop-opacity=".95"/></radialGradient>
<radialGradient id="moon" cx=".4" cy=".35"><stop offset="0" stop-color="#ffd27a"/><stop offset=".6" stop-color="#f27a2a"/><stop offset="1" stop-color="#d9481e"/></radialGradient>
<linearGradient id="keyrgb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff3d7f"/><stop offset=".33" stop-color="#ffb23d"/><stop offset=".66" stop-color="#3dffb0"/><stop offset="1" stop-color="#3d8bff"/></linearGradient>
<linearGradient id="cyl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".18"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></linearGradient>
<pattern id="mesh" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="3" fill="#2a2d35"/><path d="M0 0 L3 3 M3 0 L0 3" stroke="#3b3f49" stroke-width=".5"/></pattern>
<radialGradient id="glow"><stop offset="0" stop-color="#7fb2ff" stop-opacity=".22"/><stop offset="1" stop-color="#7fb2ff" stop-opacity="0"/></radialGradient>
<linearGradient id="lamp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd98a" stop-opacity=".55"/><stop offset="1" stop-color="#ffd98a" stop-opacity=".05"/></linearGradient>
<linearGradient id="shine" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".07"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="win"><rect width="120" height="85"/></clipPath>
<filter id="blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>
</defs>"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="120 0 560 550" width="560" height="550" role="img">'
            f'<title>{esc(cfg["handle"])} at a desk in {esc(cfg["city"])}: {temp}°C, {esc(label)}, recent commits on screen</title>'
            f'<style>{style}</style>{defs}{"".join(o)}</svg>')
