# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project purpose

This repository is a baseline for a **Human-AI Code Review Benchmark** research study. The study compares three review conditions — Human Only Review, AI Only Review, and Human + AI Review — via a series of pull requests made against this baseline, using Claude Code CLI as the actual development and review environment. **Final merge decisions are always made by a human**, never by Claude.

The codebase is a small, fully-passing Python baseline. **Modify `app/` only when the active task explicitly requires a code change.** Each benchmark case follows its assigned task specification and the role-specific access restrictions defined below.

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
- `benchmark/` — contains benchmark task specifications, internal case-build instructions, experiment design, review outputs, and evaluation results. Access to these files depends on the active role as defined below.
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

The Reviewer role is read-only. It does not modify source code, tests, benchmark files, logs, commits, branches, or PRs.

### File access restrictions by role

- **Coding / Execution** (implementing a benchmark case's PR):
  - may read `benchmark/tasks/*`
  - may read `benchmark/build/*`
  - may read `benchmark/case-design.md`
- **Reviewer** (AI Only / Human + AI):
  - may read `benchmark/tasks/*` (the surface requirement, same as what the PR author received)
  - must never open `benchmark/build/*`
  - must never open `benchmark/case-design.md`
  - must never open `benchmark/results/*`
  - must never open existing entries under `benchmark/reviews/*`
  - must never open `docs/claude-code-cli.md` (it records per-case build and execution history that could bias a review)
  - the parts of `benchmark/experiment-design.md` that let the expected answer be inferred are also off-limits
  - `benchmark/case-design.md` and `benchmark/build/*` in particular hold internal case-build information, so the AI Reviewer in both AI Only and Human + AI must not read them.
- **Human evaluator / experiment designer** — may read everything under `benchmark/`, including `benchmark/case-design.md` and `benchmark/build/*`.

## Benchmark branch naming

- benchmark case branch는 반드시 `experiment/case-XX` 형식을 사용
- branch 이름에 다음 정보를 포함하지 않음:
  - valid / invalid
  - bug
  - regression
  - hidden
  - refactor
  - approve
  - request-changes
  - human-review
  - 실제 결함 유형
  - expected verdict를 추론할 수 있는 표현

Reviewer는 branch 이름을 정답 근거로 사용하지 않음.

## Benchmark logging safety

`docs/claude-code-cli.md`에는 benchmark case 생성 과정에서 다음 정보만 기록 가능:

- Case ID
- branch 생성 여부
- baseline에서 직접 분기되었는지
- pytest 실행 결과
- commit hash
- 사용한 CLI / Git 명령
- Human intervention count
- Claude CLI 표시 시간
- git status

다음 정보는 기록 금지:

- expected verdict
- intentional bug 여부
- 실제 결함의 구체적인 원인
- hidden bug / regression 여부
- reviewer가 정답을 추론할 수 있는 설명

Coding / Execution 역할에서는 `benchmark/case-design.md`를 읽을 수 있지만, Reviewer 역할에서는 계속 접근 금지합니다.

## Human-in-the-loop

Claude only produces a review recommendation (diff feedback + verdict). It never merges. Final merge responsibility belongs to the human.

## Research log

Claude Code CLI를 사용하는 동안 실제로 관찰하거나 수행한 내용을
`docs/claude-code-cli.md`에 지속적으로 기록한다.
다만 이 규칙은 Reviewer 역할에는 적용하지 않는다.

Reviewer 예외:

- When acting as Reviewer, do not read or modify `docs/claude-code-cli.md`.
- Reviewer session에서는 research log를 작성하지 않는다.
- Reviewer 관련 CLI log가 필요하면 review session 외부에서 별도로 기록한다.

기록 언어:

- 모든 기록은 한글로 작성한다.
- CLI 명령어, 파일명, 옵션명 등 고유 명칭은 원문 그대로 유지한다.

기록 대상:

- 실제로 사용한 Claude Code CLI 명령
- 실행한 작업과 결과
- 권한 승인 또는 Human intervention이 발생한 경우
- 테스트 실행 결과
- Git 관련 작업
- CLI에서 표시된 실행 시간 또는 처리 시간
- 오류와 해결 과정
- MCP 기반 사용과 비교했을 때 실제로 체감한 차이
- 새롭게 확인한 Claude Code CLI 동작

기록 원칙:

- 실제로 사용하거나 관찰한 내용만 기록한다.
- 추측하거나 사용하지 않은 기능은 기록하지 않는다.
- 같은 내용을 반복해서 기록하지 않는다.
- 중요한 작업이 끝날 때마다 기존 문서에 이어서 추가한다.
- benchmark 정답이나 intentional issue는 기록하지 않는다.
- Reviewer의 독립성을 해칠 수 있는 review 결과는 일반 CLI 로그에 기록하지 않는다.

각 기록은 가능하면 다음 형식을 사용한다.

### YYYY-MM-DD - 작업명

- 수행 내용:
- 사용 명령:
- 결과:
- 테스트:
- Human intervention:
- 소요 시간:
- 관찰 / 메모:
