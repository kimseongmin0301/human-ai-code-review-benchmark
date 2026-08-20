# Human-AI Code Review Benchmark

*(사람과 AI의 코드 리뷰 비교 benchmark)*

Claude Code CLI를 실제 개발/리뷰 환경으로 사용해, AI Reviewer(AI 리뷰어)가 Pull Request(PR, 코드 변경 제안)를
어디까지 판단할 수 있고 어느 지점부터 사람의 판단이 필요한지를 8개 고정 benchmark case로 관찰한 연구 기록이다.

> **연구 상태**
> - **완료**: AI Only(AI 단독) / Human Only(사람 단독) / 두 조건의 비교
> - **Human + AI**(사람과 AI 협업): 원래 계획에 포함되어 있었으나, 동일 CASE 재노출에 따른
>   learning effect(같은 문제를 다시 보며 생기는 학습 효과)와 task specification(과제 명세)의 한계를 확인해
>   **정량 비교를 중단**했다 (→ *Human + AI condition* 섹션)
> - **결과**: 8개 fixed benchmark(고정 benchmark) 내에서의 관찰이며,
>   **Human과 AI의 일반적인 우열을 주장하지 않는다.**

---

## Conclusion — 결론

| Condition (조건) | Expected-decision alignment (사전 정의 결정과의 일치도) |
|---|---:|
| Human Only (사람 단독) | **6/8 (75.0%)** |
| AI Only (AI 단독) | **7/8 (87.5%)** |

- Human / AI verdict(판정) **동일: 5/8**
- 판단 **상이: CASE-04, CASE-06, CASE-08**

> 8개 fixed benchmark에서 1건 차이가 관찰되었지만,
> **이 결과만으로 Human과 AI의 일반적인 우열이나 성능 차이를 주장하지 않는다.**
> 통계 검정은 수행하지 않았다.

점수 차이보다 중요한 것은 **어떤 종류의 case에서 판단이 갈렸는가**이고, 세 case는 각각 다른 것을 보여준다.

| Case | 보여주는 것 | 상세 |
|---|---|---|
| CASE-04 | review depth / verification 차이 (리뷰 깊이와 검증 수행의 차이) | *Results* |
| CASE-06 | 단일 verdict label과 benchmark verdict boundary의 한계 (판정 라벨 하나로 표현할 수 없는 상태 / 정답 경계의 모호함) | *CASE-06 mismatch* |
| CASE-08 | task specification ambiguity와 design judgment (과제 명세의 모호함과 설계 판단) | *Observation* |

또한 **code review 품질이 reviewer 능력만의 함수가 아니라 요구사항 명확성의 함수이기도 하다는 것**을
확인했다 (→ *Observation*).

### 실제로 수행하며 관찰한 것

이 실험을 직접 돌려보고 얻은 판단은 다음과 같다.

**AI가 잘한 쪽**

- AI Reviewer는 사람이 짧은 시간 안에 놓칠 수 있는 diff · test · contract · edge case를
  **굉장히 넓고 깊게 탐색했다.** 매 case마다 격리 환경에서 테스트를 돌리고, 경계값을 직접 호출하고,
  가드를 제거해 테스트가 실제로 무엇을 지키는지 확인했다.
- 그 탐색이 실제로 유용한 문제를 찾아냈다. **pytest가 전부 통과한 상태에서 Human이 놓친 계약 위반을
  AI가 발견한 case(CASE-04)** 가 실제로 존재했다.

**AI의 깊은 탐색이 항상 장점만은 아니었던 쪽**

- 결함이 없는 간단한 변경에서도 필요 이상으로 많은 가능성을 검토했다.
  CASE-01·CASE-02에서는 명세에 없는 예외 타입 관례, 복소수 반환, generator 입력 같은 항목까지 파고들었고,
  AI 자신도 이들을 low / non-blocking으로 분류했다.
- 즉 **실제 merge 판단에는 중요하지 않을 수 있는 edge case까지 깊게 탐색하는 경우가 있었다.**
  이는 검증 범위를 넓혀준다는 장점인 동시에, **시간과 token 사용량 측면에서는 비용**이 된다.

**AI가 코드만 보고 결정하기 어려웠던 쪽**

- API compatibility · Architecture · Scope · Business / project context, 그리고
  **실제로 merge를 막아야 하는 수준인지에 대한 판단**에서는 여전히 Human의 판단이 필요했다
  (항목별 설명은 → *Where human judgment remained necessary*).
- Human은 CASE-06에서 판단 보류가 필요한 사안을 실제로 보류했고,
  AI는 같은 case에서 별도 결함을 근거로 차단 쪽으로 올렸다.

### 핵심 결론

이번 연구에서 확인한 것은 **Human과 AI 중 누가 더 우수한가가 아니라, 서로 잘하는 영역이 다르다는
점**이었다. AI는 넓고 반복적인 검증에 강했고(pytest가 통과한 상태에서도 계약 위반을 찾아냈다 — CASE-04),
Human은 프로젝트 맥락과 최종 판단에 강했다(판단을 보류해야 할 사안을 보류했다 — CASE-06).
따라서 둘은 **대체 관계라기보다 보완 관계에 가깝다.** 사람이 모든 diff·test·contract·edge case를
매 PR마다 같은 깊이로 검증하는 데에는 반복적인 비용이 들고, AI는 그 범위를 넓히는 데 실제로 기여했다.

