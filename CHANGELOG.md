# 变更记录

本文件记录内容与协作规则的重要变化。版本号描述项目整理阶段，不代表全部方法已经验证。

## 0.9.0-rc2 — 2026-12-30

全书配套零依赖可复现实验套件（**AFDM Empirical Suite**）全量落定并通过主编审定，同步完成全书核心章节双模型实证回嵌。全套累计归档 **5 套实验、6,555 次真实本地推理 / 6,891 条评测记录**（覆盖 `qwen3.6:35b-a3b`、`qwen2.5:7b` 与 `bge-m3`），全库已审定核心文稿扩充至 **62 份中英双语文件**：

- **总纲与五项实验审定（62 份 `reviewed`）**：[BENCHMARK\_SUITE.md](experiments/BENCHMARK_SUITE.md)（[EN](experiments/BENCHMARK_SUITE.en.md)）已升为审定。`exp-rag-02`、`exp-contract-03`、`exp-context-04` 与 `exp-eval-05` 亦全部升为 `reviewed`。连同 24 章正文、宣言与 `exp-memory-01`，全库审定核心文稿达 **62 份**（24 章 + 宣言 + 总纲 + 5 项实验 × 双语）。
- **11 组双语章节全量实证回填与入口同步**：全套 5 项实验数据已回填至 11 组中英章节。涵盖 [第 04](book/ch-04.md)、[06](book/ch-06.md)、[12](book/ch-12.md)、[13](book/ch-13.md)–[16](book/ch-16.md)、[18](book/ch-18.md)–[20](book/ch-20.md) 与 [22 章](book/ch-22.md)（含全部 `.en.md`）。同时同步更新 [README.md](README.md)、[README.en.md](README.en.md) 与 [experiments/README.md](experiments/README.md) 入口。
- 新增零依赖公共运行时 [experiments/\_shared.py](experiments/_shared.py) 与实验总纲 [BENCHMARK\_SUITE.md](experiments/BENCHMARK_SUITE.md)（[EN](experiments/BENCHMARK_SUITE.en.md)）。它封装无代理本地 Ollama 客户端、中英 BM25、稠密余弦、RRF 融合、零修补 JSON 校验与 2,000 次聚类自助法 95% 置信区间。
- **升级 [`exp-memory-01`](experiments/memory-scope.md)（[EN](experiments/memory-scope.en.md)）至 `v2`**：新增 20 组中文自然口语冻结数据集与 `run_experiment_v2.py`。双模型补跑 3,360 次推理（累计 4,935 次，含 `bge-m3`）。结果打破 35B 掩盖：`G1-no-confirm` 在 7B 飙至 `40.0%`（ZH）与 `87.5%`（EN），`7B + G1` 反超未治理 35B。
- **新增 [`exp-rag-02`](experiments/rag-structure.md)（[EN](experiments/rag-structure.en.md)）**：6 份中文企业手册、48 题 × 5 组 × 双模型（480 次调用 + `bge-m3` RRF）。验证定长硬切对表头/版本/例外的伤害及前置过滤对 7B 机密泄露（`33.3% → 0.0%`）的作用，并记录 `+27%` token 权衡。
- **新增 [`exp-contract-03`](experiments/io-contract-security.md)（[EN](experiments/io-contract-security.en.md)）**：60 例中文工单（含 15 例五类间接注入）× 四级防线 × 双模型（240 次推理 / 480 组）。代码门禁把 7B 合法弃权从 `0.0%` 抬至 `66.7%` 且伪造引用归零，并如实披露强提示词下 `ASR = 0.0%` 与 `+47%–56%` 信封税。
- **新增 [`exp-context-04`](experiments/context-budget.md)（[EN](experiments/context-budget.en.md)）**：7 行业 42 组 5K/10K 噪音任务 × 5 组策略 × 双模型（420 次调用）。`G1` 在 35B 达 `95.2%`（token `-85.7%`），在 7B 达 `92.9%`（token `-86.5%`）反超中部堆砌 35B（`88.1%`）。截断与失真摘要双双崩至 `0.0%–9.5%`。
- **新增 [`exp-eval-05`](experiments/eval-gate-leakage.md)（[EN](experiments/eval-gate-leakage.en.md)）**：8 集群 64 KU 48 冻结任务 × 6 组 × 双模型（480 次推理 / 576 条评测）。全套归档至此达 **5 项实验 / 6,555 次本地推理**。`E2` 泄漏下金丝雀与 6-gram 均为 `0.0%`、`bge-m3` 仅 `66.7%`，`split_lock_group` 达 `100.0%`。AFDM 门禁先行在双模型均获 **5/5**（纯均分误放行 4/5 仅 **1/5**）。`C2` 达 `95.8%` / `91.7%`、零泄漏且较 `C1` 省约 `29%` token，`7B + C2` 反超 `35B + C1`（`87.5%`）。

