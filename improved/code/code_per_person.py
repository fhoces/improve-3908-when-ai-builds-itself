"""Lines of code merged per active contributor, by quarter, as a multiple of the average before 2025.

Written from the note inside the first chart of "When AI Builds Itself" (Favaro and Clark, The Anthropic Institute, 2026) and
from the methods table of a later page of Anthropic on the same measure ("How AI is changing AI research", 21 December 2026,
Appendix E). The authors' code and data are not public. This code has run only on made-up files.

  python3 code/code_per_person.py merges.csv result [--commits commits.csv] [switches]

The steps of the chart's note:
  1. cap the lines of each merged change at the 99th percentile                      cap_lines
  2. count the different authors active in the last twelve months                    active_contributors
  3. divide the lines merged on a day by that count                                  daily_rate
  4. average the days of each quarter                                                quarter_bars
  5. divide by the average before 2025                                               baseline
Every open choice is a switch. The first value of each list in SWITCHES is the default; the reasons are in out/choices.tsv.
"""
import argparse, itertools, os
import numpy as np
import pandas as pd

SWITCHES = {
    "lines": ["added_deleted", "added"],
    "cap": ["all", "quarter", "none"],
    "days": ["calendar", "weekdays"],
    "baseline": ["days", "quarters"],
    "bots": ["keep", "drop"],
}
DEFAULT = {k: v[0] for k, v in SWITCHES.items()}
FIRST_DAY = "2021-04-01"      # the chart's first bar is the second quarter of 2021
BASE_FROM = "2021-01-01"      # the average before 2025 takes every day on record from here on, also before the first bar
TARGET = "2026Q2"             # the bar printed 8.0
PRINTED = {"2025Q1": 1.2, "2025Q2": 1.5, "2025Q3": 1.9, "2025Q4": 2.5, "2026Q1": 5.8, "2026Q2": 8.0}


def read_merges(path):
    """One line per merged change (pull request). Stops on anything it cannot read, and never repairs a record."""
    m = pd.read_csv(path, comment="#", dtype={"change_id": str, "author_id": str})
    need = ["change_id", "author_id", "merged_date", "lines_added", "lines_deleted"]
    miss = [c for c in need if c not in m]
    if miss:
        raise ValueError(f"merges: missing columns {miss}")
    if m[need].isna().any().any():
        raise ValueError("merges: blank values in the needed columns")
    if m.change_id.duplicated().any():
        raise ValueError("merges: a change_id appears twice; one line per merged change")
    m["merged_date"] = pd.to_datetime(m.merged_date, format="%Y-%m-%d")
    if (m[["lines_added", "lines_deleted"]] < 0).any().any():
        raise ValueError("merges: negative line counts")
    if "is_bot" not in m:
        m["is_bot"] = np.nan
    elif not m.is_bot.isin([0, 1]).all():
        raise ValueError("merges: is_bot must be 1 or 0")
    return m


def read_commits(path):
    """Optional: one line per author and day with a commit. It then decides who is an active contributor."""
    c = pd.read_csv(path, comment="#", dtype={"author_id": str})
    if not {"author_id", "commit_date"} <= set(c) or c[["author_id", "commit_date"]].isna().any().any():
        raise ValueError("commits: author_id and commit_date are needed on every line")
    c["commit_date"] = pd.to_datetime(c.commit_date, format="%Y-%m-%d")
    if "is_bot" in c and not c.is_bot.isin([0, 1]).all():
        raise ValueError("commits: is_bot must be 1 or 0")
    return c


def cap_lines(m, how):
    """Step 1. The 99th percentile over all changes of the period, or over those of each quarter."""
    x = m.n_lines.astype(float)
    if how == "none":
        return x
    if how == "all":
        return x.clip(upper=x.quantile(0.99))
    top = x.groupby(m.merged_date.dt.to_period("Q")).transform(lambda s: s.quantile(0.99))
    return np.minimum(x, top)


def active_contributors(authors, dates, days):
    """Step 2. For each day d: distinct authors with activity after the same date one year earlier, up to d."""
    act = pd.DataFrame({"a": np.asarray(authors), "d": pd.DatetimeIndex(dates)}).drop_duplicates().sort_values(["a", "d"])
    change = pd.Series(0, index=pd.date_range(min(act.d.min(), days[0]), days[-1] + pd.DateOffset(years=2)))
    # An activity on day d counts from d to the day before the same date one year later. Overlaps of one author are merged.
    end = act.d + pd.DateOffset(years=1)
    nxt = act.groupby("a").d.shift(-1)
    stop = end.where(nxt.isna() | (nxt > end), nxt)
    change = change.add(act.d.value_counts(), fill_value=0).sub(stop.value_counts(), fill_value=0)
    return change.sort_index().cumsum().reindex(days).astype(int)


