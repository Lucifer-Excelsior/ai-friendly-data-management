# 生产起点模板库 / Production Starter Templates (`v1.0`)

状态：《AI友好的数据管理》`v1.0` 配套 **18 份生产起点模板库**，供学习、工程改填与共创，不强制全行业统一格式。

模板内的 `kind`、`status`、`evidence_state` 等字段描述业务与运行期记录，与[写作指南](../docs/WRITING_GUIDE.md)中的文档编辑元数据各自独立。例如，`status: proposed` 表示业务记录尚待确认，并非文稿编辑进度。需要同时保存两类元数据时，请用 `document` 与 `record` 命名空间隔离，或将业务记录放入正文代码块。

## `v1.0` 跨章契约统一规范（对齐附录 B `BaseEnvelope`）

全套模板统一消除早先跨章字段漂移。所有新模板与升级模板均遵循同一最小元数据包络：

- **统一核心标识与权责**：使用 `id`、`object_type`、`kind`、`status`、`lineage_id` 与无前缀 `snake_case` 角色名 `owner`。
- **统一完整性与权限表达**：使用 `content_hash`（`sha256:...`）记录正文摘要。权限统一采用 ABAC 布尔表达式 `access_scope`（如 `tenant:acme AND (role:a OR role:b)`）。
- **统一核验与信任层级**：`evidence_state` 固定三态（`verified | observed_only | unverified`）。`trust_tier` 固定小写四态（`authority | user_input | reference_data | untrusted_data`）。
- **废止旧版漂移字段**：全面替换旧版主键别名、校验和与签名别名、大写信任标签，以及记忆条目的旧退役状态。
- **工作流与核验分离**：流程进度写入 `status`（如 `completed`、`issued`、`closed`）。核验结论独立写入 `evidence_state`（如 `verified`），两者绝不混写。
- **推理输出两阶段校验**：[inference-output.schema.json](inference-output.schema.json) 采用四态 `oneOf` 判别联合，并将 `reasoning_summary` 置于键首。该模式适配 Stage-1 受限解码（OpenAI `strict: true` 与 vLLM XGrammar）。集合去重、`source_ids` 白名单与业务上限交由 Stage-2 Pydantic 校验器拦截。

## 全书 18 份模板总目（按章节顺序）

