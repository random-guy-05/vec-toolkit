# 측정하지 않은 유전자는 측정된 영이 아니다

**한국어 · Reliability Lab 19 · 풀이가 있는 신뢰성 실험**

없는 유전자를 영으로 채우면 측정 여부가 숨겨집니다. 측정 마스크는 결측값 대체 전에 이 차이를 보존합니다.

## 예제 실행

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 19 --seed 7
```

## 질문

묵시적 영 채우기는 어떤 정보를 잃나요?

## 기준 출력: 난수 시드 7

```json
{
  "measured_zero": {
    "gene": "G",
    "measured": true,
    "value": 0
  },
  "absent_panel_gene": {
    "gene": "G",
    "measured": false,
    "value": null
  },
  "zero_fill_cannot_preserve_measurement_status": true
}
```

## 결과 해석

측정 상태입니다. 예제는 measured를 유지하고 측정하지 않은 값을 null로 표시합니다.

## 추가 실험

처리 실패로 빠진 값도 추가해 세 경우를 구별하세요.

## 한계

예제는 하나의 수치적 메커니즘을 분리합니다. 실제 데이터에서의 중요성이나 인과관계를 증명하지 않으며 공식 평가기를 대체하지 않습니다. 가정, 출처와 원본 데이터를 보존하고 허용된 데이터로 검증하세요.

기계의 도움으로 각색한 판본이며, 원어민의 검증된 교정을 받지 않았습니다. 수정을 환영합니다. 사실관계의 기준은 영어판이고 코드와 수치는 유지됩니다. 자동 검사는 언어 품질을 보증하지 않습니다.

[Source code](../../tools/experiments.py) · [Canonical English](../en/19-unmeasured-is-not-zero.md) · [Sources and scope](../../SOURCES.md)
