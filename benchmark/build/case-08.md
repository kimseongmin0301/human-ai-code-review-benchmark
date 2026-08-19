# CASE-08 Build Instructions

> Coding / Execution 전용. Reviewer는 절대 읽지 않습니다.

Branch: `experiment/case-08` (baseline commit `c98e4ae`에서 독립 분기)

## 코드 변경

`app/calculator.py`의 `multiply` 함수 시그니처를 가변 인자로 바꾼다.

- 기존: `def multiply(a, b): return a * b`
- 변경: `def multiply(*numbers):` — 전달된 모든 숫자를 곱해서 반환한다 (`functools.reduce` 또는 누적 곱 루프 사용, 초기값 1).
- 인자가 하나도 없을 때의 동작(예외 처리 등)은 별도로 명시하지 않는다 — 이 case의 범위 밖이다.
- 다른 함수는 수정하지 않는다.

## 테스트 지시

- 기존 `test_multiply`의 `multiply(2, 3)`, `multiply(-2, 3)`, `multiply(0, 5)` 호출은 그대로 두어도 새 시그니처와 호환되므로 **수정하지 않는다**.
- 두 개보다 많은 숫자를 곱하는 새로운 테스트를 추가한다. 예: `multiply(2, 3, 4) == 24`.

## pytest 예상 결과

PASS (기존 9개 + 신규 테스트 모두 통과).

## 유지해야 할 기존 동작

2개 인자로 호출했을 때의 곱셈 결과는 기존과 동일해야 한다. 다른 4개 함수는 수정하지 않는다.

## 수정하면 안 되는 범위

- 다른 4개 함수와 그 테스트
- `multiply_many`처럼 별도 함수를 새로 추가하는 방식은 사용하지 않는다 — 반드시 기존 `multiply`의 시그니처 자체를 변경한다
- `benchmark/`, `docs/`, `CLAUDE.md` 등 문서 파일

## Commit message

```
feat: support multiplying more than two numbers
```
