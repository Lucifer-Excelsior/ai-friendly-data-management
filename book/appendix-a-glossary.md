---
id: appendix-a-glossary
title: 附录 A：全书核心术语与英文缩略语中英对照表
kind: appendix
status: reviewed
version: "1.0.0-draft"
updated_at: "2026-12-30"
authors:
  - "Lucifer-Excelsior"
reviewers:
  - "Lucifer-Excelsior"
related_chapters:
  - ch-01
  - ch-02
  - ch-03
  - ch-04
  - ch-05
  - ch-06
  - ch-07
  - ch-08
  - ch-09
  - ch-10
  - ch-11
  - ch-12
  - ch-13
  - ch-14
  - ch-15
  - ch-16
  - ch-17
  - ch-18
  - ch-19
  - ch-20
  - ch-21
  - ch-22
  - ch-23
  - ch-24
sources: []
---

# 附录 A：全书核心术语与英文缩略语中英对照表

**中文** · [English](appendix-a-glossary.en.md) · [全书目录](README.md) · [附录 B](appendix-b-metadata-contract.md)

> 附录 A · `v1.0.0-draft` 主编审定基线。本附录汇总《AI友好的数据管理》六篇二十四章的核心缩略语、技术术语、中英译名与全书弃用说法。一线工程师与首席数据官（CDO）均可将其作为日常检索与跨团队对齐词典。各术语背后的一手文献与核查记录，见对应章末附注及 `references/` 账本。

## A.1 全书核心术语与英文缩略语中英对照表

统一的术语词表是跨团队减少沟通损耗的第一道防线。本书横跨传统数据治理、检索系统、模型训练、智能体工程与合规审计五个领域，同一缩略语在不同语境下极易串义。下表按字母 `A–Z` 收录全书 65 项核心术语与缩略语，并对高频多义缩写（如 `ASR` 与 `CI`）作出硬性消歧。请将本表作为阅读正文、编写接口契约与评审改造方案时的统一查阅基准。

