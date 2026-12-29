# 第 01 章与宣言首轮来源核查记录

> 状态：首轮公开资料核查（`v0.2.0-draft`），对应 [第 01 章](../book/ch-01.md) 与 [宣言初稿](../articles/01-manifesto.md)。本表按 [references/README.md](README.md) 规范记录公开摘要与标准概览核查结果，不代表已完成全文系统性文献综述。

| reference_id | title / author / date | url / identifier | accessed_at | supports | locator | evidence_type | limitations | reuse_terms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* / Patrick Lewis, Ethan Perez, Aleksandra Piktus, Fabio Petroni, Vladimir Karpukhin, Naman Goyal, Heinrich Küttler, Mike Lewis, Wen-tau Yih, Tim Rocktäschel, Sebastian Riedel, Douwe Kiela / 2020-05-22 (arXiv), NeurIPS 2020 | https://arxiv.org/abs/2005.11401 | 2026-12-28 | `ch-01` §1.2、`article-01` 第一节：外部非参数检索与参数化生成结合，及索引可独立更新的背景说明 | 摘要与核心方法概述（未逐表复核全文实验） | 学术论文 | 原实验基于特定知识密集型 NLP 基准与早期模型（BART + DPR），不直接证明通用企业数据治理方案有效 | 仅作学术引述与元数据著录，未复制论文正文 |
| S2 | *Lost in the Middle: How Language Models Use Long Contexts* / Nelson F. Liu, Kevin Lin, John Hewitt, Ashwin Paranjape, Michele Bevilacqua, Fabio Petroni, Percy Liang / 2024 (TACL Vol. 12, pp. 157–173) | https://aclanthology.org/2024.tacl-1.9/ ; DOI: 10.1162/tacl_a_00638 | 2026-12-28 | `ch-01` §1.2、`article-01` 第一节：长上下文中相关信息所处位置可能影响模型利用效果 | 摘要与主要实验设定概述（多文档问答与键值检索） | 学术论文（期刊） | 测试结论基于论文所选模型与合成/问答基准，不同代际模型的位置敏感度可能变化，需按目标模型实测 | 仅作学术引述与元数据著录，未复制论文正文 |
| S3 | *“Everyone wants to do the model work, not the data work”: Data Cascades in High-Stakes AI* / Nithya Sambasivan, Shivani Kapania, Hannah Highfill, Diana Akrong, Praveen Kumar Paritosh, Lora M. Aroyo / 2021-05 (CHI 2021) | https://research.google/pubs/everyone-wants-to-do-the-model-work-not-the-data-work-data-cascades-in-high-stakes-ai/ ; DOI: 10.1145/3411764.3445518 | 2026-12-28 | `ch-01` §1.2、`article-01` 第一节：上游数据工作问题在下游 AI 系统中产生级联影响的背景依据 | 摘要与从业者访谈核心发现概述（53 名高风险领域 AI 从业者） | 学术论文（会议） | 属于质性访谈研究，主要聚焦高风险 ML 应用，不能直接量化生成式智能体系统的错误率下降幅度 | 仅作学术引述与元数据著录，未复制论文正文 |
| S4 | *PROV-O: The PROV Ontology* / Timothy Lebo, Satya Sahoo, Deborah McGuinness (eds.), W3C / 2013-04-30 | https://www.w3.org/TR/prov-o/ | 2026-12-28 | `ch-01` §1.2 与 §1.5、`article-01` 第三节第 2 条：跨系统来源概念模型（Entity / Activity / Agent）的参考依据 | 规范概览与核心起始类定义 | 开放技术标准（W3C Recommendation） | 标准本身提供本体表达模型，不保证所记录来源的真实性或内容正确性；项目不要求强制采用 RDF/OWL 实现 | 仅作概念参考与规范引述，未复制规范原文 |

## 社区讨论参考（非学术来源）

- **Discussion #3 评论**：[https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions/3#discussioncomment-20834490](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions/3#discussioncomment-20834490)（访问日期：2026-12-28）。该公开讨论启发了 [第 01 章 1.7 节](../book/ch-01.md)、[宣言第五节](../articles/01-manifesto.md) 与 [项目级记忆治理的行为验证](../experiments/memory-scope.md) 中的跨项目规则作用域、证据分层与删除传播验证场景。书中案例与实验均为独立构造的虚构数据与工程分析，未直接复制他人受保护长文本，亦不代表讨论参与者认可书稿全部论点。
