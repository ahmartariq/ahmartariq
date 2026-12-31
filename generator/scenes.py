"""Renders the two animated README scenes as plain SVG (CSS keyframes only, no JS).

Both functions take the same `data` dict:
  commits:   [{sha, repo, message, hours_ago}]
  languages: [{name, pct}]
  weather:   {temp_c, code, humidity, wind_kmh}   (code = WMO weather code from Open-Meteo)
  local_hour: float, 0-24, local time in the configured city
"""
import math

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"


def esc(s):
    s = "".join(ch for ch in str(s) if ch >= " ")
    return (s.replace("&", "&amp;").replace("<", "&lt;")
             .replace(">", "&gt;").replace('"', "&quot;"))


def clip(s, n):
    s = str(s).splitlines()[0] if str(s) else ""
    return s if len(s) <= n else s[: n - 1] + "…"


def ago(h):
    h = float(h)
    if h < 1:
        return f"{max(1, int(h * 60))}m"
    if h < 48:
        return f"{int(h)}h"
    return f"{int(h // 24)}d"


def clock(h):
    hh, mm = int(h) % 24, int(round((h % 1) * 60)) % 60
    ap = "AM" if hh < 12 else "PM"
    return f"{(hh % 12) or 12}:{mm:02d} {ap}"


def weather_kind(code):
    c = int(code)
    if c == 0:
        return "clear", "Clear"
    if c in (1, 2):
        return "partly", "Partly cloudy"
    if c == 3:
        return "cloudy", "Overcast"
    if c in (45, 48):
        return "fog", "Fog"
    if 51 <= c <= 67 or 80 <= c <= 82:
        return "rain", "Rain" if c >= 61 else "Drizzle"
    if 71 <= c <= 77 or c in (85, 86):
        return "snow", "Snow"
    if c >= 95:
        return "storm", "Thunderstorm"
    return "cloudy", "Cloudy"


def phase(h):
    if 5 <= h < 7:
        return "dawn"
    if 7 <= h < 17:
        return "day"
    if 17 <= h < 19.5:
        return "dusk"
    return "night"


class Timeline:
    """Builds per-element @keyframes inside one shared loop of `dur` seconds."""

    def __init__(self, dur):
        self.dur, self.css, self.n = dur, [], 0

    def _name(self):
        self.n += 1
        return f"k{self.n}"

    def show(self, a, b=95.0):
        """Visible from a% to b% of the loop. Returns a style attribute."""
        k = self._name()
        self.css.append(
            f"@keyframes {k}{{0%,{a:.2f}%{{opacity:0}}{a + 0.3:.2f}%,{b:.2f}%{{opacity:1}}"
            f"{min(b + 0.6, 100):.2f}%,100%{{opacity:0}}}}")
        cls = ' class="boot"' if b < 90 else ""
        return f'{cls} style="animation:{k} {self.dur}s linear infinite"'

    def wipe(self, a, b, width, steps):
        """A cover rect that slides right from a% to b%, revealing text under it."""
        k = self._name()
        self.css.append(
            f"@keyframes {k}{{0%,{a:.2f}%{{transform:translateX(0);animation-timing-function:steps({steps},end)}}"
            f"{b:.2f}%,100%{{transform:translateX({width}px)}}}}")
        return f'class="cv" style="animation:{k} {self.dur}s linear infinite"'


# ---------------------------------------------------------------- desk scene

PAL = {
    #        sky top    sky low    far hill   near hill  wall       wall low   floor
    "dawn":  ("#f6a47e", "#ffe1b5", "#9c8f93", "#6f6a76", "#e7d3c0", "#d8c0aa", "#a7826a"),
    "day":   ("#5aa9f5", "#cfe8ff", "#7fa87a", "#4f8754", "#ece0cd", "#dccbb3", "#a9836a"),
    "dusk":  ("#3a3b7d", "#f19062", "#5b4f74", "#3b3452", "#cdb6a4", "#b89f8d", "#80634f"),
    "night": ("#0a1130", "#26325f", "#1e2849", "#131b35", "#3a3447", "#2e2939", "#241f2c"),
}


