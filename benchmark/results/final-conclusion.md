# Final Conclusion — Human-AI Code Review Benchmark

이 문서는 Human-AI Code Review Benchmark 연구의 최종 정리다.
근거는 실제로 수행되어 저장소에 기록된 결과뿐이며, 수행하지 않은 condition의
수치는 생성하지 않았다.

- Baseline commit: `c98e4ae`
- Case 수: 8 (fixed benchmark, PR #1 ~ #8)
- 대상 코드베이스: 작은 Python calculator repository (`app/calculator.py`, `tests/test_calculator.py`)
- Human reviewer: 1명 / AI reviewer: `claude-opus-5` (Claude Code CLI) 1종
- 수행일: AI Only 2026-08-19, Human Only 2026-08-20, 비교 분석 2026-08-20

---

## 1. 실제로 완료된 범위

| Condition | 상태 | 산출물 |
|---|---|---|
| AI Only | ✅ 완료 (CASE-01~08) | `benchmark/reviews/ai-only/`, `benchmark/results/ai-only-summary.md` |
| Human Only | ✅ 완료 (CASE-01~08) | `benchmark/reviews/human-only/` |
| Human Only vs AI Only 비교 | ✅ 완료 | `benchmark/results/human-vs-ai-summary.md` |
| **Human + AI** | ❌ **planned, not completed** | `benchmark/reviews/human-ai/ABORTED.md` (수치 없음) |

최초 목표는 Human Only / AI Only / Human + AI 3-condition 비교였다.
실제로 quantitative 결과를 산출한 condition은 **Human Only와 AI Only 두 개**이며,
Human + AI는 수행 과정에서 방법론적 문제를 확인해 정량 실험을 중단했다(6절).

**이 연구는 Human + AI condition의 우월성을 주장하지 않는다.**

---

## 2. 정량 결과 요약

아래 수치는 각 condition의 review 파일에 기록된 verdict를 그대로 집계한 것이며,
이 문서에서 새로 산출한 값은 없다. Expected verdict는 사후 변경하지 않았다.

### Expected-decision alignment within this fixed benchmark

| Condition | Alignment | Mismatch case |
|---|---|---|
| Human Only | **6/8 (75.0%)** | CASE-04, CASE-08 |
| AI Only | **7/8 (87.5%)** | CASE-06 |

### Verdict 일치 / 상이

| 항목 | 값 |
|---|---|
| Human과 AI verdict 동일 | **5/8** (CASE-01, 02, 03, 05, 07) |
| verdict 상이 | **3/8** — CASE-04, CASE-06, CASE-08 |

### 그 밖에 기록된 값

| 항목 | Human Only | AI Only |
|---|---|---|
| Missed blocking issue | 1 (CASE-04) | 0 |
| Missed judgment escalation | 1 (CASE-08) | 0 |
| False positive (존재하지 않는 결함 지적) | 0 | 0 |
| Judgment-call case를 blocking으로 상향 | 0 | 1 (CASE-06) |
| HUMAN_REVIEW 선택 수 | 1 (CASE-06) | 1 (CASE-08) |
| Human intervention (review 진행 중) | 기록 없음 | 0/8 |

### 이 수치를 어떻게 읽어야 하는가

> **8개 fixed benchmark에서 1건의 차이가 관찰되었으며,
> 이 결과만으로 Human과 AI의 일반적인 우열이나 성능 차이를 주장하지 않는다.**

6/8과 7/8은 verdict 한 건의 차이다. 이 연구에서는 통계 검정을 수행하지 않았으므로,
두 수치의 차이에 대해 어떤 통계적 주장도 하지 않는다.
의미 있는 해석은 **어느 쪽이 몇 점을 받았는가**가 아니라
**어떤 종류의 case에서 판단이 갈렸는가**에 있다(3~5절).

### verdict가 갈린 3개 case의 성격

| Case | Human | AI | 갈린 지점 |
|---|---|---|---|
| CASE-04 | APPROVE | REQUEST_CHANGES | Human은 반환값 층위에서 판단했고(반환값 자체는 정확했다), AI는 task 문서에 명시된 계약과 구현의 부수효과를 대조해 위반을 실행으로 재현했다. pytest는 전부 통과한 상태였다. |
| CASE-06 | HUMAN_REVIEW | REQUEST_CHANGES | Human은 입력 방식 변경 자체는 수용하되 값 범위에 의문을 남기고 판단을 보류했다. AI도 계약 변경 자체는 사람이 결정할 사안으로 분류했으나, 같은 diff에서 별도의 test-quality 결함을 발견해 더 보수적인 blocking을 선택했다. |
| CASE-08 | APPROVE | HUMAN_REVIEW | 기능 구현 자체의 정확성에는 두 판단이 일치했다. 차이는 diff를 "기능 추가"로 볼지 "공개 API 계약 변경"으로 볼지에서 발생했다. |

case별 상세 대조는 `benchmark/results/human-vs-ai-summary.md`에 있다.

---

## 3. Observation 1 — Requirement / Task Specification Quality

이번 연구에서 새롭게 얻은 핵심 observation이다.

> **Code Review Quality는 Reviewer 능력만의 문제가 아니다.**

Human Only를 실제로 수행하는 과정에서, 일부 task의 요구사항이
**무엇이 defect이고 무엇이 design decision인지 판단하기에 충분히 상세하지 않다**는 점이 확인되었다.

관찰된 내용:

- **요구사항이 불충분하면 defect와 design decision의 경계가 흔들린다.**
  같은 diff를 놓고 "요구사항 위반이므로 고쳐야 한다"와 "명시되지 않았으므로 작성자의 선택이다"가
  모두 성립하는 구간이 생긴다.
- **Human과 AI가 서로 다른 가정을 사용하게 된다.**
  verdict가 갈린 CASE-04와 CASE-08이 이 성격에 해당한다.
  두 case 모두 "구현이 요청받은 계산을 올바르게 수행하는가"라는 축에서는 문제가 없었고,
  차이는 **명시되지 않은 계약을 어디까지 요구사항으로 볼 것인가**에서 발생했다.
  Human은 요청된 기능의 결과가 맞는지를 기준으로, AI는 문서에 적힌 문장과 코드의
  부수효과·시그니처 변경을 대조하는 기준으로 판단했다.
  어느 한쪽이 규칙을 위반한 것이 아니라, **판단 기준이 문서로 고정되어 있지 않았다.**
- **API compatibility / edge-case policy / 반환 계약이 명시되지 않으면 판단 편차가 커진다.**
  이번 benchmark에서 실제로 문제가 된 미명시 항목: 기존 호출자와의 하위 호환 허용 범위,
  인자 개수 경계(0개·1개) 정책, 반환 타입과 정밀도 계약, 입력 검증을 어디까지 복제할지.
  이 항목들이 비어 있는 지점마다 reviewer가 자체 가정을 세워야 했고,
  가정이 다르면 동일한 코드에 대해 다른 verdict가 나온다.
- **AI의 finding 수가 많았던 것도 부분적으로 이 문제의 결과다.**
  명시되지 않은 영역에서 AI는 "가능한 문제"를 넓게 열거하는 방향으로 동작했고,
  그중 상당수를 스스로 low / non-blocking으로 분류했다.
  즉 finding의 양은 결함의 양이 아니라 **명시되지 않은 판단 공간의 크기**를 반영하기도 한다.

**결론: 향후 benchmark에서는 task specification quality도 통제 변수가 되어야 한다.**
이번 benchmark에서는 통제되지 않았다. case 유형(defect 종류)과 난이도는 pair 단위로
맞추었으나, "요구사항이 판단 기준을 어디까지 고정하는가"는 case마다 달랐다.
review condition의 효과를 보려면 이 축을 함께 고정해야 한다.

> 이 절의 CASE-04 / CASE-08 언급은 이미 공개된 비교 결과(verdict, 각 condition이
> 실제로 적용한 판단 축) 수준에서만 설명했고, 내부 answer key의 세부는 인용하지 않았다.

---

## 4. Observation 2 — Human Reviewer의 현실적 한계

이 8개 case, 1명의 reviewer, 실제 PR 리뷰 수준의 메모라는 조건에서 관찰된 내용이다.

- 사람은 실제 PR 리뷰처럼 **비교적 빠르고 간결하게 판단했다.**
  Human review 8건의 기록 총량은 약 0.5KB이며, verdict와 한두 줄 근거로 구성된다.
- 사람이 **모든 구현 영역이나 edge case에 대한 전문지식을 항상 가지고 있는 것은 아니다.**
- 사람이 처음부터 **모든 diff · test · contract · edge case를 깊게 검증하는 것은 비용이 크다.**
  이번 benchmark에서 Human이 어떤 검증을 수행했는지는 기록되지 않았고,
  실제 리뷰 환경에서 이 비용은 PR 하나마다 반복적으로 발생한다.
- **AI는 상세 탐색과 추가 검증에 강점을 보였다.**
  격리된 트리에서 `python -m pytest -q` 실행, 경계값 직접 호출, 가드를 제거한
  mutation 검증, 반환 객체 identity 확인, `git ls-tree` / `git grep` 탐색을
  8개 case 전부에서 수행했다.

**단, 이를 Human의 일반적 열등함으로 일반화하지 않는다.**
이 차이는 이번 fixed benchmark에서 관찰된 것이며, 다음 사실과 함께 읽어야 한다.

- Human은 CASE-06에서 판단 보류가 필요한 사안을 `HUMAN_REVIEW`로 처리해
  사전에 정의된 escalation 경로와 결과가 일치했다. AI는 같은 case에서 blocking을 선택했다.
- Human은 CASE-03, CASE-05에서 한두 줄 메모로 사전 정의된 verdict에 도달했다.
  alignment에 도달하기 위해 AI 수준의 기록 분량이 반드시 필요한 것은 아니다.
- Human review 파일에 verification 과정이 기록되지 않았기 때문에,
  "기록되지 않은 것"과 "발견하지 못한 것"을 구분할 수 없다.
  Human의 고유 finding이 집계상 잡히지 않은 것은 **발견 능력의 부재가 아니라
  기록 밀도와 review depth 차이의 결과**로 읽어야 한다.

---

## 5. Observation 3 — AI Reviewer의 한계

- **AI는 더 많은 finding을 생성했지만, 모든 finding이 merge-blocking인 것은 아니다.**
  AI 자신도 상당수를 low / informational / non-blocking으로 분류했고,
  CASE-01·CASE-02에서는 low severity 항목을 발견하고도 verdict를 `APPROVE`로 유지했다.
  finding의 양을 review 품질의 지표로 쓰면 이 구분이 지워진다.
- **CASE-06에서 사전 정의된 `HUMAN_REVIEW`보다 더 보수적인 `REQUEST_CHANGES`를 선택했다.**
  AI는 API 계약 변경 자체를 "사람이 결정할 사안"으로 명시적으로 분리했으나,
  같은 diff에서 발견한 별도의 test-quality 결함을 우선해 blocking으로 올렸다.
  판단 보류가 적절한 사안을 차단 방향으로 처리한 사례다.
- **프로젝트 맥락, API 변경 허용 여부, scope, business requirement는
  AI가 단독으로 확정하기 어려운 영역이다.**
  기존 호출자의 존재, 릴리스 일정, 마이그레이션 비용, 하위 호환을 깨도 되는지에 대한
  조직의 정책은 저장소 안에 없다. AI는 "이 결정이 필요하다"까지는 도달했지만
  "이 결정을 이렇게 한다"는 저장소 밖의 정보를 요구한다.
- 현재의 단일 verdict 라벨 체계(`APPROVE` / `REQUEST_CHANGES` / `HUMAN_REVIEW`)는
  "고쳐야 할 구체적 결함이 있으면서 동시에 사람의 결정도 필요한" 상태를 표현할 수 없다.
  CASE-06의 mismatch는 정확히 이 지점에서 발생했다.

---

## 6. Human + AI condition: planned, not completed

- Human + AI condition은 **원래 실험 계획에 포함되어 있었다.**
  프로토콜(`benchmark/experiment-design.md`), 지표(`benchmark/metrics.md`),
  출력 형식(`CLAUDE.md`)까지 정의되어 있었다.
- 그러나 **Human + AI quantitative review는 수행하지 않았다.**
  `benchmark/reviews/human-ai/`에는 case별 결과 파일이 존재하지 않는다.

중단 사유:

1. **Learning effect** — Human Only와 AI Only를 CASE-01~08 전체에 대해 먼저 수행한 뒤
   동일 CASE를 다시 검토하면, reviewer가 이미 그 diff와 자신의 이전 판단을 알고 있는
   상태에서 review하게 된다. 그 결과는 review condition의 효과와 이전 노출의 효과가 섞인다.
2. **동일 CASE 재노출로 인한 비독립성** — 같은 CASE를 세 번째로 검토하는 것은
   앞의 두 condition과 독립적인 비교 조건으로 보기 어렵다.
3. **task specification의 불충분함 확인** — 3절의 observation이 실험 수행 중에 확인되었다.
   판단 기준이 문서로 고정되지 않은 상태에서 세 번째 condition의 수치를 산출해도
   condition 간 차이로 해석하기 어렵다.

따라서 현재 CASE-01~08로 Human + AI 정량 비교를 계속하지 않기로 결정했다.

- **Human + AI의 우월성에 대한 수치나 결과는 존재하지 않는다.**
  alignment, verdict 분포, finding 수치를 이 문서에도, 다른 결과 문서에도 기록하지 않았다.
- Human + AI는 quantitative result가 아니라 **7절의 practical recommendation으로만 제시**한다.

상세 기록: `benchmark/reviews/human-ai/ABORTED.md`

---

## 7. Practical Recommendation

```
PR
  ↓
AI First Review
  ↓
Human Validation / Judgment
  ↓
Human Final Merge Decision
```

### AI First Review

- diff 분석
- test 해석 (실패 원인 특정, 통과의 의미 판별)
- regression 가능성 확인
- requirement / contract 비교
- edge case 탐색
- 잠재 finding 제시 (severity와 evidence 포함)

### Human Validation / Judgment

- AI finding 검증
- false positive / 과도한 지적 필터링
- project / business context 적용
- API / architecture / scope 판단
- merge-blocking 여부 결정
- 최종 merge 책임

### 핵심

**"AI가 Human을 대체하는 것"이 아니다.**
AI가 먼저 넓고 반복적인 검증을 수행하고, Human이 그 결과에 프로젝트 맥락과
책임 있는 판단을 더하는 구조가 더 현실적인 code review workflow다.

이 구조를 제안하는 근거는 완료된 두 condition에서 각각 관찰된 강점이 서로 다른
지점에 있었다는 사실이다. AI는 pytest가 통과하는 상태에서도 요구사항과 구현을
대조해 계약 위반을 찾아냈고(CASE-04), Human은 판단 보류가 필요한 사안을 보류했다(CASE-06).
`python -m pytest -q` 통과는 두 condition 어디에서도 승인 근거가 되지 못했다.

> **이 workflow는 Human + AI condition의 정량적 우월성을 실험으로 입증한 결과가 아니라,
> 완료된 Human Only / AI Only 실험과 실험 수행 과정에서 얻은 observation을 바탕으로 한
> practical recommendation이다.**

---

## 8. Limitations

- **Case 수가 8개다.** verdict 1건이 alignment 지표를 12.5%p 움직인다.
  통계 검정을 수행하지 않았으므로 6/8과 7/8의 차이에 대해 통계적 주장을 하지 않는다.
- **대상이 작은 calculator repository다.** 단일 모듈, 순수 함수, 외부 의존성 없음,
  프로덕션 호출부 없음. 대규모 codebase의 의존성·동시성·성능 문제는 포함되지 않았다.
- **Human reviewer가 1명, AI reviewer가 1종(`claude-opus-5`)이다.**
  reviewer 간 분산과 모델 간 차이를 측정하지 않았다.
- **Human review는 실제 사람이 평소 PR을 보는 수준의 간결한 메모로 수행되었다.**
  지정된 출력 형식(Verification / Findings / Verdict)을 따르지 않았고,
  test result·duration·intervention count가 기록되지 않았다.
  "기록되지 않은 것"과 "발견하지 못한 것"을 구분할 수 없다.
- **review depth가 Human과 AI 사이에 동일하지 않다.**
  따라서 이 비교는 동일 조건 하의 능력 비교가 아니라
  **각 condition이 실제로 수행된 방식 그대로의 결과 비교**다.
- **task specification 자체의 품질이 통제 변수로 관리되지 않았다** (3절).
  판단 기준이 문서로 고정되지 않은 지점이 남아 있었고, 이는 이번 연구의 결과이자 한계다.
- **finding 수는 사전에 정의·고정된 지표가 아니다.**
  finding의 단위와 severity 기준이 condition별로 다르게 기록되었으므로,
  finding 개수를 정량 결론의 근거로 사용하지 않았다. qualitative observation으로만 다룬다.
- **일부 timing이 정확히 기록되지 않았다.** AI review duration은 대략치이고
  (CASE-04만 시각 범위 기록), Human review에는 duration 기록이 없다.
- **Expected verdict는 실험 설계자가 사전에 정의한 값이며 유일한 정답이 아니다.**
  특히 `REQUEST_CHANGES` / `HUMAN_REVIEW` 경계는 설계자의 판단이다.
  CASE-06의 AI mismatch가 이 경계와 관련되어 있으나, expected verdict를 사후 변경하지 않았다.
- **수행 시점이 다르다.** AI Only 2026-08-19, Human Only 2026-08-20.
  두 condition은 서로의 결과를 보지 않았으나 완전히 동시적이지는 않다.
- **Human + AI condition의 정량 결과가 없다** (6절). 이 문서를 3-condition 비교
  결과로 읽어서는 안 된다.

---

## 9. 후속 benchmark 설계 제안

이번 수행에서 확인된 문제를 반영한 제안이다.

1. **task specification quality를 통제 변수로 관리한다.**
   각 case의 요구사항에 대해 최소한 다음을 명시하거나, 명시하지 않았다는 사실 자체를
   설계 변수로 기록한다 — 하위 호환 허용 범위, 인자·입력 경계 정책,
   반환 타입과 정밀도 계약, 입력 검증 범위.
   "요구사항이 판단 기준을 어디까지 고정하는가"를 case 간에 맞춘다.
2. **condition 간 case를 분리한다.**
   같은 CASE를 여러 condition에 순차로 노출하지 않는다.
   원래 설계에 있던 Set A / Set B 분배(동일 유형·난이도의 paired case를 서로 다른
   condition에 배치)를 실제로 적용해 learning effect를 차단한다.
3. **verdict 라벨 체계를 확장한다.**
   "concrete defect가 있으면서 동시에 human decision도 필요한" 상태를 표현할 수 있는
   라벨 또는 다차원 기록(blocking 여부 × judgment 필요 여부)을 도입한다.
4. **review depth를 조건으로 명시한다.**
   Human과 AI에 동일한 verification 체크리스트와 출력 형식을 요구하는 조건,
   그리고 각자의 자연스러운 수준으로 수행하는 조건을 구분해 설계한다.
   전자는 능력 비교, 후자는 실제 사용 환경 비교에 해당한다.
5. **finding 지표를 사전에 정의한다.**
   finding의 단위, severity 기준, merge-blocking 판정 기준을 실험 전에 고정해야
   finding 수를 지표로 사용할 수 있다.
6. **reviewer 수와 모델 수를 늘린다.**
   reviewer 간 분산과 모델 간 차이를 측정할 수 있는 최소 규모를 확보한다.

---

## 최종 결론

**AI Reviewer는 code review의 보조자(assistant)로는 유용했고,
최종 결정자(decider)로는 적절하지 않았다.**

이 8개 fixed benchmark에서 AI는 pytest가 통과하는 상태의 계약 위반을 탐지했고,
Human은 판단 보류가 필요한 사안을 보류했다. 두 condition의 alignment는 각각
6/8과 7/8로 1건 차이가 관찰되었으며, **이 결과만으로 Human과 AI의 일반적인 우열이나
성능 차이를 주장하지 않는다.**

그리고 이번 연구에서 추가로 확인된 것은,
**code review 품질이 reviewer 능력만의 함수가 아니라 요구사항 명확성의 함수이기도 하다는 것**이다.
요구사항이 판단 기준을 고정하지 않으면 Human과 AI 모두 자체 가정에 의존하게 되고,
그 가정 차이는 동일한 코드에 대한 서로 다른 verdict로 나타난다.

merge 결정 권한은 이 연구 전체에서 항상 사람에게 있었다.
AI는 단 한 번도 merge하지 않았다.
