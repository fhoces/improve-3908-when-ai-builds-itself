"""Made-up files, to see whether the code runs and finds a growth that was planted. No number from them means anything.

  python3 test/make_test_files.py folder
"""
import sys
import numpy as np
import pandas as pd

NOTE = "# MADE UP, FOR EXECUTION ONLY\n"


def random_files(seed, people=14, start="2021-02-10", end="2026-05-20", n=1500):
    """Irregular records: people who come and go, bots, empty days, days with several merges, very large merges."""
    r = np.random.default_rng(seed)
    days = pd.date_range(start, end)
    came = r.integers(0, len(days) - 200, people)
    left = np.minimum(came + r.integers(30, 1200, people), len(days) - 1)
    came[0], left[0] = 0, len(days) - 1
    who = np.r_[np.zeros(200, int), r.integers(0, people, n - 200)]
    day = np.array([r.integers(came[w], left[w] + 1) for w in who])
    growth = np.where(days[day].year >= 2025, 4, 1)
    m = pd.DataFrame({"change_id": np.arange(n), "author_id": [f"p{w}" for w in who], "merged_date": days[day],
                      "lines_added": (r.lognormal(4, 1.5, n) * growth).astype(int), "lines_deleted": r.lognormal(3, 1.5, n).astype(int),
                      "is_bot": (who >= people - 2).astype(int)})
    # commits: each merge has one some days before; some people commit and never merge
    c = m[["author_id", "merged_date", "is_bot"]].copy()
    c["commit_date"] = c.merged_date - pd.to_timedelta(r.integers(0, 9, n), "D")
    extra = pd.DataFrame({"author_id": "q" + pd.Series(r.integers(0, 6, 90)).astype(str), "commit_date": days[r.integers(0, len(days), 90)],
                          "is_bot": 0})
    return m, pd.concat([c[["author_id", "commit_date", "is_bot"]], extra], ignore_index=True)


def planted(multiple, end="2026-05-31"):
    """Three people, one merge each per day, always the same size, `multiple` times larger from 2026-04-01 on."""
    days = pd.date_range("2021-04-01", end)
    size = np.where(days >= "2026-04-01", 40 * multiple, 40)
    m = pd.concat([pd.DataFrame({"author_id": f"p{k}", "merged_date": days, "lines_added": size, "lines_deleted": size // 4, "is_bot": 0})
                   for k in range(3)], ignore_index=True)
    m.insert(0, "change_id", np.arange(len(m)))
    return m


def write(df, path):
    with open(path, "w") as f:
        f.write(NOTE)
        df.to_csv(f, index=False, date_format="%Y-%m-%d")


if __name__ == "__main__":
    m, c = random_files(1)
    write(m, f"{sys.argv[1]}/merges.csv")
    write(c, f"{sys.argv[1]}/commits.csv")