def desk(data, cfg):
    av = cfg["avatar"]
    h = float(data["local_hour"])
    ph = phase(h)
    sky1, sky2, far, near, wall, wall2, floor = PAL[ph]
    kind, label = weather_kind(data["weather"]["code"])
    night = ph == "night"
    temp = round(float(data["weather"]["temp_c"]))
    tl = Timeline(12)
    o = []
    add = o.append

    # window geometry
    WX, WY, WW, WH = 50, 40, 290, 200

    # --- room
    add(f'<rect width="800" height="420" fill="url(#wall)"/>')
    add(f'<rect y="392" width="800" height="28" fill="{floor}"/>')

    # --- window contents (clipped)
    add('<g clip-path="url(#win)">')
    add(f'<rect x="{WX}" y="{WY}" width="{WW}" height="{WH}" fill="url(#sky)"/>')
    if night and kind in ("clear", "partly"):
        stars = [(70, 60), (98, 88), (130, 54), (160, 76), (205, 50), (236, 92), (268, 62), (300, 84), (322, 52), (186, 100), (112, 112), (290, 118)]
        for i, (x, y) in enumerate(stars):
            add(f'<circle class="tw" cx="{x}" cy="{y}" r="{1.4 if i % 3 else 1.9}" fill="#fff" style="animation-delay:-{i * 0.7:.1f}s"/>')
    # sun or moon on an arc across the window
    if ph != "night":
        t = min(max((h - 5.5) / 14.0, 0), 1)
        sx, sy = WX + 25 + t * (WW - 50), WY + 130 - math.sin(math.pi * t) * 95
        sc = "#fff4c2" if ph == "day" else "#ffd08a"
        if kind not in ("cloudy", "rain", "storm", "fog", "snow"):
            add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="26" fill="{sc}" opacity=".25"/>')
            add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="15" fill="{sc}"/>')
    else:
        t = ((h - 19.5) % 24) / 9.5
        t = min(max(t, 0), 1)
        mx, my = WX + 30 + t * (WW - 60), WY + 120 - math.sin(math.pi * t) * 80
        if kind not in ("cloudy", "rain", "storm", "fog", "snow"):
            add(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="13" fill="#f3efd8"/>')
            add(f'<circle cx="{mx + 6:.1f}" cy="{my - 4:.1f}" r="11" fill="{sky1}"/>')
    # clouds
    ncl = {"clear": 1, "partly": 3, "cloudy": 5, "rain": 5, "storm": 5, "snow": 4, "fog": 2}[kind]
    ccol = {"day": "#ffffff", "dawn": "#fff0e3", "dusk": "#d9a8a0", "night": "#3b4672"}[ph]
    if kind in ("cloudy", "rain", "storm"):
        ccol = {"day": "#dfe5ec", "dawn": "#d8cbc4", "dusk": "#8f7f93", "night": "#2c3557"}[ph]
    for i in range(ncl):
        y = WY + 28 + (i * 23) % 70
        s = 0.8 + (i % 3) * 0.25
        add(f'<g class="cl" style="animation-duration:{38 + i * 9}s;animation-delay:-{i * 13}s">'
            f'<g transform="translate({WX - 60} {y}) scale({s})" fill="{ccol}" opacity=".95">'
            f'<ellipse cx="30" cy="14" rx="30" ry="11"/><circle cx="20" cy="8" r="11"/><circle cx="38" cy="5" r="13"/></g></g>')
    if kind in ("cloudy", "rain", "storm"):
        add(f'<rect x="{WX}" y="{WY}" width="{WW}" height="{WH}" fill="#5d6675" opacity="{.35 if night else .28}"/>')
    # Margalla hills, far then near
    add(f'<path fill="{far}" d="M{WX} 168 C 78 138 104 150 134 126 S 196 116 228 134 S 288 110 {WX + WW} 138 V {WY + WH} H {WX} Z"/>')
    add(f'<path fill="{near}" d="M{WX} 204 C 88 186 128 198 168 182 S 248 196 288 178 S 330 188 {WX + WW} 186 V {WY + WH} H {WX} Z"/>')
    # a small mosque silhouette with four minarets, sitting on the plain
    mc = "#f4f1ea" if not night else "#c9c3d8"
    add(f'<g fill="{mc}" opacity="{.9 if not night else .75}"><path d="M244 200 L256 184 L268 200 Z"/>'
        '<rect x="240" y="178" width="2.2" height="22"/><rect x="270" y="178" width="2.2" height="22"/>'
        '<rect x="236" y="186" width="1.8" height="14"/><rect x="274" y="186" width="1.8" height="14"/></g>')
    # city lights in front of the hills at night
    if night or ph == "dusk":
        for i in range(14):
            x = WX + 10 + i * 20 + (i * 7) % 9
            add(f'<rect class="tw" x="{x}" y="{226 - (i * 5) % 12}" width="3" height="3" fill="#ffd27a" style="animation-delay:-{i * 0.9:.1f}s"/>')
    # weather on top
    if kind in ("rain", "storm"):
        add('<g class="rain" stroke="#bcd3ff" stroke-width="1.3" stroke-linecap="round" opacity=".75">')
        for i in range(36):
            x = WX + (i * 37) % WW
            y = WY - 40 + (i * 53) % (WH + 40)
            add(f'<line x1="{x}" y1="{y}" x2="{x - 4}" y2="{y + 12}"/>')
            add(f'<line x1="{x + 20}" y1="{y - 240}" x2="{x + 16}" y2="{y - 228}"/>')
        add('</g>')
    if kind == "storm":
        add(f'<rect class="flash" x="{WX}" y="{WY}" width="{WW}" height="{WH}" fill="#fff"/>')
    if kind == "snow":
        add('<g class="snow" fill="#fff" opacity=".9">')
        for i in range(30):
            x = WX + (i * 41) % WW
            y = WY + (i * 47) % WH
            add(f'<circle cx="{x}" cy="{y}" r="1.8"/><circle cx="{x + 14}" cy="{y - 200}" r="1.8"/>')
        add('</g>')
    if kind == "fog":
        add(f'<rect x="{WX}" y="{WY}" width="{WW}" height="{WH}" fill="#e9e6e1" opacity=".45"/>')
        add(f'<g class="fogb" fill="#f4f2ee" opacity=".55"><rect x="{WX - 120}" y="150" width="260" height="18" rx="9"/><rect x="{WX + 80}" y="186" width="300" height="14" rx="7"/></g>')
    add('</g>')

    # window frame + sill + plant
    add(f'<rect x="{WX}" y="{WY}" width="{WW}" height="{WH}" fill="none" stroke="#f7f3ec" stroke-width="10" rx="3"/>')
    add(f'<rect x="{WX + WW / 2 - 3}" y="{WY}" width="6" height="{WH}" fill="#f7f3ec"/>')
    add(f'<rect x="{WX - 14}" y="{WY + WH + 4}" width="{WW + 28}" height="10" rx="3" fill="#efe8dd"/>')
    add(f'<rect x="{WX - 14}" y="{WY + WH + 12}" width="{WW + 28}" height="4" fill="#000" opacity=".12"/>')
    px = WX + 10
    add(f'<g transform="translate({px} {WY + WH - 30})">'
        '<path d="M14 30 C 4 20 2 8 8 2 C 12 10 14 18 14 30 Z" fill="#4e9a5b"/>'
        '<path d="M16 30 C 22 16 28 10 34 8 C 32 18 26 26 16 30 Z" fill="#3f8a4d"/>'
        '<path d="M15 30 C 14 18 18 8 22 0 C 24 12 20 22 15 30 Z" fill="#5fae6a"/>'
        '<path d="M4 30 H 30 L 27 44 H 7 Z" fill="#c9714f"/></g>')

    # city / weather / time plaque on the wall
    ink = "#3a2f28" if not night else "#d9d2e6"
    add(f'<text x="{WX + WW / 2}" y="{WY + WH + 42}" text-anchor="middle" font-family="{SANS}" fill="{ink}">'
        f'<tspan font-size="15" font-weight="700">{esc(cfg["city"])} · {clock(h)}</tspan>'
        f'<tspan x="{WX + WW / 2}" dy="19" font-size="13" opacity=".8">{temp}°C · {esc(label)}</tspan></text>')

    # monitor glow at night
    if night or ph == "dusk":
        add('<ellipse cx="560" cy="200" rx="230" ry="150" fill="url(#glow)"/>')

    # --- chair + avatar (side view, facing the monitor)
    add('<g fill="#2a2d36"><rect x="318" y="220" width="14" height="110" rx="6"/><rect x="318" y="322" width="84" height="12" rx="5"/>'
        '<rect x="354" y="334" width="8" height="50" /><rect x="322" y="384" width="74" height="6" rx="3"/></g>'
        '<g fill="#16181e"><circle cx="327" cy="394" r="5"/><circle cx="391" cy="394" r="5"/></g>')
    add('<g id="avatar">')
    add(f'<rect x="352" y="312" width="100" height="20" rx="10" fill="{av["pants"]}"/><rect x="430" y="318" width="18" height="70" rx="8" fill="{av["pants"]}"/><rect x="428" y="384" width="34" height="9" rx="4" fill="#1d1d22"/>')
    add(f'<path d="M372 212 C 350 222 344 262 347 300 L 350 328 L 397 328 L 400 292 C 404 262 402 232 393 214 Z" fill="{av["shirt"]}"/>')
    add(f'<path d="M372 212 C 360 222 356 250 358 280" stroke="{av["shirt_shade"]}" stroke-width="3" fill="none" opacity=".6"/>')
    add('<g class="head">')
    add(f'<rect x="380" y="198" width="13" height="18" fill="{av["skin_shade"]}"/>')
    add(f'<circle cx="389" cy="186" r="22" fill="{av["skin"]}"/>')
    add(f'<path d="M409 182 L416 192 L408 195 Z" fill="{av["skin"]}"/>')
    add(f'<ellipse cx="381" cy="189" rx="4" ry="6" fill="{av["skin_shade"]}"/>')
    if av.get("beard"):
        add(f'<path d="M373 192 C 376 210 398 214 410 199 L 405 195 C 397 204 385 204 379 190 Z" fill="{av["hair"]}"/>')
    add(f'<path d="M366 186 C 363 165 380 156 395 158 C 408 159 414 169 411 178 C 401 171 389 171 381 177 C 377 183 375 191 373 199 C 368 197 366 192 366 186 Z" fill="{av["hair"]}"/>')
    add('<circle cx="403" cy="183" r="1.9" fill="#1a1412"/>')
    if av.get("glasses"):
        add('<g fill="none" stroke="#1a1412" stroke-width="1.6"><rect x="397" y="178" width="12" height="9" rx="2.5"/><path d="M397 182 L 384 184"/></g>')
    add('</g>')
    add(f'<g class="arm"><path d="M386 228 L 410 276 L 452 288" stroke="{av["shirt"]}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
        f'<circle cx="458" cy="289" r="6" fill="{av["skin"]}"/></g>')
    add('</g>')

    # --- desk
    add('<rect x="428" y="298" width="372" height="12" rx="2" fill="#9a6a47"/>')
    add('<rect x="436" y="310" width="356" height="84" fill="#7d5338"/>')
    add('<rect x="436" y="310" width="356" height="6" fill="#000" opacity=".15"/>')

    # keyboard + mouse
    add('<rect x="448" y="290" width="104" height="9" rx="3" fill="#d9dce3"/>')
    add('<g fill="#b4b9c4">' + "".join(f'<rect x="{453 + i * 9.5}" y="292" width="7" height="2.4" rx="1"/>' for i in range(10)) + '</g>')
    add('<ellipse cx="664" cy="296" rx="9" ry="4" fill="#d9dce3"/>')

    # monitor
    add('<rect x="566" y="270" width="18" height="24" fill="#2a2d36"/><rect x="540" y="292" width="70" height="7" rx="3" fill="#2a2d36"/>')
    add('<rect x="436" y="98" width="278" height="176" rx="10" fill="#1c1f27"/>')
    SX, SY, SW, SH = 446, 108, 258, 156
    add(f'<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" rx="4" fill="#0d1117"/>')
    add(f'<g fill="#30363d"><circle cx="{SX + 10}" cy="{SY + 9}" r="2.6"/><circle cx="{SX + 19}" cy="{SY + 9}" r="2.6"/><circle cx="{SX + 28}" cy="{SY + 9}" r="2.6"/></g>')

    # terminal on the monitor: typed command, then commits one by one
    fs, cw = 10.5, 6.3
    maxc = int((SW - 16) / cw)
    prompt = f'{cfg["handle"]}@{cfg["host"]}:~$ '
    cmd = "git log --oneline -5"
    y0 = SY + 30
    add(f'<g font-family="{MONO}" font-size="{fs}">')
    add(f'<g {tl.show(0)}><text x="{SX + 8}" y="{y0}"><tspan fill="#3fb950">{esc(prompt)}</tspan><tspan fill="#e6edf3">{esc(cmd)}</tspan></text>'
        f'<rect x="{SX + 8 + len(prompt) * cw - 1}" y="{y0 - 10}" width="{len(cmd) * cw + 8}" height="14" fill="#0d1117" {tl.wipe(2, 16, round(len(cmd) * cw + 8), len(cmd))}/></g>')
    commits = data["commits"][: cfg.get("commits_to_show", 5)]
    for i, c in enumerate(commits):
        y = y0 + 19 + i * 17
        tail = f' {ago(c["hours_ago"])}'
        room = maxc - 8 - len(tail)
        msg = clip(c["message"], room)
        add(f'<text x="{SX + 8}" y="{y}" {tl.show(20 + i * 5)}><tspan fill="#d29922">{esc(c["sha"][:7])}</tspan>'
            f'<tspan fill="#e6edf3"> {esc(msg)}</tspan><tspan fill="#7d8590">{esc(tail)}</tspan></text>')
    yp = y0 + 19 + len(commits) * 17 + 4
    add(f'<g {tl.show(20 + len(commits) * 5 + 4)}><text x="{SX + 8}" y="{yp}" fill="#3fb950">{esc(prompt)}</text>'
        f'<rect class="blink" x="{SX + 8 + len(prompt) * cw}" y="{yp - 9}" width="6" height="11" fill="#e6edf3"/></g>')
    add('</g>')
    add(f'<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" rx="4" fill="url(#shine)"/>')

    # chai: saucer, cup, steam
    add('<g transform="translate(736 266)">'
        '<path class="st" d="M10 0 C 4 -8 16 -14 10 -22" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round"/>'
        '<path class="st" style="animation-delay:-1s" d="M18 2 C 12 -6 24 -12 18 -20" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round"/>'
        '<path class="st" style="animation-delay:-2s" d="M26 0 C 20 -8 32 -14 26 -22" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round"/>'
        '<ellipse cx="18" cy="33" rx="24" ry="4" fill="#e9e4da"/>'
        '<path d="M2 8 H 34 L 30 30 C 29 33 7 33 6 30 Z" fill="#f4efe6"/>'
        '<path d="M33 12 C 44 12 44 24 31 25" stroke="#f4efe6" stroke-width="4" fill="none"/>'
        '<ellipse cx="18" cy="8" rx="16" ry="3.2" fill="#c08552"/></g>')

    style = f"""
.tw{{animation:tw 3s ease-in-out infinite}}@keyframes tw{{50%{{opacity:.25}}}}
.cl{{animation:cl 40s linear infinite}}@keyframes cl{{from{{transform:translateX(0)}}to{{transform:translateX(420px)}}}}
.rain{{animation:rn .55s linear infinite}}@keyframes rn{{from{{transform:translate(0,0)}}to{{transform:translate(-20px,240px)}}}}
.snow{{animation:sn 9s linear infinite}}@keyframes sn{{from{{transform:translate(0,0)}}to{{transform:translate(-14px,200px)}}}}
.fogb{{animation:fg 24s ease-in-out infinite alternate}}@keyframes fg{{to{{transform:translateX(90px)}}}}
.flash{{opacity:0;animation:fl 7s linear infinite}}@keyframes fl{{0%,90%,94%,100%{{opacity:0}}91%,95%{{opacity:.7}}}}
.st{{opacity:0;animation:st 3s ease-out infinite}}@keyframes st{{0%{{opacity:0;transform:translateY(4px)}}40%{{opacity:.7}}100%{{opacity:0;transform:translateY(-10px)}}}}
.arm{{animation:ty .32s ease-in-out infinite alternate}}@keyframes ty{{to{{transform:translateY(-1.6px)}}}}
.head{{animation:hd 6s ease-in-out infinite}}@keyframes hd{{50%{{transform:translateY(1.2px)}}}}
.blink{{animation:bl 1s steps(1) infinite}}@keyframes bl{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.cv,.boot{{display:none}}}}
{''.join(tl.css)}"""

    defs = f"""<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky1}"/><stop offset="1" stop-color="{sky2}"/></linearGradient>
<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{wall}"/><stop offset="1" stop-color="{wall2}"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#7fb2ff" stop-opacity=".28"/><stop offset="1" stop-color="#7fb2ff" stop-opacity="0"/></radialGradient>
<linearGradient id="shine" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".06"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="win"><rect x="{WX}" y="{WY}" width="{WW}" height="{WH}"/></clipPath>
</defs>"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 420" width="800" height="420" role="img">'
            f'<title>{esc(cfg["handle"])} at a desk in {esc(cfg["city"])}: {temp}°C, {esc(label)}, recent commits on screen</title>'
            f'<style>{style}</style>{defs}{"".join(o)}</svg>')


# ------------------------------------------------------------ terminal scene

def terminal(data, cfg):
    h = float(data["local_hour"])
    w = data["weather"]
    kind, label = weather_kind(w["code"])
    temp = round(float(w["temp_c"]))
    tl = Timeline(18)
    G, DIM, BLUE, AMB, WHITE = "#7dffb0", "#3f8f62", "#5b9bff", "#ffc66d", "#e8fff1"
    fs, cw, lh = 13, 7.8, 19
    o = []
    add = o.append

    add('<rect width="800" height="420" rx="14" fill="#06110b"/>')
    add('<rect x="0" y="0" width="800" height="30" rx="14" fill="#0c1c13"/><rect y="16" width="800" height="14" fill="#0c1c13"/>')
    add(f'<text x="400" y="20" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{DIM}">tty1 · TixerOS</text>')
    add('<g fill="#1f3a2a"><circle cx="20" cy="15" r="5"/><circle cx="36" cy="15" r="5"/><circle cx="52" cy="15" r="5"/></g>')

    add(f'<g font-family="{MONO}" font-size="{fs}" filter="url(#ph)">')
    # ---- phase 1: boot log (0% to 34%)
    boot = [
        (f"TixerOS 26.12 LTS  ·  {cfg['city']} node", WHITE, None),
        (f"cpu0: chai-powered  ·  {cfg['latitude']:.2f}N {cfg['longitude']:.2f}E", DIM, None),
        (f"Mounting /home/{cfg['handle']}", G, "OK"),
        ("Starting chai.service (steeping)", G, "OK"),
        ("Reached target: Margalla Hills view", G, "OK"),
        ("Syncing weather from open-meteo", G, "OK"),
        (f"Loading {len(data['commits'])} recent commits", G, "OK"),
        ("Starting tixer-tech.service", G, "OK"),
        (f"Welcome back, {cfg['handle']}.  Local time {clock(h)}", WHITE, None),
    ]
    for i, (txt, col, ok) in enumerate(boot):
        y = 60 + i * lh
        a = 1 + i * 3.2
        if ok:
            add(f'<text x="28" y="{y}" {tl.show(a, 34)}><tspan fill="{DIM}">[ </tspan><tspan fill="{G}">OK</tspan>'
                f'<tspan fill="{DIM}"> ] </tspan><tspan fill="{col}">{esc(txt)}</tspan></text>')
        else:
            add(f'<text x="28" y="{y}" fill="{col}" {tl.show(a, 34)}>{esc(txt)}</text>')
    # progress bar under the boot log
    by = 60 + len(boot) * lh + 6
    add(f'<g {tl.show(1, 34)}><rect x="28" y="{by}" width="300" height="8" rx="2" fill="#0f2a1b"/>'
        f'<rect x="28" y="{by}" width="300" height="8" rx="2" fill="{G}"/>'
        f'<rect x="28" y="{by}" width="300" height="8" fill="#06110b" {tl.wipe(1, 30, 300, 24)}/></g>')

    # ---- phase 2: dashboard (36% to 95%)
    add(f'<g {tl.show(36)}><text x="28" y="72" font-size="34" font-weight="700" fill="{BLUE}" letter-spacing="1">TixerOS</text>'
        f'<text x="200" y="72" fill="{DIM}">{esc(cfg["handle"])}@{esc(cfg["host"])} · {esc(cfg["tagline"])}</text></g>')
    add(f'<rect x="28" y="86" width="744" height="1" fill="{DIM}" {tl.show(37)}/>')

    # commits panel (left)
    add(f'<text x="28" y="112" fill="{AMB}" {tl.show(38)}>RECENT COMMITS</text>')
    maxc = int((470 - 28) / cw)
    for i, c in enumerate(data["commits"][: cfg.get("commits_to_show", 5)]):
        y = 136 + i * 30
        tail = f"  {ago(c['hours_ago'])}"
        repo = clip(c["repo"], 16)
        room = maxc - 9 - len(tail)
        msg = clip(c["message"], room)
        add(f'<text x="28" y="{y}" {tl.show(40 + i * 2.5)}><tspan fill="{AMB}">{esc(c["sha"][:7])}</tspan>'
            f'<tspan fill="{WHITE}">  {esc(msg)}</tspan><tspan fill="{DIM}">{esc(tail)}</tspan></text>'
            f'<text x="94" y="{y + 12}" font-size="10" fill="{DIM}" {tl.show(40 + i * 2.5)}>{esc(repo)}</text>')

    # weather panel (right top)
    add(f'<text x="500" y="112" fill="{AMB}" {tl.show(42)}>WEATHER · {esc(cfg["city"].upper())}</text>')
    icon = {
        "clear": f'<circle cx="18" cy="18" r="10" fill="{AMB}"/>',
        "partly": f'<circle cx="14" cy="14" r="8" fill="{AMB}"/><rect x="8" y="18" width="28" height="10" rx="5" fill="{G}"/>',
    }.get(kind, f'<rect x="4" y="12" width="32" height="12" rx="6" fill="{G}"/>'
               + ('<g stroke="#5b9bff" stroke-width="2"><line x1="10" y1="28" x2="7" y2="35"/><line x1="20" y1="28" x2="17" y2="35"/><line x1="30" y1="28" x2="27" y2="35"/></g>' if kind in ("rain", "storm") else ""))
    add(f'<g transform="translate(500 124)" {tl.show(43)}>{icon}</g>')
    add(f'<text x="548" y="150" font-size="26" font-weight="700" fill="{WHITE}" {tl.show(43)}>{temp}°C</text>')
    add(f'<text x="640" y="142" fill="{G}" {tl.show(44)}>{esc(label)}</text>')
    add(f'<text x="640" y="160" fill="{DIM}" font-size="11" {tl.show(44)}>{clock(h)} local</text>')
    add(f'<text x="500" y="182" fill="{DIM}" font-size="12" {tl.show(45)}>humidity {int(w.get("humidity", 0))}%   wind {round(float(w.get("wind_kmh", 0)))} km/h</text>')

    # languages panel (right bottom), bars typed out with block characters
    add(f'<text x="500" y="214" fill="{AMB}" {tl.show(47)}>TOP LANGUAGES</text>')
    cells = 14
    langs = data["languages"][:5]
    top = max([l["pct"] for l in langs] or [1]) or 1
    for i, lang in enumerate(langs):
        y = 238 + i * 19
        n = min(cells, max(1, round(lang["pct"] / top * cells)))
        bar = "".join(f'<rect x="{590 + j * 9}" y="{y - 10}" width="7" height="11" rx="1" fill="{G if j < n else "#123322"}"/>' for j in range(cells))
        a = 49 + i * 2.5
        add(f'<g {tl.show(a)}><text x="500" y="{y}" font-size="12" fill="{WHITE}">{esc(clip(lang["name"], 11))}</text>'
            f'{bar}'
            f'<rect x="589" y="{y - 11}" width="{cells * 9 + 2}" height="14" fill="#06110b" {tl.wipe(a, a + 6, cells * 9 + 2, cells)}/>'
            f'<text x="742" y="{y}" font-size="12" fill="{DIM}">{int(lang["pct"])}%</text></g>')

    # prompt at the bottom
    prompt = f"{cfg['handle']}@tixeros:~$ "
    cmd = "uptime --pretty"
    out = "up since 2022, still shipping"
    py = 372
    add(f'<rect x="28" y="{py - 24}" width="744" height="1" fill="{DIM}" {tl.show(62)}/>')
    add(f'<g {tl.show(63)}><text x="28" y="{py}"><tspan fill="{G}">{esc(prompt)}</tspan><tspan fill="{WHITE}">{esc(cmd)}</tspan></text>'
        f'<rect x="{28 + len(prompt) * cw - 1:.0f}" y="{py - 13}" width="{len(cmd) * cw + 10:.0f}" height="18" fill="#06110b" {tl.wipe(64, 74, round(len(cmd) * cw + 10), len(cmd))}/></g>')
    add(f'<text x="28" y="{py + 20}" fill="{DIM}" {tl.show(77)}>{esc(out)}</text>')
    add(f'<g {tl.show(79)}><text x="{28 + len(out) * cw + 14:.0f}" y="{py + 20}" fill="{G}">$</text>'
        f'<rect class="blink" x="{28 + len(out) * cw + 26:.0f}" y="{py + 8}" width="8" height="15" fill="{G}"/></g>')
    add('</g>')

    # CRT overlay: scanlines, vignette, slow flicker
    add('<rect width="800" height="420" rx="14" fill="url(#scan)" class="flk"/>')
    add('<rect width="800" height="420" rx="14" fill="url(#vig)"/>')

    style = f"""
.blink{{animation:bl 1s steps(1) infinite}}@keyframes bl{{50%{{opacity:0}}}}
.flk{{animation:fk 5s steps(2) infinite}}@keyframes fk{{50%{{opacity:.75}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.cv,.boot{{display:none}}}}
{''.join(tl.css)}"""
    defs = """<defs>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity=".22"/></pattern>
<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>
<filter id="ph" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="1.1" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 420" width="800" height="420" role="img">'
            f'<title>TixerOS terminal: recent commits, top languages and {esc(cfg["city"])} weather ({temp}°C, {esc(label)})</title>'
            f'<style>{style}</style>{defs}{"".join(o)}</svg>')
