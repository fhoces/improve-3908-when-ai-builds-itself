"""Tests on made-up files. The second calculation goes day by day with plain loops and shares no function with the code."""
import itertools, os, subprocess, sys
from collections import defaultdict
from datetime import date, timedelta
import pandas as pd
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "code"), HERE]
import code_per_person as cp
from make_test_files import planted, random_files, write

COMBOS = [dict(zip(cp.SWITCHES, c)) for c in itertools.product(*cp.SWITCHES.values())]


def p99(v):
    v = sorted(v)
    k = 0.99 * (len(v) - 1)
    lo = int(k)
    return v[lo] + (k - lo) * (v[min(lo + 1, len(v) - 1)] - v[lo])


def same_day_next_year(d):
    try:
        return d.replace(year=d.year + 1)
    except ValueError:
        return d.replace(year=d.year + 1, day=28)


def second(m, commits, sw, first=date(2021, 4, 1), base_from=date(2021, 1, 1), last=None):
    recs = [(r.author_id, r.merged_date.date(), r.lines_added, r.lines_deleted, r.is_bot) for r in m.itertuples()]
    last = last or max(r[1] for r in recs)
    who = [(r.author_id, r.commit_date.date(), r.is_bot) for r in commits.itertuples()] if commits is not None else [(r[0], r[1], r[4]) for r in recs]
    if sw["bots"] == "drop":
        recs, who = [r for r in recs if not r[4]], [w for w in who if not w[2]]
    q = lambda d: (d.year, (d.month - 1) // 3 + 1)
    size = [(r[1], r[2] + (r[3] if sw["lines"] == "added_deleted" else 0)) for r in recs if base_from <= r[1] <= last]
    pools = defaultdict(list)
    for d, s in size:
        pools[q(d) if sw["cap"] == "quarter" else 0].append(s)
    tops = {k: p99(v) for k, v in pools.items()}
    total = defaultdict(float)
    for d, s in size:
        total[d] += s if sw["cap"] == "none" else min(s, tops[q(d) if sw["cap"] == "quarter" else 0])
    seen = defaultdict(set)
    for a, d, _ in who:
        seen[a].add(d)
    rates, d = {}, base_from
    while d <= last:
        if sw["days"] == "calendar" or d.weekday() < 5:
            n = sum(any(x <= d < same_day_next_year(x) for x in s) for s in seen.values())
            if n:
                rates[d] = total[d] / n
        d += timedelta(1)
    byq = defaultdict(list)
    for d, r in rates.items():
        byq[q(d)].append(r)
    bar = {k: sum(v) / len(v) for k, v in byq.items()}

    def base(a, b):
        v = [r for d, r in rates.items() if a <= d.year <= b] if sw["baseline"] == "days" else [r for k, r in bar.items() if a <= k[0] <= b]
        return sum(v) / len(v)
    b0 = base(2021, 2024)
    return {f"{k[0]}Q{k[1]}": v / b0 for k, v in bar.items() if k >= q(first)}, [bar[(2026, 2)] / base(*y) for y in ((2021, 2024), (2024, 2024), (2021, 2025))]


def compare(got, want):
    _, bars, nums = got
    assert list(bars.index) == sorted(want[0])
    assert bars.multiple.to_dict() == pytest.approx(want[0], rel=1e-9)
    assert list(nums.values()) == pytest.approx(want[1], rel=1e-9)


@pytest.mark.parametrize("sw", COMBOS, ids=lambda s: "-".join(s.values()))
@pytest.mark.parametrize("with_commits", [False, True])
def test_second_calculation(sw, with_commits):
    m, c = random_files(1)
    c = c if with_commits else None
    compare(cp.run(m, c, **sw), second(m, c, sw))


@pytest.mark.parametrize("seed", range(2, 6))
def test_other_files_and_dates(seed):
    m, c = random_files(seed)
    compare(cp.run(m, c, base_from="2021-04-01", last_day="2026-05-03"),
            second(m, c, cp.DEFAULT, base_from=date(2021, 4, 1), last=date(2026, 5, 3)))


def test_planted_growth():
    # `cap none`: with three equal people every rate is known. The baseline is flat, so all rules give the planted number.
    for days, how in itertools.product(cp.SWITCHES["days"], cp.SWITCHES["baseline"]):
        _, bars, nums = cp.run(planted(6), cap="none", days=days, baseline=how)
        assert bars.multiple["2026Q2"] == pytest.approx(6)
        assert (bars.multiple[:"2026Q1"].round(9) == 1).all()
        assert nums["against 2024 (text, 8 times)"] == pytest.approx(6)
    assert cp.run(planted(6))[1].multiple["2026Q2"] == pytest.approx(6)


def test_baseline_that_begins_before_2021():
    # Three authors from April 2021 on, and one with other sizes before: every day from --base-from on must enter the average.
    days = pd.date_range("2019-06-01", "2020-12-31")
    old = pd.DataFrame({"author_id": "p0", "merged_date": days, "lines_added": 4000, "lines_deleted": 0, "is_bot": 0})
    m = pd.concat([planted(6), old], ignore_index=True)
    m["change_id"] = range(len(m))
    d, bars, nums = cp.run(m, base_from="2020-07-01", cap="none")
    rate = {day: r for day, r in d.rate.items()}
    before = [r for day, r in rate.items() if day.year < 2025 and r == r]
    top = [r for day, r in rate.items() if day >= pd.Timestamp("2026-04-01")]
    assert min(rate) == pd.Timestamp("2020-07-01")
    assert list(nums.values())[0] == pytest.approx(sum(top) / len(top) / (sum(before) / len(before)))
    assert bars.multiple["2026Q2"] == pytest.approx(list(nums.values())[0])


def test_window_edges():
    days = pd.date_range("2023-02-27", "2025-03-05")
    n = cp.active_contributors(["a", "a", "b"], pd.to_datetime(["2023-03-01", "2023-06-01", "2024-02-29"]), days)
    assert n["2023-02-28"] == 0 and n["2023-03-01"] == 1
    assert n["2024-02-28"] == 1 and n["2024-02-29"] == 2 and n["2024-05-31"] == 2 and n["2024-06-01"] == 1
    assert n["2025-02-27"] == 1 and n["2025-02-28"] == 0


def test_side_columns():
    m, _ = random_files(1)
    d, bars, _ = cp.run(m)
    for q in ("2021Q2", "2024Q1", "2026Q2"):
        v = [n for day, n in d.contributors.items() if f"{day.year}Q{day.quarter}" == q]
        assert bars.contributors[q] == pytest.approx(sum(v) / len(v)) and bars.days[q] == len(v)


def test_cap_is_the_99th_percentile():
    m = pd.DataFrame({"n_lines": range(101), "merged_date": pd.Timestamp("2024-01-01")})
    assert cp.cap_lines(m, "all").max() == 99 and cp.cap_lines(m, "none").max() == 100


def test_bad_input_is_refused(tmp_path):
    m = planted(2).head(5)
    f = str(tmp_path / "m.csv")
    for bad in (m.drop(columns="author_id"), m.assign(change_id=1), m.assign(lines_added=-1), m.assign(author_id=None), m.assign(is_bot=3)):
        write(bad, f)
        with pytest.raises(ValueError):
            cp.read_merges(f)
    full = planted(2)
    with pytest.raises(ValueError):
        cp.run(full.drop(columns="is_bot").assign(is_bot=float("nan")), bots="drop")
    with pytest.raises(ValueError):
        cp.run(full, cap="median")
    with pytest.raises(ValueError):
        cp.run(full, base_from="2022-01-01")
    late = pd.DataFrame({"author_id": ["p0"], "commit_date": [pd.Timestamp("2022-01-01")]})
    with pytest.raises(ValueError):
        cp.run(full, late)


def test_command_line(tmp_path):
    m, c = random_files(1)
    write(m, tmp_path / "merges.csv")
    write(c, tmp_path / "commits.csv")
    code = os.path.join(HERE, "..", "code")
    out = tmp_path / "result"
    subprocess.run([sys.executable, f"{code}/code_per_person.py", tmp_path / "merges.csv", out, "--commits", tmp_path / "commits.csv",
                    "--cap", "quarter", "--lines", "added"], check=True, capture_output=True)
    want = second(m, c, {**cp.DEFAULT, "cap": "quarter", "lines": "added"})
    b = pd.read_csv(out / "bars.csv", index_col=0)
    assert b.multiple.to_dict() == pytest.approx(want[0]) and b.printed.dropna().to_dict() == cp.PRINTED
    assert list(pd.read_csv(out / "numbers.csv").value) == pytest.approx(want[1])
    other = pd.read_csv(out / "other_rules.csv")
    assert len(other) == len(COMBOS)
    for row in other.sample(6, random_state=0).to_dict("records"):
        x = row.pop("multiple")
        assert x == pytest.approx(second(m, c, row)[1][0])
    subprocess.run([sys.executable, f"{code}/figure1.py", out / "bars.csv", out], check=True)
    assert (out / "figure1.png").stat().st_size > 10000
