# 语义相等与内存布局是两种检查

**简体中文 · Reliability Lab 18 · 可靠性实验与解答**

数值相同的矩阵可以有不同内存顺序。转换为固定数据类型和规范连续表示，可得到不受该布局影响的摘要。

## 运行示例

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 18 --seed 7
```

## 思考问题

规范哈希为何相同？

## 参考输出：随机种子 7

```json
{
  "c_layout": true,
  "f_layout": true,
  "semantic_digest_equal": true,
  "warning": "A real semantic hash must also include shape, gene order, cell order and coordinates."
}
```

## 结果解释

两者先转换为相同类型和顺序。完整语义哈希还需包含形状、基因顺序、细胞顺序与坐标。

## 扩展练习

交换基因列，说明摘要需要哪些元数据。

## 适用范围

示例只隔离一个数值机制，不能证明它在真实数据中的影响程度，不能识别因果关系，也不能替代官方评估器。请保留建模假设、来源记录和原始数据，并使用允许的数据验证决策。

本版本经过机器辅助改编，尚未经母语使用者认证审校。欢迎纠错。英文为事实参考版本；代码和数学数值保持一致。自动测试验证程序行为与页面结构，不证明语言表达或生物学解释正确。

[Source code](../../tools/experiments.py) · [Canonical English](../en/18-semantic-array-hash.md) · [Sources and scope](../../SOURCES.md)
