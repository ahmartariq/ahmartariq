"""Fetches live data and rewrites out/desk.svg and out/terminal.svg.

Run in the GitHub Action:   python generator/update.py
Preview with sample data:   python generator/update.py --sample [--hour 21.5] [--code 63] [--suffix -night]

Uses only the Python standard library. Data sources:
- Commits: GitHub search API, public commits authored by the configured username.
- Languages: primary language of the user's own public repos, weighted by repo size.
- Weather: Open-Meteo (free, no API key).
"""
import argparse
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import scenes  # noqa: E402
import iso_scene  # noqa: E402


def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "readme-scenes", **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def gh(path, tok=None):
    hdr = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    tok = tok or os.environ.get("GITHUB_TOKEN")
    if tok:
        hdr["Authorization"] = f"Bearer {tok}"
    return get("https://api.github.com" + path, hdr)


def fetch_private_commits(user, cfg, now, days=14):
    """Commits by `user` in private repos the token(s) in PRIVATE_COMMITS_TOKEN can read.

    Only times are kept. Repo names and commit messages never leave this function, so
    the README shows nothing more than "pushed N commits to a private repo".
    PRIVATE_COMMITS_TOKEN may hold several tokens separated by commas (for example one
    for the personal account and one for an organization).
    """
    toks = [t.strip() for t in os.environ.get("PRIVATE_COMMITS_TOKEN", "").split(",") if t.strip()]
    if not toks:
        return []
    since = (now - dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    off = dt.timedelta(hours=cfg.get("utc_offset_hours", 5))
    repos = {}
    for tok in toks:
        lists = ["/user/repos?visibility=private&affiliation=owner,collaborator,organization_member&sort=pushed&per_page=50"]
        lists += [f"/orgs/{o}/repos?type=private&sort=pushed&per_page=50" for o in cfg.get("private_orgs", [])]
        for path in lists:
            try:
                for r in gh(path, tok):
                    if r.get("private") and (r.get("pushed_at") or "") >= since:
                        repos[r["id"]] = (r["full_name"], tok)
            except Exception as e:
                print("private repo list failed:", type(e).__name__, file=sys.stderr)
    groups = {}
    for rid, (full, tok) in repos.items():
        try:
            items = gh(f"/repos/{full}/commits?author={urllib.parse.quote(user)}&since={since}&per_page=30", tok)
        except Exception as e:
            print("private commits failed:", type(e).__name__, file=sys.stderr)
            continue
        for it in items:
            msg = (it.get("commit", {}).get("message") or "")
            if len(it.get("parents", [])) > 1 or msg.lower().startswith("merge "):
                continue
            when = dt.datetime.fromisoformat(it["commit"]["author"]["date"].replace("Z", "+00:00"))
            day = (when + off).date()
            g = groups.setdefault((rid, day), {"n": 0, "last": when})
            g["n"] += 1
            g["last"] = max(g["last"], when)
    out = []
    for g in groups.values():
        out.append({
            "sha": "•••••••",
            "repo": "",
            "message": f"pushed {g['n']} commit{'s' if g['n'] != 1 else ''} to a private repo",
            "hours_ago": max(0.0, (now - g["last"]).total_seconds() / 3600),
            "private": True,
        })
    return out


def fetch_commits(user, n, now):
    q = urllib.parse.quote(f"author:{user}")
    res = gh(f"/search/commits?q={q}&sort=author-date&order=desc&per_page={n * 3}")
    out, seen = [], set()
    for it in res.get("items", []):
        msg = it["commit"]["message"].splitlines()[0]
        if it["sha"] in seen or msg.lower().startswith("merge "):
            continue
        seen.add(it["sha"])
        when = dt.datetime.fromisoformat(it["commit"]["author"]["date"].replace("Z", "+00:00"))
        out.append({
            "sha": it["sha"][:7],
            "repo": it["repository"]["name"],
            "message": msg,
            "hours_ago": max(0.0, (now - when).total_seconds() / 3600),
        })
        if len(out) == n:
            break
    return out


def fetch_languages(user):
    repos = gh(f"/users/{user}/repos?type=owner&per_page=100&sort=pushed")
    tally = {}
    for r in repos:
        if r.get("fork") or not r.get("language"):
            continue
        tally[r["language"]] = tally.get(r["language"], 0) + max(r.get("size", 0), 1)
    total = sum(tally.values()) or 1
    top = sorted(tally.items(), key=lambda kv: -kv[1])[:5]
    return [{"name": k, "pct": round(v * 100 / total)} for k, v in top]


def fetch_weather(cfg):
    qs = urllib.parse.urlencode({
        "latitude": cfg["latitude"], "longitude": cfg["longitude"],
        "current": "temperature_2m,weather_code,relative_humidity_2m,wind_speed_10m",
        "timezone": cfg["timezone"],
    })
    cur = get("https://api.open-meteo.com/v1/forecast?" + qs)["current"]
    return {"temp_c": cur["temperature_2m"], "code": cur["weather_code"],
            "humidity": cur["relative_humidity_2m"], "wind_kmh": cur["wind_speed_10m"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", action="store_true", help="use sample-data.json instead of live APIs")
    ap.add_argument("--hour", type=float, help="override local hour (0-24)")
    ap.add_argument("--code", type=int, help="override WMO weather code")
    ap.add_argument("--temp", type=float, help="override temperature")
    ap.add_argument("--suffix", default="", help="added to output file names")
    ap.add_argument("--outdir", default=os.path.join(ROOT, "out"))
    a = ap.parse_args()

    cfg = json.load(open(os.path.join(ROOT, "config.json")))
    now = dt.datetime.now(dt.timezone.utc)

    if a.sample:
        data = json.load(open(os.path.join(ROOT, "sample-data.json")))
    else:
        user = cfg["github_username"]
        data = {"commits": [], "languages": [], "weather": {"temp_c": 0, "code": 0, "humidity": 0, "wind_kmh": 0}}
        n = cfg.get("commits_to_show", 5)
        pub, priv = [], []
        try:
            pub = fetch_commits(user, n, now)
        except Exception as e:  # keep going so one failed API doesn't blank the image
            print("commits failed:", e, file=sys.stderr)
        try:
            priv = fetch_private_commits(user, cfg, now)
        except Exception as e:
            print("private commits failed:", type(e).__name__, file=sys.stderr)
        data["commits"] = sorted(pub + priv, key=lambda c: c["hours_ago"])[:n]
        try:
            data["languages"] = fetch_languages(user)
        except Exception as e:
            print("languages failed:", e, file=sys.stderr)
        try:
            data["weather"] = fetch_weather(cfg)
        except Exception as e:
            print("weather failed:", e, file=sys.stderr)
        local = now + dt.timedelta(hours=cfg.get("utc_offset_hours", 5))
        data["local_hour"] = local.hour + local.minute / 60

    if a.hour is not None:
        data["local_hour"] = a.hour
    if a.code is not None:
        data["weather"]["code"] = a.code
    if a.temp is not None:
        data["weather"]["temp_c"] = a.temp

    os.makedirs(a.outdir, exist_ok=True)
    makers = {"desk": iso_scene.desk, "terminal": scenes.terminal}
    for name in cfg.get("scenes", ["desk", "terminal"]):
        fn = makers[name]
        path = os.path.join(a.outdir, f"{name}{a.suffix}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(fn(data, cfg))
        print("wrote", path)


if __name__ == "__main__":
    main()
