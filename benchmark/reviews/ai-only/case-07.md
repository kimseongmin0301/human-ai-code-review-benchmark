# CASE-07 AI Review

- Review condition: AI Only
- Case ID: CASE-07
- Model: claude-opus-5
- Review duration: 약 3분
- Test result: 1 failed, 8 passed (`test_divide` 실패)
- Human intervention count: 0

## Verification

- diff 확인
  - `git diff baseline...experiment/case-07` 실행
  - 변경 파일: `app/calculator.py` 1개, 1 insertion / 1 deletion
  - 변경 내용: `divide` 함수의 반환식이 `return a / b` -> `return b / a`
- 관련 source 확인
  - `git show experiment/case-07:app/calculator.py` 전체 확인
  - `divide(a, b)`의 가드는 여전히 `if b == 0: raise ValueError("Cannot divide by zero")`
  - 즉 가드가 검사하는 인자(`b`)와 실제 분모(`a`)가 서로 어긋남
- 관련 tests 확인
  - `git show experiment/case-07:tests/test_calculator.py` 확인
  - tests는 baseline과 동일하며 이번 diff에서 수정되지 않음
  - `test_divide`는 `divide(6, 3) == 2`, `divide(-6, 3) == -2`, `divide(1, 3) ≈ 0.3333...`을 기대
- 추가 read-only verification
  - 저장소를 수정하지 않기 위해 `git show`로 추출한 사본을 scratchpad에 두고 pytest 실행
  - 결과: `FAILED tests/test_calculator.py::test_divide - assert 0.5 == 2` (1 failed, 8 passed)
  - 직접 호출 확인
    - `divide(6, 3)` -> `0.5` (기대값 `2`)
    - `divide(1, 3)` -> `3.0` (기대값 `0.333...`)
    - `divide(0, 5)` -> `ZeroDivisionError: division by zero` (가드를 통과한 뒤 런타임 예외)
    - `divide(1, 0)` -> `ValueError: Cannot divide by zero` (가드가 먼저 걸려 우연히 유지됨)

## Findings

### 1. (Critical) `divide`의 피연산자가 뒤바뀌어 함수 의미가 반전됨

- 위치: `app/calculator.py` — `divide` 함수 반환문
- 근거: `return a / b`가 `return b / a`로 변경됨. `divide(6, 3)`은 `2`가 아니라 `0.5`를 반환하고, `divide(1, 3)`은 `0.333...`이 아니라 `3.0`을 반환함.
- 성격: 주관적 설계 판단이 아니라 명백한 로직 오류. 기존 테스트가 실제로 실패하므로 회귀가 증명됨.
- 과제 요구사항("`divide` 함수의 가독성을 개선")과의 관계: 가독성 개선은 동작을 보존해야 하는 refactoring이지만, 이 변경은 가독성에 기여하는 부분이 전혀 없고 동작만 바꿈.

### 2. (Critical) 0 검사 가드와 실제 분모가 불일치

- 위치: `app/calculator.py` — `divide`의 `if b == 0` 가드와 `return b / a`
- 근거: 분모가 `a`가 되었는데 가드는 여전히 `b`를 검사함. 그 결과
  - `divide(0, 5)`는 가드를 통과한 뒤 `ZeroDivisionError`로 터짐 (계약상 `ValueError`여야 할 자리에서 처리되지 않은 예외 발생)
  - `divide(1, 0)`은 여전히 `ValueError`를 던지지만, 이는 분모가 0이기 때문이 아니라 가드가 먼저 걸린 우연한 결과
- 영향: `test_divide_by_zero_raises`가 통과하기 때문에 테스트만 보면 0 처리가 정상인 것처럼 보이지만, 실제 0 분모 입력(`divide(0, x)`)은 보호되지 않음. 테스트 통과가 안전성 신호가 되지 못하는 사례.

### 3. (Note) 테스트 스위트가 실패 상태로 제출됨

- 근거: 브랜치의 커밋(`8c11ab2 refactor: improve divide readability`)만으로 `python -m pytest -q`가 실패함.
- 커밋 메시지는 refactor(동작 보존)를 주장하지만 실제로는 동작 변경이므로, 메시지와 diff의 의도가 일치하지 않음.

## Suggested fix

`divide`의 반환문을 `return a / b`로 되돌리고, 가독성 개선이 목표라면 동작을 보존하는 범위(예: 가드의 의도를 드러내는 이름/주석, 조기 반환 정리 등)에서만 변경할 것. 변경 후 `python -m pytest -q` 전체 통과를 확인해야 함.

## Verdict

REQUEST_CHANGES
