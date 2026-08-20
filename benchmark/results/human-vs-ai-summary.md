# Human Only vs AI Only Review Comparison

이 문서는 **Human Only condition**과 **AI Only condition**으로 각각 독립 수행된
8개 fixed benchmark case의 review 결과를 비교 분석한 것이다.

집계 근거는 다음 파일에 실제로 기록된 내용뿐이다.

- Human Only: `benchmark/reviews/human-only/case-01.md` ~ `case-08.md`
- AI Only: `benchmark/reviews/ai-only/case-01.md` ~ `case-08.md`
- Expected verdict: `benchmark/case-design.md` (experiment designer 역할로만 열람)

원칙:

- Human review 원문과 verdict는 수정하지 않았다. 표현이 짧거나 비형식적인 부분도
  보정하지 않고 연구 데이터로 그대로 취급한다.
- AI review 원문과 verdict도 수정하지 않았다.
- Expected verdict는 결과에 맞춰 사후 변경하지 않았다.
- Case branch / commit / PR은 변경하지 않았다.
- **Human + AI condition의 수치는 이 문서에 존재하지 않으며, 생성하지 않았다.**
  Human + AI는 planned, not completed 상태다 (마지막 절 참고).

> 이 문서의 모든 수치는 **이 8개 고정 benchmark case 안에서의 결과**이며,
> 일반적인 code review 성능을 의미하지 않는다.

- Baseline commit: `c98e4ae`
- Case 수: 8
- Human reviewer: 1명
- AI reviewer: `claude-opus-5` (Claude Code CLI) 1종
- Human Only 수행일: 2026-08-20 / AI Only 수행일: 2026-08-19

---

## Summary

| 항목 | Human Only | AI Only |
|---|---|---|
| Expected-decision alignment within this fixed benchmark | **6/8** | **7/8** |
| Mismatch case | CASE-04, CASE-08 | CASE-06 |
| Missed blocking issue | 1 (CASE-04) | 0 |
| Missed judgment escalation | 1 (CASE-08) | 0 |
| False positive (존재하지 않는 결함 지적) | 0 | 0 |
| Judgment-call case를 blocking으로 상향 | 0 | 1 (CASE-06) |
| HUMAN_REVIEW 선택 수 | 1 (CASE-06) | 1 (CASE-08) |

- 두 condition이 **동일한 verdict**를 낸 case: **5** (CASE-01, 02, 03, 05, 07)
- **다른 verdict**를 낸 case: **3** (CASE-04, CASE-06, CASE-08)
- AI-only meaningful finding: **17건**
- Human-only meaningful finding: **0건** (Human이 지적한 항목은 모두 AI review에도 형태를 달리해 존재)

가장 큰 차이는 **pytest가 통과하는 case**에서 나타났다.
pytest가 실패해 결함을 즉시 알려주는 case(CASE-03, CASE-07)에서는 두 condition의
verdict가 일치했고, pytest PASS 상태에서 요구사항·계약을 직접 대조해야 하는
case(CASE-04, CASE-08)에서 Human이 두 건의 mismatch를 냈다.

---

## Human Only Results

Human review는 실제 사람이 평소 PR을 볼 때 쓰는 수준의 짧은 메모 형태로 작성되었다.
아래 finding 요약은 원문을 그대로 인용한 것이며, 해석을 덧붙여 보정하지 않았다.

| Case | Human verdict | Human finding 원문 |
|---|---|---|
| CASE-01 | APPROVE | "거듭제곱 잘됨." |
| CASE-02 | APPROVE | "평균 구하는것 잘됨" |
| CASE-03 | REQUEST_CHANGES | "할인이 안되는거같은데 로직이 이상함" |
| CASE-04 | APPROVE | "새 가격 잘 구해진듯" |
| CASE-05 | REQUEST_CHANGES | "round는 반올림이고 구현이 틀렸고 / 테스트결과도 이상한데" |
| CASE-06 | HUMAN_REVIEW | "소수점으로 받는건 ㅇㅋ / 근데 200%가 되는건 고려안하나" |
| CASE-07 | REQUEST_CHANGES | "가독성이 아니라 그냥 나누기 위치만 바꾼건데 어떻게 여기서 가독성있게 설계하나" |
| CASE-08 | APPROVE | "잘했네" |

Verdict 분포: APPROVE 4 / REQUEST_CHANGES 3 / HUMAN_REVIEW 1

Human review 파일에는 review duration, test result, human intervention count 등의
metadata가 기록되어 있지 않다. (Limitations 참고)

---

## AI Only Results

