---
id: "org-review-2026-q4-example"
object_type: "maturity_and_postmortem"
title: "组织成熟度自评与无责怪事故复盘模板"
kind: "maturity_self_check_and_postmortem"
status: "draft"                   # 工作流状态：draft | active | closed | archived
lineage_id: "lin-org-governance-example"
owner: "cdo_and_data_governance"  # 无前缀 snake_case 责任角色标识
content_hash: "sha256:0000000000000000000000000000000000000000000000000000000000000000"
access_scope: "tenant:example AND (role:cdo_and_data_governance OR role:business_owner OR role:ai_platform_eng)"
evidence_state: "unverified"      # 全书三态：verified | observed_only | unverified
trust_tier: "reference_data"      # 全书小写四态：authority | user_input | reference_data | untrusted_data
scope:
  domain: "enterprise_ai_governance"
  region: "global_internal"
recorded_at: null
updated_at: null
supersedes: []
superseded_by: []
---

# 组织成熟度自评与无责怪事故复盘模板

> 配套章节：[第 24 章 从个人实践到组织落地](../book/ch-24.md)。本文件为《AI友好的数据管理》`v1.0` 季度诊断与事故复盘模板，旨在找准短板与升级机制，不用于追责个人或堆砌达标分数。

## 第一部分：四级能力自评表

按“短板决定水位”评估单条核心业务线，按风险分级设定目标，不要求探索原型冲向 Level 4。

| 评估维度 | Level 1：临时救火级 | Level 2：单点规范级 | Level 3：平台受控级 | Level 4：可核验全周期级 | 当前级别 / 目标级别 |
| --- | --- | --- | --- | --- | --- |
| **1. 任务边界与需求定义** | 全量文档直灌向量库，未分清约束与禁用数据 | 核心试点填写 [任务与数据需求描述表](task-data-requirements.md) | 新项目按“复用频次 × 错误代价”强制分级治理 | 业务变化自动触发边界复核，低价值资产有序退出 | 待填 / 待填 |
| **2. 元数据、语义与血缘** | 仅存纯文本切块，缺少 `scope`、`status` 与出处 | 试点补齐最小治理头，切分保留表头与原文锚点 | 统一 `lineage_id` 目录登记切片、索引、缓存与模板 | 端到端血缘支持秒级双向追溯，源改一键查全派生物 | 待填 / 待填 |
| **3. 检索过滤与安全隔离** | 靠提示词叮嘱不越权，检索与缓存无硬过滤 | 单团队在检索前执行 `scope` 与 `status=active` 硬过滤 | 共享网关落实代码级 RBAC/ABAC，缓存按权限分区 | 调离或密级变化秒级撤销，定期红队探针零泄漏 | 待填 / 待填 |
| **4. 记忆维护与退役同步** | 日志、推测与旧规混存；改删只动源文档 | 区分确认规则与观察推测，脚本同步刷新本团队索引 | 共享记忆与变更单联动，按 SLA 同步清理替代链 | 跨系统退役自动校验双残留，训练快照登记退出预案 | 待填 / 待填 |
| **5. 评测基线与反馈归因** | 凭主观抽看或单一召回率上线，出错堆提示词 | 维护冻结测试集与公平基线，提交 [任务级评测记录表](task-eval-record.md) | CI/CD 嵌入自动化评测门禁与回归探针，错例定期回流 | 持续监测漂移与多维指标，灰度发布与一键回退常态化 | 待填 / 待填 |
| **6. 组织分工、文化与账本** | 无人统筹衍生数据，只看单次 token 费用 | 试点明确单一 `A` 问责人，统计维护工时与错因分布 | 建立联邦数据管家制、共享平台与无责怪复盘机制 | 季度独立审计与三本账价值复盘持续运转并动态配资 | 待填 / 待填 |

- **本季度优先补齐的红线短板**：先列出任意停留在 Level 1 的权限、删除或门禁短板，明确责任角色与 90 天验收标准。

## 第二部分：无责怪事故复盘记录

复盘只针对缺失的工程护栏、血缘登记或流程门禁，不追究一线人员个人过失。

```yaml
# 无责怪事故复盘记录（构造示例，实际复盘时替换为真实工单信息）
id: "case-2026-1228-b2b-shadow-index"
object_type: "postmortem_review"
kind: "postmortem_case_review"
status: "closed"                      # open | investigating | action_items_open | closed
lineage_id: "pol-b2b-rebate-002"
owner: "b2b_channel_steward"          # 无前缀 snake_case 责任角色标识
content_hash: "sha256:0000000000000000000000000000000000000000000000000000000000000000"
access_scope: "role:b2b_account_mgr OR role:channel_ops OR role:cdo_and_data_governance"
evidence_state: "verified"            # 全书三态：verified | observed_only | unverified
trust_tier: "reference_data"          # 全书小写四态：authority | user_input | reference_data | untrusted_data

scope:
  domain: "b2b_sales"
  region: "cn_east"
index_version: "idx-b2b-prod-20261229-r03"
recorded_at: "2026-12-28T09:15:00Z"
updated_at: "2026-12-29T16:40:00Z"
supersedes: []
superseded_by: []

incident_summary:
  stage_level_before: "Level 2（单业务线试点迁移至共享平台期间）"
  symptom: "渠道返利政策更新上线 5 天后，大客户报价助手仍报出已废止的旧返利档位"
  blast_radius: "影响华东大区 14 份报价草稿复核；未发生跨租户越权泄漏"

root_cause_diagnosis:
  primary_lifecycle_stage: "历史试点资产漏登记与变更未触达影子副本"
  failure_bucket: "未入账影子向量库与过期夜间摘要缓存未接入统一 lineage_id 目录"
  retrieval_layer_evidence: "回退路由命中未登记影子集合 shadow-b2b-q3-vec，夜间缓存仍保留旧版条款"
  behavioral_layer_evidence: "回归探针复现旧档位答复，与现行条款 asset-pol-b2b-rebate-v2#sec-3.1 冲突"

remediation_and_controls:
  immediate_fix: "下线影子向量库，按 lineage_id 重建摘要缓存并切至主网关索引 idx-b2b-prod-20261229-r03"
  systemic_upgrade: "在共享网关增设未登记数据源阻断，并将影子索引清查纳入上线门禁（Gate-2）"
  regression_probe_added: "probe-b2b-rebate-tier-sync（政策修订后自动核验索引与缓存旧残留为 0）"

verification_and_cost:
  post_fix_check: "探针实测索引与缓存旧残留归零，回归样例全部符合 v2 口径（待替换为真实日志）"
  cost_impact: "清理旧库与接入网关为一次性工程投入，后续政策同步转为平台自动触发"
  boundary_or_anti_pattern: "迁入共享平台时不能只迁源文档；所有未登记 lineage_id 的影子副本须先清查再放量"
```

## 复盘结项核对

- [ ] 复盘全程聚焦系统缺口、血缘覆盖与自动门禁，未将根因归咎于个人失误。
- [ ] 已将本次事故的脱敏故障样本补入冻结评测集或回归探针，防止同类事故复发。
- [ ] 已更新对应业务线的四级能力自评表与季度短板改进清单。
