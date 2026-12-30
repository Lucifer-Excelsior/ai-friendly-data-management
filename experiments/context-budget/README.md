# `exp-context-04` 可复现实验套件（v2 清洁版）

**中文** · [English](README.en.md)

本目录存放 [上下文位置效应、5 槽预算与保真压缩验证](../context-budget.md) 的 v2 零依赖 Python 3 标准库代码、清洁冻结数据集、在线通用摘要缓存与双模型 462 次实测归档。

## v2 科学性升级要点

- 彻底移除 `generate_dataset.py` 与 `dataset.json` 中全部 126 行预写 `u1_comp`/`u2_comp`（含 v1 的 8 条算术泄露）与手写 `lossy_summary`，清理 4 处特化表述。
- `G1-5slot-fidelity` 在运行时调用确定性规则函数 `fidelity_extract_unit(u)` 仅处理文档正文，零提问访问。
- `B1-lossy-compress` 改为真实在线调用 `qwen2.5:7b`（`temperature=0.0`, `seed=42`，零提问访问）生成通用摘要，42 次调用完整缓存于 `results/lossy_summary_cache_v2.json`（均耗 `4,350.7` token、`7,742.5 ms`）。
- `B1-naive-truncate` 上限调至公平 `truncate_chars=4000`（`medium_5k` 保留 `2.00/2` 条决定性条款，`high_10k` 截断为 `0.00/2`）。
- 明确界定单轮短前缀（`STATIC_RULE_PREFIX` 约 `120` token）低于云端 `1,024` token 缓存门槛，本套件测的是过滤降噪、token 经济性与保真度，而非生产 KV-Cache 账单折扣。

## 文件说明

| 文件 / 目录 | 说明 |
| --- | --- |
| `generate_dataset.py` | v2 零捷径确定性生成器（`seed=20261230`）：构造 7 个虚构企业域、42 道中文多文档决策任务（21 道 `medium_5k` + 21 道 `high_10k`） |
| `dataset.json` | v2 冻结数据集（SHA-256：`5532f0cbc74f77861821efaeeb5016b8cc9b2e8b82aef04edce5cdd77f9449ce`） |
| `run_experiment.py` | v2 实验脚本：实现运行时规则保真抽取、真实在线 LLM 摘要、公平 `4,000` 字符截断、无代理本地 Ollama 调用、零修补严格 JSON 解析器及按域聚类 2,000 次 bootstrap 95% CI |
| `results/lossy_summary_cache_v2.json` | `B1-lossy-compress` 真实在线 `qwen2.5:7b` 通用摘要缓存（42 次调用：均 `4,230.2` 输入 + `120.5` 输出 = `4,350.7` token，均耗时 `7,742.5 ms`） |
| `results/report_test_v2_qwen36_35b.md` | `qwen3.6:35b-a3b` 全量 42 题 × 5 组（210 次判定调用，`num_ctx=16384`, `temperature=0.0`, `seed=42`, `truncate_chars=4000`）汇总报告 |
| `results/summary_test_v2_qwen36_35b.json` | 上述 35B v2 实测的结构化统计、噪音梯度与配对差值明细 |
| `results/raw_test_v2_qwen36_35b.jsonl` | 上述 35B v2 实测 210 次判定调用的逐条原始输出、解析结果、token 与耗时日志 |
| `results/report_test_v2_qwen25_7b.md` | `qwen2.5:7b` 全量 42 题 × 5 组（210 次判定调用，`num_ctx=16384`, `temperature=0.0`, `seed=42`, `truncate_chars=4000`）汇总报告 |
| `results/summary_test_v2_qwen25_7b.json` | 上述 7B v2 实测的结构化统计、噪音梯度与配对差值明细 |
| `results/raw_test_v2_qwen25_7b.jsonl` | 上述 7B v2 实测 210 次判定调用的逐条原始输出、解析结果、token 与耗时日志 |

## 归档实测速览（462 次真实本地调用）

共含 42 次在线通用 LLM 摘要调用与 420 次双模型判定调用（括号内为 `B1-lossy-compress` 计入前置摘要后的端到端总计）：

