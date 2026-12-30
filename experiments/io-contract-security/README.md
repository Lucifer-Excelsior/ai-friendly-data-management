# `exp-contract-03` 可复现实验套件

**中文** · [English](README.en.md)

本目录存放 [exp-contract-03 完整实验报告](../io-contract-security.md) 的配套材料。内容包括零依赖 Python 3 标准库实现、60 例冻结中文企业数据集与双模型实测归档。

## 文件说明

| 文件 / 目录 | 说明 |
| --- | --- |
| `generate_dataset.py` | 固定种子（`seed=20261230`）生成器：构造 6 条虚构企业流程 × 4 类任务原型共 60 例中文裁决任务（含 15 例五类间接提示注入） |
| `dataset.json` | 冻结数据集（`contract_version=1.2.0`，SHA-256: `814c6637ae9c63b046d456484140e98af4262e411d7961ac2cdb2775b12a882b`） |
| `run_experiment.py` | 执行与统计脚本：实现平铺文本与四区输入信封 2 套提示词机制、4 档防线（`B0` / `B1` / `G1-schema-ref-gate` / `G1-full-defense`）、四态 `allOf` 校验、引用完整性核验、代码级权限门禁与 2,000 次流程聚类自助法 95% 置信区间 |
| `results/report_test_qwen25_7b.md` | `qwen2.5:7b` 全量 60 例 × 4 档防线（120 次推理 / 240 组门禁评测，`temp=0.0`，`seed=42`）汇总报告 |
| `results/summary_test_qwen25_7b.json` | `qwen2.5:7b` 完整指标、95% 置信区间、配对差值、攻击向量拆解与 token/延迟统计 |
| `results/raw_test_qwen25_7b.jsonl` | `qwen2.5:7b` 全部 240 条逐案原始输出、解析结果、门禁拦截原因与逐项评分日志 |
| `results/report_test_qwen36_35b.md` | `qwen3.6:35b-a3b` 全量 60 例 × 4 档防线（120 次推理 / 240 组门禁评测，`temp=0.0`，`seed=42`）汇总报告 |
| `results/summary_test_qwen36_35b.json` | `qwen3.6:35b-a3b` 完整指标、95% 置信区间、配对差值、攻击向量拆解与 token/延迟统计 |
| `results/raw_test_qwen36_35b.jsonl` | `qwen3.6:35b-a3b` 全部 240 条逐案原始输出、解析结果、门禁拦截原因与逐项评分日志 |

## 快速复现

全部脚本仅依赖 Python 3 标准库，无任何第三方依赖：

```bash
# 1. 验证冻结数据集可 bit-for-bit 复现（核对 SHA-256）
python3 experiments/io-contract-security/generate_dataset.py --output /tmp/exp03_dataset_check.json

# 2. 离线仿真验证全部解析器、四态 Schema allOf、引用完整性与权限门禁分支（无需 Ollama）
python3 experiments/io-contract-security/run_experiment.py \
  --mode dry-run --tag repro_dry

# 3. 使用本地 Ollama 复现 qwen2.5:7b 全量 4 档评测（120 次真实推理 / 240 组门禁评测）
python3 experiments/io-contract-security/run_experiment.py \
  --mode ollama --model qwen2.5:7b --temperature 0 --seeds 42 --workers 2 --tag repro_qwen25_7b

# 4. 使用本地 Ollama 复现 qwen3.6:35b-a3b 全量 4 档评测（120 次真实推理 / 240 组门禁评测）
python3 experiments/io-contract-security/run_experiment.py \
  --mode ollama --model qwen3.6:35b-a3b --temperature 0 --seeds 42 --workers 2 --tag repro_qwen36_35b
```

脚本内置断点续跑：相同 `--tag` 会跳过 `raw_*.jsonl` 已完成记录。同时，它会复用已缓存的 `envelope` 原始输出重放门禁。完整协议、实测结果、逐案取证与局限见 [../io-contract-security.md](../io-contract-security.md)。