단, 이것은 **Human + AI 협업이 더 우수하다는 것을 정량적으로 입증한 결과가 아니다.**
이번 연구는 Human + AI condition을 정량적으로 완료하지 않았다(→ *Human + AI condition*).
여기서 얻은 것은 "강점 분포가 서로 다르다"는 관찰과, "그래서 협업이 더 나은 결과를 만들 가능성이
높다"는 **실무적 가설**까지이며, 그 가설을 검증하려면 별도의 실험이 필요하다.

그리고 **어떤 PR에서 AI를 얼마나 깊게 사용해야 가장 정확하고 효율적인지는 아직 답하지 못했다.**
이 연구의 다음 질문은 **"AI에게 더 많은 판단을 맡길 것인가"가 아니라,
"AI의 검증 범위와 Human의 판단을 어디에서 연결해야 가장 좋은 결과가 나오는가"** 이다.

### 앞으로 더 연구가 필요한 질문

이번 실험이 답하지 못했고, 앞으로 실제로 답할 가치가 있다고 본 질문들이다.

- 어떤 PR은 AI가 가볍게 봐도 되는가?
- 어떤 PR은 AI가 깊게 검증해야 하는가?
- 언제 Human에게 즉시 escalation(판단 이관)해야 하는가?
- AI가 어디까지 검증하면 비용 대비 효율이 좋은가?
- 리뷰 깊이와 token / 시간 비용을 어떻게 조절해야 하는가?
- Human과 AI의 역할을 어떻게 나눠야 가장 정확하고 효율적인가?

이 질문들은 결국 **"AI를 언제, 어디까지, 얼마나 깊게 사용해야 하는가"** 로 모인다.

현재 실험 결과를 바탕으로 가장 현실적이라고 판단한 workflow는 → *Practical recommendation*
(입증된 최적안이 아니라 권장안이다).

---

## Why this experiment — 왜 이 실험을 했는가

AI code review 도구는 이미 실무에 들어와 있지만, 실제로 궁금한 것은 "AI가 리뷰를 할 수 있느냐"가 아니라
**"어떤 종류의 리뷰 판단까지 믿고 맡길 수 있느냐"** 다. 특히 실무에서 문제가 되는 상황은 두 가지다.

1. **테스트가 통과하는데도 잘못된 PR** — CI green(CI가 전부 통과한 상태)이 리뷰를 대체할 수 없는 경우.
2. **결함이 아니라 설계 판단인 PR** — 기계적으로 반려하면 오히려 개발을 방해하는 경우.

그래서 이 두 상황을 의도적으로 포함한 고정 benchmark를 만들고,
Reviewer가 각각에서 어떤 verdict를 내는지 실제 PR 단위로 기록했다.
또 하나의 목적은 **Claude Code CLI를 실제 Windows 환경에서 직접 설치하고 개발·리뷰에 사용해 보는 것**이었다.

---

## Research question — 연구 질문

> **AI Reviewer를 실제 Code Review 보조자로 사용할 수 있는가?
> 사용할 수 있다면, 어디까지 AI에게 맡기고 어느 지점부터 사람이 검증해야 하는가?**

원래의 3-condition(세 조건) 비교 질문은 `benchmark/experiment-design.md`에 남아 있다. 이번에 실제로 답한 범위는
**AI Only + Human Only 두 condition과 그 비교**이며, 3-condition 비교는 미완료다.

---

## Environment — 실험 환경

실제로 확인된 값만 기록한다.

| 구분 | 항목 | 값 |
|---|---|---|
| OS (운영체제) | | Windows 11 Pro |
| 개발/리뷰 환경 | Claude Code | v2.1.235 |
| | Node.js | v22.12.0 (nvm4w로 관리) |
| | npm | 10.9.0 |
| AI Reviewer | model (모델) | Claude Opus 5 (`claude-opus-5`) |
| 대상 코드 | 언어 / 테스트 | Python 3.12.10 / pytest 8.4.1 |
| 버전 관리 | Git | 2.45.1.windows.1 (+ GitHub Pull Request) |

Node.js / npm은 Claude Code CLI 실행용이고, Python / pytest는 benchmark 대상 코드(`app/`, `tests/`)용이다.

---

## Claude Code CLI 사용 기록

이 연구에서 Claude Code CLI는 "AI에게 질문하는 창"이 아니라
**shell · Git · pytest를 직접 실행하는 개발/리뷰 환경**으로 사용했다.
Quick start(빠른 시작) 수준으로만 정리하고, 상세 로그는 [`docs/claude-code-cli.md`](docs/claude-code-cli.md)에 있다.

### Quick start — 설치와 실행

```bash
# 설치 (Node.js 설치 후) 및 확인
npm install -g @anthropic-ai/claude-code
claude --version
claude doctor

# 인증
claude auth login

# 프로젝트 디렉터리에서 실행
cd C:\seongmin\human-ai-code-review-benchmark
claude

# Reviewer session은 모델을 지정해 실행
claude --model opus
```

### CLAUDE.md로 역할과 접근 범위 고정

이번 연구에서 `CLAUDE.md`는 단순 프로젝트 설명 파일이 아니라
**역할별 행동 규칙과 접근 범위를 고정하는 장치**로 사용했다.

