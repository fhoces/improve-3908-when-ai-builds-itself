# Code for the first chart of "When AI Builds Itself"

Marina Favaro and Jack Clark, The Anthropic Institute, 4 June 2026, version marked "Update 9/18/2026", https://www.anthropic.com/institute/recursive-self-improvement.
The authors published the page. The data are private records of Anthropic, and the code is not published. This folder holds code written from the page.
**It has never run on Anthropic's records.** It ran only on made-up files that test it. What was improved and how it was checked: [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

Main output: in the second quarter of 2026, Anthropic's engineers merged 8.0 times as much code per day as on average before 2025.

The method comes from the note printed inside the chart. A later page of Anthropic on the same measure adds the count of lines and the definition of a contributor: "How AI is changing AI research", 21 December 2026, Appendix E, https://www.anthropic.com/research/ai-changing-ai-research.

## What each file does

- `code/code_per_person.py`: from records of merged changes to lines per active contributor and day, the quarterly bars, and the multiple of the average before 2025.
- `code/figure1.py`: draws the chart from that output.
- `code/read_figures.py`: reads the chart, and the later page's chart of the same measure, off their images and compares them. Results: `out/checks_printed.txt` and `out/figure_readings.csv`.
- `test/`: the tests and the maker of made-up files. Result: `test/RESULT.txt`.
- `out/choices.tsv`: every choice the sources leave open. `out/places.tsv`: where materials were searched for.
- `inputs/SOURCES.tsv`: the pages and images that were read, with their addresses.

## Run

Python 3.11 with numpy 1.26.4, pandas 2.2.3, matplotlib 3.10.0 and Pillow 11.0.0. The tests also need pytest 7.4.4. From this folder:

    python3 -m pytest -q test
    python3 code/read_figures.py inputs/pages out
    python3 code/code_per_person.py merges.csv result
    python3 code/figure1.py result/bars.csv result

The second line needs the two images, to download into `inputs/pages` from the addresses in `inputs/SOURCES.tsv` (they are Anthropic's and are not copied here).
The third writes `daily.csv`, `bars.csv`, `numbers.csv` (the 8.0 and the two other comparisons of the text) and `other_rules.csv` (the 8.0 under every combination of the switches; those that drop bots are there only when the files have `is_bot`).

## The input files

Anthropic's own layout is not known here. Rename its columns to these.

`merges.csv`, one line per merged change (pull request), from the first change on record to the last day observed:

| Column | Content |
|---|---|
| change_id | any label, each one once |
| author_id | any label of the person credited with the change |
| merged_date | YYYY-MM-DD |
| lines_added, lines_deleted | whole numbers |
| is_bot | optional, 1 for a rule-based bot, otherwise 0 |

`commits.csv`, optional, given with `--commits`: one line per person and day with a commit (`author_id`, `commit_date`, and `is_bot` if bots are to be dropped). It then decides who is an active contributor.

## Switches

The first value is the default. Reasons are in `out/choices.tsv`.

- `--lines added_deleted` or `added`.
- `--cap all`, `quarter` or `none`: which changes the 99th percentile is taken over.
- `--days calendar` or `weekdays`.
- `--baseline days` or `quarters`: the average before 2025 over days or over quarterly bars.
- `--bots keep` or `drop`.
- `--first-day 2021-04-01`: where the bars begin. `--base-from 2021-01-01`: where the average before 2025 begins; days before the first record have no value and do not count. This default was set after the bars were read (section 6 of the report).
- `--last-day`: the last day observed. The default is the last merge in the file.

## How to get the data

The records belong to Anthropic. The page names no way to ask for them.
