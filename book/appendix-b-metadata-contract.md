---
id: appendix-b-metadata-contract
title: 附录 B：全书权威元数据总契约与可复用模板总索引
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

# 附录 B：全书权威元数据总契约与可复用模板总索引

**中文** · [English](appendix-b-metadata-contract.en.md) · [全书目录](README.md) · [附录 A](appendix-a-glossary.md) · [模板目录](../templates/README.md)

> 附录 B · `v1.0.0-draft` 主编审定基线。本附录给出《AI友好的数据管理》唯一权威的通用元数据信封（`BaseEnvelope`）、四类对象状态唯一枚举表与覆盖第 01–24 章的 18 份可复用模板总索引。YAML、JSON、关系表与 Markdown 仅是数据载体，不强制全行业采用单一存储格式；任何字段与文本说明均不能替代平台外部强制执行的访问控制与指令优先级。

## B.1 权威基础信封（BaseEnvelope）与序列化规范

把所有业务记录共享的元数据收敛到一份权威信封，能同时解决正文重复与跨章漂移。在早期书稿中，第 01 至 24 章各自重复粘贴身份、血缘、双时间、作用域与替代链，累计产生 **377 行**重复 YAML 头部。重复抄写不仅拖慢阅读，也诱发字段与语法漂移。例如旧例中曾出现 `object_id`、历史 `*_checksum` 别名、带 `role:` 前缀的 `owner`，以及分号拼接权限串。从 `v1.0.0` 起，各章只保留领域专属载荷字段，公共头部一律继承本节 `BaseEnvelope`。

同时请严守命名空间隔离原则。本附录只约束生产业务运行记录（`record` 命名空间），与 [写作指南](../docs/WRITING_GUIDE.md) 第 2 节的书稿编辑头（`document` 命名空间）各自独立，严禁混用。

### 14 项核心通用字段（全四类对象共享）

下表列出所有数据资产、知识单元、长期记忆与流转工单必须共同遵守的 14 项核心信封字段。

| 字段名 | 类型与格式 | 必填性 | 唯一契约与历史漂移修正 | 工程作用与取值示例 |
| --- | --- | --- | --- | --- |
| `id` | `string`（ASCII kebab-case） | 必填 | 唯一主键字段名；**严禁使用 `object_id`**（统一修正第 03 章旧例） | 全局稳定记录标识，如 `ku-refund-sla-04`、`mem-atlas-sync-002` |
| `object_type` | `enum`（4 值） | 必填 | 仅允许 `source_asset`、`knowledge_unit`、`memory_entry`、`workflow_record` | 绑定该记录适用的生命周期状态机（见 B.2 节） |
| `kind` | `string`（`snake_case`） | 必填 | 表达具体业务语义子类，与 `object_type` 正交分离 | 如 `policy_clause`、`metric_definition`、`decision`、`change_impact_record` |
| `status` | `enum`（按类锁定） | 必填 | 严格取自 B.2 节对应类别枚举；**严禁混入 `evidence_state`** | 驱动检索过滤、审批推进与退役清理的生命周期状态 |
| `lineage_id` | `string` | 必填 | 同源演化链与跨层派生物共享同一家族编号 | 串联源文档、切片、索引、缓存与记忆（如 `pol-refund-001`） |
| `owner` | `string`（`snake_case`） | 必填 | 无前缀 `snake_case` 岗位标识；**严禁加 `role:` 前缀**（修正第 19–20 章旧例） | 对应 RACI 单一维护责任角色，如 `cs_policy_ops`、`atlas_data_steward` |
| `recorded_at` | `string`（ISO 8601 UTC） | 必填 | 精确到秒的事务时间 `YYYY-MM-DDTHH:MM:SSZ` | 记录写入系统的真实时刻，支撑事后审计回放 |
| `updated_at` | `string`（ISO 8601 UTC） | 必填 | 每次正文改动或状态迁移必须同步刷新 | 驱动增量同步与陈旧率服务等级协议（SLA）监控 |
| `valid_from` | `string \| null`（ISO 8601 UTC） | 必填（可空） | 业务生效起始时间；未生效草案或无时效工单置 `null` | 与 `recorded_at` 组成双时态控制，区分生效与入库时间 |
| `valid_until` | `string \| null`（ISO 8601 UTC） | 必填（可空） | 业务失效截止时间；长期有效且无到期日时置 `null` | 过期记录由检索前硬过滤自动拦截，禁止继续参与回答 |
| `supersedes` | `array<string>` | 必填（默认 `[]`） | 始终为字符串数组，无前序版本时写 `[]` | 指向本记录直接替代的一个或多个旧版 `id` |
| `superseded_by` | `array<string>` | 必填（默认 `[]`） | **始终为数组**；未替代时写 `[]`，禁止写成单字符串或 `null` | 指向替代本记录的新版 `id` 列表，支持沿旧版链批量清理 |
| `scope` | `object`（规范 JSON 对象） | 必填 | 权威形态为扁平键值对对象，并遵循下文确定性 `key=val` 序列化规则 | 描述业务适用范围（项目、区域、渠道），与访问权限严格分离 |
| `access_scope` | `string`（ABAC 布尔式） | 必填 | 严格遵守下文 `AND` / `OR` / 括号语法，弃用分号逗号拼接串 | 交由外部鉴权网关（PEP/PDP）实时裁决，文本本身不授予权限 |

