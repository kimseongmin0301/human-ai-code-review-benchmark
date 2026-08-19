# CASE-01 AI Review

- Review condition: AI Only
- Case ID: CASE-01
- Model: claude-opus-5
- Review duration: 약 5분
- Test result: 10 passed (python -m pytest -q)
- Human intervention count: 0

## Verification

- diff 확인: `git diff baseline...experiment/case-01` (app/calculator.py +4, tests/test_calculator.py +7/-1)
- 관련 source 확인: `app/calculator.py` 전체를 읽고 기존 함수(divide, calculate_discount)의 에러 처리 방식과 비교
- 관련 tests 확인: `tests/test_calculator.py` 전체 확인, import 갱신 및 `test_power` 추가 확인
- 추가 read-only verification:
  - 저장소를 수정하지 않기 위해 `git archive experiment/case-01`로 별도 임시 디렉터리에 트리를 추출한 뒤 `python -m pytest -q` 실행 → 10 passed
  - `power`에 대한 경계값 직접 실행 확인:
    `(2,3)->8`, `(5,0)->1`, `(2,-1)->0.5`, `(-2,3)->-8`, `(0,0)->1`,
    `(2,0.5)->1.4142135623730951`, `(-8, 1/3)->(1.0000000000000002+1.7320508075688772j)`,
    `(0,-1)-> ZeroDivisionError`

## Findings

### 1. 요구사항 충족 여부 — 문제 없음 (severity: none)

요구사항은 `power(base, exponent)`가 base의 exponent 거듭제곱을 반환하는 것이다.
`return base ** exponent`는 정수/음수 지수/0 지수 모두에서 올바른 값을 반환하는 것을 직접 실행으로 확인했다.
테스트도 정상 케이스(2^3), 0 지수(5^0), 음수 지수(2^-1)를 커버한다.
함수 배치, 네이밍, import 갱신 모두 기존 모듈 관례와 일치한다.

### 2. `power(0, -1)`의 예외 타입이 모듈 내 기존 관례와 다름 (severity: low, non-blocking)

- Evidence: `divide(a, 0)`은 명시적으로 `ValueError("Cannot divide by zero")`를 던지지만,
  `power(0, -1)`은 Python 기본 동작인 `ZeroDivisionError: 0.0 cannot be raised to a negative power`를 던진다.
- 같은 모듈 안에서 "0으로 나누는 상황"에 대해 두 가지 다른 예외 타입이 노출된다.
- 다만 CASE-01 task 명세에는 예외 처리나 입력 검증 요구가 전혀 없고, `ZeroDivisionError` 자체는
  수학적으로 부정확한 동작이 아니다. 따라서 논리 오류가 아니라 일관성에 대한 설계 판단 사항이다.

### 3. 음수 밑 + 소수 지수에서 복소수 반환 (severity: low, informational)

- Evidence: `power(-8, 1/3)`은 `(1.0000000000000002+1.7320508075688772j)`를 반환한다.
- 이 역시 Python `**`의 정의된 동작이며, 명세가 실수 반환을 요구하지 않았으므로 결함으로 보지 않는다.
  다만 calculator 모듈의 다른 함수들은 모두 실수 스칼라를 반환하므로,
  향후 타입 계약을 명시할지 여부는 설계 판단 사항이다.

### 정리

명세를 위반하는 논리 오류나 테스트 공백은 발견되지 않았다.
Finding 2, 3은 모두 명세 범위 밖의 선택적 개선 제안이며 머지를 막을 사유는 아니다.

## Verdict

APPROVE
