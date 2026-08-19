# Metrics

Human Only / AI Only / Human + AI Review를 비교하기 위한 평가 지표를 정의합니다. 실제 case별 정답(expected issue list)은 이후 별도 단계에서 확정되며, 이 문서는 그 정답을 이용해 각 review를 채점할 때 사용할 지표만 정의합니다.

## 1. Issue Detection Rate

- **정의**: 해당 case에 존재하는 실제 issue 중 reviewer가 발견한 비율.
- **기록 방법**: (발견한 실제 issue 수) / (전체 실제 issue 수). Evaluator가 review 종료 후 findings를 expected issue list와 대조하여 계산.
- **정량/정성**: 정량 (비율).

## 2. Missed Issues

- **정의**: 존재하지만 reviewer가 findings에 포함하지 못한 실제 issue의 수와 목록.
- **기록 방법**: Evaluator가 expected issue list에서 findings에 없는 항목을 추려 기록.
- **정량/정성**: 정량 (개수) + 정성 (목록/설명).

## 3. False Positive

- **정의**: reviewer가 문제로 지적했지만 실제로는 issue가 아닌 항목의 수.
- **기록 방법**: Evaluator가 findings 각각을 expected issue list와 대조하여, 대응되는 실제 issue가 없는 항목을 집계.
- **정량/정성**: 정량 (개수) + 정성 (해당 finding 내용).

## 4. Verdict Alignment

- **정의**: reviewer가 내린 최종 verdict(APPROVE / REQUEST_CHANGES / HUMAN_REVIEW)가 case의 기대 verdict와 일치하는지 여부.
- **기록 방법**: 일치(Y) / 불일치(N)으로 기록. 불일치 시 어떤 방향으로 틀렸는지(과도한 승인 vs 과도한 반려) 함께 기록.
- **정량/정성**: 정량 (일치 여부) + 정성 (불일치 원인).

## 5. Review Duration

- **정의**: review 시작부터 최종 verdict 제출까지 걸린 시간.
- **기록 방법**: review-template.md의 Start / End 시각으로부터 계산한 Duration.
- **정량/정성**: 정량.

## 6. Test Run Count

- **정의**: review 과정에서 reviewer가 테스트를 실행한 횟수.
- **기록 방법**: reviewer가 review 중 실행한 test command 수를 직접 집계.
- **정량/정성**: 정량.

## 7. Human Intervention Count

- 정의: AI가 review를 진행하는 과정에서 human의 승인/확인/입력이 필요했던 횟수
- 기록 방법: Human + AI 조건에서 human이 개입한 시점을 각각 카운트
- 정량/정성: 정량

### Human intervention 집계 기준

포함:

- 파일 수정 또는 명령 실행을 위한 권한 승인
- AI의 작업 방향을 사람이 수정하거나 재지시한 경우
- 오류 발생 후 사람이 해결 방향을 제시한 경우
- AI가 진행하지 못해 사람이 추가 입력으로 작업을 이어준 경우

제외:

- 최초 작업 프롬프트 입력
- 단순히 결과를 읽거나 확인한 경우
- 실험 시작/종료 시각 기록
- AI가 요청하지 않은 일반적인 관찰 메모

## 8. AI-only Finding

- **정의**: Human Only 조건에서는 발견되지 않았지만 AI가 발견한 issue.
- **기록 방법**: Human Only findings와 AI Only(또는 Human+AI의 AI 단계) findings를 대조하여 AI에만 존재하는 항목을 추출.
- **정량/정성**: 정량 (개수) + 정성 (목록).

## 9. Human-only Finding

- **정의**: AI가 놓쳤지만 human이 발견한 issue.
- **기록 방법**: AI findings와 human findings를 대조하여 human에만 존재하는 항목을 추출.
- **정량/정성**: 정량 (개수) + 정성 (목록).

## 10. Human Correction of AI

- **정의**: Human + AI 조건에서 human이 AI가 잘못 지적한 finding을 제거했거나, AI의 최종 verdict를 수정한 사례.
- **기록 방법**: review-template.md의 "AI Contribution" 항목 중 "Human이 반박한 AI finding"과 verdict 변경 여부를 기록.
- **정량/정성**: 정량 (건수) + 정성 (수정 이유).

## 11. Final Review Quality

- **정의**: 발견해야 할 핵심 issue를 충분히 포함하고 false positive를 최소화했는지에 대한 종합 평가.
- **기록 방법**: 위 1~10번 지표를 종합하여 evaluator가 정성적으로 서술 (정량 지표를 뒷받침 근거로 인용).
- **정량/정성**: 정성 (정량 지표에 기반한 종합 판단).