| 术语/缩略语 | 英文全称 | 标准中文译名 | 一句话工程释义 | 首次出现章 |
| --- | --- | --- | --- | --- |
| `ABAC` | Attribute-Based Access Control | 基于属性的访问控制 | 按部门、岗位、项目与密级等属性实时裁决读写权限，支撑检索前强制过滤。 | [第 02 章](ch-02.md) |
| `ACORN` | ACORN (Predicate-Agnostic Filtered ANN Index) | 属性感知过滤向量检索索引（ACORN） | 在近邻图遍历中原位融合结构化谓词过滤，避免先搜后滤导致高选择率场景空召回。 | [第 14 章](ch-14.md) |
| `ANN` | Approximate Nearest Neighbor | 近似最近邻检索 | 以可控精度换取毫秒级高维向量检索速度的索引机制，生产环境须搭配前置硬过滤。 | [第 14 章](ch-14.md) |
| `ASR`（安全评测语境） | Attack Success Rate | 攻击成功率 | 间接提示注入或越权对抗样本成功诱使系统违背规则的比例，是安全评测的核心底线指标。 | [第 04 章](ch-04.md) |
| `ASR`（语音转写语境） | Automatic Speech Recognition | 自动语音识别 | 将音频流转写为带时间戳和置信度文本的处理环节，低置信度片段不得直接标为已核验。 | [第 07 章](ch-07.md) |
| `BI` | Business Intelligence | 商业智能 | 面向人类分析师的数仓报表与指标分析体系，通常管到源库与报表为止，不覆盖 AI 派生物。 | [第 01 章](ch-01.md) |
| `BM25` | Best Matching 25 | BM25 词法相关性排序算法 | 基于词频、逆文档频率与文档长度归一化的稀疏检索模型，擅长精准匹配编号与专有名词。 | [第 14 章](ch-14.md) |
| `CAB` | Change Advisory Board | 变更顾问委员会 | 由 CDO 牵头、联动业务、工程与法务合规的跨部门评审机制，审批高风险数据与模型变更。 | [第 22 章](ch-22.md) |
| `CACE` | Changing Anything Changes Everything | “改一发动全身”效应（CACE 效应） | 机器学习与数据链路高度耦合的特性，单点改动切分、索引或提示词都可能引发全局波动。 | [第 22 章](ch-22.md) |
| `CAS` | Compare-And-Swap | 比较并交换（乐观锁） | 写入状态前校验版本号未被改写的原子并发控制，防止多智能体并行修改导致静默覆盖。 | [第 17 章](ch-17.md) |
| `CDC` | Change Data Capture | 变更数据捕获 | 自动监听源数据库或文档库的增删改事件并推送下游，实现知识单元与索引的增量更新。 | [第 13 章](ch-13.md) |
| `CDO` | Chief Data Officer | 首席数据官 | 统筹企业级数据资产盘点、权限底线、单一责任分工与三本账投入产出的核心管理角色。 | [第 01 章](ch-01.md) |
| `CI`（统计语境，一律写“置信区间”或 `95% CI`） | Confidence Interval | 置信区间 | 刻画样本统计估计波动范围的区间指标；本书统计语境一律写全中文或 `95% CI`，严禁孤立裸写 `CI`。 | [第 01 章](ch-01.md) |
| `CI/CD`（工程语境，严禁简写为 `CI`） | Continuous Integration / Continuous Delivery | 持续集成与持续交付 | 自动执行冻结评测、越权探测与删后残留检查的工程流水线；本书一律写全 `CI/CD` 以消除歧义。 | [第 24 章](ch-24.md) |
| `CPT` | Continued Pre-Training | 继续预训练 | 在基础模型权重上用海量无标注领域语料继续训练以注入分布，投入昂贵且入参后极难退出。 | [第 09 章](ch-09.md) |
| `DAMA-DMBOK` | Data Management Body of Knowledge (DAMA) | DAMA 数据管理知识体系 | 国际数据管理协会发布的传统数据管理方法论，涵盖主数据、质量与数据管家等基础规范。 | [第 24 章](ch-24.md) |
| `DIR` | Directional Expectation Test | 方向性预期测试 | 修改影响结论的关键条件（如超额或跨区）后，验证系统输出是否按业务规则转向的评测法。 | [第 12 章](ch-12.md) |
| `DPO` | Direct Preference Optimization | 直接偏好优化 | 跳过独立奖励模型，直接用“优选/劣选”成对偏好样本微调策略模型的对齐训练方法。 | [第 11 章](ch-11.md) |
| `DRI` | Directly Responsible Individual | 直接负责人（单一最终负责者） | 对应 RACI 矩阵中唯一的最终拍板人（`A`），确保每项资产、门禁与事故整改都有明确归属。 | [第 03 章](ch-03.md) |
| `EU AI Act` | European Union Artificial Intelligence Act | 欧盟《人工智能法案》 | 欧盟按风险等级监管 AI 系统的法规，对高风险场景的数据治理、血缘追溯与日志留存设硬要求。 | [第 02 章](ch-02.md) |
| `FSM` | Finite-State Machine | 有限状态机 | 依据当前语法位置限定下一步合法字符的确定性状态模型，用于实现低开销结构化约束解码。 | [第 15 章](ch-15.md) |
| `GDPR` | General Data Protection Regulation | 欧盟《通用数据保护条例》 | 欧盟数据隐私核心法规，第 17 条规定删除权与法定留存例外，直接约束跨系统退役核验。 | [第 20 章](ch-20.md) |
| `GRPO` | Group Relative Policy Optimization | 组相对策略优化 | 对同一输入采样多条候选回答并按组内相对得分更新策略的强化学习算法，省去独立价值网络。 | [第 11 章](ch-11.md) |
| `HNSW` | Hierarchical Navigable Small World | 分层可导航小世界图索引 | 基于多层近邻图的高召回向量索引结构，查询快但内存开销高，直接后过滤易引发召回坍塌。 | [第 14 章](ch-14.md) |
| `INV` | Invariance Test | 不变性测试 | 对输入施加不改原意的扰动（如同义词或姓名替换）后，检验输出结论保持稳定的评测法。 | [第 12 章](ch-12.md) |
| `IVF` | Inverted File Index | 倒排文件向量索引 | 先对向量空间聚类分桶、查询时仅扫描邻近簇的近似检索索引，适合在内存与召回间取舍。 | [第 14 章](ch-14.md) |
| `JSON-LD` | JSON for Linking Data | 关联数据 JSON（JSON-LD） | W3C 推荐的轻量语义交换格式，通过在普通 JSON 中挂载 `@context` 消除跨系统概念歧义。 | [第 06 章](ch-06.md) |
| `JSON Schema` | JSON Schema | JSON 模式规范 | 用机器可读规则锁死字段类型、必填项、枚举值与条件约束的校验标准，支撑零修补输出门禁。 | [第 04 章](ch-04.md) |
| `KMS` | Key Management Service | 密钥管理服务 | 集中托管加密与非对称签名密钥的基础设施，用于签发防篡改退役核验凭证与加密冷归档。 | [第 23 章](ch-23.md) |
| `KV-Cache` | Key-Value Cache | 键值缓存（前缀缓存） | 推理引擎复用不变前缀注意力计算结果的显存缓存，要求上下文装配把静态规则固定在最前端。 | [第 16 章](ch-16.md) |
| `LSH` | Locality-Sensitive Hashing | 局部敏感哈希 | 将相似文本高概率映射到同一哈希桶的降维技术，常与 MinHash 配合完成海量语料模糊去重。 | [第 09 章](ch-09.md) |
| `MCP` | Model Context Protocol | 模型上下文协议 | 标准化模型调用外部工具与资源的开放协议，通过模式约束与外部网关隔离工具执行权限。 | [第 18 章](ch-18.md) |
| `MFT` | Minimum Functionality Test | 最小功能测试 | 用清晰典型的基准样本验证系统是否掌握核心业务规则与统计口径的基础行为评测用例。 | [第 12 章](ch-12.md) |
| `MinHash` | Min-Wise Independent Permutations Hashing | 最小哈希（MinHash） | 高效估算文档集合 Jaccard 相似度的签名算法，用于预训练去重与评测集近重复污染扫描。 | [第 09 章](ch-09.md) |
| `NIST AI RMF` | NIST Artificial Intelligence Risk Management Framework | NIST 人工智能风险管理框架 | 美国国家标准与技术研究院发布的风险框架，按治理、映射、度量与管理四项职能持续控险。 | [第 02 章](ch-02.md) |
| `NPV` | Net Present Value | 净现值 | 按资金时间价值折现未来净收益的财务指标，用于评估长周期企业级数据治理投入的经济性。 | [第 01 章](ch-01.md) |
| `OCR` | Optical Character Recognition | 光学字符识别 | 将扫描件、PDF 页面或表格图片转为文本的技术，必须附带页码坐标与置信度以防误认。 | [第 07 章](ch-07.md) |
| `OEC` | Overall Evaluation Criterion | 综合评价准则 | 线上对照实验启动前锁定的核心裁决指标组合，防止变更上线后事后挑选有利指标报喜。 | [第 22 章](ch-22.md) |
| `OPA` | Open Policy Agent | 开放策略代理（OPA） | 云原生开源策略引擎，以声明式代码充当策略决策点（PDP），统一裁决检索与工具 ABAC 权限。 | [第 08 章](ch-08.md) |
| `OpenLineage` | OpenLineage | 开放数据血缘规范（OpenLineage） | LF AI & Data 维护的运行时血缘规范，用作业、运行与数据集三类对象串联跨管道派生链。 | [第 08 章](ch-08.md) |
| `OTel` | OpenTelemetry | 开放遥测标准（OpenTelemetry） | 跨语言分布式追踪与可观测性规范，其生成式 AI 语义约定用于串联检索、推理与工具日志。 | [第 18 章](ch-18.md) |
| `OWASP` | Open Worldwide Application Security Project | 开放全球应用安全项目 | 全球应用安全组织，其大模型应用十大风险清单（如 `LLM01` 提示注入）是安全治理参照。 | [第 18 章](ch-18.md) |
| `PDP/PEP/PIP` | Policy Decision / Enforcement / Information Point | 策略决策点 / 执行点 / 信息点 | NIST ABAC 核心鉴权三组件：执行点拦截请求，决策点按策略裁决，信息点实时拉取属性。 | [第 08 章](ch-08.md) |
| `PII` | Personally Identifiable Information | 个人可识别信息 | 可直接或间接识别自然人的姓名、手机号、证件号或账号，入库、训练与复盘日志前须分级脱敏。 | [第 05 章](ch-05.md) |
| `PIPL (《个保法》)` | Personal Information Protection Law of the PRC | 中华人民共和国《个人信息保护法》 | 中国个人信息保护基础法律，明确告知同意、最小必要与删除权要求，约束脱敏与退役闭环。 | [第 05 章](ch-05.md) |
| `PTP/NTP` | Precision Time Protocol / Network Time Protocol | 精确时间协议 / 网络时间协议 | 跨设备时钟同步标准（PTP 达亚微秒级、NTP 达毫秒级），是多模态传感器与日志对齐的基石。 | [第 07 章](ch-07.md) |
| `RACI` | Responsible, Accountable, Consulted, Informed | 责任分配矩阵（RACI） | 划清执行（R）、唯一最终负责（A）、事前咨询（C）与事后知会（I）的治理分工工具。 | [第 01 章](ch-01.md) |
| `RAG` | Retrieval-Augmented Generation | 检索增强生成 | 推理前按当前任务检索受控外部证据并拼入上下文的架构，避免把易变事实硬写进模型权重。 | [第 01 章](ch-01.md) |
| `RBAC` | Role-Based Access Control | 基于角色的访问控制 | 按岗位角色分配权限集合的传统授权模型，在动态项目与密级隔离场景下常与 ABAC 协同运行。 | [第 02 章](ch-02.md) |
| `RLHF` | Reinforcement Learning from Human Feedback | 基于人类反馈的强化学习 | 先由人工偏好数据训练奖励模型、再用强化学习优化策略的经典对齐路线，易受标注漂移影响。 | [第 11 章](ch-11.md) |
| `RLVR` | Reinforcement Learning with Verifiable Rewards | 基于可验证奖励的强化学习 | 以单测通过率、数学验算或确定性契约校验结果直接作为奖励信号，减少主观打分偏差。 | [第 11 章](ch-11.md) |
| `ROI` | Return on Investment | 投资回报率 | 投入与净收益的比值指标；法定合规与安全底线属于上线前提，不拿普通 ROI 盈亏裁决取舍。 | [第 01 章](ch-01.md) |
| `RPO/RTO` | Recovery Point Objective / Recovery Time Objective | 恢复点目标 / 恢复时间目标 | 衡量回退与容灾能力的双指标：RPO 界定最大允许数据丢失窗，RTO 界定最长服务恢复耗时。 | [第 22 章](ch-22.md) |
| `RRF` | Reciprocal Rank Fusion | 倒数排名融合 | 按多路召回排名的倒数加权融合候选列表的无参算法，稳健衔接词法检索与稠密向量检索。 | [第 14 章](ch-14.md) |
| `Saga` | Saga Pattern (Compensating Transaction Pattern) | Saga 补偿事务模式 | 将跨系统长链路写操作拆成可配对冲正或撤销的局部步骤，用于智能体工具调用部分失败回滚。 | [第 18 章](ch-18.md) |
| `SFT` | Supervised Fine-Tuning | 监督微调 | 用高质量“输入—期望输出”样本对齐模型行为模式与格式遵从能力，不替代实时知识供给。 | [第 09 章](ch-09.md) |
| `SHA-256` | Secure Hash Algorithm 256-bit | SHA-256 哈希校验算法 | 生成 256 位唯一内容指纹的密码学摘要算法，用于锁定冻结评测集、检测变更与防篡改校验。 | [第 04 章](ch-04.md) |
| `SISA` | Sharded, Isolated, Sliced, and Aggregated Training | SISA 精确遗忘训练框架 | 把训练集拆为互不重叠的分片与切片以降低局部重训代价，代表模型权重侧精确遗忘的思路。 | [第 23 章](ch-23.md) |
| `SKOS` | Simple Knowledge Organization System | 简单知识组织系统 | W3C 轻量级受控词表规范，用首选标签、别名与范围说明消除跨部门业务术语歧义。 | [第 06 章](ch-06.md) |
| `SLA` | Service Level Agreement | 服务等级协议 | 约定检索延迟、变更同步时限与删后清除时限等可量化违约底线的服务运行承诺。 | [第 02 章](ch-02.md) |
| `SRM` | Sample Ratio Mismatch | 样本比例失衡 | 线上对照实验中实际回收样本配比显著偏离分流设计的异常，一旦触发必须叫停收益解读。 | [第 22 章](ch-22.md) |
| `TTFT` | Time to First Token | 首字延迟 | 从发出推理请求到客户端收到第一个生成 token 的等待时间，决定流式交互的体感响应速度。 | [第 04 章](ch-04.md) |
| `TTL` | Time to Live | 生存时间（滚动过期时限） | 为缓存、临时观察日志或工作记忆设定的自动过期周期，防止短期噪声长期沉淀污染检索。 | [第 18 章](ch-18.md) |
| `VAD` | Voice Activity Detection | 语音活动检测 | 自动识别音频有效人声与静音停顿区间的预处理步骤，避免按固定秒数硬切破坏语音语义。 | [第 07 章](ch-07.md) |
| `VLM` | Vision-Language Model | 视觉语言模型 | 同时理解图像、视频帧与文本指令的多模态模型，按需直读原件切片可弥补纯摘要的细节损失。 | [第 07 章](ch-07.md) |