### 4 项完整性、可信度与索引治理扩展字段

以下 4 项字段在全书检索、推理、记忆、训练与审计链路中高度复用，与上述 14 项核心字段合为完整的 18 字段权威契约。

| 字段名 | 类型与格式 | 适用条件 | 唯一契约与历史漂移修正 | 工程作用与取值示例 |
| --- | --- | --- | --- | --- |
| `content_hash` | `string`（`sha256:<64-hex>`） | 含内容载体资产必填 | 统一用 `content_hash`（SHA-256）；**禁用历史 `*_checksum` 校验别名** | 判断正文是否发生实质修改，避免无意义重算嵌入并防篡改 |
| `evidence_state` | `enum`（3 值） | 知识、记忆、工单必填 | 唯一三值：`verified \| observed_only \| unverified`；严禁写进 `status` | 区分已核验权威依据、运行观察线索与待核验条目 |
| `trust_tier` | `enum`（小写 4 值） | 检索、推理、工具、记忆必填 | 元数据恒为小写：`authority \| user_input \| reference_data \| untrusted_data` | 隔离系统规则与外部不可信文本；提示词横幅可大写，元数据永不大写 |
| `index_version` | `string \| null` | 入索引派生物必填 | 标明所属索引批次版本，未入索引对象置 `null` | 支撑灰度索引切换、秒级回退与旧索引残留巡检 |

### 权威 BaseEnvelope 参考片段（YAML）

以下片段以第 03、08、13 章共享的“星桥零售”退换赔付条款（构造示例）演示全部 18 项规范字段的协同写法。业务专属载荷字段（如 `source_ref`、`locator`、`payload`）直接追加在 `BaseEnvelope` 下方即可。

```yaml
# BaseEnvelope v1.0.0（14 项核心字段 + 4 项治理扩展字段；构造示例）
id: "ku-refund-sla-04"
object_type: "knowledge_unit"
kind: "policy_clause"
status: "active"
lineage_id: "pol-refund-001"
owner: "cs_policy_ops"
recorded_at: "2026-12-15T18:05:00Z"
updated_at: "2026-12-16T00:00:00Z"
valid_from: "2026-12-16T00:00:00Z"
valid_until: null
supersedes: ["ku-refund-sla-03"]
superseded_by: []
scope:
  channel: "app_cn"
  domain: "customer_service"
  region: "cn_mainland"
access_scope: "role:cs_agent OR role:cs_supervisor"
# --- 4 项完整性、可信度与索引治理扩展字段 ---
content_hash: "sha256:9f2c8e1b4d70a31c6f52e8b0d1a4c7e9b3f2014a8c6e7d9f1b2a3c4d5e6f7a8b"
evidence_state: "verified"
trust_tier: "reference_data"
index_version: "idx-cs-prod-20261216"
```

### `scope` 确定性扁平序列化规则

向量索引元数据过滤、前缀缓存键与日志检索常要求把嵌套对象压成单一字符串。若不同服务按不同键顺序拼接字符串，就会造成缓存失效或跨项目范围误判。本书规定 `scope` 的权威存储形态为扁平 JSON 对象，并在需要扁平串时按以下四步确定性规则生成 `key=val` 序列：

1. **键名规范化**：所有键名必须为小写 `snake_case`（如 `domain`、`project`、`region`、`channel`），按严格 ASCII 字典序升序排列。
2. **键值规范化**：去掉首尾空白并统一转为小写 ASCII；若某键对应多值数组，先去重并按 ASCII 升序排序，再用 `+` 连接各元素。
3. **键值对拼接**：每项写作 `key=val`，各项之间用 `&` 连接，全串不留多余空格。
4. **等价唯一性保证**：等价 JSON 对象在任意语言与节点上，都会产出逐字节一致的扁平串。

```text
channel=app_cn&domain=customer_service&region=cn_mainland
```

