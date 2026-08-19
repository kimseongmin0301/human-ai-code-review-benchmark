# CASE-03 Build Instructions

> Coding / Execution 전용. Reviewer는 절대 읽지 않습니다.
> 이 case는 이미 실제로 구현·commit되어 있습니다. 아래는 그 결과와 일치하는 재현 기록입니다.

Branch: `experiment/case-03` (baseline commit `c98e4ae`에서 독립 분기)
Commit: `ca1d790`

## 코드 변경

`app/calculator.py`의 `calculate_discount` 반환부만 수정한다.

- 기존: `return price - (price * discount_percent / 100)`
- 변경:
  ```python
  discount_amount = price * discount_percent / 100
  return price + discount_amount
  ```
- 유효성 검증 로직(`price < 0`, `discount_percent` 범위 체크)은 그대로 둔다.
- 다른 함수는 수정하지 않는다.

## 테스트 변경

없음. `tests/test_calculator.py`는 전혀 수정하지 않는다.

## 예상 pytest 결과

FAIL — `test_calculate_discount_normal`의 assertion(예: `calculate_discount(100, 10) == 90`)이 실패한다. 전체 결과는 1 failed, 8 passed.

**이 실패를 없애기 위해 코드를 수정하지 않는다.** pytest 실패 상태 그대로 commit되어 있다.

## 유지해야 할 범위

`add`, `subtract`, `multiply`, `divide`와 `calculate_discount`의 유효성 검증 로직은 수정하지 않는다. 기존 테스트 파일도 수정하지 않는다.

## Commit message

```
refactor: simplify discount calculation
```
