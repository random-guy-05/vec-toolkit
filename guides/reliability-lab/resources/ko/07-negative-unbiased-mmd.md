# 불편 MMD 추정값이 음수일 수 있는 이유

**한국어 · Reliability Lab 07 · 풀이가 있는 신뢰성 실험**

모집단의 제곱 커널 거리는 음수가 아닙니다. 그러나 불편 추정량은 대각항을 제거해 작은 표본에서 음수가 될 수 있습니다. 편향 추정량은 그 항을 포함합니다.

## 예제 실행

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 07 --seed 7
```

## 질문

두 추정값의 부호가 왜 다른가요?

## 기준 출력: 난수 시드 7

```json
{
  "unbiased_mmd_squared": -0.8617044036602768,
  "biased_mmd_squared": 0.0029603131031104013,
  "population_distance_nonnegative": true
}
```

## 결과 해석

대각 보정이 유한 표본 값을 바꾸기 때문입니다. 음의 추정값이 음의 모집단 거리를 뜻하지 않습니다.

## 추가 실험

커널을 고정하고 두 번째 표본을 멀리 이동시키세요.

## 한계

예제는 하나의 수치적 메커니즘을 분리합니다. 실제 데이터에서의 중요성이나 인과관계를 증명하지 않으며 공식 평가기를 대체하지 않습니다. 가정, 출처와 원본 데이터를 보존하고 허용된 데이터로 검증하세요.

기계의 도움으로 각색한 판본이며, 원어민의 검증된 교정을 받지 않았습니다. 수정을 환영합니다. 사실관계의 기준은 영어판이고 코드와 수치는 유지됩니다. 자동 검사는 언어 품질을 보증하지 않습니다.

[Source code](../../tools/experiments.py) · [Canonical English](../en/07-negative-unbiased-mmd.md) · [Sources and scope](../../SOURCES.md)
