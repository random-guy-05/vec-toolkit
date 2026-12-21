# 未测量的基因不等于测量为零

**简体中文 · Reliability Lab 19 · 可靠性实验与解答**

把缺失基因填成零会隐藏是否进行了测量。测量掩码可在插补前保留这个区别。

## 运行示例

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 19 --seed 7
```

## 思考问题

静默填零丢失什么信息？

## 参考输出：随机种子 7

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

## 结果解释

丢失测量状态。示例保留 measured，并以 null 表示未测量值。

## 扩展练习

再加入处理失败导致的缺失值，分别表示三种情况。

## 适用范围

示例只隔离一个数值机制，不能证明它在真实数据中的影响程度，不能识别因果关系，也不能替代官方评估器。请保留建模假设、来源记录和原始数据，并使用允许的数据验证决策。

本版本经过机器辅助改编，尚未经母语使用者认证审校。欢迎纠错。英文为事实参考版本；代码和数学数值保持一致。自动测试验证程序行为与页面结构，不证明语言表达或生物学解释正确。

[Source code](../../tools/experiments.py) · [Canonical English](../en/19-unmeasured-is-not-zero.md) · [Sources and scope](../../SOURCES.md)
