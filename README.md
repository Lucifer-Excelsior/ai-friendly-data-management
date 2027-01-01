# AI友好的数据管理

**AI-Friendly Data Management**  
面向训练、推理与智能体全生命周期的数据工程、治理与企业落地指南

[English](README.en.md) · [全书目录](book/README.md) · [宣言（审定）](articles/01-manifesto.md) · [第 01 章](book/ch-01.md) · [附录 A/B/C](book/appendix-a-glossary.md) · [18 套模板](templates/README.md) · [参与共创](CONTRIBUTING.md) · [讨论区](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions)

> **v2.0.0-rc1 中英双语畅销书体出版审稿版（中文 + 英文宣言与全书 24 章 100% 图书化重塑，50 / 50 同步收口）｜非商业学习与共创许可**  
> 本仓库中英文核心书稿现已**100% 同步升级至 `v2.0.0-rc1` 畅销书体出版审稿版**：[《AI友好的数据管理宣言》](articles/01-manifesto.md)（[EN](articles/01-manifesto.en.md)）与全书 **24 / 24 章**中英文版（中文约 16.4 万汉字、英文约 11.5 万词；50 篇书稿 100% 结构对称，全面去除技术文档壳与行内代码胶囊、改用“敏捷宣言立旗 + 单一贯穿场景 + 钢骨因果主线 + `【工程手记】` / `【给管理者的决策笔记】` 双栏分层 + `[1]..[n]` 出版尾注”）全部通过 `v2.0` 双语自动化门禁（0 报错、0 篇待同步）与全书 Python/SQL/JSON 实机代码校验；[附录 A/B/C](book/appendix-a-glossary.md)、[配套实验总纲](experiments/BENCHMARK_SUITE.md) 与 **5 项洁净双模型实验**（累计 **6,597 次**本地推理 / **6,891 条**评测记录 + **42 条**在线摘要）、**18 份 `v1.0` 生产模板**（含 Draft 2020-12 [`inference-output.schema.json`](templates/inference-output.schema.json)）、24 份一手溯源账本与双轨出版法律边界规划草案同步维护（现行 [`LICENSE.md`](LICENSE.md) 保持不变）。文中实测均明确标注合成语料与本地双模型范围，不作未经复验的通用性能承诺。

## 项目目标与适用读者

在企业落地知识问答、RAG 与智能体应用的过程中，源数据准确并不自动等于 AI 能够正确使用。制度版本更新未同步至索引、文档切分丢失统计口径、跨项目规则串用、已删除记忆重新进入召回链路，往往是系统可靠性的主要瓶颈。

在配套受控实验 [exp-memory-01](experiments/memory-scope.md) 中，面对同一段禁止跨项目的系统提示词与同一 35B 模型，平铺向量检索记忆（`B1`）的跨项目串用率反而高于原始会话历史（75.0% vs 35.0%）；而在检索前补齐项目作用域、确认状态、版本替代与整链删除过滤（`G1`）后，跨项目污染与删除残留均降至 0.0%，平均总 token 较原始历史减少 33.6%。

本书面向两类核心读者提供兼具战略视野与可操作性的实践指引：

- **面向一线研发、数据专员与产品团队**：明确具体任务中需要沉淀哪些元数据、如何排查数据供给断口、如何设置公平基线与核验清单，做到按章可执行。
- **面向首席数据官（CDO）、CTO 与数据治理负责人**：厘清 AI 运行期派生物（切片、向量索引、上下文包、长期记忆）与传统数据治理的衔接边界，明确资产纳管、分级投入、权责划分与综合成本核算的布局路径。

## 阅读入口

