"""Redraw the pictures in assets/ from live npm and GitHub numbers.

    python3 scripts/build.py

Needs GITHUB_TOKEN, or `gh` logged in. Standard library only.
Writes hero.svg and npm.svg, each with a taller version for phones.
"""
import datetime as dt
import json
import os
import subprocess
import urllib.parse
import urllib.request
from collections import OrderedDict
from html import escape
from pathlib import Path

USER = "vishaal2002"
ASSETS = Path(__file__).resolve().parent.parent / "assets"

# Colour follows the package.
PACKAGES = [
    ("rn-rich-text-editor", "#3987e5"),
    ("react-native-board-view", "#d95926"),
    ("react-native-geocodex", "#199e70"),
]

# GitHub's own dark theme, so the panels sit on the page like code does.
SURFACE, LINE, INK, INK2, MUTED = "#0d1117", "#30363d", "#f0f6fc", "#c9d1d9", "#8b949e"
KEY, STR, NUM, FN = "#ff7b72", "#a5d6ff", "#79c0ff", "#d2a8ff"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"


# ---------------------------------------------------------------- numbers
def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-build", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def github(path):
    token = os.environ.get("GITHUB_TOKEN") or subprocess.run(
        ["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    return get(f"https://api.github.com/{path}", {"Authorization": f"Bearer {token}"})


def npm_months(package, today):
    """Downloads by month. npm gives at most 18 months per request, so ask twice."""
    months = OrderedDict()
    middle = today - dt.timedelta(days=365)
    for a, b in ((middle - dt.timedelta(days=364), middle), (middle + dt.timedelta(days=1), today)):
        for day in get(f"https://api.npmjs.org/downloads/range/{a}:{b}/{package}")["downloads"]:
            months[day["day"][:7]] = months.get(day["day"][:7], 0) + day["downloads"]
    return months


def stars():
    return sum(r["stargazers_count"] for r in github(f"users/{USER}/repos?per_page=100") if not r["fork"])


def merged_elsewhere():
    q = urllib.parse.quote(f"author:{USER} is:pr is:merged -user:{USER}")
    return github(f"search/issues?q={q}&per_page=1")["total_count"]


# ---------------------------------------------------------------- drawing
def text(x, y, s, size, fill=INK2, weight=400, anchor="start", font=SANS, extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{extra}>{s}</text>')


def panel(w, h, title, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t">'
            f'<title id="t">{escape(title)}</title>{style}'
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{SURFACE}" stroke="{LINE}" stroke-width="2"/>'
            f'{body}</svg>\n')


def code(x, y, size, lead, lines):
    """Lines of (colour, text) pieces, with line numbers. The caret waits at the end."""
    out, char = [], size * 0.602
    for i, line in enumerate(lines):
        at = y + i * lead
        out.append(text(x, at, i + 1, size, "#484f58", font=MONO, anchor="end"))
        spans = "".join(f'<tspan fill="{c}">{escape(s, quote=False)}</tspan>' for c, s in line)
        out.append(text(x + size * 1.3, at, spans, size, INK2, font=MONO, extra=' xml:space="preserve"'))
    end = x + size * 1.3 + sum(len(s) for _, s in lines[-1]) * char
    out.append(f'<rect class="caret" x="{end + 4:.1f}" y="{y + (len(lines) - 1) * lead - size * 0.86:.1f}" width="{size * 0.5:.1f}" height="{size * 1.12:.1f}" fill="{NUM}"/>')
    return "".join(out)


CARET = ('<style>@media (prefers-reduced-motion:no-preference){.caret{animation:b 1.1s steps(1) infinite}}'
         '@keyframes b{50%{opacity:0}}</style>')


def hero(downloads, star, merged):
    num = lambda n: f"{n:,}".replace(",", "_")
    p = INK2
    lines = [
        [(KEY, "export const "), (NUM, "vishaal"), (KEY, " = "), (p, "{")],
        [(p, "  role: "), (STR, "'Software Engineer, Mobile'"), (p, ",")],
        [(p, "  at: "), (STR, "'Workhall'"), (p, ",")],
        [(p, "  shippingReactNativeSince: "), (NUM, "2023"), (p, ",")],
        [(p, "  npmDownloads: "), (NUM, num(downloads)), (p, ",")],
        [(p, "  githubStars: "), (NUM, num(star)), (p, ",")],
        [(p, "  mergedElsewhere: "), (NUM, num(merged)), (p, ",")],
        [(p, "  latest: "), (STR, "'Tracklings'"), (p, ",")],
        [(p, "} "), (KEY, "satisfies "), (FN, "Engineer"), (p, ";")],
    ]
    title = (f"Vishaal Karthik, Software Engineer (Mobile) at Workhall. I build the systems under React Native apps: registries, "
             f"gesture engines and release pipelines. {downloads:,} npm downloads, {star} GitHub stars, {merged} pull requests merged in other projects.")

    def bar(w, y, size):
        """The editor's tab."""
        tab = size * 0.602 * 10 + 56
        return (f'<path d="M1 {y}H{w - 1}" stroke="{LINE}" stroke-width="2"/>'
                f'<rect x="{28}" y="{y - 2}" width="{tab:.0f}" height="4" fill="{NUM}"/>'
                + text(56, y - size * 0.95, "vishaal.ts", size, INK, font=MONO))

    wide = (bar(1280, 62, 20)
            + text(54, 222, "Vishaal Karthik", 78, INK, 700, extra=' letter-spacing="-2.6"')
            + text(58, 286, "I build the systems under React", 32, INK2)
            + text(58, 330, "Native apps: registries, gesture", 32, INK2)
            + text(58, 374, "engines and release pipelines.", 32, INK2)
            + f'<path d="M632 62V479" stroke="{LINE}" stroke-width="2"/>'
            + code(694, 126, 23, 39.5, lines))
    (ASSETS / "hero.svg").write_text(panel(1280, 480, title, wide, CARET))

    phone = (bar(720, 76, 25)
             + text(46, 194, "Vishaal Karthik", 88, INK, 700, extra=' letter-spacing="-3"')
             + text(50, 264, "I build the systems under React", 36, INK2)
             + text(50, 312, "Native apps: registries, gesture", 36, INK2)
             + text(50, 360, "engines and release pipelines.", 36, INK2)
             + f'<path d="M1 412H719" stroke="{LINE}" stroke-width="2"/>'
             + code(62, 474, 26, 48, lines))
    (ASSETS / "hero-phone.svg").write_text(panel(720, 900, title, phone, CARET))


def column(x, y, w, h, fill, top):
    r = min(4, h, w / 2) if top else 0
    head = f"Q{x:.1f} {y:.1f} {x + r:.1f} {y:.1f}H{x + w - r:.1f}Q{x + w:.1f} {y:.1f} {x + w:.1f} {y + r:.1f}" if r else f"H{x + w:.1f}"
    return f'<path d="M{x:.1f} {y + h:.1f}V{y + r:.1f}{head}V{y + h:.1f}Z" fill="{fill}"/>'


def chart(name, series, months, today, W, H, plot, big, small, rows):
    """Finished months only. The total runs to today."""
    x0, x1, top, base = plot
    totals = {p: sum(series[p].values()) for p, _ in PACKAGES}
    grand = sum(totals.values())
    height = lambda m: sum(series[p].get(m, 0) for p, _ in PACKAGES)
    ymax = -(-max(map(height, months)) // 1000) * 1000
    k, slot = (base - top) / ymax, (x1 - x0) / len(months)
    cw = min(34, slot * 0.56)
    pad = 48
    b = [text(pad, 40 + big * 0.62, f"{grand:,}", big, INK, 700, extra=' letter-spacing="-1.5"'),
         text(pad + 2, 40 + big * 0.62 + small * 1.7, f"npm downloads to {today:%-d %B %Y}", small, MUTED)]
    for i, (p, c) in enumerate(PACKAGES):
        y = (52 + i * small * 1.6) if not rows else (40 + big * 0.62 + small * 3.7 + i * small * 1.65)
        left = W - 48 - 400 if not rows else pad
        b.append(f'<rect x="{left}" y="{y - small * 0.72:.1f}" width="{small * 0.7:.1f}" height="{small * 0.7:.1f}" rx="3" fill="{c}"/>')
        b.append(text(left + small * 1.25, y, p, small, INK2))
        b.append(text(W - 48, y, f"{totals[p]:,}", small, INK, 600, "end", extra=' style="font-variant-numeric:tabular-nums"'))
    for v in range(0, ymax + 1, 1000 if ymax <= 5000 else 2000):
        y = base - v * k
        b.append(f'<path d="M{x0} {y:.1f}H{x1}" stroke="{LINE if v == 0 else "#21262d"}" stroke-width="{2 if v == 0 else 1}"/>')
        b.append(text(x0 - 14, y + small * 0.34, f"{v // 1000}K" if v else "0", small * 0.86, MUTED, anchor="end"))
    best = max(months, key=height)
    for i, m in enumerate(months):
        cx, y = x0 + slot * (i + 0.5), base
        drawn = [(series[p].get(m, 0), c) for p, c in PACKAGES if series[p].get(m, 0) * k >= 1]
        for j, (v, c) in enumerate(drawn):
            last = j == len(drawn) - 1
            y -= v * k
            b.append(column(cx - cw / 2, y, cw, max(1, v * k - (0 if last else 2)), c, last))
        month = dt.date(int(m[:4]), int(m[5:]), 1)
        b.append(text(cx, base + small * 1.5, f"{month:%b}", small * 0.86, MUTED, anchor="middle"))
        if i == 0 or month.month == 1:
            b.append(text(cx, base + small * 2.7, month.year, small * 0.86, INK2, 600, "middle"))
        if m in (best, months[-1]):
            b.append(text(cx, y - small * 0.6, f"{height(m):,}", small * 0.92, INK, 600, "middle"))
    title = f"{grand:,} npm downloads to {today:%-d %B %Y}: " + ", ".join(f"{p} {totals[p]:,}" for p, _ in PACKAGES) + "."
    (ASSETS / name).write_text(panel(W, H, title, "".join(b)))


if __name__ == "__main__":
    today = dt.datetime.now(dt.timezone.utc).date()
    series = {p: npm_months(p, today) for p, _ in PACKAGES}
    done = sorted({m for s in series.values() for m, n in s.items() if n and m < f"{today:%Y-%m}"})
    grand = sum(sum(s.values()) for s in series.values())
    hero(grand, stars(), merged_elsewhere())
    chart("npm.svg", series, done[-12:], today, 1280, 440, (104, 1232, 176, 366), 62, 20, False)
    chart("npm-phone.svg", series, done[-7:], today, 720, 760, (92, 672, 402, 664), 84, 28, True)
    print(f"{grand:,} downloads, {done[0]} to {done[-1]}")
