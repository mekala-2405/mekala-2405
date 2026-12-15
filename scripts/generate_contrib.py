from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path
from urllib.request import urlopen

USER = "mekala-2405"
API = f"https://github-contributions-api.jogruber.de/v4/{USER}?y=last"
OUT = Path(__file__).resolve().parents[1] / "assets" / "contribution-graph.svg"

with urlopen(API, timeout=30) as response:
    data = json.load(response)

days = data["contributions"]
total = data["total"]["lastYear"]
colors = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def row(day: date) -> int:
    return (day.weekday() + 1) % 7


first = date.fromisoformat(days[0]["date"])
start = first - timedelta(days=row(first))
last = date.fromisoformat(days[-1]["date"])
cols = ((last - start).days // 7) + 1

cell = 12
gap = 3
step = cell + gap
left = 58
top = 58
width = left + cols * step + 24
height = top + 7 * step + 40

parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="activity-title">',
    '<title id="activity-title">GitHub contribution activity for the last 12 months</title>',
    '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#111827"/></linearGradient></defs>',
    f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="url(#bg)" stroke="#30363d"/>',
    '<text x="24" y="28" fill="#c9d1d9" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12" font-weight="700" letter-spacing="2">CONTRIBUTION ACTIVITY</text>',
    f'<text x="{width - 24}" y="28" text-anchor="end" fill="#8b949e" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12">{total} contributions · last 12 months</text>',
]

previous_month = None
for col in range(cols):
    week_dates = [
        date.fromisoformat(item["date"])
        for item in days
        if ((date.fromisoformat(item["date"]) - start).days // 7) == col
    ]
    if not week_dates:
        continue
    month = min(week_dates).month
    if month != previous_month and col < cols - 1:
        parts.append(
            f'<text x="{left + col * step}" y="47" fill="#8b949e" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10">{months[month - 1]}</text>'
        )
        previous_month = month

for label, index in [("Mon", 1), ("Wed", 3), ("Fri", 5)]:
    parts.append(
        f'<text x="{left - 10}" y="{top + index * step + 9}" text-anchor="end" fill="#8b949e" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9">{label}</text>'
    )

for item in days:
    day = date.fromisoformat(item["date"])
    col = (day - start).days // 7
    level = max(0, min(4, int(item["level"])))
    parts.append(
        f'<rect x="{left + col * step}" y="{top + row(day) * step}" width="{cell}" height="{cell}" rx="3" fill="{colors[level]}"/>'
    )

legend_y = top + 7 * step + 18
parts.append(
    f'<text x="{width - 166}" y="{legend_y + 9}" text-anchor="end" fill="#8b949e" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10">Less</text>'
)
for i, color in enumerate(colors):
    parts.append(f'<rect x="{width - 156 + i * 16}" y="{legend_y}" width="12" height="12" rx="3" fill="{color}"/>')
parts.append(
    f'<text x="{width - 24}" y="{legend_y + 9}" text-anchor="end" fill="#8b949e" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10">More</text>'
)
parts.append("</svg>")

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(parts) + "\n", encoding="utf-8")
print(f"wrote {OUT} ({width}x{height}, {total} contributions)")
