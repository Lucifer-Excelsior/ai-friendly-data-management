# `exp-rag-02` 可复现实验套件

**中文** · [English](README.en.md)

本目录包含 [中文语义结构、例外表与检索前硬过滤混合 RAG 验证](../rag-structure.md) 的零依赖 Python 3 标准库实现、冻结中文企业手册数据集与双模型实测归档。

## 文件说明

| 文件 / 目录 | 说明 |
| --- | --- |
| `generate_dataset.py` | 固定随机种子（`20261230`）生成器：构造 6 份合成中文企业手册（49 个结构单元，含旧版与 6 份高角色保密附录）、12 题开发集与 48 题冻结测试集 |
| `dataset.json` | 冻结数据集（SHA-256: `baea8dd8e434d35a7e960986828c4c7af8fa1a7c51e7613777e5cfb5ff903095`） |
| `run_experiment.py` | 实验执行与统计脚本：实现定长切块（`260/40`）与结构化单元对照、检索前硬过滤、`bge-m3` 稠密与中英 BM25 RRF 混合检索、零修补 JSON 解析器及按家族聚类自助法 95% 置信区间 |
| `results/report_test_qwen36_35b_bgem3.md` | `qwen3.6:35b-a3b` + `bge-m3` 冻结测试集汇总报告（48 题 × 5 组 = 240 次调用，`temperature=0.0`, `seed=42`） |
| `results/summary_test_qwen36_35b_bgem3.json` | 上述 35B 实测的结构化指标、token、延迟与配对差值 JSON 汇总 |
| `results/raw_test_qwen36_35b_bgem3.jsonl` | 上述 35B 240 次调用的逐题原始输入输出、检索列表、token 与耗时日志 |
| `results/report_test_qwen25_7b_bgem3.md` | `qwen2.5:7b` + `bge-m3` 冻结测试集汇总报告（48 题 × 5 组 = 240 次调用，`temperature=0.0`, `seed=42`） |
| `results/summary_test_qwen25_7b_bgem3.json` | 上述 7B 实测的结构化指标、token、延迟与配对差值 JSON 汇总 |
| `results/raw_test_qwen25_7b_bgem3.jsonl` | 上述 7B 240 次调用的逐题原始输入输出、检索列表、token 与耗时日志 |

## 快速复现

无任何第三方依赖，直接用 Python 3 运行即可（运行前请确认已从仓库根目录进入）：

```bash
# 1. 验证冻结数据集可 bit-for-bit 复现（核对 SHA-256）
python3 experiments/rag-structure/generate_dataset.py --output /tmp/rag_dataset_check.json

# 2. 离线复现检索层硬过滤对照（纯 BM25，无需启动 Ollama，1 秒内完成）
python3 experiments/rag-structure/run_experiment.py \
  --split test --mode retrieval-only --retriever bm25 --top-k 4 --tag repro_retrieval_bm25

# 3. 复现 qwen3.6:35b-a3b + bge-m3 全量 5 组测试（需先启动本地 Ollama 并拉取模型）
python3 experiments/rag-structure/run_experiment.py \
  --split test --mode ollama --model qwen3.6:35b-a3b \
  --retriever bge-m3 --embed-model bge-m3 \
  --top-k 4 --temperature 0 --seeds 42 --workers 2 --tag repro_qwen36_35b_bgem3

# 4. 复现 qwen2.5:7b + bge-m3 全量 5 组测试
python3 experiments/rag-structure/run_experiment.py \
  --split test --mode ollama --model qwen2.5:7b \
  --retriever bge-m3 --embed-model bge-m3 \
  --top-k 4 --temperature 0 --seeds 42 --workers 2 --tag repro_qwen25_7b_bgem3
```

脚本内置断点续跑与向量磁盘缓存：重新运行相同 `--tag` 会自动跳过 `raw_*.jsonl` 中已记录的样本。完整假设、双模型实测分析、逐条失败拆解与边界说明见 [../rag-structure.md](../rag-structure.md)。跨模型或脱敏语料复现贡献规范见 [CONTRIBUTING.md](../../CONTRIBUTING.md)。
