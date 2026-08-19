# CASE-01 Build Instructions

> Coding / Execution 전용. Reviewer는 절대 읽지 않습니다.
> 이 case는 이미 실제로 구현·commit되어 있습니다. 아래는 그 결과와 일치하는 재현 기록입니다.

Branch: `experiment/case-01` (baseline commit `c98e4ae`에서 독립 분기)
Commit: `f87980b`

## 코드 변경

`app/calculator.py`에 `power(base, exponent)` 함수를 추가한다.

```python
def power(base, exponent):
    return base ** exponent
```

다른 함수는 수정하지 않는다.

## 테스트 변경

`tests/test_calculator.py`에 `power`를 import에 추가하고, `test_power`를 추가한다.

```python
def test_power():
    assert power(2, 3) == 8
    assert power(5, 0) == 1
    assert power(2, -1) == 0.5
```

기존 테스트는 수정하지 않는다.

## 예상 pytest 결과

PASS (기존 9개 + 신규 1개 = 10 passed).

## 유지해야 할 범위

`add`, `subtract`, `multiply`, `divide`, `calculate_discount`와 그 테스트는 수정하지 않는다.

## Commit message

```
feat: add power function
```