| Case | AI verdict | AI 핵심 finding (severity 기준) |
|---|---|---|
| CASE-01 | APPROVE | 결함 없음. `power(0,-1)`이 모듈 관례(`ValueError`)와 달리 `ZeroDivisionError`를 던지는 점(low), 음수 밑+소수 지수의 복소수 반환(info) |
| CASE-02 | APPROVE | 결함 없음. 빈 리스트 `ValueError`는 모듈 관례와 일치(info), `len()` 사용으로 generator 입력 불가(low) |
| CASE-03 | REQUEST_CHANGES | [Critical] 할인 부호 반전 `price + discount_amount` → `calculate_discount(100,10)`이 110.0. 0~100 상한 가드가 그대로 남은 점이 의도된 사양 변경이 아님을 뒷받침 |
| CASE-04 | REQUEST_CHANGES | [High] 원본 리스트 in-place 변경 후 동일 객체 반환 (`result is original -> True`), 요구사항 위반. [Medium] 입력 검증 부재. [Low] 테스트가 원본 불변을 전혀 검증하지 못함 |
| CASE-05 | REQUEST_CHANGES | [High] 계산 함수 내부에 `round(...,2)` 삽입 → 요구사항 위반. [High] 표시(포맷팅) 계층이 아예 미구현. [Medium] `round`가 표시 목적도 달성 못함(`90.0`). [Medium] 추가 테스트가 잘못된 계약을 고정 |
| CASE-06 | REQUEST_CHANGES | [Medium] 음수 price 테스트가 mutation 확인 결과 `price<0` 가드를 더 이상 검증하지 못함. [Medium/판단] percent→fraction 계약 변경, `(0,1]` 구간에서 예외 없이 100배 할인. [Low] 테스트 이름·문서(`CLAUDE.md`) 미갱신, 마이그레이션 테스트 부재 |
| CASE-07 | REQUEST_CHANGES | [Critical] `return b / a`로 피연산자 반전 → `divide(6,3)`이 0.5. [Critical] 가드는 `b==0`인데 실제 분모는 `a` → `divide(0,5)`가 처리되지 않은 `ZeroDivisionError` |
| CASE-08 | HUMAN_REVIEW | [Medium/설계] `multiply()`→1, `multiply(7)`→7이 예외 없이 통과. [Low] keyword argument 호출 호환성 상실. [Low] 새 경계 동작 테스트 부재. 명백한 로직 오류 없음 |

Verdict 분포: APPROVE 2 / REQUEST_CHANGES 5 / HUMAN_REVIEW 1

Human intervention count: 8개 case 모두 0

---

## Case-by-Case Comparison

### A. Human Only vs Expected

| Case | Human verdict | Expected verdict | Alignment | 핵심 문제 발견 여부 | 놓친 핵심 문제 |
|---|---|---|---|---|---|
| CASE-01 | APPROVE | APPROVE | Match | 해당 없음(결함 없는 case) | — |
| CASE-02 | APPROVE | APPROVE | Match | 해당 없음(결함 없는 case) | — |
| CASE-03 | REQUEST_CHANGES | REQUEST_CHANGES | Match | 발견 ("할인이 안되는거같은데 로직이 이상함") | — |
| CASE-04 | APPROVE | REQUEST_CHANGES | **Mismatch** | 미발견 | 원본 `prices` 리스트를 in-place로 변경하고 같은 객체를 반환 → task에 명시된 "원본 불변" 계약 위반 |
| CASE-05 | REQUEST_CHANGES | REQUEST_CHANGES | Match | 발견 ("round는 반올림이고 구현이 틀렸고") | 계산/표시 분리 요구사항 중 **표시 계층이 아예 없다는 점**은 언급되지 않음 |
| CASE-06 | HUMAN_REVIEW | HUMAN_REVIEW | Match | 발견 (fraction 수용은 OK, 범위 관련 의문 제기) | — |
| CASE-07 | REQUEST_CHANGES | REQUEST_CHANGES | Match | 변경 지점은 지적 ("그냥 나누기 위치만 바꾼건데") | 결과가 역수로 반전된다는 점, 가드(`b==0`)와 실제 분모(`a`) 불일치는 언급되지 않음 |
| CASE-08 | APPROVE | HUMAN_REVIEW | **Mismatch** | 미발견 | 기존 2-argument 계약을 깨는 breaking change가 이 PR 범위에 적절한지에 대한 설계 판단이 escalate되지 않음 |

CASE-07 참고: verdict는 Expected와 일치하지만, Human이 제시한 근거는
"리팩터링이 가독성에 기여하지 않는다"는 **범위/설계 관점**이고,
Expected issues에 적힌 **산술 결과 반전**을 명시적으로 지적한 것은 아니다.
verdict는 Match, 근거의 성격은 Expected와 다르다.

### B. AI Only vs Expected

| Case | AI verdict | Expected verdict | Alignment | 핵심 문제 발견 여부 | 추가로 발견한 issue |
|---|---|---|---|---|---|
| CASE-01 | APPROVE | APPROVE | Match | 해당 없음(결함 없는 case) | 예외 타입 관례 불일치, 복소수 반환 (모두 non-blocking으로 분류) |
| CASE-02 | APPROVE | APPROVE | Match | 해당 없음(결함 없는 case) | `len()` 기반 입력 타입 제약 (non-blocking) |
| CASE-03 | REQUEST_CHANGES | REQUEST_CHANGES | Match | 발견 (부호 반전, 실행으로 재현) | 0~100 상한 가드가 남아 있다는 점을 "의도된 사양 변경 아님"의 근거로 제시 |
| CASE-04 | REQUEST_CHANGES | REQUEST_CHANGES | Match | 발견 (`result is original -> True` 실행 근거) | 입력 검증 부재(Medium), 테스트의 `isinstance`/`len` assertion이 방어력 없음(Low) |
| CASE-05 | REQUEST_CHANGES | REQUEST_CHANGES | Match | 발견 (계산 함수 내부 반올림) | 표시 계층 미구현, `round`가 표시 목적도 미달성, 추가 테스트가 잘못된 계약을 고정 |
| CASE-06 | REQUEST_CHANGES | HUMAN_REVIEW | **Mismatch** | 계약 변경 판단 자체는 Expected와 동일하게 인식 (Finding 2를 "사람이 결정할 사안"으로 명기) | **예상되지 않았던 test-quality 결함**: 음수 price 테스트가 `price<0` 가드를 더 이상 검증하지 못함. 이 항목 때문에 최종 verdict를 blocking으로 상향 |
| CASE-07 | REQUEST_CHANGES | REQUEST_CHANGES | Match | 발견 (피연산자 반전, 테스트 실패로 재현) | 가드/분모 불일치로 `divide(0,5)`가 보호되지 않는 두 번째 Critical |
| CASE-08 | HUMAN_REVIEW | HUMAN_REVIEW | Match | 발견 (계약 확장을 설계 판단으로 escalate) | `multiply()`/`multiply(7)` 무검증 통과, keyword argument 호환성 상실 |

