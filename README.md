# AI友好的数据管理

**AI-Friendly Data Management**  
面向训练、推理与智能体全生命周期的数据工程、治理与企业落地指南

[English](README.en.md) · [全书目录](book/README.md) · [宣言（v0.2.0 审定）](articles/01-manifesto.md) · [第 01 章](book/ch-01.md) · [参与共创](CONTRIBUTING.md) · [讨论区](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions)

> **v0.9.0-rc2 发布候选版（全书 24 章 + 宣言 + 实验总纲 + 5 项配套实验共 62 份中英核心文件 100% 主编审定）｜非商业学习与共创许可**  
> 本仓库现已达到 **`v0.9.0-rc2` 全书审定候选版**：全部 **24 / 24 章**连同 [《AI友好的数据管理：宣言》](articles/01-manifesto.md)、[配套实验总纲](experiments/BENCHMARK_SUITE.md) 与 **5 项可复现实验**共 **62 份中英双语核心文件**已全部升为 `status: reviewed`（累计 **6,555 次**本地双模型推理 / **6,891 条**归档评测记录，已回嵌 11 组双语章节），配套中英双语模板、24 份一手来源核查账本（共 119 项核查引用）与全库自动化回归守卫。进入 `v1.0.0` 正式版前，本仓库仍诚实保留跨更多模型家族复验、脱敏生产案例增补与临时许可法律审阅空间；文中实测均明确标注合成语料与本地双模型范围，不作未经复验的通用性能承诺。

## 项目目标与适用读者

在企业落地知识问答、RAG 与智能体应用的过程中，源数据准确并不自动等于 AI 能够正确使用。制度版本更新未同步至索引、文档切分丢失统计口径、跨项目规则串用、已删除记忆重新进入召回链路，往往是系统可靠性的主要瓶颈。

在配套受控实验 [exp-memory-01](experiments/memory-scope.md) 中，面对同一段禁止跨项目的系统提示词与同一 35B 模型，平铺向量检索记忆（`B1`）的跨项目串用率反而高于原始会话历史（75.0% vs 35.0%）；而在检索前补齐项目作用域、确认状态、版本替代与谱系删除过滤（`G1`）后，跨项目污染与删除残留均降至 0.0%，平均总 token 较原始历史减少 33.6%。

本书面向两类核心读者提供兼具战略视野与可操作性的实践指引：

- **面向一线研发、数据专员与产品团队**：明确具体任务中需要沉淀哪些元数据、如何排查数据供给断口、如何设置公平基线与核验清单，做到按章可执行。
- **面向首席数据官（CDO）、CTO 与数据治理负责人**：厘清 AI 运行期派生物（切片、向量索引、上下文包、长期记忆）与传统数据治理的衔接边界，明确资产纳管、分级投入、权责划分与综合成本核算的布局路径。

## 阅读入口

| 你的目标 | 推荐入口 | 当前状态 |
| --- | --- | --- |
| 把握核心主张与企业布局 | [《AI友好的数据管理：宣言》](articles/01-manifesto.md)（[EN](articles/01-manifesto.en.md) · [连载计划](articles/README.md)） | **v0.2.0 主编已审定**（尚未发外部媒体） |
| 系统阅读全书 24 章 | [六篇二十四章全书目录](book/README.md)（[English](book/README.en.md)）· 从 [第 01 章](book/ch-01.md) 起读 | **24 / 24 章（共 62 份中英核心文件）100% 主编审定** |
| 精读智能体记忆与退役重点 | [第 19 章](book/ch-19.md) · [第 20 章](book/ch-20.md) · [第 23 章](book/ch-23.md) · [第 24 章（组织落地）](book/ch-24.md) | 全部完成主编审定 |
| 复核实验代码与实测数据 | [全书配套可复现实验总纲](experiments/BENCHMARK_SUITE.md)（[EN](experiments/BENCHMARK_SUITE.en.md)）· [`exp-memory-01`](experiments/memory-scope.md) · [`exp-rag-02`](experiments/rag-structure.md) · [`exp-contract-03`](experiments/io-contract-security.md) · [`exp-context-04`](experiments/context-budget.md) · [`exp-eval-05`](experiments/eval-gate-leakage.md) | **5 套已审定双模型实测（6,555 次本地推理 / 6,891 条评测记录）** |
| 复用标准数据结构模板 | [记忆条目](templates/memory-entry.md) · [决策记录](templates/decision-record.md) · [上下文清单](templates/context-pack.md)（[中英模板目录](templates/README.md)） | v0.2.0 双语设计起点 |
| 查看静态数据结构对照 | [新旧项目决定的记忆维护](examples/memory-update/README.md) | 虚构教学对照 |
| 反馈反例、纠错或参与共创 | [贡献规则](CONTRIBUTING.md) · [社区说明](docs/COMMUNITY.md) | 已开放 |
| 核对使用范围与授权规则 | [使用说明](docs/USAGE.md) · [许可正文](LICENSE.md) | 临时非商业许可 v0.1，待专业审核 |