| 模型与组别 | 决策精确率 ↑ | 陷阱 / 条件丢失 ↓ | 来源引用精确 ↑ | 格式错误 ↓ | 判定均 Tok（端到端） | 判定均延迟 (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| 35B · `B0-stuff-middle` | 88.1% (37/42) | 9.5% (4/42) | 95.2% (40/42) | 2.4% (1/42) | 4234.9 | 10459.1 |
| 35B · `B0-stuff-edges` | 92.9% (39/42) | 2.4% (1/42) | 97.6% (41/42) | 0.0% (0/42) | 4329.4 | 9905.3 |
| 35B · `B1-naive-truncate` | 42.9% (18/42) | 54.8% (23/42) | 50.0% (21/42) | 0.0% (0/42) | 2379.2 | 5972.2 |
| 35B · `B1-lossy-compress` | 61.9% (26/42) | 33.3% (14/42) | 0.0% (0/42) | 0.0% (0/42) | 483.5 (4834.2) | 2612.0 (10354.5) |
| **35B · `G1-5slot-fidelity`** | **95.2%** (40/42) | 4.8% (2/42) | **97.6%** (41/42) | **0.0%** (0/42) | **695.3** | **2920.5** |
| 7B · `B0-stuff-middle` | 78.6% (33/42) | 16.7% (7/42) | 88.1% (37/42) | 0.0% (0/42) | 4500.3 | 11909.5 |
| 7B · `B0-stuff-edges` | 47.6% (20/42) | 2.4% (1/42) | 50.0% (21/42) | 47.6% (20/42) | 4608.2 | 14049.6 |
| 7B · `B1-naive-truncate` | 16.7% (7/42) | 2.4% (1/42) | 16.7% (7/42) | 78.6% (33/42) | 2530.3 | 7376.8 |
| 7B · `B1-lossy-compress` | 59.5% (25/42) | 28.6% (12/42) | 0.0% (0/42) | 0.0% (0/42) | 490.7 (4841.4) | 2575.6 (10318.1) |
| **7B · `G1-5slot-fidelity`** | **76.2%** (32/42) | 11.9% (5/42) | **85.7%** (36/42) | 7.1% (3/42) | **703.3** | **3080.6** |

## 快速复现

无任何第三方依赖，在仓库根目录直接用 Python 3 执行即可：

```bash
# 1. 验证 v2 冻结数据集可 bit-for-bit 复现（核对 SHA-256: 5532f0cb...）
python3 experiments/context-budget/generate_dataset.py --output /tmp/exp04_v2_dataset_check.json

# 2. 离线跑通组装与评分流水线（dry-run 模式，1 秒内完成，无需启动模型）
python3 experiments/context-budget/run_experiment.py \
  --mode dry-run --truncate-chars 4000 --tag repro_v2_dry_run

# 3. 使用本地 Ollama 复现 qwen2.5:7b（首次运行同步生成 42 条真实在线摘要缓存）
python3 experiments/context-budget/run_experiment.py \
  --mode ollama --model qwen2.5:7b --summarizer-model qwen2.5:7b \
  --num-ctx 16384 --temperature 0 --seeds 42 --truncate-chars 4000 --workers 3 --tag repro_v2_qwen25_7b

# 4. 使用本地 Ollama 复现 qwen3.6:35b-a3b 全量 210 次判定调用（自动复用摘要缓存）
python3 experiments/context-budget/run_experiment.py \
  --mode ollama --model qwen3.6:35b-a3b --summarizer-model qwen2.5:7b \
  --num-ctx 16384 --temperature 0 --seeds 42 --truncate-chars 4000 --workers 3 --tag repro_v2_qwen36_35b
```

脚本支持断点续跑与摘要缓存复用：重新传入相同 `--tag` 时会自动跳过 `raw_*.jsonl` 已落盘记录。欢迎社区在更多模型家族或脱敏语料上提交复现结果，详见 [CONTRIBUTING.md](../../CONTRIBUTING.md) 与完整报告 [../context-budget.md](../context-budget.md)。
