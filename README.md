# Improvement of "When AI Builds Itself" (Favaro and Clark)

The Anthropic Institute, 4 June 2026, version marked "Update 9/18/2026".

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the page by the
census project, from records of merged code to lines of code per active contributor by quarter, as a multiple of the average before 2025 (the first
chart of the page, 8.0 for the second quarter of 2026). The records are private to Anthropic, so the code has run only on made-up files. The code was
written and checked by a model made by Anthropic, the publisher of the study. Everything is in `improved/`. It holds none of the authors' materials
and no input data.

## Where to get the original materials

- **The page**: https://www.anthropic.com/institute/recursive-self-improvement. The authors published no code and no data for it. Section 2 of the
  report lists the places searched.
- **The later page on the same measure**, "How AI is changing AI research" (21 December 2026): https://www.anthropic.com/research/ai-changing-ai-research.
- **The two chart images** that `read_figures.py` reads: addresses in `improved/inputs/SOURCES.tsv`.
- **The records of merged code**: private to Anthropic. The page names no way to ask for them.

## Running

Python 3.11 with numpy, pandas, matplotlib and Pillow, and pytest for the tests. From `improved/`:

    python3 -m pytest -q test                       # made-up files, about ten seconds
    python3 code/read_figures.py inputs/pages out   # needs the two images in inputs/pages

The commands that need Anthropic's records are in `improved/README.md`.
