# 가까운 고유값은 PCA 축을 불안정하게 만든다

**한국어 · Reliability Lab 09 · 풀이가 있는 신뢰성 실험**

고유값이 반복되면 부분공간 안의 개별 축은 유일하지 않습니다. 작은 공분산 섭동이 행렬은 거의 바꾸지 않고 축을 크게 회전시킬 수 있습니다.

## 예제 실행

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 09 --seed 7
```

## 질문

약 45도 회전은 어떻게 생기나요?

## 기준 출력: 난수 시드 7

```json
{
  "covariance_perturbation": 1.4142135623730952e-08,
  "principal_axis_angle_degrees": 45.00000000000001,
  "eigenvalues": [
    0.1,
    1.0,
    1.0
  ]
}
```

## 결과 해석

가장 큰 두 고유값이 같기 때문입니다. 섭동이 같은 평면에서 다른 유효한 기저를 선택합니다.

## 추가 실험

주요 고유값 하나를 1.2로 바꿔 각도를 비교하세요.

## 한계

예제는 하나의 수치적 메커니즘을 분리합니다. 실제 데이터에서의 중요성이나 인과관계를 증명하지 않으며 공식 평가기를 대체하지 않습니다. 가정, 출처와 원본 데이터를 보존하고 허용된 데이터로 검증하세요.

기계의 도움으로 각색한 판본이며, 원어민의 검증된 교정을 받지 않았습니다. 수정을 환영합니다. 사실관계의 기준은 영어판이고 코드와 수치는 유지됩니다. 자동 검사는 언어 품질을 보증하지 않습니다.

[Source code](../../tools/experiments.py) · [Canonical English](../en/09-pca-eigenvalue-gap.md) · [Sources and scope](../../SOURCES.md)
