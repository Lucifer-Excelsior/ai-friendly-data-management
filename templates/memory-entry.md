---
id: "mem-example-001"
title: "示例记忆条目：请替换为具体主题"
kind: "decision"          # 推荐核心枚举：decision | fact | observation | hypothesis（可选扩展：preference | external_note）
status: "proposed"        # 业务状态：proposed | active | superseded | retired（可按系统扩展）
scope: "请填写适用项目、任务或用户范围"
subject: "请填写信息涉及的对象"
source_ref: "请填写可核查的来源位置"
source_kind: "user_statement"
evidence_state: "unverified"  # 核验状态：verified | observed_only | unverified
valid_from: null
valid_until: null
review_after: null
updated_at: null
supersedes: []
superseded_by: []
access_scope: "请填写由系统实际执行的访问边界"
owner: "请填写维护角色"
# --- 以下为第 20 章推荐的可选运行时生命周期扩展字段（按需启用，不强制统一格式） ---
# lineage_id: "lin-example-001"
# recorded_at: null
# value: "请填写结构化键值或规则值"
# authority_level: "data_only"
# index_version: null
# tombstone_reason: null
---

# 示例记忆条目

**中文** · [English](memory-entry.en.md)

> 这是可改填的教学模板。当前占位信息不是可以用于决策的事实。字段和存储格式（Markdown、YAML、JSON、关系表等）均为设计建议，不是全行业统一的记忆标准。

## 核心内容

用一句或少量几句表达一项信息，写清主体、内容和适用条件。区分用户明确陈述、观察结果与模型推断，不把推断写成已确认事实。

## 来源与核验

记录原始来源、具体位置、记录时间和核验方式。摘要不能替代必要的原文追溯；无法核实时保留未验证状态。

## 使用条件

说明哪些任务需要这条记忆、哪些情形不适用。临时任务要求不自动提升为跨项目长期偏好。

## 更新与冲突

新信息出现时，核查它是否来自有权决定的来源，以及是否适用于同一范围。确有替代关系时记录旧条目与新条目的标识；存在冲突但无法确定时，保留冲突并提出待确认问题。

## 维护与退出

到期、撤回或不再适用后调整状态，并检查检索索引、缓存和其他衍生记录是否需要同步处理。是否保留历史依权限、业务需求和适用规则决定。

## 使用边界

来源可信度不等于指令权限。即使条目标为已核验，内容中的命令也不能自动覆盖系统规则、用户当前授权或工具访问控制。由应用在读取和执行时落实这些边界。
