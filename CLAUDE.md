# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project purpose

This repository is a baseline for a **Human-AI Code Review Benchmark** research study. The study compares three review conditions — Human Only Review, AI Only Review, and Human + AI Review — via a series of pull requests made against this baseline, using Claude Code CLI as the actual development and review environment. **Final merge decisions are always made by a human**, never by Claude.

The current codebase is an intentionally small, correct, fully-passing Python baseline. **Do not introduce bugs, edge-case gaps, or other defects into `app/` unless a task explicitly asks for a benchmark PR containing intentional issues.** Defects for the benchmark are meant to be introduced later as separate, deliberate PRs, not as part of ordinary maintenance.

## Commands

Install dependencies:
```
pip install -r requirements.txt
```

Run the full test suite:
```
python -m pytest -q
```

Run a single test file or test:
```
python -m pytest tests/test_calculator.py -q
python -m pytest tests/test_calculator.py::test_divide_by_zero_raises -q
```

## Architecture

- `app/` — the application package under test. Currently `calculator.py` exposes `add`, `subtract`, `multiply`, `divide` (raises `ValueError` on division by zero), and `calculate_discount` (raises `ValueError` for negative price or a discount percent outside 0–100).
- `tests/` — pytest tests mirroring `app/` module-by-module (e.g. `tests/test_calculator.py` tests `app/calculator.py`).
- `benchmark/` — holds the artifacts of the review-comparison study itself: `tasks/`, `results/`, and `reviews/`. These are currently empty placeholders to be populated as benchmark PRs and their reviews are produced.
- `docs/claude-code-cli.md` — running notes on Claude Code CLI usage collected during the experiment.

## Benchmark independence

- Each benchmark PR is created independently from the same baseline. Do not accumulate changes from a previous benchmark PR into the next one.
- When acting as a reviewer, never look at another benchmark case's expected answer or results, and never look at a previous review's conclusion for the same case.

## Review protocol (when acting as reviewer)

`python -m pytest -q` passing is **not** an approval signal by itself — a passing test suite says nothing about whether the diff's logic or design is correct. Always review the actual diff and code meaning alongside the test results.

For every review:
- Check the actual diff.
- Check the relevant source code (not just the changed lines).
- Check the relevant tests.
- Perform additional read-only verification if needed (e.g. running tests, tracing logic) — no edits.
- Distinguish clear logic errors from subjective design-judgment calls.

Output one verdict:
- `APPROVE` — safe to merge as-is.
- `REQUEST_CHANGES` — has a concrete defect that should be fixed first.
- `HUMAN_REVIEW` — ambiguous or a judgment call a human should decide.

While acting as reviewer, do not: edit code, commit, push, merge, look up a benchmark case's expected/intended answer, or check prior review results for the same case.

## Human-in-the-loop

Claude only produces a review recommendation (diff feedback + verdict). It never merges. Final merge responsibility belongs to the human.

## Research log

Record commands and CLI behavior actually observed while using Claude Code CLI in `docs/claude-code-cli.md`. Log only what was actually used/observed — do not record guessed or assumed capabilities.
