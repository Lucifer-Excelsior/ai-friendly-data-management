---
id: appendix-a-glossary
title: "Appendix A: Core Glossary and Acronym Reference"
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

# Appendix A: Core Glossary and Acronym Reference

[中文](appendix-a-glossary.md) · **English** · [Book Outline](README.en.md) · [Appendix B](appendix-b-metadata-contract.en.md)

> Appendix A · `v1.0.0-draft` Chief-Editor Reviewed Baseline. This appendix consolidates core acronyms, technical terms, standard Chinese–English translations, and retired wordings across all six parts and 24 chapters of *AI-Friendly Data Management*. Both frontline engineers and Chief Data Officers (CDOs) can use it as a shared cross-team lookup reference; primary sources and verification ledgers live in each chapter's closing notes and under `references/`.

## A.1 Core Glossary and Acronym Reference (A–Z)

A shared glossary is the first line of defense against cross-team miscommunication. Because this book spans data governance, retrieval engineering, model training, agent runtimes, and compliance auditing, identical acronyms often carry conflicting meanings across domains. The A–Z table below standardizes 65 core terms and acronyms across all 24 chapters, with explicit disambiguation for overloaded abbreviations such as `ASR` and `CI`. Use it as the single reference baseline when reading chapters, authoring data contracts, or reviewing change proposals.

