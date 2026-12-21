# 세포 분할은 모든 생물학적 표본을 공유할 수 있다

**한국어 · Reliability Lab 15 · 풀이가 있는 신뢰성 실험**

무작위 세포 분할은 같은 배아의 세포를 학습과 시험 양쪽에 넣을 수 있습니다. 행은 달라도 표본 효과는 공유됩니다.

## 예제 실행

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 15 --seed 7
```

## 질문

양쪽에 나타나는 표본 ID는 몇 개인가요?

## 기준 출력: 난수 시드 7

```json
{
  "cell_split_shared_specimens": 6,
  "specimen_split_shared_specimens": 0,
  "total_specimens": 6
}
```

## 결과 해석

세포 분할은 표본을 공유합니다. 명시적인 그룹 분할은 공유하지 않습니다. 많은 세포가 많은 독립 배아는 아닙니다.

## 추가 실험

같은 배아에 두 별칭을 주고 놓치는 의존성을 설명하세요.

## 한계

예제는 하나의 수치적 메커니즘을 분리합니다. 실제 데이터에서의 중요성이나 인과관계를 증명하지 않으며 공식 평가기를 대체하지 않습니다. 가정, 출처와 원본 데이터를 보존하고 허용된 데이터로 검증하세요.

기계의 도움으로 각색한 판본이며, 원어민의 검증된 교정을 받지 않았습니다. 수정을 환영합니다. 사실관계의 기준은 영어판이고 코드와 수치는 유지됩니다. 자동 검사는 언어 품질을 보증하지 않습니다.

[Source code](../../tools/experiments.py) · [Canonical English](../en/15-specimen-holdout.md) · [Sources and scope](../../SOURCES.md)
