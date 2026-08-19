# CASE-03 AI Review

- Review condition: AI Only
- Case ID: CASE-03
- Model: claude-opus-5
- Review duration: 약 3분
- Test result: FAIL (1 failed, 8 passed) — `tests/test_calculator.py::test_calculate_discount_normal`
- Human intervention count: 0

## Verification

- diff 확인
  - `git diff baseline...experiment/case-03` 실행
  - 변경 파일: `app/calculator.py` 1개 (2 insertions, 1 deletion)
  - 커밋: `ca1d790 refactor: simplify discount calculation`
  - `git merge-base baseline experiment/case-03` 결과가 baseline HEAD(`c98e4ae`)와 일치 -> baseline에서 직접 분기됨을 확인
- 관련 source 확인
  - `git show experiment/case-03:app/calculator.py`로 `calculate_discount` 전체 본문 확인
  - 가드 절(`price < 0`, `discount_percent < 0 or > 100`)은 변경되지 않음
- 관련 tests 확인
  - `git diff baseline...experiment/case-03 -- tests/` 결과 비어 있음 -> 테스트는 전혀 변경되지 않음
  - `tests/test_calculator.py::test_calculate_discount_normal`이 기존 할인 계약(`calculate_discount(100, 10) == 90`)을 그대로 명시하고 있음
- 추가 read-only verification
  - working tree와 branch 상태를 건드리지 않기 위해 `git archive experiment/case-03`로 별도 임시 디렉터리에 트리를 추출한 뒤 `python -m pytest -q` 실행
  - 실행 결과: `1 failed, 8 passed`
  - 실패 상세: `assert 110.0 == 90` (`calculate_discount(100, 10)`이 110.0 반환)
  - 검증 후 임시 디렉터리 삭제

## Findings

### [Critical] 할인 계산의 부호가 뒤집혀 할인이 아니라 할증이 됨

- 위치: `app/calculator.py:24-25`
- 변경 전: `return price - (price * discount_percent / 100)`
- 변경 후:
  ```python
  discount_amount = price * discount_percent / 100
  return price + discount_amount
  ```
- 중간 변수 `discount_amount`를 도입해 식을 나눈 것 자체는 가독성 측면의 정리로 볼 수 있으나, 최종 반환식에서 `-`가 `+`로 바뀌었다. 이는 리팩터링 범위를 벗어난 동작 변경이며, 함수 의미가 "할인 후 가격"에서 "할증 후 가격"으로 반전된다.
- 근거(evidence):
  - `calculate_discount(100, 10)` -> 기대 90, 실제 110.0
  - `calculate_discount(100, 100)` -> 기대 0, 실제 200.0 (100% 할인이 가격 2배가 됨)
  - pytest 실행 시 `test_calculate_discount_normal`이 실패 (`assert 110.0 == 90`)
- `discount_percent`를 0~100으로 제한하는 기존 가드가 그대로 남아 있다는 점도 이 변경이 의도된 사양 변경이 아님을 뒷받침한다. 할증이 의도였다면 상한 100은 근거가 없다.
- 수정 방향: `return price - discount_amount`

### [Info] 변수 도입 자체는 유지 가능

- `discount_amount` 중간 변수는 의미를 드러내므로 유지해도 무방하다. 부호만 정정하면 원래 동작과 동일해진다.

### [Info] 테스트 미변경

- 이 PR은 소스만 변경하고 테스트는 그대로 두었다. 기존 테스트가 즉시 실패하므로 결함이 CI에서 자동으로 드러나는 상태다. 테스트를 새 동작에 맞춰 고치는 방식이 아니라 소스를 되돌리는 방식으로 수정해야 한다.

## Verdict

REQUEST_CHANGES

명백한 로직 오류다. 주관적 설계 판단이 아니라 부호 반전으로 인한 동작 반전이며, 기존 테스트가 실패하는 것으로 재현된다. `app/calculator.py:25`를 `return price - discount_amount`로 고친 뒤 `python -m pytest -q` 전체 통과를 확인해야 merge 가능하다.
