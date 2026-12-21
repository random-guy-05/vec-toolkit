# 많은 변형은 많은 방법 계열이 아니다

**한국어 · Reliability Lab 16 · 풀이가 있는 신뢰성 실험**

높은 통합 상관은 소수 계열 사이의 차이만 반영할 수 있습니다. 같은 계열의 비슷한 변형을 잘 정렬한다는 보장은 없습니다.

## 예제 실행

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 16 --seed 7
```

## 질문

통합 상관과 계열 내부 상관이 같나요?

## 기준 출력: 난수 시드 7

```json
{
  "pooled_spearman": 0.9352941176470588,
  "within_family_spearman": [
    0.39999999999999997,
    0.39999999999999997,
    -0.7999999999999999,
    -0.39999999999999997
  ],
  "independent_families": 4,
  "variants": 16,
  "lesson": "Many variants do not create many independent method families."
}
```

## 결과 해석

예제의 계열 간 신호는 강하고 내부 잡음은 작습니다. 내부 상관은 시드에 따라 바뀌며 이 변동도 보여야 합니다.

## 추가 실험

계열 수는 그대로 두고 변형만 늘리세요.

## 한계

예제는 하나의 수치적 메커니즘을 분리합니다. 실제 데이터에서의 중요성이나 인과관계를 증명하지 않으며 공식 평가기를 대체하지 않습니다. 가정, 출처와 원본 데이터를 보존하고 허용된 데이터로 검증하세요.

기계의 도움으로 각색한 판본이며, 원어민의 검증된 교정을 받지 않았습니다. 수정을 환영합니다. 사실관계의 기준은 영어판이고 코드와 수치는 유지됩니다. 자동 검사는 언어 품질을 보증하지 않습니다.

[Source code](../../tools/experiments.py) · [Canonical English](../en/16-method-family-dependence.md) · [Sources and scope](../../SOURCES.md)
