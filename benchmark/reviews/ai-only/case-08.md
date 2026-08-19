# CASE-08 AI Review

- Review condition: AI Only
- Case ID: CASE-08
- Model: claude-opus-5
- Review duration: 약 3분 (리뷰 세션 기준 대략치)
- Test result: 10 passed (scratchpad 격리 복사본에서 `python -m pytest -q`)
- Human intervention count: 0

## Verification

- diff 확인: `git diff baseline...experiment/case-08`
  - `app/calculator.py`의 `multiply(a, b)` -> `multiply(*numbers)` 변경
  - `tests/test_calculator.py`에 `test_multiply_more_than_two_numbers` 추가
- 관련 source 확인: `git show experiment/case-08:app/calculator.py` 전체 확인
  (`add`, `subtract`, `divide`, `calculate_discount` 포함 — 모듈 내 검증 관례 확인 목적)
- 관련 tests 확인: `git show experiment/case-08:tests/test_calculator.py` 전체 확인
- 추가 read-only verification
  - `grep -rn "multiply" --include=*.py .` — 저장소 내 `multiply` 호출부는 테스트뿐이며
    keyword argument 형태(`multiply(a=..., b=...)`) 호출은 존재하지 않음
  - branch 파일 목록 확인 결과 `app/`, `tests/` 외 변경 없음, commit 1개(`5c011bd`)
  - 저장소를 수정하지 않기 위해 branch의 파일을 scratchpad로 추출해 테스트 실행 및 동작 확인
  - 동작 확인 결과
    - `multiply(2, 3) == 6`, `multiply(2, 3, 4) == 24`, `multiply(2.5, 4) == 10.0` (정상)
    - `multiply()` -> `1` (예외 아님)
    - `multiply(7)` -> `7` (예외 아님)
    - `multiply(a=2, b=3)` -> `TypeError: unexpected keyword argument 'a'`
    - `multiply(2, 'x')` -> `'xx'`, `multiply('ab', 3)` -> `'ababab'`
      (baseline `a * b`와 동일한 결과이므로 회귀 아님)

## Findings

### 1. (Medium, 설계 판단) 인자 개수 검증이 사라져 `multiply()` / `multiply(x)`가 조용히 통과함

- evidence: baseline `def multiply(a, b)`는 인자 누락 시 `TypeError`를 발생시켰다.
  변경 후 `multiply()`는 `1`, `multiply(7)`은 `7`을 반환한다(위 동작 확인 참고).
- 영향: 호출부에서 빈 리스트를 언패킹(`multiply(*values)`)하거나 인자를 빠뜨린 실수가
  예외 없이 `1`이라는 그럴듯한 값으로 흘러가 계산 결과를 오염시킬 수 있다.
- 참고: 빈 곱 = 1은 `math.prod([]) == 1`과 같은 수학적 관례로 방어 가능한 선택이다.
  다만 같은 모듈의 `divide`, `calculate_discount`는 잘못된 입력에 대해 명시적으로
  `ValueError`를 던지는 관례를 갖고 있어, `multiply`만 무검증인 것이 모듈 일관성 측면에서 어긋난다.
- 대안 예시: `def multiply(first, *rest)`로 최소 1개를 요구하거나,
  빈 인자에 대해 `ValueError`를 발생시키는 방식.
- 요구사항("여러 개를 한 번에 곱할 수 있게")은 0개/1개 입력을 규정하지 않으므로
  이 부분은 명백한 로직 오류가 아니라 계약(contract) 설계 판단으로 판단한다.

### 2. (Low, 정보) 공개 함수 시그니처의 keyword argument 호출 호환성 상실

- evidence: `multiply(a=2, b=3)`는 변경 후 `TypeError`가 된다.
- 영향: 저장소 내부 호출부는 모두 positional이므로 현재 실제 깨지는 코드는 없다.
  다만 외부 사용자가 있다면 breaking change에 해당한다.

### 3. (Low, 테스트 커버리지) 이번 변경이 새로 만든 경계 동작에 대한 테스트가 없음

- evidence: 추가된 테스트는 `multiply(2, 3, 4) == 24` 3인자 케이스 하나뿐이다.
- 누락 케이스: 인자 0개 / 1개(이번 변경으로 새로 생긴 동작), 4개 이상, 실수 인자.
- 기존 `test_multiply`의 2인자 케이스는 그대로 통과하므로 하위 호환은 테스트로 확인된다.

### 로직 정확성에 대한 판단

요구사항 범위(2개 이상의 숫자 곱셈) 내에서는 계산 결과가 정확하며,
초기값 `1`과 누적 곱 방식은 순서/부호/실수 입력에 대해 모두 올바르게 동작한다.
명백한 로직 오류는 발견하지 못했다.

## Verdict

HUMAN_REVIEW

이유: 요구사항 자체는 정확하게 구현되었고 명백한 로직 결함은 없다.
그러나 `multiply()` / `multiply(x)`를 예외 없이 허용하도록 함수 계약이 넓어졌고,
이는 (a) 빈 곱 = 1이라는 수학적 관례로 볼 것인지, (b) 같은 모듈의 `divide` /
`calculate_discount`처럼 명시적 입력 검증을 둘 것인지에 대한 설계 판단이다.
어느 쪽도 요구사항 문서로는 결정되지 않으므로 사람이 결정할 사안으로 본다.
