# Improvement report: When AI Builds Itself

| | |
|---|---|
| Study | When AI Builds Itself: Our progress toward recursive self-improvement, and its implications |
| Authors | Marina Favaro and Jack Clark, The Anthropic Institute, 2026 |
| Version used | web page of 4 June 2026, version marked "Update 9/18/2026", https://www.anthropic.com/institute/recursive-self-improvement |
| Census score before | 3 of 7: code and data not published; the data are Anthropic's internal records |
| Census score after | 4 of 7: code now exists, and it cannot run without Anthropic's records; mark "our code" |
| Date | 23 December 2026 |
| Done by | Claude Opus 5.6, a model made by Anthropic, the publisher of the study, under the census project's improvement protocol. The second check was made by another run of the same model, so also by a model made by Anthropic |
| Cost | 3.24 dollars at API list prices: 1.94 for the searches, the code and its checks and 1.30 for the second check and this repository |

## 1. Summary
The authors published a web page, without code, and the records of merged code are private to Anthropic. This repository adds code (folder `improved/`), written from the note inside the page's first chart, from those records to the 8 times of the second quarter of 2026. The new score means that the calculation is now written down and tested on made-up files; the 8 times has not been recomputed from data.

## 2. What the authors published
The page, with its charts as images. The method of the main number is stated in a note inside the first chart. A later page of Anthropic on the same measure, "How AI is changing AI research" (21 December 2026, https://www.anthropic.com/research/ai-changing-ai-research), adds how lines are counted and who is a contributor (its Appendix E).

Searched for more on 23 December 2026: the page, four other pages of the Institute and of Anthropic's research section, GitHub, DataCite (which covers Harvard Dataverse, openICPSR, Zenodo and Dryad), Zenodo and Hugging Face. No code or data was found. OSF was not asked. The list is in `out/places.tsv`.

## 3. What was improved
- The calculation behind the first chart (`code/code_per_person.py`): lines per merged change capped at the 99th percentile, active contributors over the last twelve months, lines per contributor for each day, the average over the days of each quarter, and the multiple of the average before 2025. With Anthropic's records, it would print its own value beside the published 8.0, the two other comparisons that the text makes, and its value under every combination of the open choices.
- The chart drawn from that output (`code/figure1.py`).
- A reading of the chart, and of the later page's chart of the same measure, from their images (`code/read_figures.py`).

## 4. How it was checked
- 107 tests on made-up files, all passed (`test/RESULT.txt`). The bars equal those of a second calculation, day by day, under all 48 combinations of the switches. No number from these files is reported.
- Thirty-four deliberate errors were put into the code. Thirty were caught at once and one after a test was added. The other three change no result.
- The bars read off the chart agree with its six printed labels within 0.06.
- A second check, by another run of the same model, repeated the tests and read both charts again with separate code. The bars came out the same within 0.01. It found one error: a baseline set to begin before 2021 was accepted, but the days before 2021 did not enter the average. This is corrected and has a test. It did not affect the default.
- The two charts agree. The later chart, a 28-day average moved back 14 days, gives the quarterly bars within 0.10 from the second quarter of 2021 to the first quarter of 2026.
- For the second quarter of 2026 the later chart gives 10.1 for the whole quarter. The page's bar covers only part of it. Up to 30 April the later chart gives 7.6 and up to 31 May 8.5, on both sides of 8.0.
- These checks use the authors' charts, which are the result itself. They show that the pages agree with each other, not that the result follows from the data. They add nothing to the score.

Found on the way, from the bars:
- The page prints 8 for three comparisons: with the average before 2025 (chart), with 2024 (body of the text) and with 2021 to 2025 (opening). It prints no other value for the last two. Computed here from the heights of the bars, the three are 8.00, 8.95 and 7.04. The last one counts the bars from the second quarter of 2021 to the end of 2025.
- The bars before 2025 average 0.97, not 1. The sources do not say why. A baseline that starts before the first bar would explain it, if the days of January to March 2021 averaged about 1.5.

## 5. What it does not do
- It does not recompute the 8 times. That needs Anthropic's records.
- It does not cover the other numbers of the page: the share of code written by Claude, the staff poll, the success rates, the speedup test and the comparison with human choices.
- It does not say how much more productive the engineers are. The page itself says that 8 times is "almost certainly an overstatement of the true productivity gain".

## 6. Choices the paper does not state
- Which changes the 99th percentile is taken over. The default is all changes of the period together. This choice can move the result, because one cap for all years cuts large recent changes most.
- What counts as a line. The default is lines added plus lines deleted, as on the later page. That the first chart counts the same way is an inference.
- Where the average before 2025 begins. The default is the first day on record in 2021. This default was set after the bars were read, because they average 0.97 and not 1. The other choice is to start on 1 April 2021, with the first bar. On the bars as read, it would make the last bar 8.26 and not 8.00.
- Whether days without work count (default: yes) and whether changes by rule-based bots count (default: yes).
- All 14 choices are in `out/choices.tsv`. Five can be changed with a switch, and the start of the average with an option.

## 7. How to get the data
- The records of merged changes: held by Anthropic. The page names no way to ask for them. Not requested in this work.
- The repository holds no data, only values read off the two charts. The charts themselves are not copied.

## 8. How to run it
From the folder `improved/`, with Python 3.11, numpy 1.26.4, pandas 2.2.3, matplotlib 3.10.0, Pillow 11.0.0; pytest 7.4.4 for the tests.

    python3 -m pytest -q test
    python3 code/read_figures.py inputs/pages out
    python3 code/code_per_person.py merges.csv result

The second line needs the two chart images, to download into `inputs/pages` from the addresses in `inputs/SOURCES.tsv`. The third needs Anthropic's records. The layout of the input files is in `improved/README.md`.

## 9. Files
- `improved/code/`: the calculation, the chart, and the reading of the two published charts.
- `improved/test/`: the tests, the maker of made-up files, and the result of the tests.
- `improved/out/`: the values read off the charts, the checks, the choices, and the places searched.
- `improved/inputs/SOURCES.tsv`: the addresses of the two pages and the two images. The files themselves are not here.
- The authors published no materials. The page is at the link above.
