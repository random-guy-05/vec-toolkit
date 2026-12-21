# 旋转配准需要约束行列式

**简体中文 · Reliability Lab 10 · 可靠性实验与解答**

无约束正交拟合可能采用反射。真正的旋转要求行列式为 +1，并保持手性；该约束改变可用解的集合。

## 运行示例

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 10 --seed 7
```

## 思考问题

完美拟合为什么行列式为 -1？

## 参考输出：随机种子 7

```json
{
  "unconstrained_determinant": -1.0000000000000007,
  "proper_determinant": 1.0000000000000016,
  "unconstrained_error": 6.891658975852732e-15,
  "proper_error": 15.367278961474724
}
```

## 结果解释

目标是源数据沿一个轴的镜像。反射可完全拟合，真正的旋转则留下残差。

## 扩展练习

用已知的真正旋转生成目标，再比较残差。

## 适用范围

示例只隔离一个数值机制，不能证明它在真实数据中的影响程度，不能识别因果关系，也不能替代官方评估器。请保留建模假设、来源记录和原始数据，并使用允许的数据验证决策。

本版本经过机器辅助改编，尚未经母语使用者认证审校。欢迎纠错。英文为事实参考版本；代码和数学数值保持一致。自动测试验证程序行为与页面结构，不证明语言表达或生物学解释正确。

[Source code](../../tools/experiments.py) · [Canonical English](../en/10-proper-rotation.md) · [Sources and scope](../../SOURCES.md)