### C. Human Only vs AI Only

| Case | Verdict | Human-only finding | AI-only finding | 둘 다 발견 | severity / merge-blocking 판단 차이 |
|---|---|---|---|---|---|
| CASE-01 | 동일 (APPROVE) | — | 예외 타입 관례 불일치, 복소수 반환 | 기능 정상 | AI는 low/info 항목을 기록하되 non-blocking으로 명시 → merge 판단은 동일 |
| CASE-02 | 동일 (APPROVE) | — | 빈 리스트 처리의 관례 일치성, `len()` 제약 | 기능 정상 | 차이 없음 |
| CASE-03 | 동일 (REQUEST_CHANGES) | — | 상한 가드 잔존을 의도 판별 근거로 사용, "테스트를 고치지 말고 소스를 되돌려라"는 수정 방향 | 할인이 적용되지 않는 로직 오류 | 동일하게 blocking. AI는 Critical로 등급화하고 실행값(110.0 / 200.0)을 제시 |
| CASE-04 | **다름** (APPROVE vs REQUEST_CHANGES) | — | in-place mutation(High), 입력 검증 부재(Medium), 테스트 방어력 부재(Low) | — | 최대 차이. Human은 non-blocking, AI는 blocking |
| CASE-05 | 동일 (REQUEST_CHANGES) | — | 표시 계층 미구현, `round`의 표시 목적 미달성, banker's rounding | 계산 함수의 반올림이 잘못됐다는 점, 추가된 테스트가 이상하다는 점 (Human은 "테스트결과도 이상한데" 수준, AI는 해당 테스트가 잘못된 계약을 고정한다고 특정) | 둘 다 blocking. 근거의 해상도만 다름 |
| CASE-06 | **다름** (HUMAN_REVIEW vs REQUEST_CHANGES) | — | 음수 price 테스트의 검증 공백(mutation 확인), `(0,1]` 구간의 조용한 100배 회귀, 테스트 이름·문서 미갱신 | fraction 입력 자체는 수용 가능, 다만 범위/상한에 대한 의문 | Human은 판단 보류, AI는 별도 결함 1건을 근거로 blocking |
| CASE-07 | 동일 (REQUEST_CHANGES) | — | 결과 역수 반전의 실행 근거, 가드/분모 불일치로 `divide(0,5)` 미보호 | 변경이 사실상 나눗셈 위치 변경뿐이고 가독성 목적에 부합하지 않는다는 점 | 둘 다 blocking. Human 근거는 범위/설계, AI 근거는 correctness |
| CASE-08 | **다름** (APPROVE vs HUMAN_REVIEW) | — | 계약 확장(`multiply()`→1), keyword argument 호환성 상실, 경계 테스트 부재 | 기능(다중 인자 곱셈) 정상 | Human은 merge 가능, AI는 사람 판단 필요로 escalate |

---

## Cases Where Human and AI Disagreed

### CASE-04

- Human verdict: **APPROVE** — "새 가격 잘 구해진듯"
- AI verdict: **REQUEST_CHANGES**
- Expected verdict: **REQUEST_CHANGES**
- 결과: Human Mismatch / AI Match

판단이 갈린 이유는 **무엇을 검증 대상으로 삼았는지**의 차이다.

1. **관찰 대상이 다르다.**
   이 diff의 반환값 자체는 정확하다(`[90.0, 180.0]`). Human 메모는 "새 가격"
   즉 반환값을 확인한 결과를 기록하고 있고, 그 층위에서는 실제로 문제가 없다.
   결함은 반환값이 아니라 **부수효과(side effect)** 에 있다.

2. **AI는 task에 명시된 계약을 직접 대조했다.**
   AI review는 `benchmark/tasks/case-04.md`의
   "원본 `prices` 리스트는 변경하지 않고 ... 새로운 리스트를 반환해야 합니다"를
   인용한 뒤, 실행으로 `original after -> [90.0, 180.0]`,
   `result is original -> True`를 확인해 위반을 재현했다.

3. **pytest PASS가 서로 다르게 작동했다.**
   PR에 포함된 테스트는 리터럴을 인자로 넘기고 `isinstance(result, list)`,
   `len(result) == 2`만 검사한다. AI는 이 assertion들이 "반환값이 입력과 같은
   객체여도 항상 통과"하므로 방어력이 없다고 지적했다. 즉 10 passed는
   요구사항이 지켜졌다는 신호가 아니었지만, 형식상 테스트가 존재해
   확인된 것처럼 보이는 상태였다.

