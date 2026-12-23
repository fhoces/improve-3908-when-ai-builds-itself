"""Draw the chart "Code contributed per person, by quarter" from the output of code_per_person.py.

  python3 code/figure1.py result/bars.csv result
"""
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(bars, path):
    fig, ax = plt.subplots(figsize=(11, 5.5))
    x = range(len(bars))
    b = ax.bar(x, bars.multiple, color="#555555", width=0.8)
    b[-1].set_hatch("//")                                   # the last quarter is partial
    b[-1].set_edgecolor("white")
    before = (bars.quarter.str[:4] < "2025").sum()
    ax.plot([-0.5, before - 0.5], [1, 1], color="grey", lw=1)
    for i, (q, v) in enumerate(zip(bars.quarter, bars.multiple)):
        if q >= "2025":
            ax.text(i, v, f"{v:.1f}×", ha="center", va="bottom")
    ax.set_xticks(list(x), [f"{q[4:]}\n{q[:4]}" if q[4:] == "Q1" or i == 0 else q[4:] for i, q in enumerate(bars.quarter)])
    ax.set_ylabel("multiple of the average before 2025")
    ax.set_title("Lines of code merged per active contributor and day, by quarter")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    draw(pd.read_csv(sys.argv[1]), f"{sys.argv[2]}/figure1.png")
