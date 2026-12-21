# 按细胞划分可能共享全部生物样本

**简体中文 · Reliability Lab 15 · 可靠性实验与解答**

随机划分细胞可能把同一胚胎的细胞放到训练和测试两边。数据行不同，但样本效应仍然共享。

## 运行示例

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 15 --seed 7
```

## 思考问题

两边共享多少样本标识？

## 参考输出：随机种子 7

```json
{
  "cell_split_shared_specimens": 6,
  "specimen_split_shared_specimens": 0,
  "total_specimens": 6
}
```

## 结果解释

细胞划分共享样本；明确按组划分没有重叠。许多细胞不等于许多独立胚胎。

## 扩展练习

给同一胚胎两个别名，解释简单字符串检查会漏掉什么。

## 适用范围

示例只隔离一个数值机制，不能证明它在真实数据中的影响程度，不能识别因果关系，也不能替代官方评估器。请保留建模假设、来源记录和原始数据，并使用允许的数据验证决策。

本版本经过机器辅助改编，尚未经母语使用者认证审校。欢迎纠错。英文为事实参考版本；代码和数学数值保持一致。自动测试验证程序行为与页面结构，不证明语言表达或生物学解释正确。

[Source code](../../tools/experiments.py) · [Canonical English](../en/15-specimen-holdout.md) · [Sources and scope](../../SOURCES.md)
