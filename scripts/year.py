"""Draws assets/year.svg: my last year on GitHub as a wall of 3D blocks.

Reads the public contribution calendar, so it needs no key and no packages.
    python3 scripts/year.py
"""
import base64
import datetime as dt
import pathlib
import re
import sys
import urllib.request

USER = 'Abiram116'
ROOT = pathlib.Path(__file__).resolve().parent.parent
# left side, right side and top of a block, from a quiet day to the busiest
SHADES = [('#123760', '#0e2c4f', '#1a4675'), ('#1b5a90', '#134572', '#2b7dbd'), ('#2a78b5', '#1c5b8f', '#4fa3dd'),
          ('#5b9fd0', '#3f82b5', '#a5d2f2'), ('#d9763a', '#b65b25', '#ff9a55')]


def calendar():
    url = f'https://github.com/users/{USER}/contributions'
    page = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'readme-year'}), timeout=30).read().decode()
    counts = {i: 0 if n == 'No' else int(n.replace(',', '')) for i, n in
              re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>\s*(No|[\d,]+) contribution', page)}
    days = []
    for tag in re.findall(r'<td[^>]*data-date=[^>]*>', page):
        date = dt.date.fromisoformat(re.search(r'data-date="([^"]+)"', tag)[1])
        days.append((date, counts.get(re.search(r'\bid="([^"]+)"', tag)[1], 0), int(re.search(r'data-level="(\d)"', tag)[1])))
    return sorted(days)


def draw(days):
    # each block is a small lozenge on the ground: `a` steps along the weeks, `b` along the weekdays
    ax, ay, bx, by = 13.6, 2.7, -8.2, 6.6
    start = days[0][0] - dt.timedelta(days=(days[0][0].weekday() + 1) % 7)
    top = max(n for _, n, _ in days) or 1
    blocks = []
    for date, n, level in days:
        gone = (date - start).days
        blocks.append((gone // 7, gone % 7, date, n, level))
    weeks = max(b[0] for b in blocks) + 1
    x0, y0 = 84, 168
    out, months, seen = [], [], set()
    for w in range(weeks):
        week = ''
        for _, d, date, n, level in sorted(b for b in blocks if b[0] == w):
            h = 3 + (118 * (n / top) ** .62 if n else 0)
            x, y = x0 + w * ax + d * bx, y0 + w * ay + d * by
            ux, uy, vx, vy = ax * .86, ay * .86, bx * .86, by * .86
            left, right, lid = SHADES[level]
            week += (f'<path fill="{left}" d="M{x + vx:.1f} {y + vy:.1f}l{ux:.1f} {uy:.1f}v{-h:.1f}l{-ux:.1f} {-uy:.1f}z"/>'
                     f'<path fill="{right}" d="M{x + ux + vx:.1f} {y + uy + vy:.1f}l{-vx:.1f} {-vy:.1f}v{-h:.1f}l{vx:.1f} {vy:.1f}z"/>'
                     f'<path fill="{lid}" d="M{x:.1f} {y - h:.1f}l{ux:.1f} {uy:.1f}l{vx:.1f} {vy:.1f}l{-ux:.1f} {-uy:.1f}z"/>')
            if date.day <= 7 and (date.year, date.month) not in seen and d == 6:
                seen.add((date.year, date.month))
                months.append(f'<text x="{x + vx + 2:.1f}" y="{y + vy + 22:.1f}" class="m">{date:%b}</text>')
        out.append(f'<g class="w" style="animation-delay:{w * .022:.2f}s">{week}</g>')
    total = sum(n for _, n, _ in days)
    font = base64.b64encode((ROOT / 'assets/fonts/special-gothic-expanded.woff2').read_bytes()).decode()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 400" width="860" height="400" role="img" aria-label="{total} contributions in the last year"><style>@font-face{{font-family:D;src:url(data:font/woff2;base64,{font})}}text{{font-family:D,sans-serif;fill:#fff}}.m{{font-size:13.5px;fill:#9dbdd8}}.w{{animation:w .9s cubic-bezier(.16,1,.3,1) both}}@keyframes w{{from{{opacity:0;transform:translateY(34px)}}}}@media(prefers-reduced-motion:reduce){{.w{{animation:none}}}}</style><rect width="860" height="400" rx="12" fill="#0a2342"/><text x="34" y="70" font-size="50" letter-spacing="-1">{total:,}</text><text x="35" y="99" font-size="19">contributions in the last year</text>{''.join(out)}{''.join(months)}</svg>'''


if __name__ == '__main__':
    days = calendar()
    if len(days) < 300:
        sys.exit('The calendar could not be read, so the picture stays as it is.')
    (ROOT / 'assets/year.svg').write_text(draw(days), encoding='utf-8')
    print(sum(n for _, n, _ in days), 'contributions,', len(days), 'days')