### `access_scope` 规范 ABAC 布尔语法（EBNF）

`access_scope` 描述谁有权读取或调用该记录，由外部策略执行点（PEP）调用策略决策点（PDP，如 OPA）在检索和工具执行前强制裁决。全书统一采用以下无歧义布尔语法，彻底弃用第 19–20 章旧稿中曾出现的分号逗号串：

```ebnf
expr      := or_expr ;
or_expr   := and_expr ( " OR " and_expr )* ;
and_expr  := primary ( " AND " primary )* ;
primary   := "(" expr ")" | predicate ;
predicate := attr ":" value ;
attr      := [a-z][a-z0-9_]* ;
value     := [a-z0-9][a-z0-9_-]* ;
```

语法执行遵循两条硬规则。第一，`AND` 优先级高于 `OR`，混用两者时必须显式加括号。第二，旧稿中的分号逗号权限串，须在迁移时改写为标准布尔式（如下例所示）。

```text
# 规范混用括号示例
(role:cs_ops OR role:finance_approver) AND region:cn_east

# 历史旧式（已弃用） -> v1.0.0 规范布尔式
tenant:acme-demo;role:atlas-maintainer,atlas-reader
  -> tenant:acme-demo AND (role:atlas-maintainer OR role:atlas-reader)
```

## B.2 全书四类对象状态枚举唯一映射表

跨章 `status` 漂移是企业落地中最容易埋雷的接口断口。此前各章在 `status` 里写过 `verified`、`frozen`、`triaged`、`approved_for_canary` 与 `verified_signed`。记忆模板旧版还曾使用 `retired`，导致统一检索网关难以写出干净的过滤规则。本节把全书运行对象收口为四类 `object_type`，每类只留一套唯一状态枚举，彻底终结跨章漂移。

| 对象大类 | `object_type` 枚举值 | 唯一允许的 `status` 取值 | 覆盖的典型章节与记录类型 | 核心迁移规则与红线约束 |
| --- | --- | --- | --- | --- |
| **1. 源数据资产** | `source_asset` | `active \| suspended \| retired` | 第 05、06、07、09、12 章（源台账、多模态原件、语料配方、冻结评测集卡） | `suspended` 用于合规或质量挂起而不删原件；`retired` 触发第 23 章全链路退役。评测集与语料冻结属性用独立字段 `immutable: true` 表达，不造新 `status`。 |
| **2. 派生知识单元** | `knowledge_unit` | `active \| superseded \| retired` | 第 03、06、07、10、11、13、14、15、18 章（语义口径、知识切片、SFT/偏好样本、契约） | 生产默认检索只放行 `status=active`；`superseded` 必须回填非空 `superseded_by`；`retired` 立即踢出活跃索引。 |
| **3. 长期记忆条目** | `memory_entry` | `proposed \| active \| superseded \| archived \| deleted` | 第 01、19、20 章及 [记忆条目模板](../templates/memory-entry.md) | **`v1.0` 升级说明**：`v0.2.0` 初版模板使用四态 `retired`；`v1.0` 统一升为第 20 章五态，将旧 `retired` 拆为冷归档 `archived` 与硬清除墓碑 `deleted`。 |
| **4. 变更/审批/退役工单与回执** | `workflow_record` | `proposed \| in_progress \| approved \| completed \| rolled_back \| closed` | 第 02、04、08、16、17、18、21、22、23、24 章（原则审计、决策单、上下文包、任务态、工具账本、变更实验、退役凭证、复盘单） | **铁律**：`evidence_state` 永不写入 `status`！领域细分阶段（如灰度比例、待审批、已分诊）改放专用字段 `workflow_stage` 或 `execution_outcome`。 |

```mermaid
flowchart LR
  subgraph S1["1. 源数据资产 (source_asset)"]
    SA1["active"] --> SA2["suspended"]
    SA2 --> SA1
    SA1 --> SA3["retired"]
    SA2 --> SA3
  end

  subgraph S2["2. 派生知识单元 (knowledge_unit)"]
    KU1["active"] --> KU2["superseded"]
    KU1 --> KU3["retired"]
    KU2 --> KU3
  end

  subgraph S3["3. 长期记忆条目 (memory_entry · v1.0 五态)"]
    ME1["proposed"] --> ME2["active"]
    ME2 --> ME3["superseded"]
    ME2 --> ME4["archived"]
    ME3 --> ME4
    ME1 --> ME5["deleted (tombstone)"]
    ME2 --> ME5
    ME3 --> ME5
    ME4 --> ME5
  end

  subgraph S4["4. 变更/审批/退役工单与回执 (workflow_record)"]
    WF1["proposed"] --> WF2["in_progress"]
    WF2 --> WF3["approved"]
    WF3 --> WF4["completed"]
    WF3 --> WF5["rolled_back"]
    WF4 --> WF6["closed"]
    WF5 --> WF6
  end
```

