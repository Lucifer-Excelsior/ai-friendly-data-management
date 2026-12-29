# 实验设计与复现记录

本目录存放《AI友好的数据管理》中用于检验核心假设的对照实验方案、可复现脚本、冻结测试集说明与实测结果记录。

## 与 `examples/` 的区别

- [`examples/`](../examples/README.md)：存放用于解释概念、数据结构或维护流程的教学示例与脱敏案例，不代表已验证的效果结论。
- `experiments/`：存放具备明确研究问题、公平基线、固定样本、输出契约、评价口径与复现路径的实证方案及运行结果；未完成实测前，仅标为“预实验方案”。

## 当前实验

| 实验标识 | 主题 | 关联章节 | 当前状态 |
| --- | --- | --- | --- |
| `exp-memory-01` | [项目级记忆治理的行为验证](memory-scope.md)（[English](memory-scope.en.md) · [可复现套件](memory-scope/README.md) · [主实测报告](memory-scope/results/report_test_test_all8_t0.md)） | 第 01、04、19、20、23 章 | 首轮探索性实测已完成（`v0.2.0-draft`，单一本地模型 `qwen3.6:35b-a3b`，1,575 次推理） |

新增实验或提交复现结果请遵循 [写作指南（第 6 节）](../docs/WRITING_GUIDE.md) 与 [贡献规则](../CONTRIBUTING.md)。
