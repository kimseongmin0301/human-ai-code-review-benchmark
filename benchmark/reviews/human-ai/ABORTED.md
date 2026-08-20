# Human + AI Condition — Planned, Not Completed

이 디렉터리에는 Human + AI condition의 case별 review 결과가 존재하지 않는다.
이 문서는 그 사실과 이유를 기록한다.

## 상태

- Human + AI condition은 **원래 실험 계획에 포함되어 있었다.**
  프로토콜은 `benchmark/experiment-design.md`, 지표 정의는 `benchmark/metrics.md`,
  출력 형식은 `CLAUDE.md`의 Reviewer review output 규칙에 정의되어 있다.
- 그러나 **Human + AI quantitative review는 수행하지 않았다.**
- `benchmark/reviews/human-ai/case-01.md` ~ `case-08.md`는 생성되지 않았다.
- **Human + AI의 우월성에 대한 수치나 결과는 존재하지 않는다.**
  다른 결과 문서에도 Human + AI의 alignment, verdict 분포, finding 수치는 기록하지 않았다.

## 중단 사유

1. **Learning effect**
   Human Only와 AI Only를 CASE-01~08 전체에 대해 먼저 수행한 뒤
   동일한 CASE를 다시 검토하면, reviewer가 이미 해당 diff와 자신의 이전 판단을
   알고 있는 상태에서 review하게 된다. 이때의 판단은 review condition의 효과와
   이전 노출의 효과가 섞인 결과가 된다.

2. **동일 CASE 재노출로 인한 비독립성**
   같은 CASE를 세 번째로 검토하는 것은 앞의 두 condition과 독립적인
   비교 조건으로 보기 어렵다. 세 condition을 같은 8개 CASE로 순차 수행하는 설계는
   condition 간 차이와 노출 순서의 효과를 분리하지 못한다.
   (원래 설계에는 Set A / Set B 분배를 통한 bias control이 포함되어 있었으나,
   이번 수행에서는 Human Only와 AI Only가 동일한 8개 CASE 전체를 사용했다.)

3. **task specification의 불충분함 확인**
   실험 수행 과정에서, 일부 task의 요구사항이 무엇이 defect이고 무엇이
   design decision인지 판단하기에 충분히 상세하지 않다는 점이 확인되었다.
   API contract, backward compatibility, edge-case policy가 명시되지 않은 지점에서는
   reviewer가 자체 가정을 세워야 했다. 이 상태에서 세 번째 condition의 수치를
   추가로 산출해도 condition 간 차이로 해석하기 어렵다.

따라서 **현재 CASE-01~08로 Human + AI 정량 비교를 계속하지 않기로 결정했다.**

## 대신 제시한 것

Human + AI를 정량 결과로 제시하는 대신,
완료된 Human Only / AI Only 결과와 실험 수행 과정에서 얻은 observation을 바탕으로
다음 구조를 **practical recommendation**으로 제안한다.

```
PR
  ↓
AI First Review
  ↓
Human Validation / Judgment
  ↓
Human Final Merge Decision
```

이 recommendation은 `benchmark/results/final-conclusion.md`에 정리되어 있다.
정량적 우월성이 실험으로 입증된 결과가 아니라는 점도 그 문서에 함께 명시했다.

## 이 문서에 포함하지 않은 것

- expected verdict / case별 정답
- `benchmark/case-design.md`의 내부 설계 정보
- `benchmark/build/*`의 내부 구현 기록

## 관련 문서

- `benchmark/results/final-conclusion.md` — 연구 최종 결론 및 practical recommendation
- `benchmark/results/human-vs-ai-summary.md` — Human Only vs AI Only 비교 (완료된 범위)
- `benchmark/results/ai-only-summary.md` — AI Only 결과 집계
- `benchmark/experiment-design.md` — 원래의 3-condition 프로토콜
