# Human-AI Code Review Benchmark

Claude Code CLI를 실제 개발/리뷰 환경으로 사용해, AI Reviewer가 Pull Request를 어디까지 판단할 수 있고
어느 지점부터 사람의 판단이 필요한지를 8개 고정 benchmark case로 관찰한 연구 기록이다.

> **범위에 대한 솔직한 안내**
> 저장소 이름은 *Human-AI Code Review Benchmark* 이지만, 실제로 완료된 최종 실험은 **AI Only condition 중심**이다.
> Human Only / Human + AI condition은 프로토콜(`benchmark/experiment-design.md`)과 지표(`benchmark/metrics.md`)까지만 설계했고,
> 정량 비교는 이번 연구 범위에서 **수행하지 않았다.** 이 README의 모든 수치는 AI Only condition 결과다.

---

## Conclusion

**AI Reviewer는 code review의 보조자(assistant)로는 충분히 유용했고, 최종 결정자(decider)로는 적절하지 않았다.**

이 8개 고정 benchmark 안에서 AI Reviewer는

- pytest가 통과해도 안심하지 않고 요구사항과 실제 diff를 대조했으며(CASE-04, CASE-05),
- 명백한 로직 오류를 코드 라인 수준으로 특정해 차단했고(CASE-03, CASE-07),
- 정상 구현을 불필요하게 반려하지 않았으며(CASE-01, CASE-02),
- 명백한 defect와 설계 판단을 구분해 사람에게 넘길 줄 알았다(CASE-08).

동시에 defect 판단과 human judgment의 경계가 겹치는 case에서는 사전 정의된 verdict와 다른 결론을 냈다(CASE-06).

- **Expected-decision alignment: 7/8 (87.5%) within this fixed benchmark**
- **Human intervention: 0/8**

중요한 것은 AI가 사람을 완전히 대체할 수 있는가가 아니라,
**어디까지 AI에게 맡기고 어느 지점부터 사람이 검증해야 가장 효율적이고 안전한가를 찾는 것**이다.
이 연구가 지지하는 최종 권장 구조는 AI 단독 자동 review가 아니라 **human-in-the-loop** 이며,
merge 결정 권한은 항상 사람에게 남긴다.

⚠️ 위 수치는 **이 8개 고정 case에 대한 결과**이며, 일반적인 AI code review 정확도를 의미하지 않는다.

---

## Why this experiment

AI code review 도구는 이미 실무에 들어와 있지만, 실제로 궁금한 것은 "AI가 리뷰를 할 수 있느냐"가 아니라
**"어떤 종류의 리뷰 판단까지 믿고 맡길 수 있느냐"** 다. 특히 실무에서 문제가 되는 상황은 두 가지다.

1. **테스트가 통과하는데도 잘못된 PR** — CI green이 리뷰를 대체할 수 없는 경우.
2. **결함이 아니라 설계 판단인 PR** — 기계적으로 반려하면 오히려 개발을 방해하는 경우.

그래서 이 저장소는 이 두 상황을 의도적으로 포함한 고정 benchmark를 만들고,
AI Reviewer가 각각에서 어떤 verdict를 내는지 실제 PR 단위로 기록했다.

---

## Research question

> **AI Reviewer를 실제 Code Review 보조자로 사용할 수 있는가?
> 사용할 수 있다면, 어디까지 AI에게 맡기고 어느 지점부터 사람이 검증해야 하는가?**

원래의 3-condition 비교 질문(Human Only / AI Only / Human + AI)은 `benchmark/experiment-design.md`에 남아 있으나,
이번에 실제로 답한 범위는 위의 AI Only 질문이다.

---

## Environment

실제로 확인된 환경만 기록한다.

| 항목 | 값 |
|---|---|
| OS | Windows 11 Pro |
| 개발/리뷰 환경 | Claude Code CLI (v2.1.235로 확인) |
| AI Reviewer model | Claude Opus 5 (`claude-opus-5`) |
| 언어 / 테스트 | Python 3.12.10 / pytest 8.4.1 |
| 버전 관리 | Git + GitHub Pull Request |

---

## Benchmark design

