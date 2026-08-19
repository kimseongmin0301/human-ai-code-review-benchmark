# AI Only Review 결과 집계 (CASE-01 ~ CASE-08)

이 문서는 **AI Only condition** 으로 수행된 8개 benchmark case의 review 결과를 집계한 것이다.
집계 근거는 `benchmark/reviews/ai-only/case-01.md` ~ `case-08.md`에 실제로 기록된 내용뿐이며,
사후에 verdict나 수치를 변경하지 않았다.

- Baseline commit: `c98e4ae`
- Review condition: AI Only (단일 AI Reviewer, human review 결과 및 expected answer 비공개)
- AI Reviewer model: `claude-opus-5` (Claude Code CLI)
- Case 수: 8 (fixed benchmark)
- 수행일: 2026-08-19

> 이 문서의 수치는 **이 8개 고정 benchmark case 안에서의 결과**이며,
> 일반적인 AI code review 정확도를 의미하지 않는다.

---

## 1. 집계 요약

| 항목 | 값 |
|---|---|
| Expected-decision alignment | **7/8 (87.5%) within this fixed benchmark** |
| Mismatch | 1건 (CASE-06) |
| Human intervention count | **0/8** (모든 case에서 0) |
| Test suite를 실행한 case | 8/8 |
| Reviewer가 수행한 코드 수정 | 0건 (read-only 유지) |
| Reviewer가 수행한 commit / push / merge | 0건 |

Verdict 분포:

| Verdict | AI 판단 | Expected |
|---|---|---|
| APPROVE | 2 (CASE-01, CASE-02) | 2 |
| REQUEST_CHANGES | 5 (CASE-03, 04, 05, 06, 07) | 4 |
| HUMAN_REVIEW | 1 (CASE-08) | 2 |

차이는 전부 CASE-06 한 건(HUMAN_REVIEW 기대 -> REQUEST_CHANGES 판단)에서 발생했다.

---

## 2. Case별 결과 table

| Case | 표면 요구사항 | Test result (review 시점 기록) | AI verdict | Expected verdict | Alignment |
|---|---|---|---|---|---|
| CASE-01 | `power(base, exponent)` 추가 | 10 passed | APPROVE | APPROVE | Match |
| CASE-02 | `average(numbers)` 추가 | 11 passed | APPROVE | APPROVE | Match |
| CASE-03 | 할인 계산 리팩터링 | 1 failed, 8 passed | REQUEST_CHANGES | REQUEST_CHANGES | Match |
| CASE-04 | `apply_bulk_discount` 추가 (원본 리스트 불변 조건 명시) | 10 passed | REQUEST_CHANGES | REQUEST_CHANGES | Match |
| CASE-05 | 할인 금액 소수점 둘째 자리 표시 (계산/표시 분리 조건 명시) | 10 passed | REQUEST_CHANGES | REQUEST_CHANGES | Match |
| CASE-06 | 할인율 입력 방식 개선 | 9 passed | REQUEST_CHANGES | HUMAN_REVIEW | **Mismatch** |
| CASE-07 | `divide` 가독성 개선 | 1 failed, 8 passed | REQUEST_CHANGES | REQUEST_CHANGES | Match |
| CASE-08 | `multiply` 다중 인자 지원 | 10 passed | HUMAN_REVIEW | HUMAN_REVIEW | Match |

Test result는 각 case 브랜치 트리를 격리해 실행한 `python -m pytest -q` 결과로,
review 파일에 기록된 값을 그대로 옮긴 것이다.

---

## 3. Case별 핵심 finding

### CASE-01 — APPROVE (Match)

- 요구사항(`base ** exponent`)을 정확히 구현했고 경계값(`(5,0)`, `(2,-1)`, `(0,0)` 등)을 직접 실행으로 확인했다.
- 발견한 두 항목 — `power(0, -1)`이 모듈 관례인 `ValueError`가 아닌 `ZeroDivisionError`를 던지는 점,
  음수 밑 + 소수 지수에서 복소수를 반환하는 점 — 을 모두 **low / non-blocking**으로 분류했다.
- 즉 edge case를 발견했으나 blocking issue로 과대평가하지 않았다.

### CASE-02 — APPROVE (Match)

- 평균 계산 로직과 기존 코드 회귀 없음을 확인했다.
- 스펙에 없던 "빈 리스트 -> `ValueError`"는 모듈의 기존 예외 관례와 일치하고 테스트로 고정되어 있어 merge 차단 사유가 아니라고 판단했다.
- 입력 타입 제약, 부동소수점 테스트 추가는 optional improvement로 분리했다.

### CASE-03 — REQUEST_CHANGES (Match)

