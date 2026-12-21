# 裁剪会在没有生物增长时改变 RMS 半径

**简体中文 · Reliability Lab 12 · 可靠性实验与解答**

RMS 半径相对于观测点云自身中心计算。中心裁剪移除远处点，即使保留的细胞不移动，半径也会减小。

## 运行示例

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 12 --seed 7
```

## 思考问题

裁剪后的点云为什么半径更小？

## 参考输出：随机种子 7

```json
{
  "full_rms": 1.7226292470793867,
  "cropped_rms": 1.0827934049272807,
  "retained_cells": 4852,
  "biological_growth": 0
}
```

## 结果解释

距离超过 1.5 的点被排除。这里没有模拟发育，差异完全来自观测过程。

## 扩展练习

只裁剪一侧，重新计算中心和半径。

## 适用范围

示例只隔离一个数值机制，不能证明它在真实数据中的影响程度，不能识别因果关系，也不能替代官方评估器。请保留建模假设、来源记录和原始数据，并使用允许的数据验证决策。

本版本经过机器辅助改编，尚未经母语使用者认证审校。欢迎纠错。英文为事实参考版本；代码和数学数值保持一致。自动测试验证程序行为与页面结构，不证明语言表达或生物学解释正确。

[Source code](../../tools/experiments.py) · [Canonical English](../en/12-crop-rms.md) · [Sources and scope](../../SOURCES.md)
