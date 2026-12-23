"""Read two charts of Anthropic off their images, and check the last step of the calculation and the printed numbers.

  python3 code/read_figures.py inputs/pages out

Chart A: "Code contributed per person, by quarter", the first chart of "When AI Builds Itself" (figure1.png).
Chart B: "Lines of code per contributor", left panel of Figure 6 of "How AI is changing AI research" (figure6_december.png).
         Same measure, as a 28-day average, on a log scale.
These values are the result itself, not an input to it: the checks show whether the pages agree with themselves and with each other.
"""
import sys
import numpy as np
import pandas as pd
from PIL import Image

ORANGE = np.array([217, 119, 87])
PRINTED = {"2025Q1": 1.2, "2025Q2": 1.5, "2025Q3": 1.9, "2025Q4": 2.5, "2026Q1": 5.8, "2026Q2": 8.0}


def load(path):
    return np.array(Image.open(path).convert("RGB")).astype(int)


def runs(mask):
    """Start and end (exclusive) of each stretch of True."""
    e = np.flatnonzero(np.diff(np.r_[0, mask.astype(int), 0]))
    return list(zip(e[::2], e[1::2]))


def read_bars(im):
    """The top edge of each bar, against the tick marks of the vertical axis (0 to 11)."""
    grey = im[150:1080, 183].sum(1) < 600                       # tick marks left of the axis line
    ticks = [(a + b - 1) / 2 + 150 for a, b in runs(grey)]
    if len(ticks) != 12:
        raise ValueError(f"{len(ticks)} tick marks found, 12 expected")
    slope, zero = np.polyfit(np.arange(11, -1, -1), ticks, 1)
    orange = np.abs(im - ORANGE).sum(2) < 60
    cols = [r for r in runs(orange[1040]) if r[1] - r[0] > 60][:20]
    last = cols[-1][1] + 18                                     # the 21st bar is hatched: same width, next place
    cols.append((last, last + 73))
    if len(cols) != 21:
        raise ValueError(f"{len(cols)} bars found, 21 expected")
    out = []
    for a, b in cols:
        # Going up from the axis, the topmost row where the bar still fills more than half of its width (hatching included).
        full = [np.mean(np.abs(im[y, a + 8:b - 8] - ORANGE).sum(1) < 260) > 0.5 for y in range(int(zero) - 6, 150, -1)]
        top = int(zero) - 6 - (full.index(False) if False in full else len(full)) + 1
        out.append((top - 0.5 - zero) / slope)
    q = pd.period_range("2021Q2", "2026Q2", freq="Q").astype(str)
    return pd.Series(out, index=q)


def read_curve(im):
    """The middle of the line in each column. Ticks: 1, 10 and 100 on the left, 1 January of 2022 to 2026 below."""
    y_ticks = [(a + b - 1) / 2 + 300 for a, b in runs(im[300:900, 161].sum(1) < 500)]
    x_ticks = [(a + b - 1) / 2 + 175 for a, b in runs(im[957, 175:790].sum(1) < 500)]
    if len(y_ticks) != 3 or len(x_ticks) != 5:
        raise ValueError(f"ticks found: {y_ticks} {x_ticks}")
    ys, y0 = np.polyfit([2, 1, 0], y_ticks, 1)
    jan = [pd.Timestamp(f"{y}-01-01").toordinal() for y in range(2022, 2027)]
    xs, x0 = np.polyfit(x_ticks, jan, 1)
    near = np.abs(im - ORANGE).sum(2) < 90
    near[:, :169] = near[:, 795:] = False                       # the axis on the left, the end point and its label on the right
    near[:290] = near[945:] = False
    out = {}
    for x in range(169, 795):
        y = np.flatnonzero(near[:, x])
        if len(y):
            out[pd.Timestamp.fromordinal(int(round(xs * x + x0)))] = 10 ** (((y.min() + y.max()) / 2 - y0) / ys)
    return pd.Series(out)


def main(src, out):
    bars = read_bars(load(f"{src}/figure1.png"))
    curve = read_curve(load(f"{src}/figure6_december.png"))
    daily = curve.resample("D").mean().interpolate()
    # A 28-day average up to day t has its middle about 14 days earlier.
    by_q = {s: daily.shift(-s, freq="D").pipe(lambda v: v.groupby(v.index.to_period("Q").astype(str)).mean()) for s in (0, 14)}
    t = pd.DataFrame({"chart_A": bars, "printed": pd.Series(PRINTED), "chart_B_by_quarter": by_q[0], "chart_B_moved_14_days": by_q[14]}
                     ).reindex(bars.index)
    t.index.name = "quarter"
    t.round(3).to_csv(f"{out}/figure_readings.csv")
    days = pd.Series([(pd.Period(q).end_time.normalize() - pd.Period(q).start_time).days + 1 for q in bars.index], index=bars.index)
    yr = bars.index.str[:4]
    pre, y24, y2125 = yr < "2025", yr == "2024", yr < "2026"
    wavg = lambda k: np.average(bars[k], weights=days[k])
    top = bars["2026Q2"]
    moved = daily.shift(-14, freq="D")
    L = ["Values read off two charts of Anthropic. They are the result itself, so these checks add nothing to the score.", "",
         "1. Reading of chart A against its printed labels"]
    L += [f"   {q}: read {bars[q]:.2f}, printed {v}: {'agrees' if abs(bars[q] - v) <= 0.06 else 'DIFFERS'}" for q, v in PRINTED.items()]
    L += ["", "2. The average before 2025 is the unit of chart A, so its bars before 2025 should average 1",
          f"   average of the 15 bars: {bars[pre].mean():.3f}; weighted by days: {wavg(pre):.3f}",
          "   If the average before 2025 is taken over these bars only (from 1 April 2021, --base-from 2021-04-01), the last bar is",
          f"   {top / wavg(pre):.2f} and not {top:.2f}",
          "", "3. The page prints 8 for each of three comparisons. The same three, computed here from the bars as read",
          f"   against the average before 2025 (chart): {top:.2f}",
          f"   against 2024 (body of the text): {top / wavg(y24):.2f}",
          f"   against 2021 to 2025 (opening of the text): {top / wavg(y2125):.2f}",
          "", "4. Chart A against chart B, averaged by quarter (as plotted; moved back 14 days)"]
    L += [f"   {q}: {t.chart_A[q]:.2f} | {t.chart_B_by_quarter[q]:.2f} | {t.chart_B_moved_14_days[q]:.2f}" for q in t.index]
    L += [f"   chart B begins in {curve.index[0]:%B %Y}; its average before 2025: {daily[:'2024-12-31'].mean():.3f}",
          "   The last bar of chart A is a partial quarter; the page is dated 4 June 2026. Chart B, moved, averaged from 1 April",
          f"   to 30 April: {moved['2026-04-01':'2026-04-30'].mean():.2f}; to 31 May: {moved['2026-04-01':'2026-05-31'].mean():.2f}; "
          f"to 30 June: {moved['2026-04-01':'2026-06-30'].mean():.2f}"]
    txt = "\n".join(L) + "\n"
    open(f"{out}/checks_printed.txt", "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main(*sys.argv[1:3])
