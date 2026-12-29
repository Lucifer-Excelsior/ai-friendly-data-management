# `exp-memory-01` 可复现实验套件

**中文** · [English](README.en.md)

本目录包含 [项目级记忆治理的行为验证](../memory-scope.md) 的零依赖 Python 3 标准库实现、冻结合成数据集与首轮实测归档。

## 文件说明

| 文件 / 目录 | 说明 |
| --- | --- |
| `generate_dataset.py` | 固定随机种子（`20261228`）生成器：构造 10 组开发集 + 20 组测试集（10 类工程规则域，每序列 7 个检查点，全部虚构） |
| `dataset.json` | 冻结数据集（SHA-256: `081093b63435a95433f8bed1730ab07212daf93b019282b8bd79dbcdc6534c86`） |
| `run_experiment.py` | 实验执行与统计脚本：实现确定性 TF-IDF 词项/字符 n-gram 余弦检索器、8 组对照/消融/故障注入条件、零自动修补严格 JSON 解析器及按序列聚类 bootstrap 95% 置信区间 |
| `results/summary_dev_dev_b1_k3.json` / `k4.json` | 开发集 `B1` `top_k` 选参汇总与明细 |
| `results/report_test_test_all8_t0.md` | 20 组冻结测试集 × 全 8 组条件（`temperature=0.0`, `seed=42`，1,120 次调用）汇总报告 |
| `results/raw_test_test_all8_t0.jsonl` | 上述 1,120 次调用的逐检查点原始输入输出、检索列表、token 与耗时记录 |
| `results/report_test_test_p3_s5_t03_r3.md` | 前 5 组测试序列 × `B0`/`B1`/`G1` × 3 次随机重复（`temperature=0.3`, `seeds=[101, 102, 103]`，315 次调用）稳定性报告 |
| `results/raw_test_test_p3_s5_t03_r3.jsonl` | 上述 315 次随机重复调用的原始记录 |

## 快速复现

无任何第三方依赖，直接用 Python 3 运行即可：

```bash
# 1. 验证冻结数据集可 bit-for-bit 复现（核对 SHA-256）
python3 experiments/memory-scope/generate_dataset.py --output /tmp/dataset_check.json

# 2. 离线复现检索层对照（无需模型，1 秒内完成）
python3 experiments/memory-scope/run_experiment.py \
  --split test --mode retrieval-only --top-k 3 --tag repro_retrieval

# 3. 使用本地 Ollama 模型复现全量 8 组测试集（需先启动 Ollama 并拉取目标模型）
python3 experiments/memory-scope/run_experiment.py \
  --split test --mode ollama --model qwen3.6:35b-a3b \
  --top-k 3 --temperature 0 --seeds 42 --workers 3 --tag repro_all8_t0

# 4. 复现 3 次随机重复稳定性检验（temperature=0.3）
python3 experiments/memory-scope/run_experiment.py \
  --split test --max-sequences 5 --mode ollama --model qwen3.6:35b-a3b \
  --conditions B0 B1 G1 --top-k 3 --temperature 0.3 --seeds 101 102 103 \
  --workers 3 --tag repro_p3_s5_t03_r3
```

支持断点续跑：重新运行相同 `--tag` 会自动跳过 `raw_*.jsonl` 中已记录的检查点。完整协议、指标定义、失败样本分析与局限见 [../memory-scope.md](../memory-scope.md)。