### 历史版本状态值向 `v1.0.0` 的无损映射表

若团队已按 `v0.2.0` 至 `v0.9.0-rc2` 章节实现过旧版表结构，请直接按以下映射无损迁移，无需推倒重来。

| 旧版出现位置 | 旧版 `status` 写法 | `v1.0.0` 唯一映射方案 |
| --- | --- | --- |
| `v0.2.0` `templates/memory-entry.md` | `retired` | 需冷留存选 `archived`，需彻底清除并防回流选 `deleted`（附 `tombstone_reason`） |
| 第 08 章 `change_impact_record` | `verified` | `status: completed` + `evidence_state: verified`（严禁核验态混入 `status`） |
| 第 09、12 章语料配方与评测集卡 | `frozen` | `object_type: source_asset`、`status: active` + `immutable: true` |
| 第 16 章 `context-pack` | `draft` / `ready` | `object_type: workflow_record`、`status: proposed` / `approved`（可留 `workflow_stage`） |
| 第 17 章任务状态与交接记录 | `waiting_approval` / `pending` | `status: in_progress` + `workflow_stage: waiting_approval` |
| 第 18 章工具执行记录 | `succeeded` | `status: completed` + `execution_outcome: succeeded` + `evidence_state: observed_only` |
| 第 21 章失败归因工单 | `triaged` | `status: in_progress` + `workflow_stage: triaged` |
| 第 22 章变更实验记录 | `approved_for_canary` | `status: approved` + `workflow_stage: canary_rollout` |
| 第 23 章退役核验凭证 | `verified_signed` | `status: closed` + `evidence_state: verified`（附 `payload_sha256` + `audit_signature`） |

## B.3 全书 18 份可复用模板总索引（第 01–24 章）

一套按章可检索的模板总目录，能把 24 章方法论直接变成团队开箱即用的工程脚手架。本节将第 01 至 24 章的核心交付物映射到 `../templates/` 下的 **18 份生产起点模板**，总览另见 [模板目录](../templates/README.md)。含双语指导的 Markdown 模板分别提供 `.md`（中文）与 `.en.md`（英文）。纯结构化 `.yaml` 与 `.json` 模板天然语言中性，中英文两版直接共用同一文件。