def daily_rate(m, commits=None, base_from=BASE_FROM, last_day=None, **sw):
    """Steps 1 to 3. One line per day: capped lines merged, active contributors, lines per contributor."""
    sw = {**DEFAULT, **sw}
    for k, v in sw.items():
        if v not in SWITCHES[k]:
            raise ValueError(f"{k}: {v} is not one of {SWITCHES[k]}")
    first, last = pd.Timestamp(base_from), pd.Timestamp(last_day) if last_day else m.merged_date.max()
    if sw["bots"] == "drop":
        if m.is_bot.isna().any() or (commits is not None and "is_bot" not in commits):
            raise ValueError("--bots drop needs the column is_bot in every file")
        m = m[m.is_bot == 0]
        commits = commits[commits.is_bot == 0] if commits is not None else None
    m = m[m.merged_date <= last]
    who = (m.author_id, m.merged_date) if commits is None else (commits.author_id, commits.commit_date)
    keep = np.asarray(who[1] <= last)
    days = pd.date_range(first, last)
    n = active_contributors(who[0][keep], who[1][keep], days)       # records before the first day count here
    m = m[m.merged_date >= first].copy()
    if m.empty:
        raise ValueError("no merges in the period")
    m["n_lines"] = m.lines_added + (m.lines_deleted if sw["lines"] == "added_deleted" else 0)
    m["capped"] = cap_lines(m, sw["cap"])
    d = pd.DataFrame({"lines": m.groupby("merged_date").capped.sum().reindex(days, fill_value=0.0), "contributors": n})
    if sw["days"] == "weekdays":
        d = d[d.index.dayofweek < 5]
    if ((d.contributors == 0) & (d.lines > 0)).any():
        raise ValueError("a day has merged lines and no active contributor: the commits file does not cover the merges")
    d["rate"] = d.lines / d.contributors.where(d.contributors > 0)  # a day with nobody active has no rate
    d.index.name = "day"
    return d


def quarter_bars(d):
    """Step 4. The average of the daily rates in each quarter; the last quarter holds only the days observed."""
    q = d.index.to_period("Q")
    out = d.groupby(q).agg(rate=("rate", "mean"), days=("rate", "count"), contributors=("contributors", "mean"))
    out.index = out.index.astype(str)
    out.index.name = "quarter"
    return out


def baseline(d, bars, how, first=None, last="2024"):
    """Step 5. The average over the days of the years first to last, or over their quarterly bars. No first year: from the first day of d."""
    first = first or str(d.index[0].year)
    if how == "days":
        y = d.index.year
        return d.rate[(y >= int(first)) & (y <= int(last))].mean()
    y = bars.index.str[:4]
    return bars.rate[(y >= first) & (y <= last)].mean()


def main_numbers(d, bars, how):
    """The bar of the chart, and the two comparisons that the text of the page makes with other years."""
    top = bars.rate[TARGET] if TARGET in bars.index else np.nan
    return {"against the average before 2025 (chart, printed 8.0)": top / baseline(d, bars, how),
            "against 2024 (text, 8 times)": top / baseline(d, bars, how, "2024", "2024"),
            "against 2021 to 2025 (text, 8 times)": top / baseline(d, bars, how, "2021", "2025")}


def run(m, commits=None, first_day=FIRST_DAY, base_from=BASE_FROM, last_day=None, **sw):
    sw = {**DEFAULT, **sw}
    if pd.Timestamp(base_from) > pd.Timestamp(first_day):
        raise ValueError("the baseline must begin on or before the first day of the chart")
    d = daily_rate(m, commits, base_from, last_day, **sw)
    bars = quarter_bars(d)
    base = baseline(d, bars, sw["baseline"])
    if not base > 0:
        raise ValueError("no lines merged before 2025: the baseline is empty")
    bars["multiple"] = bars.rate / base
    nums = main_numbers(d, bars, sw["baseline"])
    return d, bars[bars.index >= str(pd.Period(first_day, freq="Q"))].copy(), nums


def main():
    p = argparse.ArgumentParser()
    p.add_argument("merges")
    p.add_argument("out")
    p.add_argument("--commits")
    p.add_argument("--first-day", default=FIRST_DAY)
    p.add_argument("--base-from", default=BASE_FROM, help="first day of the average before 2025")
    p.add_argument("--last-day", help="last day observed; default: the last merge in the file")
    for k, v in SWITCHES.items():
        p.add_argument(f"--{k}", choices=v, default=v[0])
    a = p.parse_args()
    m = read_merges(a.merges)
    c = read_commits(a.commits) if a.commits else None
    sw = {k: getattr(a, k) for k in SWITCHES}
    d, bars, nums = run(m, c, a.first_day, a.base_from, a.last_day, **sw)
    os.makedirs(a.out, exist_ok=True)
    bars["printed"] = pd.Series(PRINTED)
    d.to_csv(f"{a.out}/daily.csv")
    bars.to_csv(f"{a.out}/bars.csv")
    pd.Series(nums, name="value").rename_axis("number").to_csv(f"{a.out}/numbers.csv")
    rows = []
    for combo in itertools.product(*SWITCHES.values()):             # the chart's 8.0 under every combination of the switches
        s = dict(zip(SWITCHES, combo))
        if s["bots"] == "drop" and (m.is_bot.isna().any() or (c is not None and "is_bot" not in c)):
            continue
        rows.append({**s, "multiple": list(run(m, c, a.first_day, a.base_from, a.last_day, **s)[2].values())[0]})
    pd.DataFrame(rows).to_csv(f"{a.out}/other_rules.csv", index=False)
    got = list(nums.values())[0]
    print(f"{TARGET}: {got:.2f} times the average before 2025; printed 8.0; "
          f"{'within' if abs(got / 8.0 - 1) <= 0.04 else 'not within'} 4 percent")


if __name__ == "__main__":
    main()