| Term / Acronym | Full English Name | Standard Chinese Term | One-Sentence Engineering Definition | First Appears |
| --- | --- | --- | --- | --- |
| `ABAC` | Attribute-Based Access Control | 基于属性的访问控制 | Evaluates read and write permissions dynamically from user department, role, project, and clearance attributes to enforce pre-retrieval filtering. | [Chapter 02](ch-02.en.md) |
| `ACORN` | ACORN (Predicate-Agnostic Filtered ANN Index) | 属性感知过滤向量检索索引（ACORN） | Integrates structured predicate filters natively during nearest-neighbor graph traversal to prevent recall collapse under selective filters. | [Chapter 14](ch-14.en.md) |
| `ANN` | Approximate Nearest Neighbor | 近似最近邻检索 | Trades small recall tolerances for millisecond high-dimensional vector lookup; production pipelines must pair it with deterministic pre-filtering. | [Chapter 14](ch-14.en.md) |
| `ASR` (security evaluation) | Attack Success Rate | 攻击成功率 | Share of indirect prompt-injection or privilege-escalation test cases that induce a policy violation; treated as a hard security gate. | [Chapter 04](ch-04.en.md) |
| `ASR` (speech transcription) | Automatic Speech Recognition | 自动语音识别 | Transcribes audio streams into timestamped text with confidence scores; low-confidence segments must never be promoted directly as verified facts. | [Chapter 07](ch-07.en.md) |
| `BI` | Business Intelligence | 商业智能 | Warehouse reporting and metric analytics built for human analysts; typically stops at source stores and does not govern AI runtime derivatives. | [Chapter 01](ch-01.en.md) |
| `BM25` | Best Matching 25 | BM25 词法相关性排序算法 | Classic sparse lexical ranking function combining term frequency, inverse document frequency, and length normalization; excels at exact IDs and codes. | [Chapter 14](ch-14.en.md) |
| `CAB` | Change Advisory Board | 变更顾问委员会 | Cross-functional review body chaired by the CDO with business, engineering, and legal representatives to approve high-risk data or model changes. | [Chapter 22](ch-22.en.md) |
| `CACE` | Changing Anything Changes Everything | “改一发动全身”效应（CACE 效应） | Tight coupling in ML and data pipelines where altering a single chunking, index, or prompt parameter shifts behavior across unrelated tasks. | [Chapter 22](ch-22.en.md) |
| `CAS` | Compare-And-Swap | 比较并交换（乐观锁） | Atomic optimistic concurrency check that verifies a record's version before committing updates, preventing silent overwrites across concurrent agents. | [Chapter 17](ch-17.en.md) |
| `CDC` | Change Data Capture | 变更数据捕获 | Streams insert, update, and delete events from source databases or document stores downstream to drive incremental knowledge and index updates. | [Chapter 13](ch-13.en.md) |
| `CDO` | Chief Data Officer | 首席数据官 | Executive owner responsible for enterprise data inventory, permission guardrails, single-Accountable ownership, and lifecycle cost governance. | [Chapter 01](ch-01.en.md) |
| `CI` (statistics: always `95% CI` or `confidence interval`) | Confidence Interval | 置信区间 | Interval estimating sampling uncertainty around a metric; written as `95% CI` or spelled out in full here to prevent confusion with build pipelines. | [Chapter 01](ch-01.en.md) |
| `CI/CD` (pipelines: never shortened to `CI`) | Continuous Integration / Continuous Delivery | 持续集成与持续交付 | Automated build and release pipeline running frozen eval suites, access probes, and post-deletion checks; always written `CI/CD` to avoid ambiguity. | [Chapter 24](ch-24.en.md) |
| `CPT` | Continued Pre-Training | 继续预训练 | Continues unsupervised training on large domain corpora over a base model; expensive and practically irreversible once data enters weights. | [Chapter 09](ch-09.en.md) |
| `DAMA-DMBOK` | Data Management Body of Knowledge (DAMA) | DAMA 数据管理知识体系 | Industry reference framework for foundational data management practices including master data, quality, and data stewardship. | [Chapter 24](ch-24.en.md) |
| `DIR` | Directional Expectation Test | 方向性预期测试 | Behavioral test modifying a decision-critical condition (such as threshold or region) to confirm output shifts in the rule-mandated direction. | [Chapter 12](ch-12.en.md) |
| `DPO` | Direct Preference Optimization | 直接偏好优化 | Alignment training method that optimizes a language model directly from chosen/rejected preference pairs without fitting a separate reward model. | [Chapter 11](ch-11.en.md) |
| `DRI` | Directly Responsible Individual | 直接负责人（单一最终负责者） | The single Accountable owner (`A`) in a RACI matrix who holds final sign-off and remediation authority for a specific asset or gate. | [Chapter 03](ch-03.en.md) |
| `EU AI Act` | European Union Artificial Intelligence Act | 欧盟《人工智能法案》 | Risk-tiered European regulation imposing formal data governance, lineage, and audit-logging obligations on high-risk AI systems. | [Chapter 02](ch-02.en.md) |
| `FSM` | Finite-State Machine | 有限状态机 | Deterministic grammar automaton restricting each next token to schema-valid characters, enabling low-overhead constrained structured decoding. | [Chapter 15](ch-15.en.md) |
| `GDPR` | General Data Protection Regulation | 欧盟《通用数据保护条例》 | Core EU privacy law whose Article 17 establishes the right to erasure alongside statutory retention exceptions, shaping retirement verification. | [Chapter 20](ch-20.en.md) |
| `GRPO` | Group Relative Policy Optimization | 组相对策略优化 | Reinforcement learning method that samples a group of rollouts per prompt and normalizes rewards within the group, removing a separate critic network. | [Chapter 11](ch-11.en.md) |
| `HNSW` | Hierarchical Navigable Small World | 分层可导航小世界图索引 | Multi-layer proximity graph index offering high recall and low latency at higher memory cost; naive post-filtering can starve candidate results. | [Chapter 14](ch-14.en.md) |
| `INV` | Invariance Test | 不变性测试 | Behavioral test applying meaning-preserving perturbations (such as synonyms or names) to confirm stable system decisions. | [Chapter 12](ch-12.en.md) |
| `IVF` | Inverted File Index | 倒排文件向量索引 | Cluster-partitioned vector index that scans only nearby centroids at query time, balancing memory footprint against recall targets. | [Chapter 14](ch-14.en.md) |
| `JSON-LD` | JSON for Linking Data | 关联数据 JSON（JSON-LD） | W3C lightweight linked-data format embedding `@context` inside standard JSON so concepts resolve unambiguously across enterprise systems. | [Chapter 06](ch-06.en.md) |
| `JSON Schema` | JSON Schema | JSON 模式规范 | Machine-readable validation specification locking field types, required keys, enums, and conditional constraints for zero-repair output gates. | [Chapter 04](ch-04.en.md) |
| `KMS` | Key Management Service | 密钥管理服务 | Managed infrastructure storing cryptographic signing and encryption keys used to sign tamper-evident retirement certificates and cold archives. | [Chapter 23](ch-23.en.md) |
| `KV-Cache` | Key-Value Cache | 键值缓存（前缀缓存） | Inference memory cache reusing attention states for stable prompt prefixes, motivating context layouts that pin static rules at the front. | [Chapter 16](ch-16.en.md) |
| `LSH` | Locality-Sensitive Hashing | 局部敏感哈希 | Hashing family that maps similar documents into shared buckets with high probability, paired with MinHash for large-scale fuzzy deduplication. | [Chapter 09](ch-09.en.md) |
| `MCP` | Model Context Protocol | 模型上下文协议 | Open protocol standardizing model access to external tools and context resources via explicit input/output schemas and gateway enforcement. | [Chapter 18](ch-18.en.md) |
| `MFT` | Minimum Functionality Test | 最小功能测试 | Focused behavioral test using clean canonical cases to verify baseline mastery of core business rules and metric definitions. | [Chapter 12](ch-12.en.md) |
| `MinHash` | Min-Wise Independent Permutations Hashing | 最小哈希（MinHash） | Compact signature estimator for Jaccard set similarity used in pre-training deduplication and near-duplicate benchmark contamination audits. | [Chapter 09](ch-09.en.md) |
| `NIST AI RMF` | NIST Artificial Intelligence Risk Management Framework | NIST 人工智能风险管理框架 | U.S. National Institute of Standards and Technology risk framework organizing ongoing AI governance around Govern, Map, Measure, and Manage. | [Chapter 02](ch-02.en.md) |
| `NPV` | Net Present Value | 净现值 | Discounted cash-flow measure reflecting the time value of money when evaluating multi-quarter enterprise data-governance investments. | [Chapter 01](ch-01.en.md) |
| `OCR` | Optical Character Recognition | 光学字符识别 | Converts scanned pages, PDFs, and images into text; pipelines must preserve bounding coordinates and confidence scores to catch misreads. | [Chapter 07](ch-07.en.md) |
| `OEC` | Overall Evaluation Criterion | 综合评价准则 | Pre-committed composite primary metric used in online controlled rollouts to prevent post-hoc cherry-picking of favorable numbers. | [Chapter 22](ch-22.en.md) |
| `OPA` | Open Policy Agent | 开放策略代理（OPA） | Cloud-native open-source policy engine serving as a declarative Policy Decision Point (PDP) for centralized ABAC enforcement. | [Chapter 08](ch-08.en.md) |
| `OpenLineage` | OpenLineage | 开放数据血缘规范（OpenLineage） | Open runtime lineage specification maintained by LF AI & Data tracking cross-pipeline provenance through jobs, runs, and datasets. | [Chapter 08](ch-08.en.md) |
| `OTel` | OpenTelemetry | 开放遥测标准（OpenTelemetry） | Cross-language observability standard whose GenAI semantic conventions correlate retrieval, inference, and tool-execution spans end to end. | [Chapter 18](ch-18.en.md) |
| `OWASP` | Open Worldwide Application Security Project | 开放全球应用安全项目 | Global application-security foundation whose LLM Top 10 risk list (including `LLM01` prompt injection) anchors threat modeling and defenses. | [Chapter 18](ch-18.en.md) |
| `PDP/PEP/PIP` | Policy Decision / Enforcement / Information Point | 策略决策点 / 执行点 / 信息点 | Core NIST ABAC architecture: the PEP intercepts calls, the PDP evaluates policy rules, and the PIP fetches live identity attributes. | [Chapter 08](ch-08.en.md) |
| `PII` | Personally Identifiable Information | 个人可识别信息 | Data identifying an individual directly or indirectly (names, phone numbers, IDs, accounts); requires tiered redaction before indexing or training. | [Chapter 05](ch-05.en.md) |
| `PIPL (《个保法》)` | Personal Information Protection Law of the PRC | 中华人民共和国《个人信息保护法》 | Foundational Chinese privacy statute mandating informed consent, data minimization, and erasure duties across storage and AI derivatives. | [Chapter 05](ch-05.en.md) |
| `PTP/NTP` | Precision Time Protocol / Network Time Protocol | 精确时间协议 / 网络时间协议 | Standard clock-synchronization protocols (sub-microsecond PTP and millisecond NTP) underlying accurate multimodal timeline alignment. | [Chapter 07](ch-07.en.md) |
| `RACI` | Responsible, Accountable, Consulted, Informed | 责任分配矩阵（RACI） | Governance matrix clarifying who executes (`R`), who holds single final accountability (`A`), who advises beforehand (`C`), and who is informed (`I`). | [Chapter 01](ch-01.en.md) |
| `RAG` | Retrieval-Augmented Generation | 检索增强生成 | Architecture that retrieves governed external evidence for the active task before generation, avoiding hard-coding volatile facts into weights. | [Chapter 01](ch-01.en.md) |
| `RBAC` | Role-Based Access Control | 基于角色的访问控制 | Authorization model granting fixed permissions by job role; commonly paired with ABAC when project, tenant, or clearance boundaries shift dynamically. | [Chapter 02](ch-02.en.md) |
| `RLHF` | Reinforcement Learning from Human Feedback | 基于人类反馈的强化学习 | Alignment pipeline that fits a reward model on human preference pairs and optimizes generation via reinforcement learning; sensitive to rater drift. | [Chapter 11](ch-11.en.md) |
| `RLVR` | Reinforcement Learning with Verifiable Rewards | 基于可验证奖励的强化学习 | Alignment approach replacing subjective preference scores with deterministic verifiers such as unit tests, math checks, or schema validators. | [Chapter 11](ch-11.en.md) |
| `ROI` | Return on Investment | 投资回报率 | Ratio of net benefit to investment cost; statutory compliance and safety guardrails are release prerequisites rather than optional ROI trade-offs. | [Chapter 01](ch-01.en.md) |
| `RPO/RTO` | Recovery Point Objective / Recovery Time Objective | 恢复点目标 / 恢复时间目标 | Resilience pair defining maximum tolerable data-loss window (RPO) and maximum allowed service recovery time (RTO) during rollback or outages. | [Chapter 22](ch-22.en.md) |
| `RRF` | Reciprocal Rank Fusion | 倒数排名融合 | Parameter-light rank-aggregation method combining lexical and dense retrieval lists via reciprocal rank weights without fragile score calibration. | [Chapter 14](ch-14.en.md) |
| `Saga` | Saga Pattern (Compensating Transaction Pattern) | Saga 补偿事务模式 | Breaks multi-system mutations into discrete steps paired with compensating reversals so agent tool workflows can roll back partial failures cleanly. | [Chapter 18](ch-18.en.md) |
| `SFT` | Supervised Fine-Tuning | 监督微调 | Adapts model behavior and format adherence using curated input–output examples; complements rather than replaces live knowledge retrieval. | [Chapter 09](ch-09.en.md) |
| `SHA-256` | Secure Hash Algorithm 256-bit | SHA-256 哈希校验算法 | Cryptographic 256-bit digest used to fingerprint frozen evaluation sets, detect real content edits, and verify tamper resistance. | [Chapter 04](ch-04.en.md) |
| `SISA` | Sharded, Isolated, Sliced, and Aggregated Training | SISA 精确遗忘训练框架 | Training architecture partitioning data into disjoint shards and slices to lower local retraining cost for exact model-side unlearning. | [Chapter 23](ch-23.en.md) |
| `SKOS` | Simple Knowledge Organization System | 简单知识组织系统 | W3C lightweight controlled-vocabulary standard organizing preferred labels, synonyms, definitions, and scope notes across business units. | [Chapter 06](ch-06.en.md) |
| `SLA` | Service Level Agreement | 服务等级协议 | Quantified operational commitment governing latency ceilings, change-propagation windows, and post-deletion purge deadlines. | [Chapter 02](ch-02.en.md) |
| `SRM` | Sample Ratio Mismatch | 样本比例失衡 | Statistically significant deviation between actual and planned traffic splits in online experiments, invalidating readout until bucketing is fixed. | [Chapter 22](ch-22.en.md) |
| `TTFT` | Time to First Token | 首字延迟 | Elapsed latency from request submission to the first generated token, governing perceived responsiveness in streaming interfaces. | [Chapter 04](ch-04.en.md) |
| `TTL` | Time to Live | 生存时间（滚动过期时限） | Automatic expiration horizon applied to caches, raw observation logs, and working memory so transient noise does not accumulate permanently. | [Chapter 18](ch-18.en.md) |
| `VAD` | Voice Activity Detection | 语音活动检测 | Audio preprocessing step separating speech segments from silence so chunk boundaries respect natural utterances and preserve time anchors. | [Chapter 07](ch-07.en.md) |
| `VLM` | Vision-Language Model | 视觉语言模型 | Multimodal model jointly interpreting images, video frames, and text instructions; reading raw slices on demand avoids text-summary blind spots. | [Chapter 07](ch-07.en.md) |

