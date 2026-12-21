# 유형 간 공통 변화가 반드시 기술적이지는 않다

**한국어 · Reliability Lab 13 · 풀이가 있는 신뢰성 실험**

유형 간 중앙값은 공통 성분과 유형별 잔차를 나눕니다. 공통 성분을 기술적 효과라 부르려면 추가 가정이 필요합니다. 공통 생물 반응도 같은 패턴을 냅니다.

## 예제 실행

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 13 --seed 7
```

## 질문

계산으로 원인을 식별하나요?

## 기준 출력: 난수 시드 7

```json
{
  "observed_type_deltas": [
    [
      -1.0,
      1.5
    ],
    [
      -1.0,
      -0.5
    ],
    [
      -1.0,
      0.5
    ]
  ],
  "common_component": [
    -1.0,
    0.5
  ],
  "residual": [
    [
      0.0,
      1.0
    ],
    [
      0.0,
      -1.0
    ],
    [
      0.0,
      0.0
    ]
  ],
  "caveat": "Common biology and batch remain confounded without additional assumptions."
}
```

## 결과 해석

아닙니다. 넣어 둔 공통 성분은 복원하지만 같은 수치가 공통 생물 반응을 나타내도 모순되지 않습니다.

## 추가 실험

모든 유형에 같은 생물학적 효과를 추가하세요.

## 한계

예제는 하나의 수치적 메커니즘을 분리합니다. 실제 데이터에서의 중요성이나 인과관계를 증명하지 않으며 공식 평가기를 대체하지 않습니다. 가정, 출처와 원본 데이터를 보존하고 허용된 데이터로 검증하세요.

기계의 도움으로 각색한 판본이며, 원어민의 검증된 교정을 받지 않았습니다. 수정을 환영합니다. 사실관계의 기준은 영어판이고 코드와 수치는 유지됩니다. 자동 검사는 언어 품질을 보증하지 않습니다.

[Source code](../../tools/experiments.py) · [Canonical English](../en/13-common-shift-confounding.md) · [Sources and scope](../../SOURCES.md)