距离 `v1.0.0` 正式版仍保留以下诚实待办：跨非 Qwen 模型家族（如 Llama、DeepSeek、Mistral 或商用闭源 API）独立复验、更多真实脱敏生产案例、外部媒体账号正式连载发布，以及 [LICENSE.md](LICENSE.md) 的专业法律审阅。

## 0.9.0-rc1 — 2026-12-30

全书六篇二十四章 **100% 主编审定达成（52 / 52 份中英核心文件全部 `status: reviewed`）**，发布 `v0.9.0-rc1` 候选版本：

- **收官审定最后 10 章（20 份中英文件升为 `status: reviewed` / `version: "0.9.0-rc1"`）**：
  - 第三篇（训练、适配与评测数据）：[第 09 章](book/ch-09.md)（[EN](book/ch-09.en.md)）、[第 10 章](book/ch-10.md)（[EN](book/ch-10.en.md)）、[第 11 章](book/ch-11.md)（[EN](book/ch-11.en.md)）、[第 12 章](book/ch-12.md)（[EN](book/ch-12.en.md)）；
  - 第五篇余章（智能体执行与工具审计）：[第 17 章](book/ch-17.md)（[EN](book/ch-17.en.md)）、[第 18 章](book/ch-18.md)（[EN](book/ch-18.en.md)）；
  - 第六篇（持续优化、退役与组织落地）：[第 21 章](book/ch-21.md)（[EN](book/ch-21.en.md)）、[第 22 章](book/ch-22.md)（[EN](book/ch-22.en.md)）、[第 23 章](book/ch-23.md)（[EN](book/ch-23.en.md)）、[第 24 章](book/ch-24.md)（[EN](book/ch-24.en.md)）。
- **Track B2 全书一致性与技术严谨性终审修复**：
  - **第三篇阅读路径全链路纠偏**：在 [README.md](README.md)、[README.en.md](README.en.md)、[book/README.md](book/README.md)、[book/README.en.md](book/README.en.md)、[第 03 章](book/ch-03.md)、[第 09 章](book/ch-09.md) 与 [第 12 章](book/ch-12.md) 全链路明确声明“采用现成基础模型的团队可跳过第 09–11 章，但必须保留第 12 章评测数据建设”；将 [第 11 章](book/ch-11.md) 路径 3 准入门槛提至 §11.1 并补入实体分组 `split_lock_group`。
  - **执行与独立审计 RACI 闭环**：统一全书 24 章执行侧（平台/数据工程 `A/R`）与独立审计/治理标准侧（CDO / 安全与法务 `A`，平台工程严守 `C`）分工，校准 `ch-09 §9.5`、`ch-10 §10.6`、`ch-22 §22.6` 与 `ch-24 §24.3`；修正 `ch-09` Chinchilla 从头预训练范围与“调度器硬门禁”措辞。
  - **退役凭证、状态字段与跨章词表收口**：修正 `ch-23` 内部时间跨度（4 小时 38 分钟 / 5 小时内）并将 `signature_sha256` 拆分为 `payload_sha256` + 带密钥 `audit_signature`；拆分 `ch-24 §24.5` `status: closed` + `evidence_state: verified` 并补齐 CDO 前 30 天高管推进动作与缩略语注释；统一 `ch-10/18` 为 `ku-refund-sla-04`、修正 `ch-18`“幂等防重”、统一 `ch-21` ABAC 布尔语法与无前缀 `owner`，并将 `ku-refund-delay-04`、`signature_sha256`、`幂等防重入` 加入 `check_manuscript.py` 永久防回退守卫。

距离 `v1.0.0` 正式版仍保留以下诚实待办：跨多模型与稠密检索器的 `exp-memory-01` 独立复验、更多脱敏生产实践案例与潜在第二个轻量实证实验、外部媒体账号正式连载发布，以及 [LICENSE.md](LICENSE.md) 的专业法律审阅。

## 0.3.0 — 2026-12-30

第二篇（数据获取、组织与治理）与第四篇（检索、推理与上下文）主编审定发版，全书已累计 **32 份中英核心文件（14 / 24 章 + 宣言 + 实验）升为 `reviewed`**：