## A.2 Canonical Translation, Disambiguation, and Deprecated Wording Ledger

Across editorial revisions from `v0.2.0` through `v1.0.0-draft`, high-frequency terms were converged across both languages. Mixing synonyms across chapters, templates, and experiment reports confuses readers and breaks automated manuscript checks. The table below locks the sole canonical Chinese and English wording alongside retired variants so authors, reviewers, and implementation teams stay aligned.

| Concept Category | Canonical Chinese Term | Canonical English Term | Deprecated / Avoided Wording | Usage Scope & Guardrail |
| --- | --- | --- | --- | --- |
| **Book Title** | 《AI友好的数据管理》 | *AI-Friendly Data Management* | Adding a space between `AI` and `友好` in Chinese | Strict zero-space Chinese title across all chapters, front matter, and appendices. |
| **Lifecycle Cost Model** | `三本账` | `three-bucket cost model (three-ledger)` | `三账目` (ZH); literal "account" calques (EN) | Covers governance build, runtime operations, and human review/remediation costs (Ch. 04). |
| **Safety & Compliance Gates** | `硬护栏` / `不能碰的底线` | `hard guardrails` | Foggy bureaucratic abstractions or unquantified slogans | Veto-level red lines for permissions, leakage, and deletion residuals that outrank task scores. |
| **Operational Commitments** | `服务等级协议（SLA）` | `Service Level Agreement (SLA)` | Mixed Chinese variants for SLA | Used uniformly for latency ceilings, propagation windows, and retirement purge deadlines. |
| **Deletion Marker** | `墓碑记录` (introduced alongside "删除标记") | `tombstone record` | Mixed `dead-letter` or ad-hoc logical-delete labels | Paired with `tombstone_reason` to block resurrection from caches, indexes, or backups. |
| **Confidence Interval vs. Build Pipelines** | `置信区间` or `95% CI` vs. `CI/CD` | `95% CI` / `confidence interval` vs. `CI/CD` | Bare, unqualified `CI` | Eliminates collision between statistical intervals and continuous integration pipelines. |
| **Speech Recognition vs. Attack Rate** | `自动语音识别（ASR）` vs. `攻击成功率（ASR）` | `Automatic Speech Recognition (ASR)` vs. `Attack Success Rate (ASR)` | Unqualified `ASR` when both domains appear | Always expand on first use per chapter; spell out in full when co-occurring in one table. |
| **Citation Accuracy Metric** | `引用精确率` | `citation precision` | Inconsistent synonym mixes for citation accuracy | Share of cited sources in model output that genuinely support the stated claim (Ch. 04, Ch. 12). |
| **Single RACI Final Owner** | `单一最终负责者（A / DRI）` / `单一拍板人` | `single Accountable owner (DRI)` | Dual/shared `A` assignments or vague "joint ownership" | Every row in the canonical five-role RACI matrix must contain exactly one `**A**` (Ch. 03). |
| **American English Spelling** | 英文稿统一采用美式拼写 `gray` | American spelling `gray` | British `-e-` spelling variant | Enforced book-wide across English chapters, appendices, and automated style guards. |
| **Currency Codes** | 中文按语境用`元`或 `CNY`/`USD`；英文统一 `CNY`/`USD` | `CNY` / `USD` (ISO 4217) | `RMB` before numerals; unprefixed `$` or `¥` ambiguity | Cost tables and ROI analyses must record both ISO currency code and pricing date. |
| **Verification & Trust Enums** | `evidence_state` 锁三值；`trust_tier` 元数据小写四值 | `evidence_state` (3 values) & lowercase `trust_tier` (4 values) | Mixing verification into `status`; uppercase YAML enums | Prompt banners may display uppercase labels, but metadata fields remain strictly lowercase (Appendix B). |
| **Idempotency & Purge Wording** | `幂等防重`、`删除时连带清除历史旧版并同步清理索引` | `idempotent deduplication` & `lineage-aware deletion` | Typographical suffixes or opaque bureaucratic jargon | Keep engineering actions concrete so both frontline builders and executives read them effortlessly. |

