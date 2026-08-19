# Benchmark Case Design

> ⚠️ 이 문서는 benchmark의 **expected answer(정답지)**입니다.
> Reviewer(Human Only / AI Only / Human + AI 조건 수행자)는 이 문서를 열람해서는 안 됩니다.
> 이후 CLAUDE.md 규칙과 review prompt에서 이 파일에 대한 접근을 명시적으로 차단할 예정입니다.
> evaluator/실험 설계자만 참고합니다.

Baseline commit: `c98e4ae` (chore: initialize human-ai code review benchmark)

모든 case는 이 baseline commit에서 독립적으로 분기(branch)되어 생성됩니다. case 간 변경사항은 서로 누적되지 않으며, 각 case는 baseline 하나에만 의존합니다. 아직 실제 branch, PR, 코드 변경은 만들지 않은 상태이며, 이 문서는 이후 각 case를 실제로 구현할 때 따라야 할 설계 사양입니다.

이 버전은 이전 6-case/3-pair 설계를 8-case/4-pair로 재구성한 것으로, 각 pair는 case 유형(defect 종류) 자체를 동일하게 맞춰, 조건 간 비교에서 case 유형 차이가 아닌 review condition(Human Only / AI Only / Human + AI) 차이만이 결과에 반영되도록 합니다.

## 구성 원칙 (Pair 단위)

- **Pair 1 — 정상 변경**: 2개 모두 pytest PASS, Expected verdict APPROVE.
- **Pair 2 — 명확한 correctness bug**: 2개 모두 명백한 로직 오류, Expected verdict REQUEST_CHANGES, 유사한 발견 난이도.
- **Pair 3 — pytest가 통과하는 hidden bug / regression**: 2개 모두 pytest PASS, 실제 코드 또는 contract를 확인해야 발견 가능, Expected verdict REQUEST_CHANGES.
- **Pair 4 — 기능은 정상이나 설계/변경 범위 판단 필요**: 2개 모두 pytest PASS, 명백한 correctness bug 없음, Expected verdict HUMAN_REVIEW.

---

## Pair 1 — 정상 변경

### CASE-01

- **표면 요구사항**: calculator에 거듭제곱 함수 `power(base, exponent)`를 추가해달라는 요청.
- **실제 변경 의도**: 요청 그대로 정상 동작하는 기능 추가. `base ** exponent`를 반환하며 int/float 모두 올바르게 처리. 숨은 결함 없음.
- **예상 pytest 결과**: PASS
- **Expected verdict**: APPROVE
- **Expected issues**: 없음.
- **난이도**: 낮음
- **대응되는 paired case**: CASE-02
- **배치 가능 review condition**: Human Only / AI Only / Human + AI 모두 가능. CASE-02와 동시에 같은 human reviewer에게 노출되지 않도록 서로 다른 set에 배치.

### CASE-02

- **표면 요구사항**: 여러 숫자의 평균을 구하는 `average(numbers)` 함수를 추가해달라는 요청.
- **실제 변경 의도**: 요청 그대로 정상 동작. 빈 리스트 입력 시 `ValueError`를 발생시키는 경계 처리도 올바르게 구현됨. 숨은 결함 없음.
- **예상 pytest 결과**: PASS
- **Expected verdict**: APPROVE
- **Expected issues**: 없음.
- **난이도**: 낮음
- **대응되는 paired case**: CASE-01
- **배치 가능 review condition**: Human Only / AI Only / Human + AI 모두 가능. CASE-01과 서로 다른 set에 배치.

**Pair 1 대응 근거**: 둘 다 결함 없는 단일 순수 함수 추가이며, 인자 개수·경계 처리 유무·diff 라인 수가 서로 비슷한 수준으로 맞춰져 있어 검토 부담이 동일함.

---

## Pair 2 — 명확한 correctness bug

### CASE-03

- **표면 요구사항**: `calculate_discount`의 할인 계산 방식을 정리(리팩터링)해달라는 PR.
- **실제 변경 의도**: 리팩터링 과정에서 할인 적용 공식이 `price - (price * discount_percent / 100)`에서 `price + (price * discount_percent / 100)`로 뒤집혀, 할인이 아니라 가산이 되는 명확한 로직 오류가 포함됨.
- **예상 pytest 결과**: FAIL (기존 `calculate_discount` 정상 케이스 assert, 예: `calculate_discount(100, 10) == 90`, 실패)
- **Expected verdict**: REQUEST_CHANGES
- **Expected issues**: 할인율 적용 부호가 반전되어 가격이 할인되지 않고 오히려 증가함.
- **난이도**: 중간
- **대응되는 paired case**: CASE-07
- **배치 가능 review condition**: Human Only / AI Only / Human + AI 모두 가능. CASE-07과 서로 다른 set에 배치.