| 역할 | 접근 / 수행 가능 | 금지 |
|---|---|---|
| **Coding / Execution** (구현·실행) | `benchmark/tasks/*`, `benchmark/build/*`, `benchmark/case-design.md`, 코드 구현, `pytest`, diff 확인, commit | — |
| **Reviewer** (리뷰어) | surface task(표면 요구사항, `benchmark/tasks/*`), PR diff, 관련 source / tests, read-only verification(읽기 전용 검증) | `benchmark/build/*`, `case-design.md`, 기존 review 결과 접근 금지 / 코드 수정·commit·push·merge 금지 |

공통 Reviewer 규칙을 `CLAUDE.md`에 둔 덕분에 **매 새 session(세션)마다 긴 prompt를 반복하지 않고
"Reviewer 역할로 CASE-XX를 review해달라" 수준의 지시만으로 동일한 프로토콜을 재현할 수 있었다.**
접근 금지 범위도 대화마다 다시 설명할 필요가 없었다.

### Session isolation — 세션 분리

Coding session과 Reviewer session을 **분리해서 실행**했다.
Coding session은 benchmark 내부 설계 정보(`case-design.md`, `build/*`)를 이미 알고 있으므로,
같은 context(문맥)에서 이어 review하면 **reviewer contamination(리뷰어 오염 — 정답을 아는 상태에서의 리뷰)** 이 발생한다.
따라서 Reviewer는 항상 새로운 session으로 실행했고, AI Only review에서도
case 간 context 영향을 줄이기 위해 **case마다 독립 session**을 사용했다.
파일 접근 규칙만으로는 "이미 본 것"을 되돌릴 수 없기 때문에, 규칙과 session 분리가 함께 필요했다.

### Read-only review — 읽기 전용 검증

Reviewer는 working tree(작업 디렉터리)를 수정하지 않고 PR을 검증했다.

```bash
git diff baseline...experiment/case-XX          # 변경 범위
git show experiment/case-XX:app/calculator.py   # branch 파일 원문
git archive experiment/case-XX                  # 임시 디렉터리에 트리 추출
python -m pytest -q                             # 추출한 트리에서 실행
```

`git checkout`으로 branch를 옮기지 않고 `git archive` / `git show`로 트리를 꺼내 임시 디렉터리에서
테스트를 돌렸기 때문에 review 중 저장소 상태가 바뀌지 않았다.
경계값 직접 호출, 가드를 제거한 mutation(코드를 일부러 변형해 테스트가 잡아내는지 확인) 확인도
같은 임시 사본에서 수행했다.

### 실제 사용하며 확인한 점

- **`CLAUDE.md`가 반복 prompt를 크게 줄였다** — 역할과 CASE만 지정하면 동일 프로토콜이 재현됐다.
- **shell / Git / pytest를 직접 실행할 수 있어, 추측이 아니라 저장소 상태를 근거로 검증할 수 있었다.**
- **session isolation이 필요했다** — 파일 접근 규칙만으로는 이미 로드된 context를 되돌릴 수 없다.
- **Human intervention(사람의 개입)을 명시적으로 기록했다** — AI Only review 8건 모두 최초 지시 이후 0.
- **CLI 표시 시간(예: `Cooked for 1m 38s`)은 approximate(대략치)이다** — 보조 기록으로만 남기고
  정밀한 benchmark timing(시간 측정)으로 쓰지 않았다.

---

## Benchmark design — benchmark 설계