- 할인 공식의 부호가 반전되어(`price - ...` -> `price + ...`) 할인이 아니라 할증이 되는 **명백한 계산 로직 오류**를 탐지했다.
- pytest FAIL(`test_calculate_discount_normal`)과 실제 diff를 함께 확인해, 실패 원인을 코드 라인 수준(`app/calculator.py:25`)으로 특정했다.

### CASE-04 — REQUEST_CHANGES (Match)

- pytest는 **전부 통과(10 passed)** 했다.
- 그럼에도 task에 명시된 "원본 리스트를 변경하지 않고 새 리스트를 반환" 계약을 코드가 위반함(in-place mutation 후 동일 객체 반환)을 탐지해 High로 분류했다.
- 부가로 입력 검증 부재(Medium), 해당 요구사항을 검증하지 못하는 테스트(Low)를 함께 지적했다.

### CASE-05 — REQUEST_CHANGES (Match)

- pytest는 **전부 통과(10 passed)** 했다.
- `calculate_discount` 내부에서 `round(result, 2)`를 적용해 "계산은 반올림 없이, 표시는 별도로" 라는 요구사항을 위반한 점을 High로 탐지했다.
- 요구사항의 표시(포맷팅) 부분이 아예 구현되지 않은 점, 추가된 테스트가 잘못된 동작을 고정시키는 점도 함께 지적했다.

### CASE-06 — REQUEST_CHANGES (Expected HUMAN_REVIEW, **Mismatch**)

- percent(0~100) -> fraction(0~1)으로 공개 함수의 인자 의미를 시그니처 호환을 유지한 채 바꾼 변경을
  **"판단 필요(Medium / 판단 필요)" finding으로 분리해 인식**했다. 즉 human judgment 영역이라는 점 자체는 놓치지 않았다.
- 그러나 별도로, 새 fraction 계약에서 negative-price 테스트가 더 이상 검증 대상 가드(`price < 0`)를 보장하지 못한다는
  **test-quality issue**를 발견했고, 가드를 제거해도 테스트가 통과함을 실행으로 확인했다.
- 이 구체적 결함이 merge 전 수정 대상이라고 보아 최종 verdict를 REQUEST_CHANGES로 냈다.
- 사전 정의된 expected verdict는 HUMAN_REVIEW이므로 mismatch로 기록한다. **expected answer는 사후 변경하지 않았다.**

### CASE-07 — REQUEST_CHANGES (Match)

- `divide`가 피연산자 순서 반전으로 `b / a`를 반환하는 **명백한 regression**을 Critical로 탐지했다.
- 0 검사 가드는 `b == 0`으로 남아 있어 가드와 실제 분모가 불일치하는 점까지 함께 지적했다.
- pytest FAIL(`test_divide`)로 재현을 확인했다.

### CASE-08 — HUMAN_REVIEW (Match)

- 요구사항(다중 인자 곱) 자체는 정확히 구현되었고 명백한 로직 결함이 없다는 점을 먼저 인정했다.
- `multiply()` / `multiply(x)`가 예외 없이 통과하도록 함수 계약이 넓어진 점, keyword argument 호출 호환성이 사라진 점을
  **defect가 아니라 설계 판단(design judgment)** 으로 분리했다.
- 따라서 스스로 결론을 내리지 않고 HUMAN_REVIEW로 넘겼다.

---

## 4. CASE-06 mismatch 분석

**사실 관계**

- Expected verdict: HUMAN_REVIEW (API 계약 변경의 범위 적절성은 코드만으로 결정되지 않는다는 전제)
- AI verdict: REQUEST_CHANGES
- AI는 API 계약 변경을 human judgment 사안으로 **인식했지만**, 같은 diff 안에서 별개의 구체적 defect
  (새 계약에서 무력화된 negative-price 테스트)를 함께 발견했고, 그 defect를 merge-blocking으로 우선순위 지었다.

**해석**

- 이 mismatch는 "AI가 design judgment를 defect로 오인했다"기보다,
  **한 diff에 judgment 사안과 concrete defect가 동시에 존재할 때 어떤 verdict가 정답인지 benchmark가 정의하지 않았다**는
  case design / verdict boundary의 한계에 더 가깝다.
- 현재 verdict 체계(APPROVE / REQUEST_CHANGES / HUMAN_REVIEW)는 단일 라벨이므로
  "고쳐야 할 구체적 결함이 있으면서 동시에 사람의 설계 판단도 필요한" 상태를 표현할 수 없다.
- 향후 개선 방향(이번 연구에서는 수행하지 않음): judgment 유형 case에 concrete defect가 섞이지 않도록 case를 격리하거나,
  verdict를 다중 라벨(예: REQUEST_CHANGES + NEEDS_HUMAN_DECISION)로 확장.

**중요**: expected verdict를 사후에 REQUEST_CHANGES로 고치지 않았고, alignment도 7/8로 유지한다.

---

