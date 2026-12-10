"""Small PNG chart helpers (Pillow only), used by analyze.py.

Charts are drawn at 2x and saved as PNG so that they can be shown on slides.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2                                   # supersampling factor
# Polices essayées dans l'ordre : la première qui existe sur la machine est utilisée.
# Liberation Sans a les mêmes dimensions qu'Arial : la mise en page ne change pas sous Linux.
FONTS = [
    "/System/Library/Fonts/Supplemental/Arial.ttf",                   # macOS
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",  # Linux
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",                 # Linux
    "C:/Windows/Fonts/arial.ttf",                                      # Windows
]
FONTS_B = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]


def first_existing(paths):
    """Renvoie le premier fichier de police qui existe, sinon une erreur claire."""
    for path in paths:
        if os.path.exists(path):
            return path
    raise FileNotFoundError("aucune police trouvée parmi : " + ", ".join(paths))


FONT = first_existing(FONTS)
FONT_B = first_existing(FONTS_B)

BG = "#FBFBF8"
INK = "#1B2230"
INK2 = "#4A5363"
GRID = "#E3E5EA"

# One colour per algorithm, fixed for the whole deck (colour follows the entity).
COLORS = {
    "bruteforce": "#257de0",
    "dynamicprogramming": "#f47230",
    "bnb": "#00a37f",
    "bnb-greedy": "#6a4ce2",
    "greedy": "#257de0",
    "greedy-random": "#f47230",
    "sa": "#00a37f",
    "local-search": "#6a4ce2",
}
LABELS = {
    "bruteforce": "brute force",
    "dynamicprogramming": "dynamic prog.",
    "bnb": "bnb",
    "bnb-greedy": "bnb-greedy",
    "greedy": "greedy",
    "greedy-random": "greedy-random",
    "sa": "sim. annealing",
    "local-search": "local search",
}


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size * S)


class Canvas:
    def __init__(self, w, h, left=110, right=40, top=30, bottom=90):
        self.w, self.h = w, h
        self.im = Image.new("RGB", (w * S, h * S), BG)
        self.d = ImageDraw.Draw(self.im)
        self.x0, self.x1 = left, w - right
        self.y0, self.y1 = top, h - bottom      # y0 = top of plot, y1 = baseline

    def text(self, x, y, s, size=22, color=INK2, anchor="la", bold=False):
        self.d.text((x * S, y * S), s, fill=color, font=font(size, bold), anchor=anchor)

    def line(self, pts, color, width=2):
        self.d.line([(x * S, y * S) for x, y in pts], fill=color, width=width * S, joint="curve")

    def rect(self, x0, y0, x1, y1, color):
        if y1 < y0:
            y0, y1 = y1, y0
        self.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=3 * S, fill=color)

    def dot(self, x, y, color, r=5):
        self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S],
                       fill=color, outline=BG, width=2 * S)

    def save(self, path):
        self.im.save(path)


def legend(c, algos, x=None, y=None):
    """One row of swatches + names at the top left of the plot."""
    x = c.x0 + 10 if x is None else x
    y = c.y0 - 6 if y is None else y
    for a in algos:
        c.rect(x, y - 8, x + 28, y + 8, COLORS[a])
        c.text(x + 38, y, LABELS[a], 22, INK, anchor="lm")
        x += 38 + font(22).getlength(LABELS[a]) / S + 40


def nice_step(vmax, n=5):
    raw = vmax / n
    mag = 10 ** math.floor(math.log10(raw))
    for k in (1, 2, 2.5, 5, 10):
        if k * mag >= raw:
            return k * mag
    return 10 * mag


def log_ticks(lo, hi):
    out = []
    e = math.floor(math.log10(lo))
    while 10 ** e <= hi * 1.0001:
        if 10 ** e >= lo * 0.9999:
            out.append(10 ** e)
        e += 1
    return out


def fmt_time(t):
    if t >= 1:
        return f"{t:g} s"
    if t >= 1e-3:
        return f"{t * 1e3:g} ms"
    return f"{t * 1e6:g} µs"


def line_chart_log(path, series, xlabel, ylabel, ylim, limit=None, w=1500, h=760,
                   xticks=None, fmt=fmt_time):
    """series: {algo: [(x, y or None), ...]}; y on a log scale.
    Points with y None are not drawn (timeout). limit: draws the time-limit line."""
    c = Canvas(w, h, top=80)
    xs = sorted({x for pts in series.values() for x, _ in pts})
    xmin, xmax = min(xs), max(xs)
    lo, hi = ylim

    def X(x):
        return c.x0 + (x - xmin) / (xmax - xmin) * (c.x1 - c.x0)

    def Y(y):
        y = min(max(y, lo), hi)
        return c.y1 - (math.log10(y) - math.log10(lo)) / (math.log10(hi) - math.log10(lo)) * (c.y1 - c.y0)

    for t in log_ticks(lo, hi):
        c.line([(c.x0, Y(t)), (c.x1, Y(t))], GRID, 1)
        c.text(c.x0 - 12, Y(t), fmt(t), 20, anchor="rm")
    for x in (xticks or xs):
        c.text(X(x), c.y1 + 14, f"{x:g}", 20, anchor="ma")
    c.line([(c.x0, c.y1), (c.x1, c.y1)], INK2, 1)
    c.text((c.x0 + c.x1) / 2, h - 30, xlabel, 22, anchor="ms")
    if limit:
        c.line([(c.x0, Y(limit)), (c.x1, Y(limit))], "#B5482A", 2)
        c.text(c.x1, Y(limit) - 8, f"time limit {limit:g} s", 20, "#B5482A", anchor="rb")
    for algo, pts in series.items():
        col = COLORS[algo]
        seg = []
        for x, y in pts:
            if y is None:
                if len(seg) > 1:
                    c.line(seg, col, 3)
                seg = []
                continue
            seg.append((X(x), Y(y)))
        if len(seg) > 1:
            c.line(seg, col, 3)
        for x, y in pts:
            if y is not None:
                c.dot(X(x), Y(y), col)
    if len(series) > 1:                 # a single series is named by the slide, not a legend
        legend(c, list(series), y=30)
    c.save(path)
    return c


def grouped_bars(path, groups, algos, value, ylabel, ymax, w=1500, h=700, fmt="{:.1f}", err=None,
                 dividers=(), panels=()):
    """groups: [(label, {algo: v or None})]; vertical bars from 0.
    err: optional [{algo: standard deviation}] in the order of groups, drawn as error bars.
    dividers: group indexes before which a vertical separator is drawn."""
    c = Canvas(w, h, left=90, top=80 if len(algos) > 1 else 30)
    gw = (c.x1 - c.x0) / len(groups)
    bw = min(46, gw * 0.8 / len(algos) - 4)

    def Y(v):
        return c.y1 - v / ymax * (c.y1 - c.y0)

    step = nice_step(ymax)
    ymax = step * math.ceil(ymax / step)
    for i in range(int(round(ymax / step)) + 1):
        v = i * step
        c.line([(c.x0, Y(v)), (c.x1, Y(v))], GRID, 1)
        c.text(c.x0 - 12, Y(v), f"{v:g}" + ylabel, 20, anchor="rm")
    for gi, (glabel, vals) in enumerate(groups):
        gx = c.x0 + gi * gw + gw / 2
        total = len(algos) * (bw + 4) - 4
        for ai, a in enumerate(algos):
            v = vals.get(a)
            bx = gx - total / 2 + ai * (bw + 4)
            if v is None:
                continue
            c.rect(bx, Y(max(v, ymax * 0.004)), bx + bw, c.y1, COLORS[a])
            top = v
            sd = err[gi].get(a) if err else None
            if sd:
                lo, hi = max(v - sd, 0), min(v + sd, ymax)
                mx = bx + bw / 2
                c.line([(mx, Y(lo)), (mx, Y(hi))], INK, 2)
                c.line([(mx - 7, Y(hi)), (mx + 7, Y(hi))], INK, 2)
                c.line([(mx - 7, Y(lo)), (mx + 7, Y(lo))], INK, 2)
                top = hi
            c.text(bx + bw / 2, Y(top) - 6, fmt.format(v), 18, INK, anchor="mb")
        c.text(gx, c.y1 + 14, glabel, 22, INK, anchor="ma")
    for gi in dividers:
        x = c.x0 + gi * gw
        c.line([(x, c.y0 - 10), (x, c.y1 + 60)], INK2, 2)
    for gi, lab in panels:                      # label at the top left of a panel
        c.text(c.x0 + gi * gw + 14, c.y0 + 4, lab, 22, INK2, anchor="la", bold=True)
    c.line([(c.x0, c.y1), (c.x1, c.y1)], INK2, 1)
    if len(algos) > 1:
        legend(c, algos, y=30)
    c.save(path)


def split_bars(path, rows, w=1500, h=640):
    """rows: [(label, found_s, total_s)]. One 100% bar per row: time until the best cover
    was found (blue) and time spent proving it (orange)."""
    c = Canvas(w, h, left=150, right=60, top=80, bottom=60)
    bh = (c.y1 - c.y0) / len(rows)
    for i, (lab, tf, tt) in enumerate(rows):
        y0 = c.y0 + i * bh + bh * 0.18
        y1 = c.y0 + (i + 1) * bh - bh * 0.18
        f = min(tf / tt, 1) if tt > 0 else 0
        xf = c.x0 + f * (c.x1 - c.x0)
        c.rect(c.x0, y0, max(xf, c.x0 + 3), y1, "#257de0")
        c.rect(xf + 2, y0, c.x1, y1, "#f47230")
        c.text(c.x0 - 14, (y0 + y1) / 2, lab, 22, INK, anchor="rm", bold=True)
        c.text(c.x1 - 12, (y0 + y1) / 2, f"{(1 - f) * 100:.0f} % proving · total {tt:.2f} s",
               20, "#1B2230", anchor="rm")
    for i in range(5):
        x = c.x0 + i / 4 * (c.x1 - c.x0)
        c.text(x, c.y1 + 12, f"{i * 25} %", 20, anchor="ma")
    x = c.x0 + 10
    for col, lab in (("#257de0", "searching until the best cover is found"),
                     ("#f47230", "proving that nothing smaller exists")):
        c.rect(x, 22, x + 28, 38, col)
        c.text(x + 38, 30, lab, 22, INK, anchor="lm")
        x += 38 + font(22).getlength(lab) / S + 40
    c.save(path)