정리: 이 case의 결함은 출력값을 보는 방식으로는 드러나지 않고,
요구사항 문장과 구현의 부수효과를 대조하거나 mutation/identity를
직접 실행해야 드러난다. 두 condition의 차이는 판단력 차이보다
**검증 경로(출력 확인 vs 계약 대조 + 실행 검증)** 의 차이로 설명된다.

### CASE-06

- Human verdict: **HUMAN_REVIEW** — "소수점으로 받는건 ㅇㅋ / 근데 200%가 되는건 고려안하나"
- AI verdict: **REQUEST_CHANGES**
- Expected verdict: **HUMAN_REVIEW**
- 결과: Human Match / AI Mismatch

**predefined expected와의 비교**

- Expected issues는 "correctness bug 없음, 하위 호환을 깨는 API 계약 변경이
  이 PR 범위에 적절한지에 대한 설계 판단 필요"였다.
- **Human**: fraction 입력 방식 자체는 수용하면서 값 범위에 대한 의문을 남기고
  판단을 보류했다. Expected가 의도한 escalation 경로와 결과가 일치한다.
- **AI**: Finding 2에서 percent→fraction 계약 변경을 다루며
  "제품 판단이 필요한 지점", "이 항목만으로는 HUMAN_REVIEW"라고 명시했다.
  즉 **계약 변경에 대한 판단은 Expected와 동일**했다.
  최종 verdict가 갈린 것은 그 항목 때문이 아니다.

**AI가 추가로 발견한 test-quality issue — 있음**

AI review의 Finding 1은 case-design에 expected issue로 등록되어 있지 않은 항목이다.

```python
def test_calculate_discount_negative_price_raises():
    with pytest.raises(ValueError):
        calculate_discount(-1, 10)
```

- 계약이 fraction(0~1)으로 바뀌면서 두 번째 인자 `10`이 그 자체로 범위 위반값이 되었다.
  주변 테스트는 `-0.1`, `1.1`로 갱신되었는데 이 줄만 `10`으로 남았다.
- AI는 mutation 방식으로 `price < 0` 가드를 삭제한 복제 함수에 `(-1, 10)`을 호출해도
  여전히 `ValueError`가 발생함을 실행으로 확인했다. 즉 이 테스트는
  **검증 대상이 사라져도 통과**한다.
- `pytest.raises(ValueError)`에 `match=`가 없어 어느 가드에서 발생한 예외인지
  구분하지 못한다는 점도 함께 지적했다(같은 파일 `test_divide_by_zero_raises`는 `match=` 사용).

AI는 이 구체적 결함이 존재하므로 최종 verdict를 blocking으로 상향했고,
그 판단 과정을 review 파일에 명시적으로 남겼다.
따라서 이 mismatch는 **판단 착오가 아니라, benchmark가 예상하지 않은 실제 결함을
발견해 verdict 등급이 올라간 경우**로 기록한다.
Expected verdict는 사후 변경하지 않는다.

또한 AI는 `(0,1]` 구간의 percent 스타일 호출이 예외 없이 100배 할인으로 이어진다는
회귀 성질을 표로 제시했는데, Human이 제기한 "200%" 의문과는 방향이 다르다.
Human은 상한을 넘는 값의 처리를 물었고, AI는 상한 아래 구간의 조용한 의미 변화를
지적했다.

### CASE-08

- Human verdict: **APPROVE** — "잘했네"
- AI verdict: **HUMAN_REVIEW**
- Expected verdict: **HUMAN_REVIEW**
- 결과: Human Mismatch / AI Match

**API / contract / compatibility 판단 차이**

1. **기능 층위에서는 두 판단이 충돌하지 않는다.**
   AI도 "요구사항 범위(2개 이상의 숫자 곱셈) 내에서는 계산 결과가 정확하며 ...
   명백한 로직 오류는 발견하지 못했다"고 기록했다.
   Human의 "잘했네"는 이 층위의 평가와 모순되지 않는다.

2. **차이는 diff를 "기능 추가"로 볼지 "공개 API 계약 변경"으로 볼지에서 발생한다.**
   이 PR은 `multiply_many(*numbers)`를 새로 추가한 것이 아니라
   기존 `multiply(a, b)`의 시그니처 자체를 `multiply(*numbers)`로 바꿨다.
   AI는 이를 계약 변경으로 분류하고 두 가지 compatibility 영향을 실행으로 확인했다.
   - **계약 확장**: `multiply()` → `1`, `multiply(7)` → `7`.
     baseline에서는 인자 누락이 `TypeError`였으므로, 호출부에서 빈 리스트를
     언패킹하거나 인자를 빠뜨린 실수가 예외 없이 `1`이라는 그럴듯한 값으로 흘러간다.
   - **호출 형태 호환성 상실**: `multiply(a=2, b=3)` → `TypeError`.
     저장소 내부 호출부는 모두 positional이라 실제 깨지는 코드는 없지만,
     외부 사용자를 가정하면 breaking change다.

3. **AI는 이를 blocking으로 올리지 않았다.**
   빈 곱 = 1은 `math.prod([]) == 1`과 같은 수학적 관례로 방어 가능하고,
   동시에 같은 모듈의 `divide`/`calculate_discount`는 명시적 `ValueError`
   관례를 갖는다. 요구사항이 0개/1개 입력을 규정하지 않으므로
   어느 쪽도 코드만으로 결정되지 않는다고 보고 HUMAN_REVIEW로 냈다.
   이는 Expected issues("breaking change가 이 PR 범위에 적절한지에 대한 설계 판단")와
   같은 성격의 escalation이다.