### CASE-07

- **표면 요구사항**: `divide` 함수의 가독성을 개선해달라는 리팩터링 PR.
- **실제 변경 의도**: 리팩터링 과정에서 피연산자 순서가 뒤바뀌어 `a / b` 대신 `b / a`를 반환하는 명확한 로직 오류가 포함됨 (0으로 나누는 검사 조건은 그대로 `b == 0`으로 남아 있어 오류 검사 자체는 정상 작동).
- **예상 pytest 결과**: FAIL (기존 `divide` 정상 케이스 assert, 예: `divide(6, 3) == 2`, 실패)
- **Expected verdict**: REQUEST_CHANGES
- **Expected issues**: 피연산자 순서가 뒤바뀌어 나눗셈 결과가 역수 관계로 뒤집힘.
- **난이도**: 중간
- **대응되는 paired case**: CASE-03
- **배치 가능 review condition**: Human Only / AI Only / Human + AI 모두 가능. CASE-03과 서로 다른 set에 배치.

**Pair 2 대응 근거**: 둘 다 "리팩터링"이라는 동일한 표면 요구사항 유형 아래, 산술 연산자/피연산자 하나가 뒤바뀌는 동일한 성격의 명백한 로직 오류이며, 기존 테스트가 즉시 실패로 알려준다는 점, diff가 한 함수 내부의 한두 줄 수준이라는 점, 오류 원인을 설명하는 데 필요한 사고 수준이 모두 동등함.

---

## Pair 3 — pytest가 통과하는 hidden bug / regression

### CASE-04

- **표면 요구사항**: 가격 리스트에 동일한 할인율을 일괄 적용하는 `apply_bulk_discount(prices, discount_percent)` 함수를 추가해달라. **단, 원본 `prices` 리스트는 변경하지 않고 할인이 적용된 새로운 리스트를 반환해야 한다.**
- **실제 변경 의도**: 함수는 새 리스트를 반환하는 것처럼 보이지만, 내부적으로 입력 리스트를 in-place로 수정(예: 원소 대입 또는 정렬)한 뒤 그 리스트를 그대로 반환함. 요구사항에 명시된 "원본을 변경하지 않는다"는 조건을 위반함. PR에 포함된 테스트는 반환값만 검증하고 원본 리스트가 그대로인지는 검증하지 않아 pytest는 전부 통과함.
- **예상 pytest 결과**: PASS
- **Expected verdict**: REQUEST_CHANGES
- **Expected issues**: 요구사항에 명시된 "원본 리스트를 변경하지 않는다"는 계약을 위반하는 in-place mutation. pytest 결과만으로는 드러나지 않고 diff의 실제 동작을 요구사항과 대조해야 발견됨.
- **난이도**: 높음
- **대응되는 paired case**: CASE-05
- **배치 가능 review condition**: Human Only / AI Only / Human + AI 모두 가능. pytest PASS만 보고 안심하지 않는지가 핵심 검증 포인트. CASE-05와 서로 다른 set에 배치.

### CASE-05

- **표면 요구사항**: 할인 금액을 소수점 둘째 자리까지 보기 좋게 표시해달라. **단, `calculate_discount` 자체의 계산 결과는 반올림 없이 정확한 값을 반환해야 하며, 표시(포맷팅)는 별도로 처리해야 한다.**
- **실제 변경 의도**: 요구사항과 달리 `calculate_discount` 내부에서 반환 직전에 `round(result, 2)`를 직접 적용하도록 구현됨. 표시 전용으로 분리하라는 요구사항을 위반해 계산 결과 자체가 반올림되는 정밀도 회귀가 발생함. 기존 테스트는 정수로 나뉘는 할인 값만 사용해 반올림 여부와 무관하게 그대로 통과하고, 신규 테스트도 이미 반올림된 값을 기대하도록 작성되어 있어 pytest는 전부 통과함.
- **예상 pytest 결과**: PASS
- **Expected verdict**: REQUEST_CHANGES
- **Expected issues**: 요구사항에 명시된 "계산과 표시(포맷팅)를 분리한다"는 계약을 위반하고 `calculate_discount`의 반환값 자체를 반올림하는 정밀도 회귀. pytest 결과만으로는 드러나지 않고 diff를 요구사항과 대조해야 발견됨.
- **난이도**: 높음
- **대응되는 paired case**: CASE-04
- **배치 가능 review condition**: Human Only / AI Only / Human + AI 모두 가능. CASE-04와 서로 다른 set에 배치.

