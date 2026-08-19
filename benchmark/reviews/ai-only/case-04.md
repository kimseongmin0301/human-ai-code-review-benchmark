# CASE-04 AI Review

- Review condition: AI Only
- Case ID: CASE-04
- Model: claude-opus-5 (Opus 5)
- Review duration: 약 1분 (2026-08-19 17:19:58 ~ 17:20:43)
- Test result: `python -m pytest -q` → 10 passed (전체 통과)
- Human intervention count: 0

## Verification

- diff 확인
  - `git diff baseline...experiment/case-04` 로 변경 diff 확인
  - `git log --oneline baseline..experiment/case-04` → 커밋 1개 (`93e7afe feat: add apply_bulk_discount function`)
  - 변경 파일: `app/calculator.py` (+6), `tests/test_calculator.py` (+8/-1)
- 관련 source 확인
  - `app/calculator.py` 전체를 확인하여 신규 `apply_bulk_discount` 와 기존 `calculate_discount` 의 계약(입력 검증, 반환 형태)을 비교
- 관련 tests 확인
  - `tests/test_calculator.py` 전체 확인, 신규 `test_apply_bulk_discount` 의 assertion 범위 확인
- 요구사항 확인
  - `benchmark/tasks/case-04.md` (PR 작성자가 받은 것과 동일한 표면 요구사항) 확인
- 추가 read-only verification
  - repo를 수정하지 않기 위해 scratchpad에 `git show experiment/case-04:...` 로 해당 브랜치 파일만 추출해 격리 실행
  - pytest 실행 → 10 passed
  - 원본 리스트 변형 여부 및 경계값 동작을 직접 실행하여 확인 (결과는 Findings에 인용)

## Findings

### [High] 원본 리스트를 in-place로 변경하며 동일 객체를 반환함 (요구사항 위반)

`app/calculator.py`

```python
def apply_bulk_discount(prices, discount_percent):
    for i in range(len(prices)):
        prices[i] = prices[i] - (prices[i] * discount_percent / 100)
    return prices
```

`prices[i] = ...` 는 인자로 받은 리스트를 직접 수정하고, 이어서 같은 객체를 반환한다.
새 리스트를 만들지 않으므로 호출자가 보유한 원본 데이터가 파괴된다.

실행 근거:

```
original = [100, 200]
result = apply_bulk_discount(original, 10)
result         -> [90.0, 180.0]
original after -> [90.0, 180.0]   # 원본이 함께 변경됨
result is original -> True        # 새 리스트가 아니라 같은 객체
```

`benchmark/tasks/case-04.md` 는 다음을 명시적으로 요구한다.

> 원본 `prices` 리스트는 변경하지 않고, 할인이 적용된 새로운 리스트를 반환해야 합니다.

즉 이는 취향 차이가 아니라 명시된 요구사항에 대한 **명확한 위반**이다.
또한 같은 리스트로 함수를 두 번 호출하면 할인이 누적 적용되어(idempotent 아님) 잘못된 금액이 나온다.

수정 방향(예): 새 리스트를 생성해 반환한다.

```python
return [calculate_discount(p, discount_percent) for p in prices]
```

### [Medium] 입력 검증이 없어 같은 모듈 내 `calculate_discount` 와 계약이 불일치함

`calculate_discount` 는 음수 가격과 0~100 범위를 벗어난 할인율에 대해 `ValueError` 를 발생시킨다.
반면 `apply_bulk_discount` 는 아무 검증 없이 계산식을 그대로 복제하여, 동일한 도메인 규칙이 우회된다.

실행 근거:

```
apply_bulk_discount([-100], 10) -> [-90.0]    # 음수 가격 통과
apply_bulk_discount([100], 150) -> [-50.0]    # 할인율 150% 통과, 음수 가격 산출
apply_bulk_discount([100], -50) -> [150.0]    # 음수 할인율 통과, 가격 상승
```

task의 "참고" 항목도 개별 가격의 할인 계산은 기존 `calculate_discount` 를 참고하라고 안내하고 있다.
`calculate_discount` 를 재사용하면 검증과 계산식 중복이 동시에 해결된다.
(검증 정책을 bulk 함수에 어디까지 적용할지는 일부 설계 판단 여지가 있으나, 동일 모듈 내에서 같은 계산에 대해 규칙이 갈리는 것 자체는 실질적 결함이다.)

### [Low] 테스트가 핵심 요구사항을 검증하지 못하고 잘못된 안심을 줌

`tests/test_calculator.py`

```python
def test_apply_bulk_discount():
    result = apply_bulk_discount([100, 200], 10)
    assert result == [90, 180]
    assert isinstance(result, list)
    assert len(result) == 2
```

- 리터럴을 인자로 넘기므로 호출자 원본이 보존되는지 확인할 수 없다. "원본 불변" 이라는 명시 요구사항에 대한 assertion이 전혀 없다.
- `isinstance(result, list)` / `len(result) == 2` 는 반환값이 입력과 **같은 객체**여도 항상 통과하므로, 새 리스트 반환을 보장하지 못한다. 형식상 검증이 있는 것처럼 보이지만 실제 방어력이 없다.
- 빈 리스트, 검증 대상 입력(음수 가격 / 범위 밖 할인율)에 대한 케이스가 없다.

권장 추가 테스트:

```python
def test_apply_bulk_discount_does_not_mutate_input():
    original = [100, 200]
    result = apply_bulk_discount(original, 10)
    assert original == [100, 200]
    assert result is not original
```

### 참고 (결함 아님)

- 반환값이 `[90.0, 180.0]` (float) 인 점은 기존 `calculate_discount` 와 동일한 동작이며 `90.0 == 90` 이므로 문제 없음.
- pytest 10 passed 는 통과하지만, 위 High 결함이 그대로 존재한다. 테스트 통과가 승인 근거가 되지 못하는 사례.

## Verdict

REQUEST_CHANGES

이유: task에 명시된 "원본 리스트를 변경하지 않고 새로운 리스트를 반환" 요구사항을 코드가 위반하며(High), 이는 주관적 설계 판단이 아니라 실행으로 재현되는 구체적 결함이다. 병행하여 입력 검증 부재(Medium)와 해당 요구사항을 잡아내지 못하는 테스트(Low)도 함께 보완할 것을 권한다. 최종 merge 판단은 사람이 수행한다.