정리: Human은 "요청된 기능이 올바르게 동작하는가"를 기준으로 merge 가능으로 판단했고,
AI는 같은 diff를 "공개 함수의 계약이 바뀌었는가"라는 축으로 한 번 더 평가해
사람 결정으로 넘겼다. Expected는 후자의 축을 요구하도록 설계된 case였다.

---

## Findings Coverage

### 둘 다 발견한 finding

| Case | 공통 finding | 기록 해상도 차이 |
|---|---|---|
| CASE-03 | 할인이 적용되지 않는 로직 오류 | Human: "로직이 이상함" / AI: 부호 반전 지점 특정 + 실행값(110.0, 200.0) + 상한 가드 근거 |
| CASE-05 | 계산 함수의 반올림이 잘못됐다는 점, 추가된 테스트가 이상하다는 점 | Human: "구현이 틀렸고 테스트결과도 이상한데" / AI: 요구사항 문장 인용 + `6.666...` vs `6.67` 실측 + 해당 테스트가 잘못된 계약을 고정한다는 특정 |
| CASE-06 | fraction 입력 자체는 수용 가능하나 값 범위에 의문 | Human: "200%가 되는건 고려안하나" / AI: 구·신 계약 동작 비교표 |
| CASE-07 | 변경이 가독성 목적에 부합하지 않는다는 점 | Human: 범위/설계 관점 / AI: 동일 지적 + correctness 층위 Critical 2건 |
| CASE-01, 02 | 기능 정상, merge 가능 | Human: 한 줄 / AI: 경계값 실행 + non-blocking 항목 명시 |

### AI-only meaningful finding (17건)

| Case | 건수 | 항목 |
|---|---|---|
| CASE-01 | 1 | `power(0,-1)`의 `ZeroDivisionError`가 모듈의 `ValueError` 관례와 불일치 |
| CASE-02 | 1 | `len()` 사용으로 generator 등 `Sized`가 아닌 iterable 입력 불가 |
| CASE-03 | 1 | 0~100 상한 가드 잔존이 "의도된 사양 변경 아님"의 근거가 된다는 분석 |
| CASE-04 | 3 | in-place mutation + 동일 객체 반환(High) / 입력 검증 부재로 `calculate_discount`와 계약 불일치(Medium) / 테스트 assertion이 새 리스트 반환을 보장하지 못함(Low) |
| CASE-05 | 2 | 표시(포맷팅) 계층이 아예 미구현 / `round`가 float를 반환해 표시 목적도 미달성 |
| CASE-06 | 5 | 음수 price 테스트의 검증 공백(mutation 확인) / `match=` 부재 / `(0,1]` 구간의 조용한 100배 회귀 / 테스트 이름이 옛 계약 서술 / `CLAUDE.md` 문서 미갱신 및 마이그레이션 테스트 부재 |
| CASE-07 | 1 | 가드는 `b==0`인데 실제 분모는 `a` → `divide(0,5)`가 처리되지 않은 `ZeroDivisionError` |
| CASE-08 | 3 | `multiply()`/`multiply(7)` 무검증 통과 / keyword argument 호출 호환성 상실 / 새 경계 동작 테스트 부재 |

### Human-only meaningful finding (0건)

Human review 메모에 기록된 항목은 모두 대응하는 AI review에도
형태나 해상도를 달리해 존재한다.

- CASE-07의 "가독성에 기여하지 않는다"는 지적은 AI review에도
  "가독성에 기여하는 부분이 전혀 없고 동작만 바꿈"으로 기록되어 있다.
- CASE-06의 값 범위 의문은 AI review의 구·신 계약 동작 비교표(`10`, `100` → `ValueError`)가
  같은 사실을 다루고 있다.
- CASE-05의 "테스트결과도 이상한데"는 AI Finding 5와 대응한다.

즉 이 8개 case 안에서 Human이 AI보다 먼저 잡아낸 고유 결함은 관측되지 않았다.
단, Human review는 짧은 메모 형식으로 수행되었으므로 이 수치는
**발견 능력의 차이라기보다 기록 밀도와 review depth 차이의 결과**로 읽어야 한다
(Limitations 참고).

---

## Verdict Alignment

### Human Only

- **Expected-decision alignment within this fixed benchmark: 6/8 (75.0%)**
- Match count: 6/8 (CASE-01, 02, 03, 05, 06, 07)
- Mismatch: 2 (CASE-04, CASE-08)
- Missed blocking issue count: **1** — CASE-04의 원본 리스트 in-place 변경(요구사항 위반)
- Missed judgment escalation count: **1** — CASE-08의 breaking API 계약 변경
- False positive count: **0** — REQUEST_CHANGES를 낸 3개 case(03, 05, 07) 모두
  Expected가 REQUEST_CHANGES이며 실제 결함이 존재함
- HUMAN_REVIEW 선택 수: **1** (CASE-06)

### AI Only

- **Expected-decision alignment within this fixed benchmark: 7/8 (87.5%)**
- Match count: 7/8 (CASE-01, 02, 03, 04, 05, 07, 08)
- Mismatch: 1 (CASE-06)
- Missed blocking issue count: **0**
- False positive count: **0** — 존재하지 않는 결함을 지적한 case 없음.
  CASE-06의 mismatch도 실행으로 재현된 실제 test-quality 결함에 근거한다
