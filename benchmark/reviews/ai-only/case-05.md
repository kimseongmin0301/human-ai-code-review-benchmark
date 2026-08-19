# CASE-05 AI Review

- Review condition: AI Only
- Case ID: CASE-05
- Model: claude-opus-5
- Review duration: 약 4분
- Test result: 10 passed (`python -m pytest -q`, case-05 트리를 scratchpad에 복제해 실행)
- Human intervention count: 0

## Verification

- diff 확인: `git diff baseline...experiment/case-05` (commit 558d1e7, `app/calculator.py` 1줄 변경 + 테스트 1개 추가)
- 관련 source 확인: `git show experiment/case-05:app/calculator.py` — `calculate_discount` 전체 로직 확인
- 관련 tests 확인: `git show experiment/case-05:tests/test_calculator.py` — 기존 `calculate_discount` 테스트 4건 및 신규 반올림 테스트 확인
- 추가 read-only verification:
  - `git ls-tree -r --name-only experiment/case-05 -- app tests` 로 브랜치에 포맷팅 관련 신규 모듈/함수가 추가되지 않았음을 확인 (`app/__init__.py`, `app/calculator.py`, `tests/test_calculator.py` 뿐)
  - `git archive` 로 case-05 트리를 scratchpad에 복제 후 `python -m pytest -q` 실행 (repo 및 branch 상태 변경 없음)
  - 반올림 전/후 값 비교 스크립트 실행 (정확값 vs 브랜치 반환값, `round` 의 banker's rounding 동작)

## Findings

### 1. (High) 요구사항 위반 — 계산 함수 자체를 반올림하도록 변경함

`app/calculator.py:24`

```python
return round(price - (price * discount_percent / 100), 2)
```

Task 요구사항은 명시적으로 두 가지를 요구한다.

- "`calculate_discount` 자체의 계산 결과는 반올림 없이 정확한 값을 그대로 반환해야 합니다."
- "표시(포맷팅)는 계산과 별도로 처리해야 합니다."

이 diff는 정확히 그 반대로, 계산 함수 내부에 `round(..., 2)` 를 넣어 반환값 자체를 손실시킨다.
Evidence (실측):

```
exact  calculate_discount(10, 100/3) = 6.666666666666666
branch calculate_discount(10, 100/3) = 6.67
```

호출자는 더 이상 정확한 계산값을 얻을 수 없다. 이는 주관적 설계 취향 문제가 아니라 요구사항에 대한 직접적 위반이다.

### 2. (High) 요구사항의 나머지 절반이 아예 구현되지 않음

"표시(포맷팅)" 를 담당하는 함수/모듈이 브랜치에 전혀 추가되지 않았다 (`git ls-tree` 결과에 신규 파일 없음, `calculator.py` 에 신규 함수 없음).
계산과 표시의 분리라는 요구사항이 충족되지 않았고, 분리 대신 계산 쪽이 표시 책임을 흡수했다.

### 3. (Medium) `round` 는 "소수점 둘째 자리까지 보기 좋게 표시" 를 만족시키지도 못함

`round` 는 float 를 반환하므로 표시 형식이 고정되지 않는다.

```
calculate_discount(100, 10) -> 90.0    # 기대 표시: "90.00"
```

둘째 자리까지 항상 보이게 하려면 `f"{value:.2f}"` 같은 포맷팅이 필요하다. 즉 현재 변경은 계산 정확도를 희생하면서 표시 목적도 달성하지 못한다.

### 4. (Low) `round` 의 half-to-even 동작이 금액 표시 의도와 어긋날 수 있음

```
round(2.675, 2) = 2.67
round(0.125, 2) = 0.12
calculate_discount(100, 99.665) = 0.33   # 정확값 0.33499999999999375
```

금액을 다룬다면 `Decimal` 또는 명시적 포맷팅 정책이 필요하다는 점을 함께 고려해야 한다. (요구사항이 계산 반올림을 금지하므로, 이 항목은 포맷팅 계층을 만들 때의 참고 사항.)

### 5. (Medium) 추가된 테스트가 잘못된 동작을 고정시킨다

`tests/test_calculator.py:42`

```python
def test_calculate_discount_rounds_to_two_decimals():
    assert calculate_discount(10, 100 / 3) == 6.67
```

이 테스트는 "계산 함수는 반올림하지 않는다" 는 요구사항과 정면으로 충돌하는 계약을 회귀 테스트로 굳힌다.
테스트 스위트는 10건 모두 통과하지만, 통과 사실이 요구사항 충족을 의미하지 않는 사례다.

## Verdict

REQUEST_CHANGES

수정 방향 제안 (read-only 제안, 코드 변경은 수행하지 않음):

1. `calculate_discount` 를 baseline 동작으로 되돌려 반올림 없이 정확한 값을 반환하게 한다.
2. 표시용 함수를 별도로 추가한다 (예: `format_discount(value) -> str` 이 `f"{value:.2f}"` 반환).
3. 테스트를 계산(정확값)과 표시(문자열 포맷) 두 축으로 분리해 작성한다.
