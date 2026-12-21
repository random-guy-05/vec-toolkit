# 모든 유형의 평균이 올라가도 전체 평균은 내려갈 수 있다

**한국어 · Reliability Lab 17 · 풀이가 있는 신뢰성 실험**

전체 평균은 유형별 발현과 구성 비율에 함께 의존합니다. 낮은 발현 유형의 비중 증가가 각 유형 내부의 증가를 압도할 수 있습니다.

## 예제 실행

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 17 --seed 7
```

## 질문

두 유형 모두 증가하는데 전체는 왜 감소하나요?

## 기준 출력: 난수 시드 7

```json
{
  "type_means_before": [
    1.0,
    8.0
  ],
  "type_means_after": [
    2.0,
    9.0
  ],
  "aggregate_before": 7.3,
  "aggregate_after": 2.7
}
```

## 결과 해석

혼합 구성이 낮은 발현 세포 쪽으로 이동합니다. 구성 효과가 유형 내부 증가보다 큽니다.

## 추가 실험

비율을 고정하고 전체 변화 방향을 다시 계산하세요.

## 한계

예제는 하나의 수치적 메커니즘을 분리합니다. 실제 데이터에서의 중요성이나 인과관계를 증명하지 않으며 공식 평가기를 대체하지 않습니다. 가정, 출처와 원본 데이터를 보존하고 허용된 데이터로 검증하세요.

기계의 도움으로 각색한 판본이며, 원어민의 검증된 교정을 받지 않았습니다. 수정을 환영합니다. 사실관계의 기준은 영어판이고 코드와 수치는 유지됩니다. 자동 검사는 언어 품질을 보증하지 않습니다.

[Source code](../../tools/experiments.py) · [Canonical English](../en/17-composition-simpson.md) · [Sources and scope](../../SOURCES.md)