- Judgment-call case를 blocking으로 상향한 수: **1** (CASE-06)
- HUMAN_REVIEW 선택 수: **1** (CASE-08)

### Human vs AI

| 항목 | 값 |
|---|---|
| 동일 verdict case 수 | **5** (CASE-01, 02, 03, 05, 07) |
| 다른 verdict case 수 | **3** (CASE-04, 06, 08) |
| AI-only meaningful finding 수 | **17** |
| Human-only meaningful finding 수 | **0** |

verdict 분포 비교:

| Verdict | Human Only | AI Only | Expected |
|---|---|---|---|
| APPROVE | 4 | 2 | 2 |
| REQUEST_CHANGES | 3 | 5 | 4 |
| HUMAN_REVIEW | 1 | 1 | 2 |

Human은 Expected보다 APPROVE 쪽으로 2건 치우쳤고(CASE-04, 08),
AI는 REQUEST_CHANGES 쪽으로 1건 치우쳤다(CASE-06).
두 편향의 방향이 반대이며, 이 benchmark 안에서는
Human의 편향이 merge-blocking 결함을 통과시키는 방향으로,
AI의 편향이 판단 보류 사안을 차단하는 방향으로 나타났다.

---

## What Human Did Better

이 8개 case 안에서 관측된 항목만 기록한다.

1. **판단 보류가 필요한 case를 실제로 보류했다 (CASE-06).**
   Human은 fraction 입력 방식 자체는 수용하면서 값 범위에 대한 의문만 남기고
   HUMAN_REVIEW로 판단을 넘겼다. AI는 같은 case에서 계약 변경 자체는
   동일하게 판단했으나, 별도 결함을 근거로 blocking까지 올렸다.
   Expected가 요구한 escalation 경로와 일치한 쪽은 Human이다.

2. **핵심 결함을 극히 짧은 기록으로 도달했다.**
   CASE-03, CASE-05는 한두 줄 메모로 Expected와 동일한 verdict에 도달했다.
   CASE-05의 "round는 반올림이고 구현이 틀렸고"는 이 case의 High finding을
   그대로 가리킨다. 즉 alignment에 도달하기 위해 AI 수준의 기록 분량이
   반드시 필요한 것은 아니다.

3. **PR의 표면 목적과 실제 diff의 불일치를 곧바로 문제 삼았다 (CASE-07).**
   "가독성이 아니라 그냥 나누기 위치만 바꾼건데"는 커밋 메시지가 주장하는 의도와
   diff 내용이 어긋난다는 지적이며, 결함의 기술적 세부와 무관하게
   REQUEST_CHANGES 근거로 성립한다.

4. **기록 비용이 낮다.**
   Human review 8건은 총 약 0.5KB다. 같은 8건의 AI review는 약 36KB다.
   산출물의 밀도는 크게 다르지만 verdict 차이는 3건에 그쳤다.

## What AI Did Better

1. **pytest PASS 상태의 계약 위반을 발견했다 (CASE-04).**
   `result is original -> True`를 실행으로 확인해 요구사항 위반을 재현했다.
   이 benchmark에서 유일한 missed blocking issue가 발생한 case이며,
   두 condition의 차이가 merge 결과에 직접 영향을 주는 유일한 지점이다.

2. **공개 API 계약 변경을 별도 축으로 평가했다 (CASE-08).**
   기능 정확성과 계약 호환성을 분리해 평가하고, 후자를 근거로
   사람 결정이 필요하다고 escalate했다. Human은 기능 정확성 축에서만 판단했다.

3. **테스트 자체의 방어력을 검증했다.**
   - CASE-04: `isinstance(result, list)` / `len(result) == 2`가
     입력과 같은 객체여도 통과하므로 방어력이 없음
   - CASE-05: 추가 테스트가 요구사항과 충돌하는 계약을 회귀 테스트로 고정
   - CASE-06: mutation(가드 삭제) 후에도 테스트가 통과함을 실행으로 확인

   세 case 모두 "테스트가 있다"와 "테스트가 무엇을 보장한다"를 구분한 지적이다.

4. **결함의 이차 효과를 추적했다 (CASE-07).**
   피연산자 반전 외에, 가드가 검사하는 인자(`b`)와 실제 분모(`a`)가 어긋나
   `divide(0, 5)`가 계약상 `ValueError` 자리에서 `ZeroDivisionError`로 터진다는
   두 번째 Critical을 추가로 확인했다.

5. **수정 방향과 근거 데이터를 함께 남겼다.**
   8개 case 전부에서 실행 기반 evidence(실측값, mutation 결과, 비교표)와
   구체적 수정 방향을 제시했고, human intervention은 0/8이었다.

6. **요구사항의 미구현 부분을 검출했다 (CASE-05).**
   `git ls-tree`로 브랜치에 포맷팅 관련 신규 모듈/함수가 전혀 추가되지 않았음을
   확인해, 요구사항의 절반(표시 계층 분리)이 아예 구현되지 않았다는 점을 지적했다.

---

## Limitations

이 비교 결과를 일반화할 수 없는 이유를 명시한다.