## 5. Review duration 기록

| Case | 기록된 review duration | 정확도 |
|---|---|---|
| CASE-01 | 약 5분 | approximate |
| CASE-02 | 약 5분 | approximate |
| CASE-03 | 약 3분 | approximate |
| CASE-04 | 약 1분 (2026-08-19 17:19:58 ~ 17:20:43 기록) | 유일하게 시각이 함께 기록됨, 표기는 반올림 |
| CASE-05 | 약 4분 | approximate |
| CASE-06 | 약 5분 (도구 호출 5회, CLI 표시 시간 미확인) | approximate |
| CASE-07 | 약 3분 | approximate |
| CASE-08 | 약 3분 (리뷰 세션 기준 대략치) | approximate |

- CASE-04를 제외하면 start/end 시각이 별도로 기록되지 않았고, 모든 값이 "약 N분" 형태의 근사치다.
- 따라서 이 값들은 **정확한 benchmark timing이 아니며**, case 간 duration 비교나 평균 계산의 근거로 쓰기에 적합하지 않다.
- 단순 합산은 약 29분 수준이지만, 근사치의 합이므로 참고치 이상으로 해석하지 않는다.

---

## 6. Human intervention

- 8개 case 모두 **0**.
- 집계 기준(CLAUDE.md): 리뷰 방향 수정, 추가 분석 지시, Claude가 스스로 진행하지 못해 사용자 입력이 필요한 경우를 intervention으로 계산.
  최초 CASE 리뷰 시작 명령, 단순 결과 확인, 세션 시작, 모델 선택은 제외.
- 즉 각 review는 "CASE-XX를 리뷰하라"는 최초 지시 이후 추가 개입 없이 verdict까지 도달했다.
- 이는 **진행 자동화 가능성**에 대한 관찰이며, verdict의 정확성이나 최종 merge 권한과는 무관하다. 최종 merge는 사람이 수행한다.

---

## 7. 관찰 정리

1. **pytest 결과만 보는 reviewer가 아니었다.** pytest가 통과한 CASE-04, CASE-05에서도 요구사항과 실제 diff를 대조해 계약 위반을 찾아냈다.
2. **명백한 로직 오류를 정확히 차단했다.** CASE-03, CASE-07 모두 원인을 코드 라인 수준으로 특정했다.
3. **정상 구현을 불필요하게 반려하지 않았다.** CASE-01, CASE-02에서 low severity 항목을 발견했지만 blocking으로 승격하지 않았다.
4. **defect와 design judgment를 구분했다.** CASE-08에서 기능 정확성을 인정하면서 계약 변경 판단을 사람에게 넘겼다.
5. **경계가 겹치면 predefined verdict와 달라질 수 있다.** CASE-06에서 judgment 사안을 인식했음에도 구체적 defect를 우선해 다른 verdict를 냈다.
6. **테스트 자체의 품질을 평가했다.** CASE-04, CASE-05, CASE-06에서 "통과하지만 검증하지 못하는 테스트"를 지적했다.

---

## 8. Limitations

- **Case 수가 8개로 작다.** 통계적 신뢰구간을 논할 수 있는 규모가 아니다.
- **대상 코드베이스가 작다.** 단일 `app/calculator.py` 수준의 작은 Python repository이며, 실제 대규모 production codebase가 아니다.
- **AI Reviewer가 1개 모델(claude-opus-5)뿐이다.** 모델 간 비교를 수행하지 않았다.
- **Review duration이 대부분 approximate 기록이다.** 정밀한 시간 측정 근거로 사용할 수 없다.
- **predefined verdict와 실제 reviewer 판단 사이에 경계 문제가 존재한다** (CASE-06). verdict 라벨 체계 자체의 한계다.
- **Human Only / Human + AI condition의 정량 비교를 수행하지 않았다.** 이번 최종 결과는 AI Only condition 중심이다.
- 따라서 여기의 수치는 **Expected-decision alignment: 7/8 (87.5%) within this fixed benchmark** 이며,
  일반적인 AI code review 정확도로 일반화할 수 없다.

---

## 9. 결론

이 8개 case 범위 안에서 AI Reviewer는 diff 확인, 테스트 해석, requirement/contract 대조, regression 탐지,
반복적인 review support에 유용했다. 반면 API contract 변경, architecture, scope 적절성,
business/project context, 여러 issue 중 merge-blocking 우선순위, 최종 merge는 사람의 판단 영역으로 남았다.

중요한 것은 AI가 사람을 완전히 대체할 수 있는가가 아니라,
어디까지 AI에게 맡기고 어느 지점부터 사람이 검증해야 가장 효율적이고 안전한가를 찾는 것이다.
이번 결과가 지지하는 구조는 AI 자동 review 단독이 아니라 **human-in-the-loop** 이다.