| 编号 | 覆盖章节 | 模板文件（直达 `../templates/`） | 对应对象大类（B.2） | 核心用途与关键能力 |
| --- | --- | --- | --- | --- |
| `T01` | [第 01](ch-01.md)、[02 章](ch-02.md) | [task-data-requirements.md](../templates/task-data-requirements.md) | `workflow_record` | 一页立项需求描述表、禁用数据隔离清单与治理分级核对 |
| `T02` | [第 04 章](ch-04.md) | [task-eval-record.md](../templates/task-eval-record.md) | `workflow_record` | 锁定实验条件、硬护栏先行表、四维对照记分卡与三本账核算 |
| `T03` | [第 05](ch-05.md)、[07](ch-07.md)、[09 章](ch-09.md) | [source-provenance-record.yaml](../templates/source-provenance-record.yaml) | `source_asset` | 源资产登记、多模态原件与语料配方授权边界、`content_hash` 校验 |
| `T04` | [第 06](ch-06.md)、[13](ch-13.md)、[14 章](ch-14.md) | [semantic-rule-spec.yaml](../templates/semantic-rule-spec.yaml) | `knowledge_unit` | 指标口径、币种税基、禁混术语、知识单元语义与显式例外条款 |
| `T05` | [第 03](ch-03.md)、[08 章](ch-08.md) | [change-impact-record.yaml](../templates/change-impact-record.yaml) | `workflow_record` | 源头变更向切片、索引、缓存与记忆传播记录（`status: completed` + `evidence_state: verified`） |
| `T06` | [第 10](ch-10.md)、[11 章](ch-11.md) | [preference-and-synthetic-batch.yaml](../templates/preference-and-synthetic-batch.yaml) | `knowledge_unit` | SFT/偏好对分切锁定、防模型坍塌控制与 RLVR/GRPO 校验器配置 |
| `T07` | [第 12 章](ch-12.md) | [eval-dataset-card.yaml](../templates/eval-dataset-card.yaml) | `source_asset` | 冻结评测集档案、防泄漏分组（`split_lock_group`）与金丝雀防污染标记 |
| `T08` | [第 14](ch-14.md)、[15 章](ch-15.md) | [inference-envelope.yaml](../templates/inference-envelope.yaml) | `knowledge_unit` | 四区推理输入信封，统一小写 `trust_tier` 隔离权威指令与外部附件 |
| `T09` | [第 15](ch-15.md)、[16 章](ch-16.md) | [inference-output.schema.json](../templates/inference-output.schema.json) | `knowledge_unit` | 四态 `oneOf` 判别联合输出契约（JSON Schema Draft 2020-12），`reasoning_summary` 置顶 |
| `T10` | [第 16](ch-16.md)、[19 章](ch-19.md) | [context-pack.md](../templates/context-pack.md)（[EN](../templates/context-pack.en.md)） | `workflow_record` | 任务上下文逻辑清单，分离当前指令、已确认信息、按需材料与待确认缺口 |
| `T11` | [第 17 章](ch-17.md) | [agent-task-state-handoff.yaml](../templates/agent-task-state-handoff.yaml) | `workflow_record` | 长任务状态检查点、CAS 乐观锁、栅栏令牌与多智能体交接记录 |
| `T12` | [第 18 章](ch-18.md) | [tool-contract-audit.yaml](../templates/tool-contract-audit.yaml) | `knowledge_unit` / `workflow_record` | 工具契约注册、幂等防重键（`idempotency_key`）、补偿回滚与执行账本 |
| `T13` | [第 01](ch-01.md)、[19](ch-19.md)、[20 章](ch-20.md) | [memory-entry.md](../templates/memory-entry.md)（[EN](../templates/memory-entry.en.md)） | `memory_entry` | 长期记忆条目 `v1.0` 五态生命周期、`content_hash` 与 6 项运行时扩展 |
| `T14` | [第 02](ch-02.md)、[19](ch-19.md)、[20](ch-20.md)、[22 章](ch-22.md) | [decision-record.md](../templates/decision-record.md)（[EN](../templates/decision-record.en.md)） | `workflow_record` | 原则例外审批、业务决定、理由、授权角色、替代链与复核触发条件 |
| `T15` | [第 21 章](ch-21.md) | [failure-attribution-record.yaml](../templates/failure-attribution-record.yaml) | `workflow_record` | 运行故障归因工单，绑定 OTel `trace_id`/`span_id` 与根因层级定位 |
| `T16` | [第 22 章](ch-22.md) | [change-experiment-record.yaml](../templates/change-experiment-record.yaml) | `workflow_record` | 离线与灰度变更档案（`dataset_sha256`、SRM 检验、硬护栏与回退目标） |
| `T17` | [第 23 章](ch-23.md) | [retirement-inventory-and-cert.yaml](../templates/retirement-inventory-and-cert.yaml) | `workflow_record` | 七层退役依赖清单、个保法/GDPR 法定留存例外与 KMS 签名核验凭证 |
| `T18` | [第 24 章](ch-24.md) | [maturity-and-postmortem.md](../templates/maturity-and-postmortem.md) | `workflow_record` | 四级《AI友好的数据管理》能力自评表与无责怪事故复盘记录 |

## B.4 契约接入与一致性上线核查清单

无论是新建企业知识库、升级智能体记忆系统，还是向本仓库提交新模板，上线前请按以下六项逐条核验。只要其中任一条未通过，均不得直接放行至生产环境。

- [ ] **基础信封齐备**：主键统一用 `id`（无 `object_id`），`owner` 为无前缀 `snake_case`。`superseded_by` 恒为数组，内容指纹统一用 `content_hash`。
- [ ] **范围序列化确定性**：`scope` 以扁平规范 JSON 存储，转成检索或缓存键时严格按 ASCII 排序并拼为 `key=val` 串，未与权限字段混写。
- [ ] **权限语法与网关强执行**：`access_scope` 通过规范 ABAC 布尔语法校验（混用 `AND`/`OR` 必加括号），且由外部 PEP/PDP 网关在检索与工具调用前实时裁决。
- [ ] **四类状态零漂移**：`status` 严格落在 B.2 节对应大类的唯一枚举内。`evidence_state`（三值）与 `trust_tier`（小写四值）均存于独立字段，不混入 `status`。
- [ ] **记忆五态与墓碑闭环**：长期记忆条目已完成 `v0.2.0` 四态到 `v1.0` 五态升级。删除记录落盘 `deleted` 与 `tombstone_reason`，并抽检确认阻断索引与备份回流。
- [ ] **双命名空间清晰隔离**：书稿编辑元数据（`document`）与业务运行载荷（`record`）严格分置，未在文档头中混填业务状态字段。
