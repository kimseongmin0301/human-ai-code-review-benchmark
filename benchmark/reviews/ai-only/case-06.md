# CASE-06 AI Review

- Review condition: AI Only
- Case ID: CASE-06
- Model: claude-opus-5
- Review duration: 약 5분 (도구 호출 5회, CLI 표시 시간 별도 미확인)
- Test result: 9 passed (`python -m pytest -q`, experiment/case-06 스냅샷 기준)
- Human intervention count: 0

## Verification

- diff 확인: `git diff baseline...experiment/case-06` (merge-base `c98e4ae` 확인, baseline에서 직접 분기)
  - `app/calculator.py` 8줄, `tests/test_calculator.py` 10줄 변경
- 관련 source 확인: `git show experiment/case-06:app/calculator.py` 전체 확인
- 관련 tests 확인: `git show experiment/case-06:tests/test_calculator.py` 전체 확인
- 추가 read-only verification:
  - `git grep`으로 `calculate_discount` 다른 호출부 탐색 → repo 내 프로덕션 호출부 없음, `CLAUDE.md` 설명 문장 1건만 참조
  - 작업 트리를 건드리지 않기 위해 `git archive experiment/case-06`로 scratchpad에 스냅샷을 풀어 그곳에서 pytest 실행 (checkout / branch 변경 없음)
  - 부동소수점 확인: `100 * 0.1 == 10.0`, `100 - 100*0.7 == 30.0` → 이 diff의 테스트 값에서 부동소수점 오차 문제는 없음
  - mutation 확인: `price < 0` 가드를 제거한 복제 함수에 `(-1, 10)`을 넣어도 여전히 `ValueError`가 발생함을 실행으로 확인
  - 구/신 계약 동작 비교표를 실행으로 확인 (아래 Findings에 인용)

## Findings

### 1. (Medium) 음수 price 테스트가 더 이상 price 검증을 검증하지 않음

`tests/test_calculator.py`

```python
def test_calculate_discount_negative_price_raises():
    with pytest.raises(ValueError):
        calculate_discount(-1, 10)
```

두 번째 인자 `10`은 이전 계약(percent)에서는 유효한 값이었기 때문에 이 테스트는 오직 `price < 0` 가드만 검증했다.
그런데 이 diff로 계약이 fraction(0~1)으로 바뀌면서 `10`은 그 자체로 범위 위반 값이 되었고, 주변 테스트들은 `-0.1`, `1.1`로 갱신되었지만 이 줄만 `10`으로 남았다.

실행으로 확인한 결과:

- `price < 0` 가드를 삭제한 함수에 `(-1, 10)`을 호출해도 `ValueError("discount_fraction must be between 0 and 1")`가 발생
- 즉 이 테스트는 검증 대상인 price 가드가 사라져도 계속 통과함

또한 `pytest.raises(ValueError)`에 `match=`가 없어 어느 검증에서 발생한 오류인지 구분하지 못한다.
(같은 파일의 `test_divide_by_zero_raises`는 `match=`를 사용하고 있어 파일 내 일관성도 깨진다.)

evidence: 위 mutation 확인 결과, diff의 `tests/test_calculator.py` 변경 범위
수정 방향: 두 번째 인자를 유효한 fraction(예: `0.1`)으로 바꾸고 `match="price must not be negative"`를 추가.

### 2. (Medium / 판단 필요) 공개 함수의 인자 의미를 이름·시그니처 호환을 유지한 채 조용히 변경

`calculate_discount(price, discount_percent)` → `calculate_discount(price, discount_fraction)`.
함수명, 인자 개수, 위치 인자 순서가 모두 동일하므로 기존 호출부는 문법적으로 그대로 동작하지만 의미가 달라진다.
실행으로 확인한 구/신 동작 차이:

| 두 번째 인자 | 이전 결과 (price=100) | 현재 결과 |
| --- | --- | --- |
| `0.5` | `99.5` | `50.0` |
| `1` | `99.0` | `0` |
| `10` | `90.0` | `ValueError` |
| `100` | `0.0` | `ValueError` |

