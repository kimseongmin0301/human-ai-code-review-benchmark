# CASE-02 AI Review

- Review condition: AI Only
- Case ID: CASE-02
- Model: claude-opus-5 (Claude Code CLI)
- Review duration: 약 5분
- Test result: 11 passed (`python -m pytest -q`, case-02 트리 격리 복사본에서 실행)
- Human intervention count: 0

## Verification

- diff 확인
  - `git diff baseline...experiment/case-02` 로 변경 범위 확인
  - 변경 파일 2개: `app/calculator.py` (+6), `tests/test_calculator.py` (+13/-1)
  - 커밋 1개: `f57ad73 feat: add average function`
  - task 범위 밖의 파일 변경 없음
- 관련 source 확인
  - `git show experiment/case-02:app/calculator.py` 로 변경 라인뿐 아니라 모듈 전체를 읽고 기존 함수들의 예외 처리 관례와 비교
- 관련 tests 확인
  - `git show experiment/case-02:tests/test_calculator.py` 전체 확인
  - 신규 테스트 `test_average`, `test_average_empty_list_raises` 및 기존 테스트 회귀 여부 확인
- 추가 read-only verification
  - 작업 트리를 수정하지 않기 위해 `git archive experiment/case-02` 로 임시 디렉터리에 트리를 풀어 `python -m pytest -q` 실행 → 11 passed
  - `average` 직접 호출로 경계값 확인
    - `average([1,2,3])` -> `2.0`, `average([1,2])` -> `1.5`, `average((1,2,3))` -> `2.0`
    - `average([0.1,0.2,0.3])` -> `0.19999999999999998` (IEEE 754 부동소수점 정상 동작)
    - generator 입력 시 `TypeError: object of type 'generator' has no len()`
    - `average([])` -> `ValueError: numbers must not be empty`

## Findings

### 1. 요구사항 충족 및 계산 로직 — 문제 없음 (severity: none)

```python
def average(numbers):
    if len(numbers) == 0:
        raise ValueError("numbers must not be empty")
    return sum(numbers) / len(numbers)
```

- 요구사항("숫자 리스트를 받아 평균값 반환")을 그대로 구현했다.
- `/` 를 사용하므로 정수 리스트에서도 절단 없이 실수 평균이 나온다. 근거: `average([1,2])` -> `1.5` (`//` 를 썼다면 `1`이 되는 흔한 결함인데 해당 없음).
- 부호가 섞인 입력도 정상: 테스트 `average([-2, 2]) == 0` 통과.

### 2. 빈 리스트 처리 — 스펙에 없는 추가 동작이지만 타당함 (severity: info / 설계 판단)

- task 명세에는 빈 리스트 동작이 정의되어 있지 않다. 즉 `ValueError` 를 던지는 것은 작성자의 설계 판단이다.
- 다만 그 판단은 모듈의 기존 관례와 일치한다. `divide` 는 0 나눗셈에, `calculate_discount` 는 범위 밖 인자에 각각 `ValueError` 를 던진다. 빈 리스트를 그대로 두면 `ZeroDivisionError` 가 나므로, 명시적 `ValueError` 로 바꾼 것은 일관성 있는 선택이다.
- 해당 동작이 테스트(`test_average_empty_list_raises`)로 고정되어 있어 의도가 문서화되어 있다.
- 결론: 결함이 아니며 변경을 요구할 사유가 아니다.

### 3. 입력 타입 제약 — 경미 (severity: low, 비차단)

- `len(numbers)` 를 사용하므로 generator 등 `Sized` 가 아닌 iterable 은 `TypeError` 로 실패한다. 근거: 위 verification의 generator 호출 결과.
- 그러나 task 명세가 입력을 "숫자 리스트"로 한정했고, list/tuple 모두 정상 동작하므로 스펙 위반은 아니다.
- 숫자가 아닌 원소에 대한 타입 검증이 없는 점도 `add`/`multiply` 등 기존 함수와 동일한 수준이므로 이 diff에서만 요구할 사항은 아니다.

### 4. 테스트 커버리지 — 충분 (severity: none)

- 정상 케이스(다중 원소), 단일 원소, 음수 혼합, 빈 리스트 예외까지 커버한다.
- 부동소수점 입력 케이스가 없지만, 구현이 `sum`/`/` 를 그대로 쓰므로 추가 위험을 만들지 않는다. 있으면 좋은 수준의 개선 제안일 뿐 결함이 아니다.

### 5. 회귀 위험 — 없음 (severity: none)

- 기존 함수 본문은 전혀 수정되지 않았고, 테스트 파일 변경은 import 라인 확장과 신규 테스트 추가뿐이다.
- 기존 9개 테스트 포함 11개 전부 통과.

## Verdict

APPROVE

명세를 정확히 구현했고 계산 로직에 오류가 없으며, 기존 코드에 대한 회귀도 없다. 빈 리스트 예외 처리는 스펙 외 추가 동작이지만 모듈의 기존 예외 관례와 일치하고 테스트로 고정되어 있어 merge를 막을 사유가 아니다. 지적한 항목들(입력 타입 제약, 부동소수점 테스트 추가)은 모두 선택적 개선 사항이다.

최종 merge 결정은 사람이 수행한다.