- **新增 16 份中英审定稿（`status: reviewed` / `version: "0.3.0"`）**：
  - 第二篇全四章：[第 05 章](book/ch-05.md)（[EN](book/ch-05.en.md)）、[第 06 章](book/ch-06.md)（[EN](book/ch-06.en.md)）、[第 07 章](book/ch-07.md)（[EN](book/ch-07.en.md)）、[第 08 章](book/ch-08.md)（[EN](book/ch-08.en.md)）；
  - 第四篇全四章：[第 13 章](book/ch-13.md)（[EN](book/ch-13.en.md)）、[第 14 章](book/ch-14.md)（[EN](book/ch-14.en.md)）、[第 15 章](book/ch-15.md)（[EN](book/ch-15.en.md)）、[第 16 章](book/ch-16.md)（[EN](book/ch-16.en.md)）。
- **跨章案例与契约核心修复（Track B1 全清）**：
  - 锁定 `pol-refund-001` 全书唯一条款与编号映射表：`ch-13` 将 `#sec-3.2` 生鲜破损退货单元更名为 `ku-refund-return-03/04` 消除与 `ch-08`/`ch-16` `#sec-4.2`（`ku-refund-sla-03/04`）的碰撞并修正 `v2.0` 双节说明，`ch-06 §6.2` 同步全书坐标并修正 B2B 注释；`ch-15` 将完整输入信封与输出契约示例切换为云杉制造（Spruce Manufacturing）质量索赔判定（`pol-qclaim-001`），兼顾案例多样化与零碰撞。
  - 统一全书元数据词表：统一三值 `evidence_state`（`verified | observed_only | unverified`）、统一小写 `trust_tier`（`authority | user_input | reference_data | untrusted_data`，仅在视觉分区标签保留大写）、统一 `ch-13/14/15` 的 `object_type: knowledge_unit` + `kind: policy_clause` 规范、补齐 `ch-15 §15.5` JSON Schema Draft 2020-12 对 `resolved` 与 `partial` 的 `allOf` 条件约束、恢复 `ch-16 §16.5` `request_confirmation` 枚举与 ABAC 布尔语法 `access_scope`，并在 `ch-16 §16.5` 增补逻辑清单与五区物理序列化顺序桥接说明。
  - 统一第二、四篇全部 RACI 为第 03 章 §3.5 标准五角色单一 `A` 格式，细化管道治理归属与审计独立性；全面清零 8 章中所有超 75 字中文正文长句热点并同步中英 100% 结构对齐。
- **自动化防回退校验升级**：升级 [check_manuscript.py](.agents/skills/afdm-book-style/scripts/check_manuscript.py)（及 [SKILL.md](.agents/skills/afdm-book-style/SKILL.md)），对全部 `status: reviewed` 文件自动拦截禁用旧字段/术语、非标准 RACI 表头与多 `A` 违规、中英结构失配及超 75 字中文长句。

当前尚未完成：剩余 10 章（第三篇第 09–12 章、第 17–18 章、第六篇第 21–24 章）的主编审定与 Track B2 阻断项修复、跨多模型与稠密检索器的实验复验、外部媒体账号正式连载发布，以及临时许可 `LICENSE.md` 的专业法律审阅。

## 0.2.0 — 2026-12-30

首批核心书稿主编审定发版（16 份中英文件升为 `reviewed`），全书 24 章双语初稿齐备：

- **主编审定与 Track A 治理对齐（16 份中英文件正式升为 `status: reviewed` / `version: 0.2.0`）**：
  - 范围：[《AI友好的数据管理：宣言》](articles/01-manifesto.md)（[EN](articles/01-manifesto.en.md)）、第一篇全四章（[第 01 章](book/ch-01.md)、[第 02 章](book/ch-02.md)、[第 03 章](book/ch-03.md)、[第 04 章](book/ch-04.md) 及其英文版）、记忆示范双章（[第 19 章](book/ch-19.md)、[第 20 章](book/ch-20.md) 及其英文版）与 [exp-memory-01 实验报告](experiments/memory-scope.md)（[EN](experiments/memory-scope.en.md)）。
  - 治理红线与词表收敛：将第 04、19、20 章 RACI 全部统一回第 03 章 §3.5 五角色单一 `A` 标准，严禁平台与 AI 工程自审删除残留；统一记忆逻辑枚举 `kind`（`decision | fact | observation | hypothesis` + 可选扩展）并修正 `templates/context-pack.md` 任务范围与访问边界混写；修正金融术语“净现值（NPV）”、Data Mesh 官方链接、英文 `three-ledger` 术语及 `ch-20.en.md` 实验套件链接，并完成 `ch-02/04/19/20` 与 `exp-memory-01` 高密度长句拆分。
  - 新增三份核心模板的完整英文版：[memory-entry.en.md](templates/memory-entry.en.md)、[decision-record.en.md](templates/decision-record.en.md)、[context-pack.en.md](templates/context-pack.en.md)，同步更新 [templates/README.md](templates/README.md)、[CITATION.cff](CITATION.cff)、[docs/ROADMAP.md](docs/ROADMAP.md)、[CONTRIBUTORS.md](CONTRIBUTORS.md) 及中英文首页/目录入口。

