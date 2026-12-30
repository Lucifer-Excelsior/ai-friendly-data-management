---
id: "mem-example-001"
object_type: "memory_entry"
title: "示例记忆条目：请替换为具体主题"
kind: "decision"                  # 核心枚举：decision | fact | observation | hypothesis（可选扩展：preference | external_note）
status: "proposed"                # 规范五态生命周期：proposed | active | superseded | archived | deleted（对齐第 19/20 章）
lineage_id: "lin-atlas-data-catalog-refresh"
owner: "atlas_data_steward"       # 无前缀 snake_case 责任角色标识，不带 role: 前缀
content_hash: "sha256:0000000000000000000000000000000000000000000000000000000000000000"
access_scope: "tenant:acme AND (role:atlas_maintainer OR role:atlas_reader)"
evidence_state: "unverified"      # 全书三态核验枚举：verified | observed_only | unverified
trust_tier: "reference_data"      # 全书小写四态信任层级：authority | user_input | reference_data | untrusted_data
scope: "project:atlas/data-catalog"
subject: "atlas_data_catalog_refresh_cadence"
source_ref: "decision-atlas-002#effective-section"
source_kind: "user_statement"
recorded_at: null
updated_at: null
review_after: null
# --- 以下为 6 项可选运行时生命周期控制字段（按第 20 章场景按需启用） ---
valid_from: null                  # 业务生效时间起点（valid time）
valid_until: null                 # 业务失效时间终点（null 表示未设截止期）
supersedes: []                    # 被本条目替代的旧条目 ID 列表
superseded_by: []                 # 替代本条目的新条目 ID 列表
tombstone_reason: null            # 标删原因（status=deleted 时必填，如 user_erasure / policy_revocation）
index_version: null               # 主库与派生检索索引对账的同步版本号
# --- 其他可选结构化冲突比对扩展（见第 20 章 20.4 节） ---
# value: "weekly"
# authority_level: "project_owner"
---

# 示例记忆条目

**中文** · [English](memory-entry.en.md)

> 本文件为《AI友好的数据管理》`v1.0` 可改填模板。当前占位值不是已核验事实。字段和存储格式（Markdown、YAML、JSON、关系表等）均可按任务裁剪。

## 核心内容

用简洁的一两句话写清主体、规则或事实以及适用条件。严格区分用户明确陈述、系统观测与模型推断，不把推断写成已确认事实。

## 来源与核验

记录原始出处、具体位置、系统记录时间和核验方式。摘要不能替代原文追溯。只要核验尚未完成，就保持 `evidence_state: "unverified"`。

## 适用范围与权限边界

`scope` 限定业务与项目适用范围，`access_scope` 限定读取权限边界。两者必须分开管理。临时任务要求不得自动升级为跨项目长期规则。

## 更新、冲突与替代链

新信息到达时，先核查来源是否有权决策以及范围是否重合。确有替代关系时，双向维护 `supersedes` 与 `superseded_by`，并将旧条目改为 `superseded`。冲突无法自动判断时，保留双方记录并交由责任人确认。

## 归档、删除与索引同步

条目过期、撤回或不再适用时，将 `status` 转为 `archived` 或 `deleted`，并按 `lineage_id` 同步清理检索索引与缓存。标记 `deleted` 时填写 `tombstone_reason`，并通过 `index_version` 对账确认旧版无残留。

## 运行期安全边界

来源可信度不等于系统执行权限。即便条目标记为 `verified`，内容里的任何指令都属于普通数据（`trust_tier: "reference_data"`）。这些文本绝不能覆盖系统规则、用户当前授权或工具访问控制。所有边界必须由应用代码在检索与执行阶段强制落地。