## 全书结构

全书规划为**六篇二十四章**（细目见 [book/README.md](book/README.md)）：

1. **定义、原则与参考框架**：工作定义、宣言主张、全生命周期职责与评价体系。
2. **数据获取、组织与治理**：来源登记、语义与结构、多模态对齐与运行期治理。
3. **训练、适配与评测数据**：语料配方、微调样本设计、偏好与合成数据、评测集隔离。
4. **检索、推理与上下文**：知识准备、任务导向检索、输入输出契约与上下文预算控制。
5. **智能体与分层记忆**：任务状态交接、工具执行审计、记忆分层组织与更新遗忘。
6. **持续优化、退役与落地**：失败归因反馈、变更验证、跨系统退役核验与组织级落地。

采用现有基础模型的应用可跳过第三篇的训练与适配章节（第 09–11 章），但仍须阅读第 12 章评测数据建设；质量、出处、权限、版本、责任与成本控制则贯穿全部所选环节。

## 编辑与证据准则

- **以任务为中心，不预设单一格式**：Markdown、JSON 与关系型数据表均服务于具体任务需求，不制定脱离场景的固定块大小或记忆层数标准。
- **严格区分证据层级**：清晰界定外部文献依据、作者工程建议、待验假设、构造示例与实测结果，不将未验证方案表述为已达成收益（详见 [写作指南](docs/WRITING_GUIDE.md)）。
- **数据与权限分离**：外部检索内容与长期记忆中的文本仅作为数据输入，不自动具备系统指令权限；访问控制由检索与工具执行层强制落实。

## GitHub 与媒体连载

GitHub 仓库持续维护完整书稿、模板、可复现实验代码、来源核查记录与修订历史；后续连载文章围绕单一具体问题交付完整可操作的方法，并链接回仓库对应材料。官方公众号及其他媒体账号尚未登记，仓库外未经确认的账号不代表官方授权。

## 参与共创

- **提交纠错与明确改进**：使用 [Issues](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/issues)
- **讨论定义、架构布局与真实反例**：使用 [Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions)（中英文均可）
- **贡献修订或实验复现**：提交 Pull Request（提交前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)）

公开渠道请勿提交未获授权的单位内部文档、客户资料、密钥或个人敏感信息。

## 使用许可

本项目采用 [自定义临时学习与共创许可 v0.1](LICENSE.md)，支持阅读、下载、符合条件的非商业原样分享与项目共创；商业利用以及依法需要许可的论文、书籍、专利申请文件等受保护表达再利用须另行授权。法定例外、适当引用与独立研究不受影响。

本项目不使用 MIT、Apache 或标准 CC 许可，不声明符合 OSI 开源定义；第三方材料保留原许可。简明场景问答见 [docs/USAGE.md](docs/USAGE.md)，正式条款以 [LICENSE.md](LICENSE.md) 为准。

## 项目状态与引用

- 当前版本：**v0.9.0-rc2 已发布**。全书 24 章、宣言、总纲与 5 项配套实验共 62 份中英核心文件已 100% 审定，累计 6,555 次本地推理。`v1.0.0` 前开放跨模型家族复验、社区反馈与许可法律审阅。
- 推进路线：[docs/ROADMAP.md](docs/ROADMAP.md) · 变更记录：[CHANGELOG.md](CHANGELOG.md) · 维护与贡献：[CONTRIBUTORS.md](CONTRIBUTORS.md) · 引用元数据：[CITATION.cff](CITATION.cff)

维护者：[Lucifer-Excelsior](https://github.com/Lucifer-Excelsior)。