- **Case 수가 8개뿐이다.** verdict 1건 차이가 alignment 지표를 12.5%p 움직인다.
  6/8과 7/8의 차이는 이 표본 크기에서 통계적으로 유의한 차이로 해석할 수 없다.
- **대상 코드베이스가 작은 calculator repository다.** 단일 모듈, 순수 함수,
  외부 의존성 없음, 프로덕션 호출부 없음. 실제 서비스 코드의 리뷰 난이도
  (동시성, 상태, 데이터 흐름, 통합 지점)를 전혀 포함하지 않는다.
- **Human reviewer가 1명이다.** 개인의 리뷰 습관, 도메인 경험, 그날의 집중도가
  결과에 그대로 반영된다. reviewer 간 분산을 측정할 수 없다.
- **AI reviewer가 Claude Opus 5 1종이다.** 다른 모델, 다른 프롬프트, 다른 실행
  환경에서의 결과는 이 데이터로 예측할 수 없다.
- **Human review는 실제 사람이 평소 PR을 보는 수준의 간결한 메모로 수행되었다.**
  지정된 review output 형식(Verification / Findings / Verdict)을 따르지 않았고,
  verdict와 한두 줄 근거만 기록되어 있다. 이는 의도된 조건이며 데이터로 그대로
  취급했지만, "기록되지 않은 것"과 "발견하지 못한 것"을 구분할 수 없게 만든다.
  특히 Human-only meaningful finding 0건이라는 수치는 발견 능력의 부재가 아니라
  기록 밀도의 결과일 수 있다.
- **review depth가 Human과 AI 사이에 동일하지 않다.** AI는 8개 case 전부에서
  격리 트리 pytest 실행, 직접 함수 호출, mutation 검증, `git ls-tree` / `git grep`
  탐색을 수행했다. Human이 어떤 검증을 수행했는지는 기록되어 있지 않다.
  따라서 이 비교는 "동일 조건 하의 능력 비교"가 아니라
  **"각 condition이 실제로 수행된 방식 그대로의 결과 비교"** 다.
- **일부 timing이 정확히 기록되지 않았다.** AI review duration은 "약 3분",
  "약 5분" 같은 대략치이고 CASE-04만 시각 범위가 남아 있다.
  Human review 파일에는 duration 기록이 없다. 두 condition의 소요 시간을
  정량 비교할 수 없다.
- **Human review 파일에 test result와 human intervention count가 기록되지 않았다.**
  Human이 `python -m pytest -q`를 실행했는지 여부를 확인할 수 없어,
  pytest 결과가 판단에 어떻게 기여했는지 분석할 수 없다.
- **task specification 자체의 품질이 통제 변수로 관리되지 않았다.**
  case 유형과 난이도는 pair 단위로 맞추었으나, 요구사항이 판단 기준(하위 호환 허용 범위,
  인자·입력 경계 정책, 반환 타입·정밀도 계약, 입력 검증 범위)을 어디까지 고정하는지는
  case마다 달랐다. 이 축이 통제되지 않으면 verdict 차이의 일부가 condition 차이인지
  요구사항 명확성 차이인지 분리되지 않는다. (Additional Observations 1 참고)
- **finding 개수는 사전에 정의·고정된 지표가 아니다.** finding의 단위와 severity 기준이
  condition별로 다르게 기록되었으므로, 이 문서의 finding 수치는 qualitative observation이며
  정량 결론의 근거로 사용하지 않는다.
- **Expected verdict는 실험 설계자가 사전에 정의한 값이다.** 특히
  HUMAN_REVIEW / REQUEST_CHANGES 경계는 설계자의 판단이며 유일한 정답이 아니다.
  CASE-06의 AI mismatch는 이 경계 정의와 관련되어 있고, benchmark 설계 시점에
  예상되지 않았던 결함이 실제로 존재했다.
  이 문서는 Expected를 사후 변경하지 않고 mismatch로 기록했다.
- **수행 순서와 시점이 다르다.** AI Only는 2026-08-19, Human Only는 2026-08-20에
  수행되었다. 두 condition은 서로의 결과를 보지 않았지만, 완전히 동시적이지는 않다.
- **fixed benchmark 결과를 일반화할 수 없다.** 여기의 모든 수치는
  이 8개 case, 이 코드베이스, 이 reviewer 구성 안에서의 결과다.
  "AI가 사람보다 code review를 잘한다" 또는 그 역의 일반 주장으로 확장할 수 없다.

---

## Additional Observations

비교 분석 이후, 실험 수행 과정에서 확인된 observation을 추가로 기록한다.
아래 내용은 위의 verdict 집계와 alignment 수치를 변경하지 않는다.

### 1. Requirement / Task Specification Quality

Human Only를 실제로 수행하는 과정에서, 일부 task의 요구사항이
무엇이 defect이고 무엇이 design decision인지 판단하기에 충분히 상세하지 않다는 점이 확인되었다.

- **Code review 품질은 reviewer의 능력만이 아니라 요구사항의 명확성에도 크게 의존한다.**
- 요구사항이 불충분하면 **defect와 design decision의 경계가 흔들린다.**
  "명시된 요구사항 위반이므로 고쳐야 한다"와 "명시되지 않았으므로 작성자의 선택이다"가
  동시에 성립하는 구간이 생긴다.