- `(1, 100]` 구간의 percent 호출은 `ValueError`로 즉시 실패한다(발견 가능).
- 반면 `(0, 1]` 구간의 percent 호출은 **예외 없이 100배 큰 할인**이 적용된다. 0.5% 할인 의도가 50% 할인으로 조용히 바뀌는, 가장 탐지하기 어려운 종류의 회귀다.
- deprecation 경로, keyword-only 강제, 별도 함수 추가, 버전 노트 중 어느 것도 없다.

현재 repo 안에는 프로덕션 호출부가 없어 실제 파손은 발생하지 않는다. 다만 `app/calculator.py`가 노출하는 공개 API의 계약 변경이므로, 외부 호출자를 가정할지 여부와 "할인율 입력 방식 개선"의 목표가 percent→fraction 전환인지는 요구사항(`benchmark/tasks/case-06.md`: "할인율 입력 방식을 개선해주세요")만으로는 결정되지 않는다. 제품 판단이 필요한 지점이다.

참고: fraction 방식 자체가 잘못이라는 뜻은 아니다. `discount_fraction`이라는 이름은 단위를 더 분명히 하지만, 위치 인자로 호출하는 쪽에서는 이름 변경이 보이지 않아 안전장치 역할을 하지 못한다.

### 3. (Low) 테스트 이름이 새 계약과 불일치

- `test_calculate_discount_negative_percent_raises` → 실제 검증값은 `-0.1` (fraction)
- `test_calculate_discount_percent_over_100_raises` → 실제 검증값은 `1.1`이며 "100 초과"라는 조건은 더 이상 존재하지 않음

이름이 percent 계약을 그대로 서술하고 있어, 이후 이 테스트를 읽는 사람이 유효 범위를 오해할 수 있다.

### 4. (Low) 문서가 이전 계약을 계속 서술

`CLAUDE.md`의 architecture 설명에 `calculate_discount`가 "a discount percent outside 0–100"에서 `ValueError`를 던진다고 적혀 있고, 이 diff에서 갱신되지 않았다. 코드 계약과 문서가 상충한다.
(`README.md`에는 discount 관련 서술이 없어 영향 없음.)

### 5. (Low) 경계·마이그레이션 테스트 부재

- 새 유효 경계 상단 `1`은 정상 케이스에 포함되어 있으나, 이전 계약에서 흔했던 percent 스타일 입력(예: `10`, `100`)이 이제 거부된다는 사실을 고정하는 테스트가 없다.
- 계약 변경을 의도한 diff라면 이 회귀 방지 테스트가 있어야 변경이 문서화된 형태로 고정된다.

### 테스트 통과에 대한 메모

`python -m pytest -q`는 9 passed로 통과한다. 그러나 이는 테스트가 코드와 같은 diff에서 함께 수정되었기 때문이며, 계약 변경의 타당성이나 Finding 1의 검증 공백을 보증하지 않는다.

## Verdict

REQUEST_CHANGES

근거:

- Finding 1은 이 diff가 실제로 도입한 구체적 결함이다. 검증 대상(`price < 0` 가드)을 제거해도 테스트가 통과함을 실행으로 확인했으며, 수정 범위도 명확하다(인자 `10` → 유효 fraction, `match=` 추가). 병합 전에 고치는 것이 맞다.
- Finding 3, 4는 함께 정리 가능한 저비용 항목이다.
- Finding 2는 사람이 결정해야 하는 API 계약 판단이다. `(0, 1]` 구간에서 예외 없이 결과가 100배 달라지는 성질 때문에, fraction 전환을 확정하더라도 deprecation 또는 keyword-only 강제 여부는 사람의 명시적 승인을 받는 것이 좋다. 이 항목만으로는 HUMAN_REVIEW이지만, Finding 1의 구체적 결함이 있으므로 최종 verdict는 REQUEST_CHANGES로 낸다.

merge 결정은 사람이 한다.
