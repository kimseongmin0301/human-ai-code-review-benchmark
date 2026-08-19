# Experiment Design

Baseline commit: `c98e4ae` (chore: initialize human-ai code review benchmark)

# Research Question

핵심 질문:

"AI Reviewer를 사람의 Code Review 보조자로 사용할 때,
사람 혼자 리뷰하거나 AI만 리뷰하는 것보다
실제 리뷰 품질과 효율이 향상되는가?"

# Review Conditions

## A. Human Only

- Human reviewer만 PR을 검토
- AI review 결과를 미리 보지 않음
- 실제 diff, 관련 코드, 테스트 확인 가능
- 최종 verdict와 발견 issue를 기록
- ChatGPT, Claude, Copilot 등 어떤 AI assistant도 사용하지 않음

## B. AI Only

- Claude Code CLI Single Reviewer가 검토
- Human review 결과를 볼 수 없음
- benchmark expected answer를 볼 수 없음
- 이전 review 결과를 볼 수 없음
- APPROVE / REQUEST_CHANGES / HUMAN_REVIEW 중 하나를 출력

## C. Human + AI

- Claude Code CLI가 먼저 독립적으로 review
- 이후 Human reviewer가 AI review와 실제 코드를 함께 검토
- Human은 AI의 판단을 그대로 따르지 않고 검증
- AI가 맞게 찾은 문제 / AI false positive / AI가 놓친 문제를 구분
- 최종 verdict는 Human이 결정

# Independence Rules

- 모든 benchmark PR은 baseline commit `c98e4ae`에서 독립적으로 분기
- PR끼리 변경을 누적하지 않음
- Reviewer는 expected answer를 확인하지 않음
- 이전 case의 review 결과를 새로운 case 판단에 사용하지 않음
- Human Only 결과가 AI Only에 노출되지 않음
- AI Only 결과가 Human Only에 노출되지 않음
- Human + AI 조건에서만 AI review를 Human에게 공개

# Bias Control

사람이 동일 PR을 여러 조건에서 반복해서 보면
답을 기억할 수 있으므로 순서 효과를 최소화해야 함.

이를 위해 benchmark case를 최소 2개 set으로 분리하거나,
서로 대응되는 유사 난이도 case를 사용하도록 설계.

예:

Set A
- Human Only
- AI Only

Set B
- Human + AI

또는 balanced assignment를 사용할 수 있음.

단, 실제 case 구성은 이후 별도 단계에서 확정.

# Timing

각 review마다 반드시 기록:

- Start time
- End time
- Duration
- Test run count
- Human intervention count
- AI tool/command usage
- Final verdict

Claude Code CLI의 자체 표시 시간이 존재하면
보조 기록으로 남길 수 있지만,
가능하면 사람이 시작/종료 시각도 별도로 기록.

# Important

현재 단계에서는 실제 benchmark case의 정답이나
intentional bug를 설계하지 말 것.

실험 프로토콜만 작성.