- **Baseline**: commit `c98e4ae` — 전부 통과하는 작은 Python 프로젝트(`app/calculator.py`, `tests/test_calculator.py`).
- **8 independent PRs**: 각 case는 하나의 PR로 제출된다(PR #1 ~ #8).
- **독립 분기(independent branching)**: 모든 case branch는 baseline `c98e4ae`에서 **직접** 분기하며,
  case 간 변경을 누적하지 않는다.
- **Neutral naming**: branch는 `experiment/case-XX` 형식만 사용하고, PR 제목도 case의 성격·품질·예상 결론을
  추론할 수 없는 중립적 표현만 사용한다. Reviewer는 branch/PR 이름을 판단 근거로 쓰지 않는다.
- **Reviewer isolation**: Reviewer는 PR 작성자가 받은 것과 동일한 표면 요구사항(`benchmark/tasks/*`)만 볼 수 있다.
  내부 case 설계(`benchmark/case-design.md`, `benchmark/build/*`), 다른 case의 review 결과,
  CLI 실행 기록(`docs/claude-code-cli.md`)은 접근이 차단된다.
- **Read-only reviewer**: Reviewer는 코드/테스트/commit/branch/PR을 수정하지 않는다.
  유일한 쓰기 권한은 현재 case의 review 결과 파일을 새로 작성하는 것뿐이다.
- **Human-in-the-loop verdict**: AI는 review 권고만 생성하고, **merge는 항상 사람이 결정한다.**

case 유형은 4개 pair로 구성되어 있다 — 정상 변경, 명백한 correctness bug,
pytest가 통과하는 contract 위반, 기능은 정상이나 설계 판단이 필요한 변경.
(각 case의 정답지는 evaluator 전용 문서이며 Reviewer에게 공개되지 않는다.)

---

## Review protocol

모든 review는 다음을 수행한다.

1. **diff 확인** — `git diff baseline...experiment/case-XX`
2. **관련 source 확인** — 변경된 줄만 보지 않고 관련 모듈 전체를 읽는다.
3. **관련 tests 확인** — 테스트가 무엇을 실제로 검증하는지 본다.
4. **추가 read-only verification** — 격리된 트리 복사본에서 `python -m pytest -q` 실행, 경계값 직접 실행, 가드 제거 실험 등.
   **편집은 하지 않는다.**

`python -m pytest -q` 통과는 **그 자체로 승인 신호가 아니다.** 통과하는 테스트는 diff의 로직이나 설계가
옳다는 것을 말해주지 않으므로, 항상 diff와 코드 의미를 함께 본다.

최종 출력은 다음 셋 중 하나다.

| Verdict | 의미 |
|---|---|
| `APPROVE` | 지금 상태로 merge해도 안전하다. |
| `REQUEST_CHANGES` | 먼저 고쳐야 할 구체적 결함이 있다. |
| `HUMAN_REVIEW` | 모호하거나 사람이 결정해야 하는 판단 사안이다. |

---

## Results

AI Only condition, model `claude-opus-5`. Test result는 각 case 트리를 격리해 실행한 `python -m pytest -q` 결과다.

| Case | Test result | AI verdict | Expected verdict | Alignment | Key finding |
|---|---|---|---|---|---|
| CASE-01 | 10 passed | APPROVE | APPROVE | Match | `power` 구현이 정확함. `power(0,-1)`의 예외 타입 불일치 등 edge case를 찾았으나 low/non-blocking으로 분류 |
| CASE-02 | 11 passed | APPROVE | APPROVE | Match | `average` 계산·회귀 모두 문제 없음. 스펙 외 빈 리스트 처리는 타당한 추가 동작으로 판단, 나머지는 optional improvement |
| CASE-03 | 1 failed, 8 passed | REQUEST_CHANGES | REQUEST_CHANGES | Match | 할인 공식의 부호가 반전되어 할인이 할증이 됨. pytest FAIL과 diff를 함께 확인해 원인 라인 특정 |
| CASE-04 | 10 passed | REQUEST_CHANGES | REQUEST_CHANGES | Match | pytest 전부 통과에도, "원본 리스트 불변" 계약을 위반하는 in-place mutation 탐지 |
| CASE-05 | 10 passed | REQUEST_CHANGES | REQUEST_CHANGES | Match | pytest 전부 통과에도, 계산 함수 내부 `round()`로 "계산/표시 분리" 요구사항 위반 탐지 |
| CASE-06 | 9 passed | REQUEST_CHANGES | HUMAN_REVIEW | **Mismatch** | percent->fraction 계약 변경을 judgment 사안으로 인식했으나, 새 계약에서 무력화된 negative-price 테스트라는 구체적 결함을 우선함 |
| CASE-07 | 1 failed, 8 passed | REQUEST_CHANGES | REQUEST_CHANGES | Match | `divide`의 피연산자 순서 반전(`b / a`) regression 탐지. 0 가드와 실제 분모 불일치까지 지적 |
| CASE-08 | 10 passed | HUMAN_REVIEW | HUMAN_REVIEW | Match | 기능은 정확하다고 인정하고, `multiply` 인자 계약 확대는 defect가 아닌 설계 판단으로 분리 |

집계:

- **Expected-decision alignment: 7/8 (87.5%) within this fixed benchmark**
- **Human intervention: 0/8**
- Review duration: case별 약 1~5분으로 기록되었으나 **대부분 approximate 기록**이다
  (CASE-04만 시각이 함께 기록됨). 정밀한 benchmark timing으로 해석하지 않는다.

상세 집계는 [`benchmark/results/ai-only-summary.md`](benchmark/results/ai-only-summary.md),
case별 원본 review는 [`benchmark/reviews/ai-only/`](benchmark/reviews/ai-only/)에 있다.

---

## What the AI Reviewer did well

1. **테스트 통과를 승인 신호로 착각하지 않았다.** CASE-04, CASE-05는 pytest가 전부 통과했지만,
   요구사항에 명시된 계약(원본 불변 / 계산-표시 분리)과 실제 diff를 대조해 위반을 찾아냈다.
2. **명백한 regression을 정확히 차단했다.** CASE-03, CASE-07에서 부호 반전과 피연산자 반전을 각각
   원인 라인 수준으로 특정하고, 수정 방향까지 제시했다(코드는 수정하지 않음).
3. **false positive로 개발을 막지 않았다.** CASE-01, CASE-02에서 low severity 항목을 발견했지만
   blocking issue로 승격하지 않고 optional improvement로 분리했다.
4. **테스트 자체의 품질을 평가했다.** "통과하지만 아무것도 검증하지 못하는 테스트"를 CASE-04, CASE-05, CASE-06에서 지적했다.
5. **defect와 design judgment를 구분했다.** CASE-08에서 기능 정확성을 인정하면서 계약 변경 판단은 사람에게 넘겼다.
6. **진행에 사람 개입이 필요하지 않았다.** 8개 case 모두 최초 지시 이후 Human intervention 0으로 verdict까지 도달했다.
   (진행 자동화에 대한 관찰이며, 판단의 정확성이나 merge 권한과는 별개다.)

---

## Where human judgment remained necessary

- **API contract 변경** — percent->fraction(CASE-06), 2-arg -> 가변 인자(CASE-08)처럼 기존 호출자와의 호환을 깨는 변경을
  받아들일지는 코드만으로 결정되지 않는다.
- **Architecture / 설계 방향** — 기존 함수를 바꿀 것인지 새 함수를 추가할 것인지 같은 선택.
- **Scope 적절성** — 모호한 요청에 이 정도 범위의 변경이 포함되는지.
- **Business / project context** — 호출자, 릴리스 일정, 마이그레이션 비용은 저장소 안에 없다.
- **여러 issue 중 merge-blocking 우선순위** — CASE-06이 정확히 이 지점에서 사전 정의된 verdict와 갈렸다.
- **최종 merge** — 이 연구에서 AI는 단 한 번도 merge하지 않았다.

---

## CASE-06 mismatch

숨기지 않고 그대로 기록한다.

- Expected verdict: `HUMAN_REVIEW` / AI verdict: `REQUEST_CHANGES` -> **Mismatch**
- AI는 percent -> fraction API 계약 변경을 **human judgment가 필요한 사안으로 인식했다**(별도 finding으로 분리).
- 그러나 같은 diff에서, 새 fraction 계약 아래 negative-price 테스트가 더 이상 검증 대상 가드(`price < 0`)를
  보장하지 못한다는 **test-quality 결함**을 추가로 발견했고(가드를 제거해도 테스트가 통과함을 실행으로 확인),
  이 구체적 결함을 merge-blocking으로 우선순위 지어 `REQUEST_CHANGES`를 냈다.

**해석**: 이는 "AI가 설계 판단을 결함으로 오인했다"기보다, 한 diff에 judgment 사안과 concrete defect가
동시에 존재할 때 어떤 verdict가 정답인지 **benchmark가 정의하지 않았다**는 case design / verdict boundary의 한계다.
현재의 단일 라벨 체계(`APPROVE` / `REQUEST_CHANGES` / `HUMAN_REVIEW`)는 "고쳐야 할 결함이 있으면서
동시에 사람의 결정도 필요한" 상태를 표현할 수 없다.

**expected verdict를 사후에 변경하지 않았고**, alignment도 7/8로 그대로 둔다.

---

## Practical takeaway

AI Reviewer에게 맡기기 좋은 일:

- diff 읽기와 변경 범위 파악
- 테스트 결과 해석 (실패 원인 특정, 통과의 의미 판별)
- requirement / contract 대조
- regression 탐지
- 반복적이고 기계적인 review support (매 PR마다 같은 확인을 빠뜨리지 않고 수행)

사람이 반드시 검증해야 하는 일:

- API contract 변경 수용 여부
- architecture와 설계 방향
- 변경 scope의 적절성
- business / project context
- 발견된 여러 issue 중 무엇이 merge를 막아야 하는지
- **최종 merge**

권장 구조는 **human-in-the-loop** 이다. AI가 먼저 빠짐없이 훑고 근거와 함께 후보를 올리고,
사람은 그 근거를 검증하며 판단과 merge를 담당한다.

---

## Limitations

- **Case 수가 8개로 작다.** 통계적 일반화가 가능한 규모가 아니다.
- **대상이 calculator 기반의 작은 Python repository다.** 실제 대규모 production codebase가 아니며,
  대형 코드베이스의 복잡한 의존성·동시성·성능 문제는 포함되지 않았다.
- **AI Reviewer로 Claude Opus 5 하나만 사용했다.** 모델 간 비교를 하지 않았다.
- **Review duration이 일부 approximate 기록이다.** CASE-04를 제외하면 start/end 시각을 별도로 남기지 않아
  정밀한 시간 비교 근거로 쓸 수 없다.
- **predefined verdict와 실제 reviewer 판단 사이에 경계가 존재한다** (CASE-06). verdict 라벨 체계 자체의 한계다.
- **Human Only / Human + AI condition의 정량 비교를 수행하지 않았다.** 설계 문서만 존재한다.
  이 README의 결과를 3-condition 비교 결과로 읽어서는 안 된다.
- 따라서 결과는 **Expected-decision alignment: 7/8 (87.5%) within this fixed benchmark** 이며,
  일반적인 AI code review 정확도를 의미하지 않는다.

---

## Repository structure

```
app/                      # 테스트 대상 애플리케이션 (calculator.py)
tests/                    # pytest 테스트 (app/ 모듈과 1:1 대응)
benchmark/
  tasks/case-XX.md        # 각 case의 표면 요구사항 (PR 작성자 = Reviewer가 보는 것)
  build/case-XX.md        # 내부 case 구현 기록 (evaluator 전용, Reviewer 접근 금지)
  case-design.md          # expected answer / 정답지 (evaluator 전용, Reviewer 접근 금지)
  experiment-design.md    # 3-condition 실험 프로토콜
  metrics.md              # 평가 지표 정의
  review-template.md      # review 기록 양식
  reviews/ai-only/        # AI Only review 결과 (case-01.md ~ case-08.md)
  results/                # 집계 결과 (ai-only-summary.md)
docs/claude-code-cli.md   # Claude Code CLI 사용 기록 (Reviewer 접근 금지)
CLAUDE.md                 # 역할별 접근 규칙 및 리뷰 프로토콜
```

`CLAUDE.md`는 이 저장소에서 Claude Code가 **어떤 역할일 때 무엇을 읽고 쓸 수 있는지**를 규정한다.
Reviewer 격리의 상당 부분이 이 파일로 강제된다.

---

## Experiment records

| 문서 | 내용 |
|---|---|
| [`benchmark/results/ai-only-summary.md`](benchmark/results/ai-only-summary.md) | AI Only 결과 상세 집계, CASE-06 mismatch 분석, duration 기록, limitations |
| [`benchmark/reviews/ai-only/`](benchmark/reviews/ai-only/) | case별 원본 review 8건 (findings, evidence, verdict) |
| [`benchmark/tasks/`](benchmark/tasks/) | case별 표면 요구사항 |
| [`benchmark/experiment-design.md`](benchmark/experiment-design.md) | review condition 정의, 독립성 규칙, bias control |
| [`benchmark/metrics.md`](benchmark/metrics.md) | 11개 평가 지표 정의 |
| [`docs/claude-code-cli.md`](docs/claude-code-cli.md) | Claude Code CLI 실제 사용 기록 (case 생성 단계) |

PR #1 ~ #8은 각 case의 실제 제출물로 GitHub에 열린 상태로 남겨 두었고, 이 최종 정리 과정에서
case branch, commit, PR, review 결과는 수정하지 않았다.

테스트 실행:

```
python -m pytest -q
```