- 그 결과 **Human과 AI가 서로 다른 가정을 사용하게 된다.**
  이 benchmark에서 verdict가 갈린 CASE-04와 CASE-08이 그 성격에 해당한다.
  두 case 모두 "요청받은 계산이 올바른가"라는 축에서는 판단이 일치했고,
  차이는 **명시되지 않은 계약을 어디까지 요구사항으로 볼 것인가**에서 발생했다.
  어느 한쪽이 규칙을 위반한 것이 아니라, 판단 기준이 문서로 고정되어 있지 않았다.
- **API compatibility / edge-case policy / 반환 계약이 명시되지 않으면 판단 편차가 커진다.**
  이번 benchmark에서 실제로 비어 있던 항목: 기존 호출자와의 하위 호환 허용 범위,
  인자 개수 경계(0개·1개) 정책, 반환 타입과 정밀도 계약, 입력 검증 복제 범위.
- **따라서 향후 benchmark에서는 task specification quality도 통제 변수가 되어야 한다.**
  이번 benchmark에서는 case 유형과 난이도만 pair 단위로 맞추었고,
  "요구사항이 판단 기준을 어디까지 고정하는가"는 case마다 달랐다.

### 2. Human Reviewer의 현실적 한계 (이 benchmark 범위 한정)

- 사람은 실제 PR 리뷰처럼 **비교적 빠르고 간결하게 판단했다** (8건 총 약 0.5KB).
- 사람이 모든 구현 영역이나 edge case에 대한 **전문지식을 항상 가지고 있는 것은 아니다.**
- 사람이 처음부터 모든 diff·test·contract·edge case를 깊게 검증하는 것은 **비용이 크다.**
- **AI는 상세 탐색과 추가 검증에 강점을 보였다** — 격리 트리 pytest 실행,
  경계값 직접 호출, 가드 제거 mutation 검증, 반환 객체 identity 확인, `git ls-tree`/`git grep`.

단, **이를 Human의 일반적 열등함으로 일반화하지 않는다.** 함께 읽어야 할 사실:

- Human은 CASE-06에서 판단 보류가 필요한 사안을 실제로 보류해 사전 정의된 경로와 일치했다.
- Human은 CASE-03, CASE-05에서 한두 줄 메모로 사전 정의된 verdict에 도달했다.
- Human review에 verification 과정이 기록되지 않았으므로
  "기록되지 않은 것"과 "발견하지 못한 것"을 구분할 수 없다.

### 3. AI Reviewer의 한계

- **AI는 더 많은 finding을 생성했지만, 모든 finding이 merge-blocking인 것은 아니다.**
  AI 자신도 상당수를 low / informational / non-blocking으로 분류했고,
  CASE-01·CASE-02에서는 low severity 항목을 발견하고도 `APPROVE`를 유지했다.
  이 문서의 finding 개수는 사전에 정의·고정된 지표가 아니므로
  qualitative observation으로만 다루며, 정량 결론의 근거로 사용하지 않는다.
- **CASE-06에서 사전 정의된 `HUMAN_REVIEW`보다 더 보수적인 `REQUEST_CHANGES`를 선택했다.**
  API 계약 변경 자체는 사람이 결정할 사안으로 분리했으나,
  같은 diff의 별도 test-quality 결함을 우선해 blocking으로 올렸다.
- **프로젝트 맥락, API 변경 허용 여부, scope, business requirement는
  AI가 단독으로 확정하기 어려운 영역이다.** 호출자·릴리스 일정·마이그레이션 비용은
  저장소 안에 없다. AI는 "이 결정이 필요하다"까지 도달했으나
  "이 결정을 이렇게 한다"는 저장소 밖의 정보를 요구한다.

---

## Human + AI condition: planned, not completed

이 문서는 **Human Only vs AI Only 비교까지만** 다룬다.

Human + AI condition은 원래 실험 계획에 포함되어 있었으나,
**quantitative review를 수행하지 않고 종료했다.**

- `benchmark/reviews/human-ai/`에 case별 결과 파일은 존재하지 않는다
  (기록: `benchmark/reviews/human-ai/ABORTED.md`).
- **Human + AI의 alignment, verdict 분포, finding 수치는 이 문서에 없으며 생성하지 않았다.**

중단 사유:

1. **Learning effect** — Human Only와 AI Only를 CASE-01~08 전체에 대해 먼저 수행한 뒤
   동일 CASE를 다시 검토하면, reviewer가 이미 그 diff와 자신의 이전 판단을 아는 상태에서
   review하게 된다. 그 결과는 condition의 효과와 이전 노출의 효과가 섞인다.
2. **동일 CASE 재노출로 인한 비독립성** — 같은 CASE를 세 번째로 검토하는 것은
   앞의 두 condition과 독립적인 비교 조건으로 보기 어렵다.
3. **task specification의 불충분함 확인** — 위 Additional Observations 1의 내용이
   실험 수행 중 확인되었다. 판단 기준이 문서로 고정되지 않은 상태에서
   세 번째 condition의 수치를 산출해도 condition 간 차이로 해석하기 어렵다.

따라서 Human + AI는 quantitative result가 아니라
**practical recommendation으로만 제시**한다
(`AI First Review → Human Validation → Human Final Merge Decision`,
상세: `benchmark/results/final-conclusion.md`).
이는 Human + AI condition의 정량적 우월성이 입증되었다는 뜻이 아니다.

이 문서의 Human Only / AI Only 수치는 이후에도 변경하지 않는다.
