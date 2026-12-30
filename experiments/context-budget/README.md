# `exp-context-04` 可复现实验套件

**中文** · [English](README.en.md)

本目录存放 [上下文位置效应、5 槽预算与保真压缩验证](../context-budget.md) 的零依赖 Python 3 标准库代码、冻结数据集与双模型实测归档。

## 文件说明

| 文件 / 目录 | 说明 |
| --- | --- |
| `generate_dataset.py` | 固定随机种子（`seed=20261230`）生成器：构造 7 个虚构企业业务域、42 道中文多文档决策任务（21 道 `medium_5k` + 21 道 `high_10k`） |
| `dataset.json` | 冻结数据集（SHA-256：`15ec7157c8676b89abe9b16eaa00d2256af478d9ea5d4e965c46b3575384f16e`） |
| `run_experiment.py` | 实验执行与统计脚本：实现 5 组公平组装策略、本地 Ollama 无代理调用、零修补严格 JSON 解析器及按业务域聚类 2,000 次 bootstrap 95% 置信区间 |
| `results/report_test_qwen36_35b.md` | `qwen3.6:35b-a3b` 全量 42 题 × 5 组（210 次调用，`num_ctx=16384`, `temperature=0.0`, `seed=42`）汇总报告 |
| `results/summary_test_qwen36_35b.json` | 上述 35B 实测的结构化统计与配对差值明细 |
| `results/raw_test_qwen36_35b.jsonl` | 上述 35B 实测 210 次调用的逐条原始输出、解析结果、token 与耗时日志 |
| `results/report_test_qwen25_7b.md` | `qwen2.5:7b` 全量 42 题 × 5 组（210 次调用，`num_ctx=16384`, `temperature=0.0`, `seed=42`）汇总报告 |
| `results/summary_test_qwen25_7b.json` | 上述 7B 实测的结构化统计与配对差值明细 |
| `results/raw_test_qwen25_7b.jsonl` | 上述 7B 实测 210 次调用的逐条原始输出、解析结果、token 与耗时日志 |

## 归档实测速览（420 次真实本地调用）

| 模型与组别 | 决策精确率 ↑ | 陷阱 / 条件丢失 ↓ | 来源引用精确 ↑ | 格式错误 ↓ | 平均总 Tok | 平均延迟 (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| 35B · `B0-stuff-middle` | 88.1% (37/42) | 9.5% (4/42) | 97.6% (41/42) | 0.0% (0/42) | 4232.9 | 13907.8 |
| 35B · `B0-stuff-edges` | 92.9% (39/42) | 2.4% (1/42) | 97.6% (41/42) | 0.0% (0/42) | 4330.9 | 13797.3 |
| 35B · `B1-naive-truncate` | 0.0% (0/42) | 100.0% (42/42) | 0.0% (0/42) | 0.0% (0/42) | 1445.3 | 5381.5 |
| 35B · `B1-lossy-compress` | 0.0% (0/42) | 92.9% (39/42) | 0.0% (0/42) | 0.0% (0/42) | 390.4 | 3003.9 |
| **35B · `G1-5slot-fidelity`** | **95.2%** (40/42) | 4.8% (2/42) | **100.0%** (42/42) | **0.0%** (0/42) | **605.3** | **3955.0** |
| 7B · `B0-stuff-middle` | 81.0% (34/42) | 14.3% (6/42) | 88.1% (37/42) | 0.0% (0/42) | 4500.8 | 16694.6 |
| 7B · `B0-stuff-edges` | 50.0% (21/42) | 2.4% (1/42) | 52.4% (22/42) | 45.2% (19/42) | 4608.0 | 16942.3 |
| 7B · `B1-naive-truncate` | 0.0% (0/42) | 0.0% (0/42) | 0.0% (0/42) | 97.6% (41/42) | 1543.8 | 7715.5 |
| 7B · `B1-lossy-compress` | 9.5% (4/42) | 66.7% (28/42) | 0.0% (0/42) | 0.0% (0/42) | 398.9 | 3396.2 |
| **7B · `G1-5slot-fidelity`** | **92.9%** (39/42) | 7.1% (3/42) | **100.0%** (42/42) | **0.0%** (0/42) | **606.2** | **4078.7** |

## 快速复现

无任何第三方依赖，在仓库根目录直接用 Python 3 执行即可：

```bash
# 1. 验证冻结数据集可 bit-for-bit 复现（核对 SHA-256）
python3 experiments/context-budget/generate_dataset.py --output /tmp/exp04_dataset_check.json

# 2. 离线跑通组装与评分流水线（dry-run 模式，1 秒内完成，无需启动模型）
python3 experiments/context-budget/run_experiment.py \
  --mode dry-run --tag repro_dry_run

# 3. 使用本地 Ollama 复现 qwen3.6:35b-a3b 全量 210 次调用
python3 experiments/context-budget/run_experiment.py \
  --mode ollama --model qwen3.6:35b-a3b \
  --num-ctx 16384 --temperature 0 --seeds 42 --workers 3 --tag repro_qwen36_35b

# 4. 使用本地 Ollama 复现 qwen2.5:7b 全量 210 次调用
python3 experiments/context-budget/run_experiment.py \
  --mode ollama --model qwen2.5:7b \
  --num-ctx 16384 --temperature 0 --seeds 42 --workers 3 --tag repro_qwen25_7b
```

脚本支持断点续跑：重新传入相同 `--tag` 时，会自动跳过 `raw_*.jsonl` 中已落盘的任务记录。欢迎社区在更多模型家族或脱敏语料上提交复现结果，详见 [CONTRIBUTING.md](../../CONTRIBUTING.md) 与完整报告 [../context-budget.md](../context-budget.md)。
