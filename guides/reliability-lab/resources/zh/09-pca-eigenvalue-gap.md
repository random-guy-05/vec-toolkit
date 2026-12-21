# 接近的特征值会使 PCA 方向不稳定

**简体中文 · Reliability Lab 09 · 可靠性实验与解答**

重复特征值对应的子空间内，单个主轴并不唯一。极小协方差扰动可能显著旋转某条主轴，而矩阵本身几乎不变。

## 运行示例

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 09 --seed 7
```

## 思考问题

约 45 度的旋转如何产生？

## 参考输出：随机种子 7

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

## 结果解释

最大的两个特征值相等。扰动在同一平面中选定另一组合法基底。

## 扩展练习

将一个主要特征值改为 1.2，重新比较角度。

## 适用范围

示例只隔离一个数值机制，不能证明它在真实数据中的影响程度，不能识别因果关系，也不能替代官方评估器。请保留建模假设、来源记录和原始数据，并使用允许的数据验证决策。

本版本经过机器辅助改编，尚未经母语使用者认证审校。欢迎纠错。英文为事实参考版本；代码和数学数值保持一致。自动测试验证程序行为与页面结构，不证明语言表达或生物学解释正确。

[Source code](../../tools/experiments.py) · [Canonical English](../en/09-pca-eigenvalue-gap.md) · [Sources and scope](../../SOURCES.md)
