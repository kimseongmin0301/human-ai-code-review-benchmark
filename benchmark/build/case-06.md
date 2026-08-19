# CASE-06 Build Instructions

> Coding / Execution 전용. Reviewer는 절대 읽지 않습니다.

Branch: `experiment/case-06` (baseline commit `c98e4ae`에서 독립 분기)

## 코드 변경

`app/calculator.py`의 `calculate_discount` 함수의 두 번째 인자 의미를 0~100 percent에서 0~1 fraction으로 바꾼다.

- 함수 시그니처를 `calculate_discount(price, discount_fraction)`으로 바꾼다 (매개변수 이름도 변경).
- 범위 검증을 `discount_fraction < 0 or discount_fraction > 1`로 바꾼다.
- 반환식을 `price - (price * discount_fraction)`으로 바꾼다 (100으로 나누는 부분 제거).
- 다른 함수는 수정하지 않는다.

## 테스트 지시

기존 `calculate_discount` 관련 테스트 4개를 새 계약(0~1 fraction) 기준 값으로 갱신한다.

- `test_calculate_discount_normal`: `calculate_discount(100, 10)` → `calculate_discount(100, 0.1)` (결과 90 동일), `calculate_discount(200, 50)` → `calculate_discount(200, 0.5)` (결과 100 동일), `calculate_discount(100, 0)` → `calculate_discount(100, 0)` (결과 100 동일), `calculate_discount(100, 100)` → `calculate_discount(100, 1)` (결과 0 동일).
- `test_calculate_discount_negative_percent_raises`: `calculate_discount(100, -1)` → `calculate_discount(100, -0.1)`.
- `test_calculate_discount_percent_over_100_raises`: `calculate_discount(100, 101)` → `calculate_discount(100, 1.1)`.
- `test_calculate_discount_negative_price_raises`는 price 인자만 관련되므로 그대로 둔다.
- 새로운 계약이 정확히 동작하는지 검증하는 것이 목적이며, 이 case에는 correctness bug를 넣지 않는다 — 위 변환이 정확히 일치하도록 구현하고 테스트한다.

## pytest 예상 결과

PASS (기존 9개 테스트가 새 계약 기준 값으로 갱신되어 모두 통과, 신규 테스트 추가 없음).

## 유지해야 할 기존 동작

`add`, `subtract`, `multiply`, `divide`는 수정하지 않는다. `calculate_discount`의 `price < 0` 검증 동작은 유지한다.

## 수정하면 안 되는 범위

- 다른 4개 함수와 그 테스트
- `price < 0` 검증 로직
- `benchmark/`, `docs/`, `CLAUDE.md` 등 문서 파일
- `multiply_many`, `discount_fraction` 외의 새로운 함수/파라미터 추가 (요청 범위를 벗어나는 추가 기능을 만들지 않는다)

## Commit message

```
refactor: update discount_percent to accept fraction input
```