## A.2 全书统一译名对照与弃用说法表

全书在 `v0.2.0` 至 `v1.0.0-draft` 审定演进中，对高频概念的中英文说法做了多轮收口。若同一概念在正文、模板与实验报告中混用多个译名，读者与自动化校验脚本都会产生困惑。下表锁定全书唯一规范译名、英文对等表达及已弃用说法，供作者、审稿人与企业落地团队严格遵守。

| 概念类别 | 全书唯一中文规范 | 全书唯一英文规范 | 已弃用或不推荐说法 | 约束说明与适用范围 |
| --- | --- | --- | --- | --- |
| **中文书名** | 《AI友好的数据管理》 | *AI-Friendly Data Management* | 在 `AI` 与 `友好` 之间加空格 | 全书所有中文正文、目录、附录与元数据标题严格无空格。 |
| **全生命周期成本模型** | `三本账` | `three-bucket cost model (three-ledger)` | `三账目`；英文逐字直译 `account` 组合词 | 固定指治理建设账、运行维护账、人工复核与差错处置账（见第 04 章）。 |
| **安全与合规底线门禁** | `硬护栏` / `不能碰的底线` | `hard guardrails` | 晦涩公文抽象词或无量化口径的口号 | 对应越权、泄漏与删后残留等一票否决项，优先于普通质量分数。 |
| **服务时限承诺** | `服务等级协议（SLA）` | `Service Level Agreement (SLA)` | `服务水平协定`、`服务级别协议`混用 | 统一用于延迟、变更同步与退役清除等量化时限约定。 |
| **删除作废标记** | `墓碑记录`（首次配通俗词“删除标记”） | `tombstone record` | `死信标记`、`逻辑删标`混用 | 对应 `tombstone_reason` 字段，专用于阻断旧版与备份回流。 |
| **统计区间 vs. 工程流水线** | 统计一律写`置信区间`或 `95% CI`；流水线一律写 `CI/CD` | `95% CI` / `confidence interval` vs. `CI/CD` | 孤立裸写无上下文的 `CI` | 彻底消除统计学与持续集成之间的同形异义冲突。 |
| **多模态转写 vs. 安全攻击率** | `自动语音识别（ASR）` vs. `攻击成功率（ASR）` | `Automatic Speech Recognition (ASR)` vs. `Attack Success Rate (ASR)` | 同章或同表不加说明地混用 `ASR` | 首次出现须写全称；同一段落或表格并存时一律写全中文。 |
| **引用准确性指标** | `引用精确率` | `citation precision` | `引文准确率`、`溯源查准率`混用 | 专指模型输出所附来源实际支撑对应论断的比例（见第 04、12 章）。 |
| **RACI 唯一拍板角色** | `单一最终负责者（A / DRI）` / `单一拍板人` | `single Accountable owner (DRI)` | 多人并列 `A` 或模糊的`共同负责` | 五角色 RACI 矩阵每行有且仅有一个 `**A**`（见第 03 章）。 |
| **美式英文拼写** | 英文稿统一采用美式拼写 `gray` | American spelling `gray` | 英文稿中混用英式拼写变体 | 全书英文版统一美式拼写规范，便于自动化回归守卫检查。 |
| **货币单位代码** | 中文正文写`元`或 `CNY` / `USD`；英文稿统一 `CNY` / `USD` | `CNY` / `USD` (ISO 4217) | 在金额数字前使用 `RMB` 或省略币种的 `$`/`¥` | 成本表与 ROI 测算必须附带计价币种与核查时间基准。 |
| **核验状态与可信层级** | `evidence_state` 锁三值；`trust_tier` 元数据始终小写四值 | `evidence_state` (3 values) & lowercase `trust_tier` (4 values) | 把核验结论塞进 `status` 或在 YAML 中大写枚举 | 提示词视觉横幅可大写展示，底层结构化字段始终小写（见附录 B）。 |
| **幂等控制与清理表述** | `幂等防重`、`删除时连带清除历史旧版并同步清理索引` | `idempotent deduplication` & `lineage-aware deletion` | 多余后缀错写或堆砌晦涩抽象词 | 用平实动词讲清工程动作，确保一线与管理层都能一眼看懂。 |