以下为 `v0.2.0` 周期内完成的书稿撰写、实证实验与全书骨架工作（2026-12-28 至 2026-12-30）：

- 新增并校准 [《AI友好的数据管理：宣言》初稿](articles/01-manifesto.md) 与 [第 01 章《从任务出发：AI友好的数据管理是什么》初稿](book/ch-01.md)：确立专业、克制、偏实战指导的企业专著文风，兼顾一线员工执行路径（失败归因、任务需求表、最小数据结构与核查清单）与 CDO 顶层治理布局（AI 派生物纳管、分级投入、平台化权限与综合成本核算），并保留 6 列来源核查表与实测边界说明。
- 新增 [experiments/](experiments/README.md) 目录及 [项目级记忆治理的行为验证](experiments/memory-scope.md)（受 [Discussion #3](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions/3#discussioncomment-20834490) 启发），并配套零依赖可复现实验套件 [experiments/memory-scope/](experiments/memory-scope/README.md)（冻结 10 开发 + 20 测试多项目序列数据集、8 组对照/消融/故障注入实现、在本地 `qwen3.6:35b-a3b` 上完成 1,575 次推理的首轮探索性实测与原始日志归档）。
- 修订 [写作指南](docs/WRITING_GUIDE.md) 与工作区 Skill [`.agents/skills/afdm-book-style/`](.agents/skills/afdm-book-style/SKILL.md) 及校验脚本，确立**畅销教材体**写作标准（彻底清除“灰色抽象词语”，推行短句主动表达与“开头明确观点 → 中间案例/论据/数字 → 结尾小结句”的总—分—总逻辑），并完成宣言及首批 6 章（Ch.01–04、Ch.19–20）共 14 份中英文文稿的全量清晰度重铸。
- 新增完整英文审阅版（`v0.2.0-draft`）：[book/README.en.md](book/README.en.md)、[book/ch-01.en.md](book/ch-01.en.md)、[articles/01-manifesto.en.md](articles/01-manifesto.en.md)、[experiments/memory-scope.en.md](experiments/memory-scope.en.md) 与 [experiments/memory-scope/README.en.md](experiments/memory-scope/README.en.md)，打通中英文双向导航并更新 [README.en.md](README.en.md)，便于国际读者与同行审阅反馈。
- 新增 [第 01 章与宣言首轮来源核查记录](references/ch-01-sources.md)，并统一更新中英文首页、目录与连载映射。

- 完成 **Batch 1 五章中英文双语初稿**（经多智能体并行主笔、联网核查 24 项一手文献/标准、风格与事实双轨审校、跨章 RACI/Schema 对齐及地道英文编译）：
  - 第一篇收尾：[第 02 章（宣言与基本原则）](book/ch-02.md)（[EN](book/ch-02.en.md)）、[第 03 章（全生命周期参考框架）](book/ch-03.md)（[EN](book/ch-03.en.md)）、[第 04 章（如何评价 AI 友好性）](book/ch-04.md)（[EN](book/ch-04.en.md)）；
  - 第五篇记忆示范章：[第 19 章（记忆内容与分层组织）](book/ch-19.md)（[EN](book/ch-19.en.md)）、[第 20 章（记忆的写入、更新、冲突与遗忘）](book/ch-20.md)（[EN](book/ch-20.en.md)）；
  - 配套新增 5 份 9 列来源核查账本（[references/README.md](references/README.md)），并同步更新中英文目录与首页导航。

- 完成 **Batch 2 五章中英文双语初稿**（应用实践主线，全篇采用新版畅销教材体，经多智能体主笔、联网核查 25 项一手文献/标准、清晰度与事实双轨审校及地道英文编译）：
  - 第二篇语义基石：[第 06 章（语义与结构）](book/ch-06.md)（[EN](book/ch-06.en.md)）；
  - 第四篇完整四章：[第 13 章（面向检索的知识准备）](book/ch-13.md)（[EN](book/ch-13.en.md)）、[第 14 章（面向任务的检索与证据供给）](book/ch-14.md)（[EN](book/ch-14.en.md)）、[第 15 章（推理输入、输出与数据契约）](book/ch-15.md)（[EN](book/ch-15.en.md)）、[第 16 章（上下文选择、组装与压缩）](book/ch-16.md)（[EN](book/ch-16.en.md)）；
  - 配套新增 5 份 9 列来源核查账本（[references/README.md](references/README.md)），全书已累计完成 **11 / 24 章双语初稿**。

- 完成 **Batch 3 五章中英文双语初稿**（第二篇数据治理底座收尾 + 第五篇智能体协作收尾，经多智能体主笔、联网核查 25 项一手文献/标准、清晰度与事实双轨审校及地道英文编译）：
  - 第二篇收尾：[第 05 章（数据获取与来源登记）](book/ch-05.md)（[EN](book/ch-05.en.md)）、[第 07 章（多模态数据的关联与对齐）](book/ch-07.md)（[EN](book/ch-07.en.md)）、[第 08 章（贯穿使用过程的数据治理）](book/ch-08.md)（[EN](book/ch-08.en.md)）；
  - 第五篇收尾：[第 17 章（智能体的任务状态与协作数据）](book/ch-17.md)（[EN](book/ch-17.en.md)）、[第 18 章（工具调用、观察与执行记录）](book/ch-18.md)（[EN](book/ch-18.en.md)）；
  - 配套新增 5 份 9 列来源核查账本（[references/README.md](references/README.md)），全书已累计完成 **16 / 24 章双语初稿**。

- 完成 **Batch 4 四章中英文双语初稿**（第三篇完整四章：训练、适配与评测数据，经多智能体主笔、联网核查 20 项一手文献/标准、清晰度与事实双轨审校及地道英文编译）：
  - [第 09 章（预训练与继续预训练的数据准备）](book/ch-09.md)（[EN](book/ch-09.en.md)）、[第 10 章（监督微调与任务适配的数据设计）](book/ch-10.md)（[EN](book/ch-10.en.md)）、[第 11 章（偏好、反馈与合成训练数据）](book/ch-11.md)（[EN](book/ch-11.en.md)）、[第 12 章（评测数据的建设与维护）](book/ch-12.md)（[EN](book/ch-12.en.md)）；
  - 配套新增 4 份 9 列来源核查账本（[references/README.md](references/README.md)），全书已累计完成 **20 / 24 章双语初稿**（第一至第五篇全量齐备）。

- 完成 **Batch 5 四章中英文双语初稿**（第六篇完整四章：持续优化、退役与组织落地，经多智能体主笔、联网核查 20 项一手文献/标准、清晰度与事实双轨审校及地道英文编译）：
  - [第 21 章（从运行记录到改进反馈）](book/ch-21.md)（[EN](book/ch-21.en.md)）、[第 22 章（持续改进与变更验证）](book/ch-22.md)（[EN](book/ch-22.en.md)）、[第 23 章（数据更新、归档与退役）](book/ch-23.md)（[EN](book/ch-23.en.md)）、[第 24 章（从个人实践到组织落地）](book/ch-24.md)（[EN](book/ch-24.en.md)）；
  - 配套新增 4 份 9 列来源核查账本（[references/README.md](references/README.md)），并完成全书 24 章（48 份中英文正文 + 24 份来源账本、共 119 项核查引用）跨章直链收口与总目录、首页同步。

当前尚未完成：其余 18 章（第二、三、四、六篇及第 17—18 章）的逐篇主编终审与 Track B 跨章一致性修复、跨多模型与稠密检索器的实验复验、外部媒体账号正式连载发布，以及临时许可 `LICENSE.md` 的专业法律审阅。

## 0.1.0 — 2026-10-24

项目初始化：

- 建立中英文项目首页与阅读入口。
- 提供六篇二十四章的初始目录建议、写作指南和推进路线图。
- 提供《AI友好的数据管理：宣言》首篇文章的编辑提纲与后续连载建议。
- 提供临时学习与共创许可 v0.1、使用说明和贡献规则。
- 提供记忆条目、决策记录、上下文准备三份示例模板，以及一个虚构记忆更新案例。
- 提供问题反馈、案例提交和 Pull Request 模板、引用信息与社区说明。

当前尚未完成：审定宣言、章节正文、完整实验、正式媒体文章、英文全书。模板与案例属于教学设计起点，未据此宣称效果提升。
