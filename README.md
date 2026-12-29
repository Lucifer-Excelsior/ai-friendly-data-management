# AI友好的数据管理

**AI-Friendly Data Management**  
面向训练、推理与智能体全生命周期的数据工程、治理与验证实践

[English](README.en.md) · [全书目录](book/README.md) · [宣言初稿](articles/01-manifesto.md) · [第 01 章](book/ch-01.md) · [参与共创](CONTRIBUTING.md) · [讨论区](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions)

> **v0.2.0-draft（持续撰写与共创中）｜非商业学习与共创许可**  
> 当前已发布六篇二十四章目录规划、写作规范、可改填模板，以及首轮待审初稿（[宣言](articles/01-manifesto.md)、[第 01 章](book/ch-01.md) 与 [exp-memory-01 可复现记忆治理实验](experiments/memory-scope.md)）。其余章节仍在撰写，不作未经多模型复验的通用性能承诺。

## 为什么写这本书

做过 RAG、知识库或长周期智能体的人，多半踩过同一个坑：**数据库里的记录一字不错，模型能力也不差，可系统就是会拿旧规范覆盖新决定、把项目 A 的规则串到项目 B、或者把明明删掉的记忆又从向量索引里招回来。**

我们在 [exp-memory-01](experiments/memory-scope.md) 里复现了这个现象：同一段禁止跨项目的提示词、同一个 35B 模型，把聊天记录直接塞进平铺向量检索后，跨项目串规则的比例反而从原始历史的 35% 涨到了 75%；只补上项目作用域、版本状态和删除传播几道数据层过滤，错误率就降到了 0%，总 token 还比塞原始历史省了 33.6%。

这本书想认真回答一个具体问题：**数据该怎么组织、供给、更新和彻底退出，才能让 AI 在授权范围内用得准、跑得稳，而且维护账算得过来？** 书中管的不只是源头库表，还包括进入 AI 生命周期后衍生出来的训练样本、切分块、向量索引、上下文包、工具观察、任务状态和长期记忆。

## 从哪里看起

| 你想看什么 | 入口 | 当前状态 |
| --- | --- | --- |
| 十分钟读懂核心观点 | [《AI友好的数据管理：宣言》](articles/01-manifesto.md)（[连载计划](articles/README.md)） | 初稿待审，未正式发布 |
| 读第一章正文 | [第 01 章：从任务出发](book/ch-01.md) · [全书六篇二十四章目录](book/README.md) | 第 01 章初稿，其余章规划中 |
| 看代码和实测数据 | [项目级记忆治理的行为验证](experiments/memory-scope.md)（[可复现套件](experiments/memory-scope/README.md)） | 首轮单模型探索性实测（含原始日志） |
| 直接拿去改的模板 | [记忆条目](templates/memory-entry.md) · [决策记录](templates/decision-record.md) · [上下文清单](templates/context-pack.md) | 可改填起点 |
| 看静态改造示例 | [新旧项目决定的记忆维护](examples/memory-update/README.md) | 虚构教学对照 |
| 提反例、纠错或共创 | [贡献规则](CONTRIBUTING.md) · [社区说明](docs/COMMUNITY.md) | 已开放 |
| 确认怎么用、能不能商用 | [使用说明](docs/USAGE.md) · [许可正文](LICENSE.md) | 临时非商业许可 v0.1，待法律审核 |

## 全书结构

全书规划为**六篇二十四章**（细目见 [book/README.md](book/README.md)）：

1. **定义、原则与参考框架**：问题边界、宣言、全生命周期与评价口径。
2. **数据获取、组织与治理**：来源登记、语义结构、多模态对齐与运行期治理。
3. **训练、适配与评测数据**：语料配方、任务微调样本、偏好与合成数据、评测集隔离。
4. **检索、推理与上下文**：知识单元准备、证据供给、输入输出契约与上下文预算。
5. **智能体与分层记忆**：任务状态交接、工具审计记录、记忆分层与更新遗忘。
6. **持续优化、退役与落地**：错题归因、变更验证、跨系统退役核验与组织落地。

直接调用现成模型的应用可以跳过第三篇的训练路径；质量、出处、权限、版本、责任和成本则贯穿每一篇。

## 这本书的写作底线

- **先看任务，不拜格式**：Markdown、JSON、关系表都是工具，没有放之四海而皆准的块大小、记忆层数或模板格式。
- **把实测和猜想分开**：外文依据、构想示例、待验假设与真实实验各自交代清楚，没跑完的测试绝不写成结论，跑出来的边界和反例同样照实公开（详见 [写作指南](docs/WRITING_GUIDE.md)）。
- **文字只是数据，不是权限**：外部文档和记忆里的文字不自动变成系统指令，权限必须在检索与工具执行层硬拦截。

## GitHub 与连载安排

完整书稿、模板、可复现实验代码、来源账本和修订记录都在 GitHub 维护；后续连载文章会围绕单一具体问题交付完整可试的方法，并链接回仓库对应章节。目前官方公众号和其他媒体账号尚未登记，仓库外自称转载的账号不代表官方授权。

## 参与共创

- **报硬伤 / 失效链接**：提 [Issues](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/issues)
- **聊反例 / 真实踩坑 / 框架争议**：来 [Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions)（中英文均可）
- **直接改稿 / 补实验复现**：提 Pull Request（提交前请先看 [贡献规则](CONTRIBUTING.md)）

公开渠道请勿提交公司内部资料、客户数据、密钥或个人隐私。

## 使用许可

本项目采用 [自定义临时学习与共创许可 v0.1](LICENSE.md)：支持免费阅读、下载、符合条件的非商业原样分享与项目共创；商业利用及依法需要许可的论文、书籍、专利文件等受保护表达再利用须另行授权。法定例外、适当引用和独立研究不受影响。

本项目不是 MIT、Apache 或标准 CC 开源许可，不声明符合 OSI 定义；第三方材料保留原许可。简明问答见 [docs/USAGE.md](docs/USAGE.md)，正式范围以 [LICENSE.md](LICENSE.md) 为准。

## 状态与引用

- 当前版本：**v0.1.0 已发布，v0.2.0-draft 撰稿进行中**
- 推进路线：[docs/ROADMAP.md](docs/ROADMAP.md) · 变更记录：[CHANGELOG.md](CHANGELOG.md) · 维护与贡献：[CONTRIBUTORS.md](CONTRIBUTORS.md) · 引用元数据：[CITATION.cff](CITATION.cff)

维护者：[Lucifer-Excelsior](https://github.com/Lucifer-Excelsior)。
