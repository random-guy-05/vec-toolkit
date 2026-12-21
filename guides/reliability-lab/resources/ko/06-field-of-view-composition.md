# 비율 증가는 집단 성장을 증명하지 않는다

**한국어 · Reliability Lab 06 · 풀이가 있는 신뢰성 실험**

관측 비율은 시야에 의존합니다. 한 유형의 세포를 제거하면 다른 유형의 수는 그대로여도 그 비율이 올라갈 수 있습니다.

## 예제 실행

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 06 --seed 7
```

## 질문

두 번째 집단이 성장했나요?

## 기준 출력: 난수 시드 7

```json
{
  "early_counts": [
    900,
    100
  ],
  "late_counts": [
    90,
    100
  ],
  "early_fraction": [
    0.9,
    0.1
  ],
  "late_fraction": [
    0.47368421052631576,
    0.5263157894736842
  ],
  "unchanged_heart_count": true,
  "warning": "A changed observed fraction need not mean more heart cells."
}
```

## 결과 해석

아닙니다. 100개 세포 그대로입니다. 첫 집단이 900에서 90개 관측으로 줄어 두 번째 비율이 커집니다.

## 추가 실험

총수를 고정하고 유형 사이에서 세포를 옮겨 보세요.

## 한계

예제는 하나의 수치적 메커니즘을 분리합니다. 실제 데이터에서의 중요성이나 인과관계를 증명하지 않으며 공식 평가기를 대체하지 않습니다. 가정, 출처와 원본 데이터를 보존하고 허용된 데이터로 검증하세요.

기계의 도움으로 각색한 판본이며, 원어민의 검증된 교정을 받지 않았습니다. 수정을 환영합니다. 사실관계의 기준은 영어판이고 코드와 수치는 유지됩니다. 자동 검사는 언어 품질을 보증하지 않습니다.

[Source code](../../tools/experiments.py) · [Canonical English](../en/06-field-of-view-composition.md) · [Sources and scope](../../SOURCES.md)
