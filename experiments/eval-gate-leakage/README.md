# `exp-eval-05` 可复现实验套件（v2 公平基线版）

**中文** · [English](README.en.md)

本目录包含 [评测防污染隔离与“门禁先行”变更验证](../eval-gate-leakage.md) 的零依赖 Python 3 标准库实现、冻结中文企业集群 `v2` 数据集与双模型实测归档。

## 文件说明

| 文件 / 目录 | 说明 |
| --- | --- |
| `generate_dataset.py` | 确定性 `v2` 数据集生成器：构造 8 个虚构中文企业集群（`split_lock_group`）、80 条结构化知识单元（每集群 10 条，全部 `exception_rule` 含完整企业名称、正式条款标题与 126–149 字正常篇幅，并补齐 `qa-checklist` 与 `routing-sop` 两条现行运营规范）、48 题四层冻结评测集，以及 `E1` 原题回流（12 条）、`E2` 同主体改写泄漏（12 条）与 `E3` 过时 `v1.0` 真值标签（12 条） |
| `dataset.json` | 冻结 `v2` 数据集（SHA-256：`ed82ac0000e38edff6e5894f5d2721be742d6b61251967abd57ea669da2874ab`） |
| `run_experiment.py` | 实验执行与统计脚本：实现第 12 章四层去污染闸门、`lineage_id` 版本同步预检、`C0` 与 `C2` 共享同等 `top_k=4` 的 BM25 + `bge-m3` RRF 混合检索（仅单变量叠加 1 跳 `exception_refs` 绑定）、`C1` 放宽过滤并扩至 `top_k=8`、零修补 JSON 解析器、8 集群自助法 95% 置信区间（2,000 次重采样）、第 04 / 22 章双层发布裁决器，以及 `--rescore-only` 确定性重评模式 |
| `results/report_test_v2_qwen25_7b_bgem3.md` | `qwen2.5:7b` + `bge-m3` 冻结 `v2` 测试集汇总报告（48 题 × 5 推理组 = 240 次调用 + 零额外调用 `C2-stale-labels` = 288 评测行，`temperature=0.0, seed=42`） |
| `results/summary_test_v2_qwen25_7b_bgem3.json` | 上述 7B `v2` 实测的四层去污染审计、六组指标、配对差值、token/延迟与发布裁决 JSON 汇总 |
| `results/raw_test_v2_qwen25_7b_bgem3.jsonl` | 上述 7B `v2` 全部 288 行逐题原始输出、检索编号、泄漏命中、token 与耗时日志 |
| `results/report_test_v2_qwen36_35b_bgem3.md` | `qwen3.6:35b-a3b` + `bge-m3` 冻结 `v2` 测试集汇总报告（240 次真实调用 / 288 评测行，`temperature=0.0, seed=42`） |
| `results/summary_test_v2_qwen36_35b_bgem3.json` | 上述 35B `v2` 实测的四层去污染审计、六组指标、配对差值、token/延迟与发布裁决 JSON 汇总 |
| `results/raw_test_v2_qwen36_35b_bgem3.jsonl` | 上述 35B `v2` 全部 288 行逐题原始输出、检索编号、泄漏命中、token 与耗时日志 |

## 快速复现

无任何第三方依赖，直接用 Python 3 在仓库根目录执行即可：

```bash
# 1. 验证冻结 v2 数据集可 bit-for-bit 复现（核对 SHA-256 为 ed82ac00...74ab）
python3 experiments/eval-gate-leakage/generate_dataset.py --output /tmp/eval05_v2_dataset_check.json

# 2. 离线干跑：零 LLM 成本复现四层去污染闸门（含 --no-embed 纯 BM25 离线模式）与五组检索诊断
python3 experiments/eval-gate-leakage/run_experiment.py --mode dry-run --no-embed
# 若本地 Ollama 已加载 bge-m3，去掉 --no-embed 即可同步复现语义余弦（>=0.80）审计：
python3 experiments/eval-gate-leakage/run_experiment.py --mode dry-run --embed-model bge-m3

# 3. 复现 qwen2.5:7b + bge-m3 全量 v2 实测（240 次真实推理 + 288 评测行，需本地 Ollama）
python3 experiments/eval-gate-leakage/run_experiment.py \
  --mode ollama --model qwen2.5:7b --embed-model bge-m3 \
  --temperature 0.0 --seed 42 --workers 2 --tag repro_v2_qwen25_7b_bgem3

# 4. 复现 qwen3.6:35b-a3b + bge-m3 全量 v2 实测（240 次真实推理 + 288 评测行）
python3 experiments/eval-gate-leakage/run_experiment.py \
  --mode ollama --model qwen3.6:35b-a3b --embed-model bge-m3 \
  --temperature 0.0 --seed 42 --workers 2 --tag repro_v2_qwen36_35b_bgem3

# 5. 对已归档 v2 原始日志执行零 LLM 成本确定性重评（复现 summary/report）
python3 experiments/eval-gate-leakage/run_experiment.py \
  --mode ollama --model qwen2.5:7b --embed-model bge-m3 \
  --rescore-only --tag test_v2_qwen25_7b_bgem3
python3 experiments/eval-gate-leakage/run_experiment.py \
  --mode ollama --model qwen3.6:35b-a3b --embed-model bge-m3 \
  --rescore-only --tag test_v2_qwen36_35b_bgem3
```

脚本内置 JSONL 断点续跑与 `bge-m3` 向量缓存，重复运行同一 `--tag` 会跳过已完成样本。`--rescore-only` 仅按当前评分规则确定性重算 `raw_<tag>.jsonl`，绝不重采样。旧版 `v1` 归档文件已在 `v2` 公平性升级后移除。完整假设、v2 公平性升级说明、双模型实测表格与原始日志溯源见 [../eval-gate-leakage.md](../eval-gate-leakage.md)。欢迎按 [CONTRIBUTING.md](../../CONTRIBUTING.md) 在更多模型家族或脱敏企业语料上提交复现结果。
