# 두 성장 법칙은 다른 중간값을 준다

**한국어 · Reliability Lab 11 · 풀이가 있는 신뢰성 실험**

반지름과 로그 반지름의 선형 보간은 같은 끝점을 지나지만 중간 크기가 다릅니다. 두 끝점만으로 성장 법칙은 정해지지 않습니다.

## 예제 실행

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 11 --seed 7
```

## 질문

100과 400 사이 중간값은 무엇인가요?

## 기준 출력: 난수 시드 7

```json
{
  "early_radius": 100.0,
  "late_radius": 400.0,
  "linear_midpoint": 250.0,
  "constant_log_growth_midpoint": 200.0
}
```

## 결과 해석

선형 반지름은 250, 일정한 로그 성장은 기하평균 200을 줍니다. 각각 가정에 의존합니다.

## 추가 실험

두 곡선을 0.25와 0.75에서 계산하세요.

## 한계

예제는 하나의 수치적 메커니즘을 분리합니다. 실제 데이터에서의 중요성이나 인과관계를 증명하지 않으며 공식 평가기를 대체하지 않습니다. 가정, 출처와 원본 데이터를 보존하고 허용된 데이터로 검증하세요.

기계의 도움으로 각색한 판본이며, 원어민의 검증된 교정을 받지 않았습니다. 수정을 환영합니다. 사실관계의 기준은 영어판이고 코드와 수치는 유지됩니다. 자동 검사는 언어 품질을 보증하지 않습니다.

[Source code](../../tools/experiments.py) · [Canonical English](../en/11-growth-law.md) · [Sources and scope](../../SOURCES.md)