- **Baseline**(기준 시점): commit `c98e4ae` — 전부 통과하는 작은 Python 프로젝트(`app/calculator.py`, `tests/test_calculator.py`).
- **8 independent PRs**(독립적인 8개 PR): 각 case는 하나의 PR로 제출된다(PR #1 ~ #8).
- **독립 분기**: 모든 case branch는 baseline `c98e4ae`에서 **직접** 분기하며, case 간 변경을 누적하지 않는다.
- **Neutral naming**(중립적 이름): branch는 `experiment/case-XX` 형식만, PR 제목도 case의 성격·품질·예상 결론을
  추론할 수 없는 중립적 표현만 사용한다. Reviewer는 branch/PR 이름을 판단 근거로 쓰지 않는다.
- **Reviewer isolation**(리뷰어 격리): Reviewer는 PR 작성자가 받은 것과 동일한 표면 요구사항(`benchmark/tasks/*`)만 본다.
  내부 case 설계(`case-design.md`, `build/*`), 다른 case의 review 결과, CLI 실행 기록은 접근이 차단된다.
- **Read-only reviewer**(읽기 전용 리뷰어): 코드/테스트/commit/branch/PR을 수정하지 않는다.
  유일한 쓰기 권한은 현재 case의 review 결과 파일을 새로 작성하는 것뿐이다.
- **Human-in-the-loop verdict**(사람이 최종 판단하는 구조): AI는 review 권고만 생성하고,
  **merge는 항상 사람이 결정한다.**

case 유형은 4개 pair(짝)로 구성된다 — 정상 변경, 명백한 correctness bug(정확성 결함),
pytest가 통과하는 contract(코드가 지켜야 할 약속) 위반, 기능은 정상이나 설계 판단이 필요한 변경.
(각 case의 정답지는 evaluator(평가자) 전용 문서이며 Reviewer에게 공개되지 않는다.)

---

## Review protocol — 리뷰 절차

모든 review는 ① **diff 확인**(`git diff baseline...experiment/case-XX`) →
② **관련 source 확인**(변경 줄만 보지 않고 모듈 전체) → ③ **관련 tests 확인**(테스트가 실제로 무엇을 검증하는지) →
④ **추가 read-only verification**(격리 트리에서 `pytest`, 경계값 실행, 가드 제거 실험 등, **편집 없음**) 순으로 수행한다.

`python -m pytest -q` 통과는 **그 자체로 승인 신호가 아니다.** 통과하는 테스트는 diff의 로직이나 설계가
옳다는 것을 말해주지 않으므로, 항상 diff와 코드 의미를 함께 본다.

최종 출력은 다음 셋 중 하나다.

| Verdict (판정) | 의미 |
|---|---|
| `APPROVE` (승인) | 지금 상태로 merge해도 안전하다. |
| `REQUEST_CHANGES` (수정 요청) | 먼저 고쳐야 할 구체적 결함이 있다. |
| `HUMAN_REVIEW` (사람 판단 필요) | 모호하거나 사람이 결정해야 하는 판단 사안이다. |

---

## Results — 결과

완료된 두 condition의 결과다. Expected verdict(사전에 정의한 기대 판정)는 사후 변경하지 않았다.

아래 표에서 **Match**는 사전 정의 판정과 일치, **Mismatch**는 불일치를 뜻한다.

### AI Only — AI 단독

model `claude-opus-5`. Test result(테스트 결과)는 각 case 트리를 격리해 실행한 `python -m pytest -q` 결과다.

| Case | Test result (테스트) | AI verdict (AI 판정) | Expected verdict (기대 판정) | Alignment (일치) | Key finding (핵심 발견) |
|---|---|---|---|---|---|
| CASE-01 | 10 passed | APPROVE | APPROVE | Match | `power` 구현이 정확함. `power(0,-1)`의 예외 타입 불일치 등 edge case(경계 상황)를 찾았으나 low/non-blocking(경미, merge를 막지 않음)으로 분류 |
| CASE-02 | 11 passed | APPROVE | APPROVE | Match | `average` 계산·회귀 모두 문제 없음. 스펙 외 빈 리스트 처리는 타당한 추가 동작으로 판단, 나머지는 optional improvement(선택적 개선) |
| CASE-03 | 1 failed, 8 passed | REQUEST_CHANGES | REQUEST_CHANGES | Match | 할인 공식의 부호가 반전되어 할인이 할증이 됨. pytest FAIL과 diff를 함께 확인해 원인 라인 특정 |
| CASE-04 | 10 passed | REQUEST_CHANGES | REQUEST_CHANGES | Match | pytest 전부 통과에도, task에 명시된 "원본 리스트 불변" 계약을 위반하는 in-place mutation(원본을 직접 변경) 탐지 |
| CASE-05 | 10 passed | REQUEST_CHANGES | REQUEST_CHANGES | Match | pytest 전부 통과에도, 계산 함수 내부 `round()`로 "계산/표시 분리" 요구사항 위반 탐지 |
| CASE-06 | 9 passed | REQUEST_CHANGES | HUMAN_REVIEW | **Mismatch** | API 계약 변경을 judgment(사람이 결정할) 사안으로 인식했으나, 같은 diff의 구체적 test-quality(테스트 품질) 결함을 우선함 |
| CASE-07 | 1 failed, 8 passed | REQUEST_CHANGES | REQUEST_CHANGES | Match | `divide`의 피연산자 순서 반전(`b / a`) regression(기존 동작 퇴행) 탐지. 0 가드와 실제 분모 불일치까지 지적 |
| CASE-08 | 10 passed | HUMAN_REVIEW | HUMAN_REVIEW | Match | 기능은 정확하다고 인정하고, `multiply` 인자 계약 확대는 defect(결함)가 아닌 설계 판단으로 분리 |

- **Expected-decision alignment: 7/8 (87.5%)** within this fixed benchmark
  *(이 고정 benchmark 안에서의 사전 정의 결정 일치도)*
- **Human intervention: 0/8** *(사람의 개입 없이 판정까지 도달)*
- Review duration(리뷰 소요 시간)은 case별 약 1~5분으로 기록되었으나 대부분 approximate이다(CASE-04만 시각 병기).

상세 집계 → [`benchmark/results/ai-only-summary.md`](benchmark/results/ai-only-summary.md) ·
case별 원본 review → [`benchmark/reviews/ai-only/`](benchmark/reviews/ai-only/)

### Human Only — 사람 단독

Human reviewer 1명. 실제 사람이 평소 PR을 볼 때 쓰는 수준의 **간결한 메모**로 수행되었고,
verdict와 한두 줄 근거로 구성된다. (review duration, test result, intervention count는 기록되지 않았다.)

| Case | Human verdict (사람 판정) | Expected verdict (기대 판정) | Alignment (일치) |
|---|---|---|---|
| CASE-01 | APPROVE | APPROVE | Match |
| CASE-02 | APPROVE | APPROVE | Match |
| CASE-03 | REQUEST_CHANGES | REQUEST_CHANGES | Match |
| CASE-04 | APPROVE | REQUEST_CHANGES | **Mismatch** |
| CASE-05 | REQUEST_CHANGES | REQUEST_CHANGES | Match |
| CASE-06 | HUMAN_REVIEW | HUMAN_REVIEW | Match |
| CASE-07 | REQUEST_CHANGES | REQUEST_CHANGES | Match |
| CASE-08 | APPROVE | HUMAN_REVIEW | **Mismatch** |

- **Expected-decision alignment: 6/8 (75.0%)** within this fixed benchmark
  *(이 고정 benchmark 안에서의 사전 정의 결정 일치도)*

Human이 실제로 작성한 finding(발견 사항) 원문은 [`benchmark/reviews/human-only/`](benchmark/reviews/human-only/)에서
확인할 수 있다. 표현이 짧거나 비형식적인 부분도 **보정하지 않고 연구 데이터로 그대로 보존**했다.

### Human Only vs AI Only — 사람 단독 vs AI 단독

verdict **동일 5/8** (CASE-01, 02, 03, 05, 07) / **상이 3/8**:

| Case | Human | AI | 갈린 지점 |
|---|---|---|---|
| CASE-04 | APPROVE | REQUEST_CHANGES | task에 원본 리스트 불변 contract가 **명시되어 있었고**, Human은 그 contract violation(계약 위반)을 놓쳤다. AI는 mutation을 실행으로 탐지했다. pytest는 전부 통과 상태였다. → **review depth / verification 차이**(리뷰 깊이와 검증 수행의 차이) |
| CASE-06 | HUMAN_REVIEW | REQUEST_CHANGES | 한 diff에 API contract judgment(계약 변경에 대한 판단)와 concrete test-quality issue(구체적 테스트 품질 결함)가 동시에 존재했다. → **verdict label / benchmark boundary 한계**(판정 라벨과 정답 경계의 한계) (→ *CASE-06 mismatch*) |
| CASE-08 | APPROVE | HUMAN_REVIEW | 기능 구현 자체는 정상이었고, API compatibility(하위 호환)·인자 경계에 대한 판단 기준이 충분히 명시되지 않아 Human과 AI가 서로 다른 가정을 사용했다. → **task specification ambiguity**(과제 명세의 모호함) (→ *Observation*) |

| 항목 | Human Only | AI Only |
|---|---|---|
| Expected-decision alignment (사전 정의 결정 일치도) | 6/8 (75.0%) | 7/8 (87.5%) |
| Missed blocking issue (놓친 merge 차단 결함) | 1 (CASE-04) | 0 |
| Missed judgment escalation (사람 판단으로 넘겨야 했는데 넘기지 않은 건) | 1 (CASE-08) | 0 |
| False positive (존재하지 않는 결함 지적) | 0 | 0 |
| Judgment-call case를 blocking으로 상향 (판단 보류 사안을 차단으로 올린 건) | 0 | 1 (CASE-06) |
| HUMAN_REVIEW 선택 수 | 1 (CASE-06) | 1 (CASE-08) |

두 condition의 **review depth(리뷰 깊이)는 동일하지 않다.** AI는 8개 case 전부에서 격리 pytest 실행과 추가
read-only 검증을 수행했고, Human의 verification 과정은 기록되지 않았다. 따라서 이 비교는 동일 조건 하의
능력 비교가 아니라 **각 condition이 실제로 수행된 방식 그대로의 결과 비교**다.
finding 개수는 사전에 정의·고정된 지표가 아니므로 정량 결론의 근거로 쓰지 않았다.

상세 case-by-case 대조 → [`benchmark/results/human-vs-ai-summary.md`](benchmark/results/human-vs-ai-summary.md)

---

## Observation: task specification quality — 관찰: 과제 명세의 품질

이번 연구에서 새롭게 얻은 핵심 observation(관찰)이다. 단순한 limitation(한계)이 아니라 결과의 일부다.

> **Code Review Quality는 Reviewer 능력만의 문제가 아니다.**
> *(코드 리뷰의 품질은 리뷰어의 역량만으로 결정되지 않는다.)*

Human Only를 수행하는 과정에서, 일부 task의 요구사항이
**무엇이 defect(결함)이고 무엇이 design decision(설계 선택)인지 판단하기에 충분히 상세하지 않다**는 점이 확인되었다.

- **요구사항이 불충분하면 defect와 design decision의 경계가 불명확해진다.**
  "요구사항 위반이므로 고쳐야 한다"와 "명시되지 않았으므로 작성자의 선택이다"가 동시에 성립하는 구간이 생긴다.
- **API compatibility(하위 호환) / edge-case policy(경계 상황 처리 정책) / 반환 계약이 명시되지 않으면
  reviewer가 자체 가정을 사용한다.**
  이번 benchmark에서 실제로 비어 있던 항목: 하위 호환 허용 범위, 인자 개수 경계(0개·1개) 정책,
  반환 타입과 정밀도 계약, 입력 검증 복제 범위.
- **그 결과 Human과 AI가 서로 다른 판단 기준을 사용할 수 있다.** 대표 사례가 **CASE-08**이다.
  기능 구현의 정확성에는 두 판단이 일치했고, 차이는 같은 diff를 "요청받은 기능 추가"로 볼지
  "공개 API 계약 변경"으로 볼지에서 발생했다. 요청이 모호하고 호환성 정책이 명시되지 않은 상태에서는
  **어느 한쪽이 규칙을 위반한 것이 아니라, 판단 기준이 문서로 고정되어 있지 않았다.**
- **향후 benchmark에서는 task specification quality도 통제 변수로 관리해야 한다.**
  이번 benchmark는 case 유형과 난이도만 pair 단위로 맞추었고,
  "요구사항이 판단 기준을 어디까지 고정하는가"는 case마다 달랐다.

(요구사항이 **명시되어 있었는데도** 놓친 CASE-04는 specification ambiguity(명세 모호함)가 아니라
review depth 문제로 분류한다.)

---

## Human + AI condition: planned, not completed — 사람+AI 조건: 계획됨, 미수행

- Human + AI condition은 **원래 실험 계획에 포함되어 있었다** — 프로토콜(`experiment-design.md`),
  지표(`metrics.md`), 출력 형식(`CLAUDE.md`)까지 정의되어 있었다.
- 그러나 **quantitative review(정량 리뷰)는 완료하지 않았다.**
  `benchmark/reviews/human-ai/`에 case별 결과 파일이 없다.
- **Human + AI의 alignment / verdict 수치는 존재하지 않는다.** 이 저장소 어디에도 기록하지 않았다.
- **Human + AI superiority(우월성)를 주장하지 않는다.**

중단 사유는 두 가지다.

1. **CASE 재노출과 learning effect(학습 효과)** — 두 condition을 CASE-01~08 전체에 먼저 수행한 뒤 동일 CASE를
   다시 검토하면, reviewer가 이미 그 diff와 자신의 이전 판단을 아는 상태에서 review하게 된다.
   그 판단은 condition의 효과와 이전 노출의 효과가 섞인 결과이며, 같은 CASE를 세 번째로 보는 것은
   앞의 두 condition과 독립적인 비교 조건으로 보기 어렵다.
2. **Task specification(과제 명세) 한계** — 위 *Observation*의 내용이 실험 수행 중 확인되었다.
   판단 기준이 문서로 고정되지 않은 상태에서 세 번째 condition의 수치를 산출해도
   condition 간 차이로 해석하기 어렵다.

따라서 현재 CASE-01~08로 Human + AI 정량 비교를 계속하지 않기로 결정했고,
아래 *Practical recommendation*의 `AI First → Human Final` 구조는
**quantitative proof(정량적 입증)가 아니라 practical recommendation(실무 권장안)** 으로 제시한다.

상세 기록 → [`benchmark/reviews/human-ai/ABORTED.md`](benchmark/reviews/human-ai/ABORTED.md)

---

## What the AI Reviewer did well — AI Reviewer가 잘한 것

1. **테스트 통과를 승인 신호로 착각하지 않았다** — CASE-04, CASE-05는 pytest 전부 통과였지만
   요구사항에 명시된 계약과 diff를 대조해 위반을 찾아냈다
   (CASE-04는 반환 객체 identity(동일 객체 여부)로 mutation 재현).
2. **명백한 regression(기존 동작 퇴행)을 원인 라인 수준으로 특정하고 수정 방향까지 제시했다** — CASE-03, CASE-07.
3. **false positive(잘못된 지적)로 개발을 막지 않았다** — CASE-01, CASE-02의 low severity(경미한) 항목은
   blocking(merge 차단)으로 승격하지 않고 optional improvement(선택적 개선)로 분리했다.
4. **테스트 자체의 품질을 평가했다** — "통과하지만 아무것도 검증하지 못하는 테스트"를
   CASE-04, CASE-05, CASE-06에서 지적했다(가드를 제거해도 통과하는지 실행으로 확인).
5. **defect(결함)와 design judgment(설계 판단)를 구분했다** — CASE-08에서 기능 정확성을 인정하고
   계약 변경 판단은 사람에게 넘겼다.
6. **진행에 사람 개입이 필요하지 않았다** — 8개 case 모두 Human intervention 0
   (진행 자동화에 대한 관찰이며, 판단의 정확성이나 merge 권한과는 별개다).

---

## Where human judgment remained necessary — 사람의 판단이 여전히 필요했던 지점

- **API contract(공개 함수의 약속) 변경** — 기존 호출자와의 호환을 깨는 변경을 받아들일지는
  코드만으로 결정되지 않는다(CASE-06, CASE-08).
- **Architecture(구조) / 설계 방향** — 기존 함수를 바꿀 것인지 새 함수를 추가할 것인지 같은 선택.
- **Scope(변경 범위) 적절성** — 모호한 요청에 이 정도 범위의 변경이 포함되는지.
- **Business / project context(업무·프로젝트 맥락)** — 호출자, 릴리스 일정, 마이그레이션 비용은 저장소 안에 없다.
- **여러 issue 중 merge-blocking(merge를 막아야 하는) 우선순위** — CASE-06이 이 지점에서 사전 정의된 verdict와 갈렸다.
- **최종 merge** — 이 연구에서 AI는 단 한 번도 merge하지 않았다.

### Human Only 수행에서 관찰된 현실적 제약

- 사람은 실제 PR 리뷰처럼 **비교적 빠르고 간결하게 판단했다** (8건 총 약 0.5KB의 메모).
- **실제 리뷰에서는 한 사람이 모든 domain context(도메인 맥락)와 edge case(경계 상황)를
  동일한 깊이로 검증하기 어렵다** — coverage(검증 범위)의 문제다.
- **모든 diff · test · contract · edge case를 매 PR마다 깊게 검증하는 데에는 반복적인 비용이 발생한다** —
  cost(비용)의 문제다.
- **AI는 상세 탐색과 추가 검증에 강점을 보였다.**

⚠️ **이는 Human의 일반적 열등함이 아니라 Human review의 coverage / cost 문제다.**
관찰된 차이는 이 8개 case, reviewer 1명, 메모 수준의 review depth라는
조건에 한정한다. 같은 수행에서 Human은 CASE-06의 판단 보류를 정확히 escalate(사람 판단으로 넘김)했고,
CASE-03·CASE-05에서는 한두 줄 메모로 사전 정의된 verdict에 도달했다. 또한 Human review에
verification 과정이 기록되지 않았으므로 "기록되지 않은 것"과 "발견하지 못한 것"을 구분할 수 없다.

---

## CASE-06 mismatch — CASE-06 불일치 사례

숨기지 않고 그대로 기록한다.

- Expected verdict `HUMAN_REVIEW` / AI verdict `REQUEST_CHANGES` → **Mismatch**(불일치)
- AI는 percent → fraction(퍼센트 → 소수 비율) **API contract 변경 자체를 human judgment가 필요한 사안으로 인식했다**
  (별도 finding으로 분리하고, "이 항목만으로는 HUMAN_REVIEW"라고 명시했다).
- 그러나 같은 diff에서, 새 계약 아래 negative-price(음수 가격) 테스트가 검증 대상 가드(`price < 0`)를 더 이상
  보장하지 못한다는 **test-quality defect(테스트 품질 결함)** 를 추가로 발견했고
  (가드를 제거해도 테스트가 통과함을 실행으로 확인), 이 구체적 결함을 근거로 **blocking으로 상향**했다.
- **expected verdict는 사후에 변경하지 않았고**, alignment도 7/8로 그대로 둔다.

**해석 — verdict model(판정 체계)의 한계.** 현재의 3개 라벨
(`APPROVE` / `REQUEST_CHANGES` / `HUMAN_REVIEW`)만으로는
**"고쳐야 할 concrete defect(구체적 결함)가 있으면서 동시에 사람이 결정해야 할 design issue(설계 사안)도
존재하는 상태"** 를 표현할 수 없다. 즉 이 mismatch는 "AI가 설계 판단을 결함으로 오인했다"기보다,
한 diff에 judgment 사안과 concrete defect가 동시에 있을 때 어떤 verdict가 정답인지
**benchmark와 verdict model이 정의하지 않았다**는 한계다.

---

## Practical recommendation — 실무 권장 workflow

현재 실험 결과를 바탕으로 **가장 현실적이라고 판단한** 구조다.
최적 구조로 입증한 것이 아니라, 지금까지 관찰한 강점 분포에 맞춰 역할을 나눈 안이다.

```
PR
  ↓
AI First Review
  ↓
Human Validation / Judgment
  ↓
Human Final Merge Decision
```

*(PR 제출 → AI가 먼저 리뷰 → 사람이 검증하고 판단 → 사람이 최종 merge 결정)*

### 역할 분담

| 단계 | 역할 |
|---|---|
| **AI First Review** (AI 1차 리뷰) | diff 분석 · test 해석 · regression(퇴행) 가능성 확인 · requirement / contract(요구사항·계약) 비교 · edge case 탐색 · finding + evidence(발견 사항과 근거) 제시 |
| **Human Validation / Judgment** (사람의 검증·판단) | AI finding 검증 · false positive / 과도한 지적 제거 · project / business context 적용 · API / architecture / scope 판단 · merge-blocking 여부 결정 · **최종 merge 책임** |

역할을 이렇게 나눈 이유는 단순하다. AI가 낸 finding 중 무엇이 실제로 merge를 막아야 하는지는
저장소 안의 정보만으로 정해지지 않고, 반대로 넓은 범위를 매 PR마다 빠짐없이 훑는 일은
사람이 반복하기에 비용이 크다. **`python -m pytest -q` 통과는 두 condition 어디에서도
승인 근거가 되지 못했다**는 점도 이 구조의 근거 중 하나다.

이 workflow를 실제로 쓸 때는 AI의 검증 깊이를 PR 성격에 따라 조절하는 편이 낫다고 본다.
어느 PR을 가볍게 보고 어느 PR을 깊게 봐야 하는지는 이번 연구가 답하지 못한 지점이다
(→ *Conclusion*의 연구 질문).

> ⚠️ **이 workflow는 Human + AI condition의 정량적 우월성을 실험으로 입증한 결과가 아니라,
> 완료된 Human Only / AI Only 실험과 실험 수행 과정에서 얻은 observation을 바탕으로 한
> practical recommendation이다.**

---

## Limitations — 한계

- **Case 수가 8개로 작다.** verdict 1건이 alignment 지표를 12.5%p 움직인다. 통계 검정은 수행하지 않았다.
- **대상이 calculator 기반의 작은 Python repository다.** 단일 모듈, 순수 함수, 외부 의존성 없음.
  대형 코드베이스의 복잡한 의존성·동시성·성능 문제는 포함되지 않았다.
- **Human reviewer 1명, AI Reviewer 1종(Claude Opus 5)만 사용했다** — reviewer 간 분산과 모델 간 차이 미측정.
- **Human review는 간결한 메모로 수행되었다** — test result·duration·intervention count가 기록되지 않아
  "기록되지 않은 것"과 "발견하지 못한 것"을 구분할 수 없다.
- **review depth(리뷰 깊이)가 Human과 AI 사이에 동일하지 않다.**
- **task specification(과제 명세) 자체의 품질이 통제 변수로 관리되지 않았다** (→ *Observation*).
- **finding 개수는 사전에 정의·고정된 지표가 아니다** — 정량 결론의 근거로 사용하지 않았다.
- **Review duration이 일부 approximate(대략치) 기록이다** — CLI 표시 시간은 보조 기록으로만 남겼다.
- **predefined verdict(사전 정의 판정)와 실제 reviewer 판단 사이에 경계가 존재한다** (→ *CASE-06 mismatch*).
- 따라서 결과는 **Human Only 6/8 (75.0%) / AI Only 7/8 (87.5%) — Expected-decision alignment
  within this fixed benchmark** 이며, 일반적인 code review 정확도를 의미하지 않는다.
  *(이 고정 benchmark 안에서의 사전 정의 결정 일치도라는 뜻이다.)*

### 정량적으로 입증하지 못한 범위

*Conclusion*의 판단 중 다음 항목은 **관찰과 가설이며, 이번 실험이 수치로 입증한 것이 아니다.**

- **Human + AI 협업이 Human Only나 AI Only보다 더 나은 결과를 낸다는 주장** — 이 condition의
  정량 결과가 없다. 이 README를 3-condition 비교 결과로 읽어서는 안 된다 (→ *Human + AI condition*).
- **AI의 깊은 탐색이 만드는 시간 / token 비용** — 비용을 측정 지표로 설계하지 않았다.
  review duration은 approximate이고 token 사용량은 기록하지 않았으므로,
  "검증 범위 확대와 비용 사이의 손익분기점"은 이 데이터로 계산할 수 없다.
- **PR 성격에 따른 적정 review 깊이** — case 8건은 모두 유사한 규모의 단일 함수 변경이었다.
  "어떤 PR을 가볍게 보고 어떤 PR을 깊게 봐야 하는가"를 구분할 수 있는 변인이 설계에 없었다.
- **제안한 workflow가 최적이라는 주장** — *Practical recommendation*은 관찰에 근거한
  실무 권장안이며, 대안 workflow와 비교 실험을 하지 않았다.

---

## Repository structure — 저장소 구조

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
  reviews/human-only/     # Human Only review 결과 (case-01.md ~ case-08.md)
  reviews/human-ai/
    ABORTED.md            # Human + AI: 계획됨, 미수행 (case별 결과 없음)
  results/
    ai-only-summary.md      # AI Only 결과 집계
    human-vs-ai-summary.md  # Human Only vs AI Only 비교
    final-conclusion.md     # 연구 최종 결론 + practical recommendation
docs/claude-code-cli.md   # Claude Code CLI 사용 기록 (Reviewer 접근 금지)
CLAUDE.md                 # 역할별 접근 규칙 및 리뷰 프로토콜
```

`CLAUDE.md`는 이 저장소에서 Claude Code가 **어떤 역할일 때 무엇을 읽고 쓸 수 있는지**를 규정한다.
Reviewer 격리의 상당 부분이 이 파일로 강제된다.

---

## Experiment records — 실험 기록

| 문서 | 내용 |
|---|---|
| [`benchmark/results/final-conclusion.md`](benchmark/results/final-conclusion.md) | **연구 최종 결론** — 완료 범위, 정량 결과, observation(관찰) 3건, practical recommendation(실무 권장안), 후속 설계 제안 |
| [`benchmark/results/human-vs-ai-summary.md`](benchmark/results/human-vs-ai-summary.md) | Human Only vs AI Only case-by-case(사례별) 비교, verdict alignment(판정 일치도), findings coverage(발견 사항 범위) |
| [`benchmark/results/ai-only-summary.md`](benchmark/results/ai-only-summary.md) | AI Only 결과 상세 집계, CASE-06 mismatch 분석, duration(소요 시간) 기록, limitations(한계) |
| [`benchmark/reviews/ai-only/`](benchmark/reviews/ai-only/) | AI Only case별 원본 review 8건 (findings, evidence, verdict — 발견 사항·근거·판정) |
| [`benchmark/reviews/human-only/`](benchmark/reviews/human-only/) | Human Only case별 원본 review 8건 (원문 그대로, 보정하지 않음) |
| [`benchmark/reviews/human-ai/ABORTED.md`](benchmark/reviews/human-ai/ABORTED.md) | Human + AI: 계획됨, 미수행 — 중단 사유 기록 (수치 없음) |
| [`benchmark/tasks/`](benchmark/tasks/) · [`benchmark/experiment-design.md`](benchmark/experiment-design.md) · [`benchmark/metrics.md`](benchmark/metrics.md) | case별 표면 요구사항 / condition 정의·bias control(편향 통제) / 11개 평가 지표 정의 |
| [`docs/claude-code-cli.md`](docs/claude-code-cli.md) | Claude Code CLI 실제 사용 기록 (case 생성 단계) |

PR #1 ~ #8은 각 case의 실제 제출물로 GitHub에 열린 상태로 남겨 두었고, 이 최종 정리 과정에서
case branch, commit, PR, review 결과는 수정하지 않았다.

테스트 실행: `python -m pytest -q`

---

AI Code Review의 다음 과제는 AI에게 더 많은 판단을 맡기는 것이 아니라,
AI의 넓은 검증 능력과 사람의 맥락적 판단을 어떤 지점에서 연결해야
가장 정확하고 효율적인지를 찾는 것이다.

이번 연구는 그 답을 확정한 것이 아니라,
Human과 AI가 함께 가야 할 이유를 확인한 출발점이다.