| 你的目标 | 推荐入口 | 当前状态 |
| --- | --- | --- |
| 把握核心主张与企业布局 | [《AI友好的数据管理宣言》](articles/01-manifesto.md)（[EN](articles/01-manifesto.en.md) · [连载计划](articles/README.md)） | **中英双语 `v2.0.0-rc1` 敏捷宣言体已审定**（尚未发外部媒体） |
| 系统阅读全书 24 章 | [六篇二十四章全书目录](book/README.md)（[English](book/README.en.md)）· 从 [第 01 章](book/ch-01.md) 起读 | **中英双语 24 / 24 章 `v2.0.0-rc1` 畅销书体已审定**（50 / 50 同步收口） |
| 查阅权威附录与国标文献 | [附录 A（术语表）](book/appendix-a-glossary.md) · [附录 B（元数据总契约）](book/appendix-b-metadata-contract.md) · [附录 C（GB/T 7714-2015 文献与标准）](book/appendix-c-references.md) | 全部双语审定（0 项未读付费 ISO/IEC 标准） |
| 精读智能体记忆与退役重点 | [第 19 章](book/ch-19.md) · [第 20 章](book/ch-20.md) · [第 23 章](book/ch-23.md) · [第 24 章（组织落地）](book/ch-24.md) | 全部完成出版级精修与审定 |
| 复核实验代码与实测数据 | [全书配套可复现实验总纲](experiments/BENCHMARK_SUITE.md)（[EN](experiments/BENCHMARK_SUITE.en.md)）· [`exp-memory-01`](experiments/memory-scope.md) · [`exp-rag-02`](experiments/rag-structure.md) · [`exp-contract-03`](experiments/io-contract-security.md) · [`exp-context-04 v2`](experiments/context-budget.md) · [`exp-eval-05 v2`](experiments/eval-gate-leakage.md) | **5 套洁净双模型实测（6,597 次推理 / 6,891 条评测 + 42 条摘要）** |
| 复用 18 份 `v1.0` 生产模板 | [18 份模板总目](templates/README.md) · [`inference-output.schema.json`](templates/inference-output.schema.json) · [记忆条目](templates/memory-entry.md) · [决策记录](templates/decision-record.md) · [上下文清单](templates/context-pack.md) | `v1.0` 对齐附录 B `BaseEnvelope` |
| 查看静态数据结构对照 | [新旧项目决定的记忆维护](examples/memory-update/README.md) | 虚构教学对照 |
| 审阅双轨出版法律规划草案 | [双轨边界方案](docs/PUBLISHING_BIFURCATION_PLAN.md) · [CLA 草案](docs/CLA_DRAFT.md) · [权属洁净度清单](docs/COPYRIGHT_CLEANROOM_CHECKLIST.md) | 规划草案，待维护者与出版社法务终审（现行 `LICENSE.md` 未变） |
| 反馈反例、纠错或参与共创 | [贡献规则](CONTRIBUTING.md) · [社区说明](docs/COMMUNITY.md) | 已开放 |
| 核对使用范围与授权规则 | [使用说明](docs/USAGE.md) · [许可正文](LICENSE.md) | 临时非商业许可 v0.1（现行有效，未替换） |

## 全书结构

全书规划为**六篇二十四章及三份权威附录**（细目见 [book/README.md](book/README.md)）：

1. **定义、原则与参考框架**：工作定义、宣言主张、全生命周期职责与评价体系。
2. **数据获取、组织与治理**：来源登记、语义与结构、多模态对齐与运行期治理。
3. **训练、适配与评测数据**：语料配方、微调样本设计、偏好与合成数据、评测集隔离。
4. **检索、推理与上下文**：知识准备、任务导向检索、输入输出契约与上下文预算控制。
5. **智能体与分层记忆**：任务状态交接、工具执行审计、记忆分层组织与更新遗忘。
6. **持续优化、退役与落地**：失败归因反馈、变更验证、跨系统退役核验与组织级落地。
7. **权威附录（A / B / C）**：中英核心术语表、18 字段 `BaseEnvelope` 与 18 份模板总目、GB/T 7714-2015 文献及法规标准索引。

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

## 使用许可与双轨出版规划

本项目现行采用 [自定义临时学习与共创许可 v0.1](LICENSE.md)，支持阅读、下载、符合条件的非商业原样分享与项目共创；商业利用以及依法需要许可的论文、书籍、专利申请文件等受保护表达再利用须另行授权。法定例外、适当引用与独立研究不受影响。

本项目当前不使用 MIT、Apache 或标准 CC 许可，不声明符合 OSI 开源定义；第三方材料保留原许可。面向正式商业出版准备的[双轨边界方案](docs/PUBLISHING_BIFURCATION_PLAN.md)、[CLA 草案](docs/CLA_DRAFT.md)与[权属洁净度核查清单](docs/COPYRIGHT_CLEANROOM_CHECKLIST.md)均为**待维护者与出版社法务终审的规划草案**，`LICENSE.md` 与 `CONTRIBUTING.md` 均保持原状未作替换。简明场景问答见 [docs/USAGE.md](docs/USAGE.md)，正式条款以 [LICENSE.md](LICENSE.md) 为准。

## 项目状态与引用

- 当前版本：**中英双语 `v2.0.0-rc1` 畅销书体出版审稿版**（中文 + 英文宣言与全书 24 章 50 / 50 全部升级为畅销书体并通过 `v2.0` 双语门禁与实机代码验证；累计 68 份审定核心文稿、6,597 次本地推理、18 份 `v1.0` 模板与附录 A/B/C）。正式印行前开放跨模型家族复验、社区反馈与出版法务终审。
- 推进路线：[docs/ROADMAP.md](docs/ROADMAP.md) · 变更记录：[CHANGELOG.md](CHANGELOG.md) · 维护与贡献：[CONTRIBUTORS.md](CONTRIBUTORS.md) · 引用元数据：[CITATION.cff](CITATION.cff)

维护者：[Lucifer-Excelsior](https://github.com/Lucifer-Excelsior)。
