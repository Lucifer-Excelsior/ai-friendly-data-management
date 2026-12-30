---
id: "req-task-example-001"
object_type: "task_requirements"
title: "任务与数据需求描述表（立项模板）"
kind: "task_data_requirements"
status: "draft"                   # 工作流状态：draft | active | superseded | archived | deleted
lineage_id: "lin-task-example-001"
owner: "business_product_owner"   # 无前缀 snake_case 单一问责角色（RACI 中的 A）
content_hash: "sha256:0000000000000000000000000000000000000000000000000000000000000000"
access_scope: "tenant:example AND (role:product_owner OR role:data_steward OR role:ai_engineer)"
evidence_state: "unverified"      # 全书三态核验枚举：verified | observed_only | unverified
trust_tier: "reference_data"      # 全书小写四态信任层级：authority | user_input | reference_data | untrusted_data
scope:
  domain: "engineering_assistant"
  region: "global_internal"
recorded_at: null
updated_at: null
valid_from: null
valid_until: null
supersedes: []
superseded_by: []
---

# 任务与数据需求描述表（立项模板）

> 配套章节：[第 01 章 从任务出发：AI友好的数据管理是什么](../book/ch-01.md)。本表为《AI友好的数据管理》`v1.0` 一线立项起点，请按实际任务裁剪填写。

## 一页需求描述表

立项或改造前，业务、数据与研发团队共同确认下表，先锁清数据边界、禁用范围与验收口径，再启动建库或提示词开发。

| 填写项 | 需明确的内容 | 构造示例（跨项目研发助手，上线前替换为真实内容） |
| --- | --- | --- |
| **任务目标与输出** | 具体业务动作、结构化输出格式及完成标准 | 在指定代码仓库内生成依赖安装与构建方案，严格遵循当前仓库规范 |
| **调用频次与失败代价** | 日均调用频次、复用范围及单次出错损失 | 每日高频触发；选错包管理器会导致锁文件冲突与 CI 构建失败 |
| **必需数据与证据** | 缺失即应要求系统弃权的关键依据 | 当前仓库生效的包管理器规则、仓库根目录配置文件（如锁文件） |
| **需隔离或禁止的数据** | 进入上下文会直接引发误导或违规的内容 | 其他仓库规则、已替代或已删除的旧规则、未证实推测与构建日志 |
| **最小治理元数据** | 供检索前过滤与审计追溯的核心字段 | 仓库标识（`scope`）、确认状态（`evidence_state`）、版本替代链、`lineage_id` |
| **硬性约束** | 不可妥协的权限、隐私、留存与删除底线 | 禁止跨 `access_scope` 读取；删除规则必须同步清理活动记忆与检索索引 |
| **重点防范的失效模式** | 历史故障或预判的高发错误类型 | 跨项目规则串用、旧版本回流、把日志当成正式规则、删除后索引残留 |
| **验收与对照指标** | 与现状基线对比的核心质量及全周期开销 | 规则遵循率、跨项目污染率、删除残留率、单任务 token、延迟与维护工时 |

## 治理分级与立项核对

按“复用频次 × 错误代价”确定治理投入档位，不搞一刀切重投入。

- [ ] 已明确单一最终问责角色（`owner`）及业务、数据、工程、法务协作边界。
- [ ] 已确认数据治理档位（轻度探索 / 试点规范 / 生产受控），并匹配对应模板。
- [ ] 已列出全部禁用数据源与隔离条件，确认不靠提示词替代代码级权限过滤。
- [ ] 已约定公平基线与上线前硬门禁，并将评测方案衔接至 [任务级评测记录表](task-eval-record.md)。