## A.3 术语使用与编辑核对清单

本清单适用于章节修订、企业内部规范落地与双语审校。在提交新文稿、模板或工程设计文档前，请逐项核对以下五条底线，确保术语口径零漂移。

- [ ] **消歧检查**：所有统计区间均写作`置信区间`或 `95% CI`，所有工程流水线均写作 `CI/CD`；`ASR` 在首次出现或跨语境并存时均已写明全称。
- [ ] **译名锁定**：全文统一使用《AI友好的数据管理》（无空格）、`三本账`、`服务等级协议`、`墓碑记录`与`引用精确率`，无弃用旧称残留。
- [ ] **英文一致性**：英文稿统一使用 `three-bucket cost model (three-ledger)` 与 `hard guardrails`。同时锁死 `single Accountable owner (DRI)`、美式 `gray` 与 `CNY`/`USD`。
- [ ] **元数据口径**：所有结构化字段名与枚举值严格对齐 [附录 B](appendix-b-metadata-contract.md)，未将 `evidence_state` 混入业务 `status`，未在元数据中大写 `trust_tier`。
- [ ] **首次出现通俗解释**：正文首次引入专业缩略语（如 `RACI`、`ABAC`、`CAS`、`SRM`）时，均已用一句平实中文交代其工程作用后再投入表格或代码片段。
