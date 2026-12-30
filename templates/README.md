# 示例模板 / Starter Templates

状态：`v0.2.0` 配套示例模板，供学习与共创，不是全行业通用标准或已经验证的最优方案。

模板内的 `kind`、`status` 等字段描述业务记录，取值与[写作指南](../docs/WRITING_GUIDE.md)中的文档编辑元数据各自独立。例如，`status: proposed` 表示业务决定尚待确认，并非文稿的编辑进度。需要同时保存两种元数据时，使用 `document` 和 `record` 命名空间区分，或将业务记录放入正文代码块。

| 模板（中文） | English Template | 用途 |
| --- | --- | --- |
| [记忆条目](memory-entry.md) | [Memory Entry](memory-entry.en.md) | 记录一项有明确来源、范围、核验状态与访问边界的长期信息 |
| [决策记录](decision-record.md) | [Decision Record](decision-record.en.md) | 保留决定、理由、适用范围、授权角色和替代关系 |
| [上下文清单](context-pack.md) | [Context Pack](context-pack.en.md) | 为当前任务选择资料、分离任务范围与访问边界，并标注待确认事项 |

按任务删减字段，不需要为了填表而填表。时间、状态、标识符和来源应由实际系统验证；访问控制（`access_scope`）与指令优先级不能只靠文档中的一段文字实现。复制模板时保留适用许可和来源，实际使用范围见[使用说明](../docs/USAGE.md)。

配套演示：[新旧项目决定的记忆维护](../examples/memory-update/README.md)。

## English Summary

These starter templates illustrate record-level fields for long-term memory, decision logs, and task context packs. Record fields (`kind`, `status`, `evidence_state`, `scope`, `access_scope`) describe operational records independently of manuscript front matter. Adapt fields and storage formats (Markdown, YAML, JSON, SQL, etc.) to your actual task—never treat template text alone as system-enforced access control or instruction authority. See [USAGE.md](../docs/USAGE.md) for license scope.