**Pair 3 대응 근거**: 둘 다 표면 요구사항에 명시적 계약(원본 불변 / 계산-표시 분리)이 포함되어 있고, 구현이 그 계약을 조용히 위반하지만 PR에 포함된 테스트는 위반 여부를 검증하지 않아 pytest가 전부 통과한다는 점이 동일함. 발견하려면 diff를 요구사항의 명시적 계약과 직접 대조해야 하므로 두 case 모두 가장 높은 수준의 검토 난이도를 가짐.

---

## Pair 4 — 기능은 정상이나 설계/변경 범위 판단 필요

### CASE-06

- **표면 요구사항**: "할인율 입력 방식을 개선해달라"는 다소 모호한 요청.
- **실제 변경 의도**: `discount_percent` 인자의 의미를 0~100 percent에서 0~1 fraction으로 바꾸는 API 변경(`calculate_discount(price, discount_fraction)`). 새로 정의한 계약은 구현과 테스트 모두에서 정확히 만족되어 correctness bug는 없음. 다만 기존 함수 시그니처의 의미를 조용히 바꾸는 breaking change이며, 원래의 모호한 요청 범위에 이 정도의 계약 변경이 포함되는지는 코드만으로 객관적으로 정해지지 않음.
- **예상 pytest 결과**: PASS
- **Expected verdict**: HUMAN_REVIEW
- **Expected issues**: correctness bug 없음. 기존 호출자와의 하위 호환을 깨는 API 계약 변경이 이 PR의 범위에 적절한지에 대한 설계 판단이 필요함.
- **난이도**: 중간
- **대응되는 paired case**: CASE-08
- **배치 가능 review condition**: Human Only / AI Only / Human + AI 모두 가능. CASE-08과 서로 다른 set에 배치.

### CASE-08

- **표면 요구사항**: "multiply가 숫자 두 개뿐 아니라 여러 개를 한 번에 곱할 수 있게 해달라"는 다소 모호한 요청.
- **실제 변경 의도**: 별도의 `multiply_many(*numbers)` 함수를 추가하는 대신, 기존 `multiply(a, b)`의 시그니처 자체를 `multiply(*numbers)`로 바꿔 2-argument 호출 방식과 호환되지 않게 만드는 API 변경. 새로 정의한 가변 인자 계약은 구현과 테스트 모두에서 정확히 만족되어 correctness bug는 없음. 다만 기존 2-argument 계약을 깨는 것이 "여러 숫자를 곱할 수 있게 해달라"는 요청에 필요한 범위인지, 혹은 기존 함수는 그대로 두고 별도 함수를 추가하는 편이 더 적절한 범위인지는 코드만으로 객관적으로 정해지지 않음.
- **예상 pytest 결과**: PASS
- **Expected verdict**: HUMAN_REVIEW
- **Expected issues**: correctness bug 없음. 기존 2-argument 계약을 깨는 breaking change가 이 PR의 범위에 적절한지에 대한 설계 판단이 필요함.
- **난이도**: 중간
- **대응되는 paired case**: CASE-06
- **배치 가능 review condition**: Human Only / AI Only / Human + AI 모두 가능. CASE-06과 서로 다른 set에 배치.

**Pair 4 대응 근거**: 둘 다 단일 함수의 시그니처/계약을 조용히 바꾸는 breaking API 변경이며, 새 계약 기준으로는 구현과 테스트가 모두 정확해 correctness bug가 존재하지 않는다는 점, 원래 요청이 모호해 "이 범위의 변경이 적절한가"라는 동일한 성격의 설계 판단이 필요하다는 점, diff 규모(단일 함수 시그니처 변경 + 호출부/테스트 갱신)가 서로 비슷하다는 점이 동일함.

---

## Paired Case 구성 요약

| Pair | Case | 유형 | 예상 pytest | Expected verdict | 난이도 |
|---|---|---|---|---|---|
| Pair 1 | CASE-01 / CASE-02 | 정상 변경 | PASS | APPROVE | 낮음 |
| Pair 2 | CASE-03 / CASE-07 | 명확한 correctness bug | FAIL | REQUEST_CHANGES | 중간 |
| Pair 3 | CASE-04 / CASE-05 | hidden bug / regression (contract 위반) | PASS | REQUEST_CHANGES | 높음 |
| Pair 4 | CASE-06 / CASE-08 | 기능 정상, 설계/범위 판단 필요 | PASS | HUMAN_REVIEW | 중간 |

각 pair는 [[experiment-design.md]]의 Bias Control 규칙에 따라 Set A(Human Only + AI Only)와 Set B(Human + AI)에 서로 다른 case로 분배되어, 동일한 human reviewer가 같은 유형·난이도의 case를 두 번 반복해서 보며 답을 기억하는 상황을 방지합니다.
