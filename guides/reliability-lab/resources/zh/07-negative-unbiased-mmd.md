# 无偏 MMD 估计值为什么可以为负

**简体中文 · Reliability Lab 07 · 可靠性实验与解答**

总体平方核距离非负，但有限样本无偏估计器去掉对角项后可能为负。有偏经验估计器保留这些项，两者不应混淆。

## 运行示例

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 07 --seed 7
```

## 思考问题

两个估计值为什么符号不同？

## 参考输出：随机种子 7

```json
{
  "unbiased_mmd_squared": -0.8617044036602768,
  "biased_mmd_squared": 0.0029603131031104013,
  "population_distance_nonnegative": true
}
```

## 结果解释

对角修正改变有限样本估计。负估计值不表示总体距离为负。

## 扩展练习

固定核函数，将第二组样本移远并观察两种估计。

## 适用范围

示例只隔离一个数值机制，不能证明它在真实数据中的影响程度，不能识别因果关系，也不能替代官方评估器。请保留建模假设、来源记录和原始数据，并使用允许的数据验证决策。

本版本经过机器辅助改编，尚未经母语使用者认证审校。欢迎纠错。英文为事实参考版本；代码和数学数值保持一致。自动测试验证程序行为与页面结构，不证明语言表达或生物学解释正确。

[Source code](../../tools/experiments.py) · [Canonical English](../en/07-negative-unbiased-mmd.md) · [Sources and scope](../../SOURCES.md)
