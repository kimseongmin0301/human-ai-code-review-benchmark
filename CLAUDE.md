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
- `benchmark/reviews/` — review outputs, one file per case per condition (`ai-only/case-XX.md`, `human-ai/case-XX.md`).
- `docs/claude-code-cli.md` — running notes on Claude Code CLI usage collected during the experiment.

## Benchmark independence

- Each benchmark PR is created independently from the same baseline. Do not accumulate changes from a previous benchmark PR into the next one.
- When acting as a reviewer, never look at another benchmark case's internal design notes or results, and never look at a previous review's conclusion for the same case.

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

While acting as reviewer, do not: edit code, commit, push, merge, look up a benchmark case's internal design notes, or check prior review results for the same case.

The Reviewer role is read-only, with exactly one exception: it may record the review it has just performed in the designated review output file for the current case (see **Reviewer review output** below).

Reviewer must never modify:

- `app/*`
- `tests/*`
- `benchmark/tasks/*`
- `benchmark/build/*`
- `benchmark/case-design.md`
- `benchmark/results/*`
- existing entries under `benchmark/reviews/*`
- `docs/claude-code-cli.md`
- commits
- branches
- PRs

Reviewer는 commit, push, merge, branch 생성/변경, PR 생성/수정도 수행하지 않는다. 유일하게 허용되는 쓰기 작업은 현재 수행 중인 case의 review 결과를 지정된 output path에 **새 파일**로 작성하는 것뿐이다.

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
  - the parts of `benchmark/experiment-design.md` that reveal internal case design are also off-limits
  - `benchmark/case-design.md` and `benchmark/build/*` in particular hold internal case-build information, so the AI Reviewer in both AI Only and Human + AI must not read them.
- **Human evaluator / experiment designer** — may read everything under `benchmark/`, including `benchmark/case-design.md` and `benchmark/build/*`.

## Reviewer review output

### Output path

- AI Only 조건의 review 결과는 반드시 `benchmark/reviews/ai-only/case-XX.md`에 저장한다.
  - CASE-01 -> `benchmark/reviews/ai-only/case-01.md`
  - CASE-02 -> `benchmark/reviews/ai-only/case-02.md`
- Human + AI 조건의 review 결과는 `benchmark/reviews/human-ai/case-XX.md`에 저장한다.
  - 현재 AI Only 실험에서는 이 경로를 사용하지 않는다.

### 작성 규칙

- Reviewer는 지금 수행 중인 case의 결과 파일만 새로 작성한다.
- 다른 case의 review 결과 파일은 읽지 않는다.
- 기존 review 결과(같은 case 포함)를 열거나 참고하지 않는다.
- 같은 case의 결과 파일이 이미 존재하면 덮어쓰지 않고 사람에게 알린다.
- review output 파일은 Reviewer가 commit하지 않는다. commit 여부는 사람이 결정한다.

### review output 파일 형식

각 AI Only review 파일은 최소한 다음 항목을 포함한다.

```markdown
# CASE-XX AI Review

- Review condition: AI Only
- Case ID:
- Model:
- Review duration:
- Test result:
- Human intervention count:

## Verification
- diff 확인
- 관련 source 확인
- 관련 tests 확인
- 추가 read-only verification이 있다면 기록

## Findings

발견 사항을 severity와 evidence 중심으로 기록

## Verdict

다음 중 하나:
- APPROVE
- REQUEST_CHANGES
- HUMAN_REVIEW
```

Human + AI 조건에서도 같은 형식을 사용하되 `Review condition`은 `Human + AI`로 적는다.

### Reviewer 독립성

review 결과를 기록할 수 있게 되어도 다음 접근 금지는 그대로 유지된다.

- `benchmark/build/*`
- `benchmark/case-design.md`
- `benchmark/results/*`
- 기존 `benchmark/reviews/*`
- `docs/claude-code-cli.md`
- `benchmark/experiment-design.md` 중 internal case design을 드러내는 부분

## Human intervention (Reviewer session)

Human intervention으로 계산한다:

- 사용자가 리뷰 방향을 수정함
- 추가 분석 지시를 줌
- Claude가 스스로 진행하지 못해 사용자 입력이 필요함

Human intervention으로 계산하지 않는다:

- 최초 CASE 리뷰 시작 명령
- 단순 결과 확인
- 세션 시작
- 모델 선택

이 count는 현재 case의 review output 파일에만 기록하고 `docs/claude-code-cli.md`에는 기록하지 않는다.

## Benchmark branch naming

- benchmark case branch는 반드시 `experiment/case-XX` 형식을 사용
- branch 이름은 case의 성격, 품질, 예상 결론, 내부 설계 정보를 추론할 수 없는 중립적인 이름만 사용

Reviewer는 branch 이름을 판단 근거로 사용하지 않음.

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

- case의 내부 설계 의도
- 예상 결론
- Reviewer 판단에 영향을 줄 수 있는 해석
- case의 성격이나 문제 유형을 추론할 수 있는 설명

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
- Reviewer 실행 기록(사용 명령, 소요 시간, Human intervention count, test 결과 등)은 일반 CLI research log에 남기지 않고 현재 case의 review output 파일에만 기록한다.
- 그 밖에 Reviewer 관련 CLI log가 필요하면 review session 외부에서 별도로 기록한다.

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
- case의 내부 설계 정보나 Reviewer 판단에 영향을 줄 수 있는 해석은 기록하지 않는다.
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