| # | 模板文件 | 对应章节 | 格式 | 核心用途与关键能力 |
| --- | --- | --- | --- | --- |
| 1 | [task-data-requirements.md](task-data-requirements.md) | [第 01 章](../book/ch-01.md) | Markdown + YAML | 一页立项需求描述表、禁用数据隔离清单与治理分级核对 |
| 2 | [task-eval-record.md](task-eval-record.md) | [第 04 章](../book/ch-04.md) | Markdown + YAML | 锁定实验条件、硬门禁先行表、四维对照记分卡与三本账成本核算 |
| 3 | [source-provenance-record.yaml](source-provenance-record.yaml) | [第 05 章](../book/ch-05.md) | YAML | 源资产登记、授权复用边界、采集事件记录与 `content_hash` 校验 |
| 4 | [semantic-rule-spec.yaml](semantic-rule-spec.yaml) | [第 06 章](../book/ch-06.md) | YAML | 指标口径、币种税基、禁止混用术语与显式例外条款原子规范 |
| 5 | [change-impact-record.yaml](change-impact-record.yaml) | [第 08 章](../book/ch-08.md) | YAML | 源头变更向切片、索引、缓存、模板与记忆传播记录（`status: completed` + `evidence_state: verified`） |
| 6 | [preference-and-synthetic-batch.yaml](preference-and-synthetic-batch.yaml) | [第 11 章](../book/ch-11.md) | YAML | 偏好对分切锁定、防模型坍塌控制与 RLVR/GRPO 校验器配置（`verifier_cmd`、`pass_at_k_band`、`on_policy_checkpoint`、`accumulation_mode`） |
| 7 | [eval-dataset-card.yaml](eval-dataset-card.yaml) | [第 12 章](../book/ch-12.md) | YAML | 冻结评测集档案、防泄漏分组（`split_lock_group`）、金丝雀标记（`canary_token`）与 `lineage_id` 标签同步版本 |
| 8 | [inference-envelope.yaml](inference-envelope.yaml) | [第 15 章](../book/ch-15.md) | YAML | 四区推理输入信封，统一小写 `trust_tier` 并隔离系统权威、用户意图、内部证据与外部附件 |
| 9 | [inference-output.schema.json](inference-output.schema.json) | [第 15 章](../book/ch-15.md) · [第 16 章](../book/ch-16.md) | JSON Schema (Draft 2020-12) | 四态 `oneOf` 判别联合输出契约，`reasoning_summary` 置顶，含可选 `extensions` 兼容第 15/16 章 |
| 10 | [context-pack.md](context-pack.md) · [EN](context-pack.en.md) | [第 16 章](../book/ch-16.md) · [第 19 章](../book/ch-19.md) | Markdown + YAML（双语） | 任务上下文逻辑清单，分离当前指令、已确认信息、按需材料与待确认缺口 |
| 11 | [agent-task-state-handoff.yaml](agent-task-state-handoff.yaml) | [第 17 章](../book/ch-17.md) | YAML | 长任务状态检查点与多智能体交接记录（`workflow_version`、`state_schema_version`、`max_iterations`、`loop_signature_hash`、`fencing_token`、`parent_abort_token`） |
| 12 | [tool-contract-audit.yaml](tool-contract-audit.yaml) | [第 18 章](../book/ch-18.md) | YAML | 工具契约注册与执行证据账本（`tool_definition_sha256`、`idempotency_key`、`args_sha256`、补偿工具与沙箱遥测字段） |
| 13 | [memory-entry.md](memory-entry.md) · [EN](memory-entry.en.md) | [第 19 章](../book/ch-19.md) · [第 20 章](../book/ch-20.md) | Markdown + YAML（双语） | 长期记忆条目规范五态（`proposed \| active \| superseded \| archived \| deleted`）、`content_hash` 与 6 项运行时生命周期扩展 |
| 14 | [decision-record.md](decision-record.md) · [EN](decision-record.en.md) | [第 19 章](../book/ch-19.md) · [第 20 章](../book/ch-20.md) | Markdown + YAML（双语） | 保留业务决定、理由、适用范围、授权角色、替代链与复核触发条件 |
| 15 | [failure-attribution-record.yaml](failure-attribution-record.yaml) | [第 21 章](../book/ch-21.md) | YAML | 运行故障归因工单，绑定 OTel `trace_id`/`span_id`、`retrieved_ids` 与根因层级定位 |
| 16 | [change-experiment-record.yaml](change-experiment-record.yaml) | [第 22 章](../book/ch-22.md) | YAML | 离线与灰度变更档案（`change_id`、`dataset_sha256`、`srm_p_value`、`hard_gates` 与 `rollback_target_index_version`） |
| 17 | [retirement-inventory-and-cert.yaml](retirement-inventory-and-cert.yaml) | [第 23 章](../book/ch-23.md) | YAML | 七层退役依赖清单、中国个保法第 47 条 / GDPR 第 17(3) 条法定留存例外与 KMS 签名核验凭证（`payload_sha256`、`audit_signature`、`kms_key_id`） |
| 18 | [maturity-and-postmortem.md](maturity-and-postmortem.md) | [第 24 章](../book/ch-24.md) | Markdown + YAML | 四级AI友好的数据管理能力自评表与无责怪事故复盘记录 |

## 使用约定与安全提示

- **按任务裁剪，不为了填表而填表**：轻度探索任务只需最小标识与来源字段；高频高代价生产链路再启用完整门禁与核验凭证。
- **格式服务于任务**：Markdown、YAML、JSON Schema 与关系数据库表可等价承载这些字段，本书不规定全行业唯一格式、固定切块大小或固定记忆层数。
- **文本不等于系统权限**：`access_scope`、删除同步与指令隔离必须由应用代码、检索网关与工具执行层落实，不能只靠文档或提示词声明。
- **许可与配套材料**：复制或分发模板时请保留来源与仓库许可信息，使用范围见[使用说明](../docs/USAGE.md)；静态更新演示见[新旧项目决定的记忆维护](../examples/memory-update/README.md)。

## English Summary

This `v1.0` production starter library expands `templates/` to **18 contract and operational templates** covering Chapters 01–24 of *AI-Friendly Data Management*. All new and upgraded templates conform to the Appendix B canonical `BaseEnvelope` (`id`, `object_type`, `kind`, `status`, `lineage_id`, `snake_case` `owner` without `role:`, `content_hash`, ABAC boolean `access_scope`, 3-state `evidence_state`, and lowercase 4-state `trust_tier`) while eliminating legacy cross-chapter field aliases, uppercase trust labels, and the deprecated memory lifecycle state. `inference-output.schema.json` provides a Draft 2020-12 4-state `oneOf` discriminated union placing `reasoning_summary` first for Stage-1 constrained decoding (OpenAI Structured Outputs `strict: true` and vLLM XGrammar/FSM), delegating set uniqueness, `source_ids` allowlists, and business caps to Stage-2 Pydantic validators. Adapt formats (Markdown, YAML, JSON, SQL) to your task, enforce access boundaries deterministically in code, and see [USAGE.md](../docs/USAGE.md) for license terms.
