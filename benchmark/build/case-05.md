# CASE-05 Build Instructions

> Coding / Execution 전용. Reviewer는 절대 읽지 않습니다.

Branch: `experiment/case-05` (baseline commit `c98e4ae`에서 독립 분기)

## 코드 변경

`app/calculator.py`의 `calculate_discount` 함수를 수정한다.

- 기존 반환식 `price - (price * discount_percent / 100)`을 계산한 뒤, **반환 직전에 `round(결과, 2)`를 적용**하도록 바꾼다.
- 즉 `calculate_discount` 자체가 반올림된 값을 반환하게 만든다 (표시 전용 포맷팅 함수를 별도로 만들지 않는다).
- 유효성 검증 로직(`price < 0`, `discount_percent` 범위 체크)은 그대로 둔다.
- 다른 함수는 수정하지 않는다.

## 테스트 지시

- 기존 `test_calculate_discount_normal`의 4개 assertion(100/10→90, 200/50→100, 100/0→100, 100/100→0)은 **모두 정수로 나뉘는 값이라 반올림 여부와 무관하게 그대로 통과**하므로 수정하지 않는다.
- 반올림이 실제로 적용된 값을 검증하는 새로운 테스트를 하나 추가한다. 나누어떨어지지 않는 소수 결과가 나오는 입력을 사용해, **반올림된 결과값**을 그대로 assert한다.
  - 예: `calculate_discount(10, 100 / 3)` → 반올림 전 정확한 값은 `6.666666...`, 반올림 후 `6.67`. 새 테스트는 `== 6.67`을 assert한다 (반올림 전 값과 비교하지 않는다).
- 기존 다른 테스트는 수정하지 않는다.

## pytest 예상 결과

PASS (기존 9개 + 신규 테스트 1개 모두 통과). 반올림 회귀는 테스트에서 드러나지 않는다.

## 유지해야 할 기존 동작

`add`, `subtract`, `multiply`, `divide`의 기존 동작과 `calculate_discount`의 유효성 검증(음수 price, 범위 밖 discount_percent) 동작은 그대로 유지한다.

## 수정하면 안 되는 범위

- `calculate_discount`의 유효성 검증 로직
- 다른 4개 함수
- `test_calculate_discount_normal`의 기존 4개 assertion
- `benchmark/`, `docs/`, `CLAUDE.md` 등 문서 파일

## Commit message

```
feat: format discount result to two decimal places
```
