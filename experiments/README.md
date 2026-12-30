# 实验设计与复现记录

本目录存放《AI友好的数据管理》中检验核心可证伪假设的零依赖实验方案与冻结数据集（SHA-256）。同时归档 Python 3 标准库脚本与本地实测日志。截至 `v1.0.0-rc1`，已归档 **5 套洁净审定实验、6,597 次真实本地推理调用 / 6,891 条评测记录 + 42 条归档 LLM 通用摘要**。

双模型（35B + 7B）与 `bge-m3` 交叉实测总览，见 **[全书配套可复现实验总纲](BENCHMARK_SUITE.md)**（[English](BENCHMARK_SUITE.en.md)）。

## 与 `examples/` 的区别

- [`examples/`](../examples/README.md)：存放用于解释概念、数据结构或维护流程的教学示例与脱敏案例，不代表已验证的效果结论。
- `experiments/`：存放具公平基线、冻结样本、零修补契约与 95% 置信区间的实证套件及日志。未完成实测前仅标为“预实验方案”。

## 全套五项可复现实验

| 实验标识 | 主题与双语报告 | 可复现套件与主日志 | 关联章节 | 实测规模与当前状态 |
| --- | --- | --- | --- | --- |
| `exp-memory-01` | [项目级记忆治理的行为验证（含 v2 跨模型/中文/稠密向量复验）](memory-scope.md)（[EN](memory-scope.en.md)） | [套件说明](memory-scope/README.md) · [v1 报告](memory-scope/results/report_test_test_all8_t0.md) · [v2 35B ZH](memory-scope/results/report_v2_zh_qwen36_35b_bgem3.md) · [v2 7B ZH](memory-scope/results/report_v2_zh_qwen25_7b_bgem3.md) · [v2 7B EN](memory-scope/results/report_v2_en_qwen25_7b_tfidf.md) | 第 01、04、18、19、20、21、22、23 章 | `v1.0.0-rc1` 已审定（4,935 次真实推理：35B + 7B；TF-IDF + `bge-m3`） |
| `exp-rag-02` | [中文语义结构、例外表与检索前硬过滤混合 RAG 验证](rag-structure.md)（[EN](rag-structure.en.md)） | [套件说明](rag-structure/README.md) · [35B 报告](rag-structure/results/report_test_qwen36_35b_bgem3.md) · [7B 报告](rag-structure/results/report_test_qwen25_7b_bgem3.md) | 第 04、06、08、13、14、15 章 | `v1.0.0-rc1` 已审定（480 次真实推理：35B + 7B；BM25 + `bge-m3` RRF） |
| `exp-contract-03` | [数据与权限分离（DATA ≠ AUTHORITY）及零修补输出门禁验证](io-contract-security.md)（[EN](io-contract-security.en.md)） | [套件说明](io-contract-security/README.md) · [35B 报告](io-contract-security/results/report_test_qwen36_35b.md) · [7B 报告](io-contract-security/results/report_test_qwen25_7b.md) | 第 02、04、05、15、18 章 | `v1.0.0-rc1` 已审定（240 次推理 / 480 组门禁评测：35B + 7B） |
| `exp-context-04`（`v2`） | [上下文位置效应、5 槽预算与保真压缩验证（v2 公平基线）](context-budget.md)（[EN](context-budget.en.md)） | [套件说明](context-budget/README.md) · [v2 35B 报告](context-budget/results/report_test_v2_qwen36_35b.md) · [v2 7B 报告](context-budget/results/report_test_v2_qwen25_7b.md) | 第 01、04、16、18 章 | `v1.0.0-rc1` 已审定（462 次调用：42 次在线 LLM 摘要 + 420 次决策；SHA-256 `5532f0cb...`） |
| `exp-eval-05`（`v2`） | [评测去污染隔离与门禁先行变更验证（v2 公平基线）](eval-gate-leakage.md)（[EN](eval-gate-leakage.en.md)） | [套件说明](eval-gate-leakage/README.md) · [v2 35B 报告](eval-gate-leakage/results/report_test_v2_qwen36_35b_bgem3.md) · [v2 7B 报告](eval-gate-leakage/results/report_test_v2_qwen25_7b_bgem3.md) | 第 04、12、22 章 | `v1.0.0-rc1` 已审定（480 次推理 / 576 条评测；80 KU 公平混合 `top_k=4`；SHA-256 `ed82ac00...`） |

公共零依赖运行时见 [`_shared.py`](_shared.py)。新增实验或提交跨模型/真实语料复现结果，请遵循 [写作指南（第 6 节）](../docs/WRITING_GUIDE.md) 与 [贡献规则](../CONTRIBUTING.md)。
