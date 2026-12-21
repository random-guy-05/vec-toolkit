# 两种增长规律给出不同中点

**简体中文 · Reliability Lab 11 · 可靠性实验与解答**

线性插值半径与线性插值对数半径都通过相同端点，但中间尺寸不同。两个端点不足以确定增长规律。

## 运行示例

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 11 --seed 7
```

## 思考问题

100 和 400 之间的中点是多少？

## 参考输出：随机种子 7

```json
{
  "early_radius": 100.0,
  "late_radius": 400.0,
  "linear_midpoint": 250.0,
  "constant_log_growth_midpoint": 200.0
}
```

## 结果解释

线性半径得到 250；恒定对数增长得到几何平均数 200。结果均依赖各自假设。

## 扩展练习

在 0.25 和 0.75 处计算两条曲线。

## 适用范围

示例只隔离一个数值机制，不能证明它在真实数据中的影响程度，不能识别因果关系，也不能替代官方评估器。请保留建模假设、来源记录和原始数据，并使用允许的数据验证决策。

本版本经过机器辅助改编，尚未经母语使用者认证审校。欢迎纠错。英文为事实参考版本；代码和数学数值保持一致。自动测试验证程序行为与页面结构，不证明语言表达或生物学解释正确。

[Source code](../../tools/experiments.py) · [Canonical English](../en/11-growth-law.md) · [Sources and scope](../../SOURCES.md)
