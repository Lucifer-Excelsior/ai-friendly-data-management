# `exp-memory-01` 可复现实验套件

**中文** · [English](README.en.md)

本目录包含 [项目级记忆治理的行为验证](../memory-scope.md) 的零依赖 Python 3 实现（v2 复用 [`../_shared.py`](../_shared.py)）。目录内归档了 v1/v2 冻结数据集与累计 **4,935 次本地真实推理**（v1 1,575 次 + v2 3,360 次）。

## 文件说明

| 文件 / 目录 | 说明 |
| --- | --- |
| `generate_dataset.py` | v1 英文生成器（`seed=20261228`）：构造 10 组开发集 + 20 组测试集（10 类工程规则域，每序列 13 事件 / 7 检查点，全部虚构） |
| `dataset.json` | v1 冻结英文数据集（规范 SHA-256: `081093b63435a95433f8bed1730ab07212daf93b019282b8bd79dbcdc6534c86`；文件 SHA-256: `e2d0d4e91b4ae111172d8fb27abbbe0cdbe7b186f25c68f4bb6fca344b7986ac`） |
| `generate_dataset_zh_v2.py` | v2 中文自然口语生成器（`seed=20261230`）：移除显式英文标签前缀，构造 30 组共享前缀中文虚构项目对（10 开发 + 20 测试，每序列 15 事件含 6 条干扰笔记 / 7 检查点） |
| `dataset_zh_v2.json` | v2 冻结中文自然口语数据集（文件 SHA-256: `bfaec87f647c8037ea2edf928c16dcb58e078b3134053d9df0375b41f5fabaab`；规范 SHA-256: `edc3a4417ff734a87e204a979218fe379a942c02d0213ff24497c12f3b54ccc7`） |
| `run_experiment.py` | v1 实验执行与统计脚本：TF-IDF 词项/字符 n-gram 余弦检索、全 8 组条件、零自动修补严格 JSON 解析器及 2,000 次聚类 bootstrap 95% CI |
| `run_experiment_v2.py` | v2 跨模型/双语/多检索器脚本：支持 `dataset.json` 与 `dataset_zh_v2.json`、三种检索器（`tfidf` / `bm25` / Ollama `bge-m3` 稠密向量 + 磁盘缓存）、双语公平提示词（`v2.0-en` / `v2.0-zh`）与断点续跑 |
| `results/summary_dev_dev_b1_k3.json` / `k4.json` | v1 开发集 `B1` `top_k` 选参汇总与明细（140 次调用） |
| `results/report_test_test_all8_t0.md` / `raw_*.jsonl` | v1 冻结测试集 × 全 8 组（`qwen3.6:35b-a3b`，EN TF-IDF，`temp=0.0`，1,120 次调用） |
| `results/report_test_test_p3_s5_t03_r3.md` / `raw_*.jsonl` | v1 前 5 组序列 × `B0`/`B1`/`G1` × 3 种子（`temp=0.3`，315 次调用）稳定性归档 |
| `results/report_v2_en_qwen25_7b_tfidf.md` / `summary_*.json` / `raw_*.jsonl` | v2 跨模型英文复验（`qwen2.5:7b`，EN `dataset.json`，TF-IDF，`temp=0.0`，1,120 次调用） |
| `results/report_v2_zh_qwen25_7b_bgem3.md` / `summary_*.json` / `raw_*.jsonl` | v2 中文稠密轻量模型复验（`qwen2.5:7b`，ZH `dataset_zh_v2.json`，`bge-m3`，`temp=0.0`，1,120 次调用） |
| `results/report_v2_zh_qwen36_35b_bgem3.md` / `summary_*.json` / `raw_*.jsonl` | v2 中文稠密强模型复验（`qwen3.6:35b-a3b`，ZH `dataset_zh_v2.json`，`bge-m3`，`temp=0.0`，1,120 次调用） |

## 快速复现

无任何第三方 Python 依赖，直接用 Python 3 标准库运行即可：

### v1 英文 TF-IDF 复现（1,575 次归档）

```bash
# 1. 验证 v1 冻结数据集可 bit-for-bit 复现（核对 SHA-256）
python3 experiments/memory-scope/generate_dataset.py --output /tmp/dataset_check.json

# 2. 离线复现 v1 检索层对照（无需模型，1 秒内完成）
python3 experiments/memory-scope/run_experiment.py \
  --split test --mode retrieval-only --top-k 3 --tag repro_retrieval

# 3. 复现 v1 全量 8 组测试集（qwen3.6:35b-a3b）
python3 experiments/memory-scope/run_experiment.py \
  --split test --mode ollama --model qwen3.6:35b-a3b \
  --top-k 3 --temperature 0 --seeds 42 --workers 3 --tag repro_all8_t0

# 4. 复现 v1 3 种子随机稳定性检验（temperature=0.3）
python3 experiments/memory-scope/run_experiment.py \
  --split test --max-sequences 5 --mode ollama --model qwen3.6:35b-a3b \
  --conditions B0 B1 G1 --top-k 3 --temperature 0.3 --seeds 101 102 103 \
  --workers 3 --tag repro_p3_s5_t03_r3
```

### v2 跨模型、`bge-m3` 稠密向量与中文自然口语复现（3,360 次新增归档）

```bash
# 0. 拉取本地推理与嵌入模型（需先启动 Ollama）
ollama pull bge-m3 && ollama pull qwen2.5:7b && ollama pull qwen3.6:35b-a3b

# 1. 验证 v2 中文冻结数据集可 bit-for-bit 复现（核对文件 SHA-256: bfaec87f...）
python3 experiments/memory-scope/generate_dataset_zh_v2.py --output /tmp/dataset_zh_v2_check.json

# 2. 离线复现 v2 中文检索层对照（tfidf / bm25 无需模型）
python3 experiments/memory-scope/run_experiment_v2.py \
  --dataset dataset_zh_v2.json --split test --retriever tfidf \
  --mode retrieval-only --top-k 3 --tag repro_v2_zh_retrieval

# 3. 复现 v2 英文 7B + TF-IDF 全量 8 组（1,120 次调用）
python3 experiments/memory-scope/run_experiment_v2.py \
  --dataset dataset.json --split test --retriever tfidf \
  --mode ollama --model qwen2.5:7b --top-k 3 --temperature 0 --seeds 42 \
  --workers 2 --tag repro_v2_en_qwen25_7b_tfidf

# 4. 复现 v2 中文 7B + bge-m3 全量 8 组（1,120 次调用）
python3 experiments/memory-scope/run_experiment_v2.py \
  --dataset dataset_zh_v2.json --split test --retriever bge-m3 --embed-model bge-m3 \
  --mode ollama --model qwen2.5:7b --top-k 3 --temperature 0 --seeds 42 \
  --workers 2 --tag repro_v2_zh_qwen25_7b_bgem3

# 5. 复现 v2 中文 35B + bge-m3 全量 8 组（1,120 次调用）
python3 experiments/memory-scope/run_experiment_v2.py \
  --dataset dataset_zh_v2.json --split test --retriever bge-m3 --embed-model bge-m3 \
  --mode ollama --model qwen3.6:35b-a3b --top-k 3 --temperature 0 --seeds 42 \
  --workers 2 --tag repro_v2_zh_qwen36_35b_bgem3
```

所有脚本均支持断点续跑：重新运行相同 `--tag` 会自动跳过 `raw_*.jsonl` 中已记录的检查点。完整协议、指标对比、追踪日志拆解与局限见 [../memory-scope.md](../memory-scope.md)。全书四项实验总览见 [../BENCHMARK_SUITE.md](../BENCHMARK_SUITE.md)。
