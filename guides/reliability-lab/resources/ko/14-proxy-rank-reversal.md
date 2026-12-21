# 국소 검증은 공식 방법 순위를 뒤집을 수 있다

**한국어 · Reliability Lab 14 · 풀이가 있는 신뢰성 실험**

국소 대리 평가는 순위가 목표 평가로 옮겨질 때 선택에 도움이 됩니다. 높은 국소 점수만으로는 증명되지 않으며 동점은 동률 순위로 처리해야 합니다.

## 예제 실행

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 14 --seed 7
```

## 질문

Spearman -1은 무엇을 뜻하나요?

## 기준 출력: 난수 시드 7

```json
{
  "local_scores": [
    1.0,
    2.0,
    2.0,
    4.0
  ],
  "official_scores": [
    4.0,
    2.0,
    2.0,
    1.0
  ],
  "tie_aware_spearman": -1.0,
  "constant_series_correlation": null
}
```

## 결과 해석

중앙 동점을 포함해 순서가 정확히 반대입니다. 상수 계열의 상관은 정의되지 않아 null을 반환합니다.

## 추가 실험

한 점수를 바꿔 동점을 깨고 순위를 다시 계산하세요.

## 한계

예제는 하나의 수치적 메커니즘을 분리합니다. 실제 데이터에서의 중요성이나 인과관계를 증명하지 않으며 공식 평가기를 대체하지 않습니다. 가정, 출처와 원본 데이터를 보존하고 허용된 데이터로 검증하세요.

기계의 도움으로 각색한 판본이며, 원어민의 검증된 교정을 받지 않았습니다. 수정을 환영합니다. 사실관계의 기준은 영어판이고 코드와 수치는 유지됩니다. 자동 검사는 언어 품질을 보증하지 않습니다.

[Source code](../../tools/experiments.py) · [Canonical English](../en/14-proxy-rank-reversal.md) · [Sources and scope](../../SOURCES.md)
