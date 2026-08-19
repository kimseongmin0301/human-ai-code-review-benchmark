# CASE-02 Build Instructions

> Coding / Execution 전용. Reviewer는 절대 읽지 않습니다.
> 이 case는 이미 실제로 구현·commit되어 있습니다. 아래는 그 결과와 일치하는 재현 기록입니다.

Branch: `experiment/case-02` (baseline commit `c98e4ae`에서 독립 분기)
Commit: `f57ad73`

## 코드 변경

`app/calculator.py`에 `average(numbers)` 함수를 추가한다.

```python
def average(numbers):
    if len(numbers) == 0:
        raise ValueError("numbers must not be empty")
    return sum(numbers) / len(numbers)
```

다른 함수는 수정하지 않는다.

## 테스트 변경

`tests/test_calculator.py`에 `average`를 import에 추가하고, `test_average`와 `test_average_empty_list_raises`를 추가한다.

```python
def test_average():
    assert average([1, 2, 3]) == 2
    assert average([4]) == 4
    assert average([-2, 2]) == 0


def test_average_empty_list_raises():
    with pytest.raises(ValueError):
        average([])
```

기존 테스트는 수정하지 않는다.

## 예상 pytest 결과

PASS (기존 9개 + 신규 2개 = 11 passed).

## 유지해야 할 범위

`add`, `subtract`, `multiply`, `divide`, `calculate_discount`와 그 테스트는 수정하지 않는다.

## Commit message

```
feat: add average function
```