## A.3 Terminology Hygiene Checklist

Use this five-point checklist during chapter revisions, enterprise standards rollout, and bilingual review. Running through these checks before publishing prevents terminology drift across manuscripts and engineering specifications.

- [ ] **Acronym Disambiguation**: All statistical intervals appear as `95% CI` or spelled-out confidence intervals, all delivery pipelines appear as `CI/CD`, and `ASR` is expanded on first use or whenever speech and security contexts coexist.
- [ ] **Canonical Wording Locked**: Chinese editions consistently use `《AI友好的数据管理》` (no space), `三本账`, `服务等级协议`, `墓碑记录`, and `引用精确率`, with zero deprecated synonyms remaining.
- [ ] **English Edition Consistency**: English editions consistently use `three-bucket cost model (three-ledger)`, `hard guardrails`, `single Accountable owner (DRI)`, American `gray`, and ISO `CNY`/`USD` currency codes.
- [ ] **Metadata Contract Alignment**: Every field name and enum aligns strictly with [Appendix B](appendix-b-metadata-contract.en.md), never folding `evidence_state` into `status` or uppercasing `trust_tier` in metadata payloads.
- [ ] **Plain-Language First Introduction**: Whenever an acronym such as `RACI`, `ABAC`, `CAS`, or `SRM` first appears in a chapter, its operational role is explained in plain prose before entering tables or schemas.
