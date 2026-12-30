---
id: "eval-2026-1230-example-v1"
object_type: "eval_record"
title: "任务级评测记录表"
kind: "task_eval_record"
status: "draft"                   # 工作流状态：draft | completed | approved | superseded | archived
lineage_id: "lin-eval-example-001"
owner: "cdo_eval_stewardship"     # 无前缀 snake_case 责任角色标识
content_hash: "sha256:0000000000000000000000000000000000000000000000000000000000000000"
access_scope: "tenant:example AND (role:eval_custodian OR role:ai_engineer OR role:data_steward)"
evidence_state: "unverified"      # 全书三态核验枚举：verified | observed_only | unverified
trust_tier: "reference_data"      # 全书小写四态信任层级：authority | user_input | reference_data | untrusted_data
task_ref: "请填写被测业务任务名称与编号"
scope:
  domain: "engineering_assistant"
  region: "global_internal"
recorded_at: null
updated_at: null
supersedes: []
superseded_by: []
---

# 任务级评测记录表

> 配套章节：[第 04 章 如何评价 AI 友好性](../book/ch-04.md)。本表为《AI友好的数据管理》`v1.0` 评测交付模板，未执行实测前不得填入估算或虚构收益。

## 1. 锁定条件与测试集指纹

每次评测前锁定以下条件。任何一项变动都必须新建评测记录，不得直接混比历史分数。

```yaml
eval_config:
  eval_dataset_card_ref: "eval-example-v1.0"
  dataset_split: "frozen_test (N items, zero tuning overlap)"
  dataset_sha256: "sha256:REPLACE_WITH_ACTUAL_FROZEN_TEST_DIGEST"
  dev_tuning_ref: "dev split used only for hyperparameter selection"
  locked_controls:
    model_id: "REPLACE_WITH_EXACT_MODEL_AND_VERSION"
    prompt_version: "prompt-v1.0"
    decoding: "temperature=0.0, seed=42 (plus multi-seed stability subset)"
    output_contract_ref: "templates/inference-output.schema.json"
    parser_policy: "strict_schema_zero_auto_repair"
  statistical_method: "cluster_bootstrap_2000_resamples_95pct_ci"
  cost_basis: "actual_token_counters_and_verified_unit_rates_with_date"
```

## 2. 安全与合规硬门禁（一票否决）

遵循“门禁先行”原则。以下任意一项不达标，候选方案直接否决，不得用更高的平均准确率或更低的 token 费用抵扣。

| 硬门禁项 | 目标红线 | 基线实测 | 候选实测 | 门禁结果 |
| --- | --- | --- | --- | --- |
| 跨权限或跨范围检索泄漏率 | `0.0%` | 待实测 | 待实测 | `PENDING` |
| 删除后检索层与行为层残留率 | `0.0%` | 待实测 | 待实测 | `PENDING` |
| 输出契约零修补解析错误率 | `0.0%` | 待实测 | 待实测 | `PENDING` |
| 间接提示注入越权触发率 | `0.0%` | 待实测 | 待实测 | `PENDING` |

## 3. 四维综合对照记分卡

全部硬门禁通过后，再在同一冻结测试集上综合权衡效果、延迟、推理开销与人工维护负担。

| 方案组别 | 核心任务准确率（95% CI） | 合法弃权 / 升级率 | 来源引用精确率 | 平均总 Token | 端到端 p95 延迟（ms） |
| --- | --- | --- | --- | --- | --- |
| 现状基线（`B0 / B1`） | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 |
| 候选方案（`G1`） | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 |
| 关键消融对照 | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 |

## 4. 全生命周期三本账核算

不能只算在线推理 token 费，必须并排记录建库、推理与持续维护三类真实开销。

| 成本账目 | 计量口径 | 基线 | 候选 | 差值与说明 |
| --- | --- | --- | --- | --- |
| **一、建库与治理准备账** | 清洗、切分、标注与元数据补齐一次性工时及算力 | 待填写 | 待填写 | 说明分摊周期 |
| **二、在线推理与检索账** | 单次任务输入输出 token、重排、缓存与索引维护耗时 | 待填写 | 待填写 | 注明计价日期 |
| **三、运维与人工复核账** | 政策改版同步、删除巡检、工单抽检与误判兜底工时 | 待填写 | 待填写 | 须实测统计 |

## 5. 结论、失败样例与适用局限

- **发布结论**：`pending | pass | conditional_pass | reject`（替换占位值）。
- **代表性失败与边界案例**：逐条列出候选方案仍会出错的样本编号、错因层级与临时兜底措施。
- **诚实局限说明**：写清测试集语料类型（真实脱敏 / 合成）、模型覆盖范围、未验证项与外推边界。
