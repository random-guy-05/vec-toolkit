# 정규화 발현으로 분자 수를 복원할 수 없는 경우

**한국어 · Reliability Lab 01 · 풀이가 있는 신뢰성 실험**

CP10K는 행의 총합을 제거합니다. 양의 계수에 공통 정수 인수가 있으면 가장 작은 양의 정규화 값이 한 분자를 뜻하지 않을 수 있습니다.

## 예제 실행

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 01 --seed 7
```

## 질문

첫 번째 행을 정확히 복원하지 못하는 이유는 무엇인가요?

## 기준 출력: 난수 시드 7

```json
{
  "input_counts": [
    [
      2.0,
      4.0,
      8.0
    ],
    [
      1.0,
      3.0,
      5.0
    ]
  ],
  "recovered_counts": [
    [
      1.0,
      2.0,
      4.0
    ],
    [
      1.0,
      3.0,
      5.0
    ]
  ],
  "exact_rows": 1,
  "lesson": "Normalization loses a common integer factor."
}
```

## 결과 해석

[2,4,8]과 [1,2,4]는 비율이 같아 구별할 수 없습니다. [1,3,5]에는 한 분자 관측이 포함됩니다.

## 추가 실험

[3,6,12]와 [1,6,12]를 각각 넣어 비교하세요.

## 한계

예제는 하나의 수치적 메커니즘을 분리합니다. 실제 데이터에서의 중요성이나 인과관계를 증명하지 않으며 공식 평가기를 대체하지 않습니다. 가정, 출처와 원본 데이터를 보존하고 허용된 데이터로 검증하세요.

기계의 도움으로 각색한 판본이며, 원어민의 검증된 교정을 받지 않았습니다. 수정을 환영합니다. 사실관계의 기준은 영어판이고 코드와 수치는 유지됩니다. 자동 검사는 언어 품질을 보증하지 않습니다.

[Source code](../../tools/experiments.py) · [Canonical English](../en/01-count-recovery.md) · [Sources and scope](../../SOURCES.md)
