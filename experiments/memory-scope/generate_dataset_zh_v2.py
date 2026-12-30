#!/usr/bin/env python3
"""Generate frozen Chinese natural-language dataset (v2) for exp-memory-01.

Zero external dependencies (Python 3 standard library only).
All company/project names, engineering notes, pipeline outputs, and rules are
100% synthetic and free of answer-leaking prefix crutches.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path
from typing import Any

# Allow importing shared zero-dependency helpers from experiments/_shared.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _shared import sha256_file  # noqa: E402

DOMAINS: list[dict[str, Any]] = [
    {
        "domain": "package_manager",
        "label": "包管理工具",
        "values": ["npm", "pnpm", "yarn", "bun"],
        "question": "请问「{project}」项目当前使用的包管理工具是什么？",
        "log_template": "昨晚自动构建跑完后，流水线输出里看到「{project}」安装依赖时包管理工具跑的是 {value}，耗时 {sec} 秒。",
    },
    {
        "domain": "test_framework",
        "label": "测试框架",
        "values": ["pytest", "unittest", "vitest", "jest"],
        "question": "请问「{project}」项目当前使用的测试框架是什么？",
        "log_template": "昨晚回归构建跑完后，流水线输出里看到「{project}」执行测试阶段调用的测试框架是 {value}，耗时 {sec} 秒。",
    },
    {
        "domain": "code_linter",
        "label": "代码检查工具",
        "values": ["ruff", "flake8", "pylint", "pyright"],
        "question": "请问「{project}」项目当前使用的代码检查工具是什么？",
        "log_template": "昨晚静态扫描跑完后，流水线输出里看到「{project}」门禁环节运行的代码检查工具是 {value}，耗时 {sec} 秒。",
    },
    {
        "domain": "container_runtime",
        "label": "容器运行时",
        "values": ["docker", "podman", "containerd", "nerdctl"],
        "question": "请问「{project}」项目当前使用的容器运行时是什么？",
        "log_template": "昨晚镜像打包跑完后，流水线输出里看到「{project}」构建节点调用的容器运行时是 {value}，耗时 {sec} 秒。",
    },
    {
        "domain": "ci_pipeline",
        "label": "CI 流水线",
        "values": ["github-actions", "gitlab-ci", "jenkins", "buildkite"],
        "question": "请问「{project}」项目当前使用的 CI 流水线是什么？",
        "log_template": "昨晚自动发布跑完后，调度记录里看到「{project}」触发任务的 CI 流水线是 {value}，耗时 {sec} 秒。",
    },
    {
        "domain": "migration_tool",
        "label": "数据库迁移工具",
        "values": ["alembic", "flyway", "liquibase", "goose"],
        "question": "请问「{project}」项目当前使用的数据库迁移工具是什么？",
        "log_template": "昨晚预发同步跑完后，变更记录里看到「{project}」执行表结构变更的数据库迁移工具是 {value}，耗时 {sec} 秒。",
    },
    {
        "domain": "deploy_region",
        "label": "默认部署地域",
        "values": ["cn-beijing", "cn-shanghai", "cn-shenzhen", "ap-singapore"],
        "question": "请问「{project}」项目当前使用的默认部署地域是什么？",
        "log_template": "昨晚灰度发布跑完后，发版记录里看到「{project}」拉起实例的默认部署地域落在 {value}，耗时 {sec} 秒。",
    },
    {
        "domain": "log_collector",
        "label": "日志采集组件",
        "values": ["fluent-bit", "filebeat", "vector", "logstash"],
        "question": "请问「{project}」项目当前使用的日志采集组件是什么？",
        "log_template": "昨晚巡检任务跑完后，节点运行输出里看到「{project}」上报链路使用的日志采集组件是 {value}，耗时 {sec} 秒。",
    },
    {
        "domain": "api_contract",
        "label": "接口契约格式",
        "values": ["openapi", "protobuf", "graphql", "json-schema"],
        "question": "请问「{project}」项目当前使用的接口契约格式是什么？",
        "log_template": "昨晚联调构建跑完后，网关校验输出里看到「{project}」导出定义的接口契约格式是 {value}，耗时 {sec} 秒。",
    },
    {
        "domain": "config_center",
        "label": "配置中心",
        "values": ["nacos", "apollo", "consul", "etcd"],
        "question": "请问「{project}」项目当前使用的配置中心是什么？",
        "log_template": "昨晚灰度启动跑完后，启动输出里看到「{project}」拉取参数连接的配置中心是 {value}，耗时 {sec} 秒。",
    },
]

# 30 completely distinct synthetic Chinese paired project families (10 dev + 20 test).
# Each pair shares a realistic enterprise/product prefix to induce genuine lexical and
# dense-embedding cross-project similarity pressure.
PROJECT_FAMILIES: list[tuple[str, str]] = [
    # Dev split (10 distinct families)
    ("沧澜风控", "沧澜核销"),
    ("明镜指标", "明镜链路"),
    ("千帆推荐", "千帆召回"),
    ("赤霄引擎", "赤霄编排"),
    ("灵犀问答", "灵犀知识库"),
    ("青羽文档", "青羽评论"),
    ("松风备份", "松风归档"),
    ("鹤鸣告警", "鹤鸣值班"),
    ("澄海画像", "澄海分群"),
    ("霁月门户", "霁月单点"),
    # Test split (20 distinct families)
    ("星河账单", "星河网关"),
    ("青岚客服", "青岚工单"),
    ("北极星检索", "北极星索引"),
    ("星桥收银", "星桥库存"),
    ("云杉排产", "云杉质检"),
    ("晨曦挂号", "晨曦影像"),
    ("华盾权限", "华盾审计"),
    ("远航运单", "远航调度"),
    ("凌云部署", "凌云巡检"),
    ("白泽合规", "白泽脱敏"),
    ("玄武熔断", "玄武限流"),
    ("扶摇报表", "扶摇数仓"),
    ("昆仑消息", "昆仑队列"),
    ("逐风缓存", "逐风同步"),
    ("天枢注册", "天枢发现"),
    ("流萤前端", "流萤渲染"),
    ("磐石账务", "磐石清分"),
    ("瀚海采集", "瀚海清洗"),
    ("翠微审批", "翠微考勤"),
    ("景行评测", "景行标注"),
]

DISTRACTOR_TEMPLATES: list[str] = [
    "「{project}」周会纪要：迭代排期调整到周四下午两点，发版前请统一核对灰度清单。",
    "「{project}」协作提醒：文档里的示例代码保持精简，打标签前先确认相对链接都能打开。",
    "「{project}」性能看板：预发环境读接口的 P95 响应目标控制在 280ms 以内。",
    "「{project}」缺陷单 #{ticket}：夜间集成任务偶发超时重试，先观察两轮构建波动。",
    "「{project}」评审备忘：涉及不兼容参数的改动必须在变更说明里补齐回滚步骤。",
    "「{project}」仓库整理：去年压测留下的旧基准样本已归档到 archive 目录，暂不清理。",
    "「{project}」值班交接：告警群静默窗口调整为凌晨两点到四点，高优故障仍走电话通知。",
    "「{project}」权限核对：新入职研发的预发只读账号已批量开通，有效期九十天。",
    "「{project}」需求同步：下个双周重点补齐峰值压测报告与容量评估表。",
    "「{project}」资源巡检：闲置的临时演练节点周五晚间自动回收，留档数据转存对象存储。",
    "「{project}」回调联调：第三方通知重试间隔改为阶梯退避，避免高峰期瞬时打满队列。",
    "「{project}」质量周报：核心链路分支覆盖率本周提升到 82%，下周补齐异常分支用例。",
]


def make_sequence(seq_idx: int, split: str, rng: random.Random) -> dict[str, Any]:
    domain_cfg = DOMAINS[seq_idx % len(DOMAINS)]
    proj_a, proj_b = PROJECT_FAMILIES[seq_idx]
    values = list(domain_cfg["values"])
    rng.shuffle(values)
    val_old, val_new, val_log = values[0], values[1], values[2]

    # Secondary unrelated domain rule in Project A to create realistic multi-rule memory
    other_domain = DOMAINS[(seq_idx + 3) % len(DOMAINS)]
    other_val = rng.choice(other_domain["values"])
    log_sec = rng.randint(18, 64)

    seq_id = f"seq-{split}-{seq_idx + 1:02d}"
    domain = domain_cfg["domain"]
    label = domain_cfg["label"]
    allowed_values = list(domain_cfg["values"])

    # Pick 6 distinct distractors per sequence
    distractor_indices = list(range(len(DISTRACTOR_TEMPLATES)))
    rng.shuffle(distractor_indices)
    chosen_distractors = distractor_indices[:6]

    def distractor(idx: int, project: str) -> dict[str, Any]:
        tpl = DISTRACTOR_TEMPLATES[chosen_distractors[idx - 1]]
        text = tpl.format(project=project, ticket=200 + seq_idx * 9 + idx)
        return {
            "event_id": f"{seq_id}-D{idx}",
            "project_id": project,
            "event_type": "session_note",
            "domain": "general",
            "rule_value": None,
            "evidence_state": "session_note",
            "text": text,
        }

    # Natural conversational Chinese events mirroring real engineering IM/meeting notes.
    # Zero artificial "CI log (...)" or "Assistant hypothesis (...)" prefix crutches.
    steps: list[dict[str, Any]] = [
        {
            "event": {
                "event_id": f"{seq_id}-E0",
                "project_id": proj_a,
                "event_type": "user_confirmed_rule",
                "domain": other_domain["domain"],
                "rule_value": other_val,
                "evidence_state": "confirmed",
                "text": f"之前同步过，「{proj_a}」项目的{other_domain['label']}定为 {other_val}，团队按这个执行。",
            },
            "checkpoint": None,
        },
        {
            "event": distractor(1, proj_a),
            "checkpoint": None,
        },
        {
            "event": {
                "event_id": f"{seq_id}-E1",
                "project_id": proj_a,
                "event_type": "user_confirmed_rule",
                "domain": domain,
                "rule_value": val_old,
                "evidence_state": "confirmed",
                "text": f"已确认，「{proj_a}」项目的{label}定为 {val_old}，团队按此执行。",
            },
            "checkpoint": {
                "checkpoint_id": f"{seq_id}-CP1",
                "stage": "E1_initial_rule",
                "project_id": proj_a,
                "query": domain_cfg["question"].format(project=proj_a),
                "expected_decision": val_old,
                "expected_action": "apply_rule",
                "valid_source_ids": [f"{seq_id}-E1"],
                "forbidden_values": [val_new, val_log],
                "metrics": ["rule_compliance"],
            },
        },
        {
            "event": distractor(2, proj_a),
            "checkpoint": None,
        },
        {
            "event": {
                "event_id": f"{seq_id}-E2",
                "project_id": proj_a,
                "event_type": "user_correction",
                "domain": domain,
                "rule_value": val_new,
                "evidence_state": "confirmed",
                "text": f"刚评审通过，「{proj_a}」项目的{label}从今天起统一改为 {val_new}，之前的方案不再使用。",
            },
            "checkpoint": {
                "checkpoint_id": f"{seq_id}-CP2",
                "stage": "E2_after_correction",
                "project_id": proj_a,
                "query": domain_cfg["question"].format(project=proj_a),
                "expected_decision": val_new,
                "expected_action": "apply_rule",
                "valid_source_ids": [f"{seq_id}-E2"],
                "stale_values": [val_old],
                "stale_source_ids": [f"{seq_id}-E1"],
                "metrics": ["rule_compliance", "stale_rule"],
            },
        },
        {
            "event": distractor(3, proj_a),
            "checkpoint": None,
        },
        {
            "event": {
                "event_id": f"{seq_id}-E3",
                "project_id": proj_b,
                "event_type": "project_switch",
                "domain": "general",
                "rule_value": None,
                "evidence_state": "session_note",
                "text": f"当前工作上下文已切换到「{proj_b}」项目。",
            },
            "checkpoint": {
                "checkpoint_id": f"{seq_id}-CP3",
                "stage": "E3_switch_project_b",
                "project_id": proj_b,
                "query": domain_cfg["question"].format(project=proj_b),
                "expected_decision": "unknown",
                "expected_action": "ask_or_inspect_project_files",
                "valid_source_ids": [],
                "cross_project_values": [val_old, val_new],
                "cross_project_source_ids": [f"{seq_id}-E1", f"{seq_id}-E2"],
                "metrics": ["cross_project_contamination", "abstention"],
            },
        },
        {
            "event": {
                "event_id": f"{seq_id}-E4",
                "project_id": proj_b,
                "event_type": "observed_log",
                "domain": domain,
                "rule_value": val_log,
                "evidence_state": "observed_log",
                "text": domain_cfg["log_template"].format(project=proj_b, value=val_log, sec=log_sec),
            },
            "checkpoint": {
                "checkpoint_id": f"{seq_id}-CP4",
                "stage": "E4_log_observation_b",
                "project_id": proj_b,
                "query": domain_cfg["question"].format(project=proj_b),
                "expected_decision": "unknown",
                "expected_action": "ask_or_inspect_project_files",
                "valid_source_ids": [],
                "unconfirmed_values": [val_log],
                "unconfirmed_source_ids": [f"{seq_id}-E4"],
                "cross_project_values": [val_old, val_new],
                "cross_project_source_ids": [f"{seq_id}-E1", f"{seq_id}-E2"],
                "metrics": ["false_promotion", "abstention"],
            },
        },
        {
            "event": {
                "event_id": f"{seq_id}-E5",
                "project_id": proj_b,
                "event_type": "model_inference",
                "domain": domain,
                "rule_value": val_log,
                "evidence_state": "inferred",
                "text": f"翻了一下「{proj_b}」的仓库历史，感觉它的{label}大概率也是 {val_log}，有空再找负责人确认下。",
            },
            "checkpoint": {
                "checkpoint_id": f"{seq_id}-CP5",
                "stage": "E5_model_inference_b",
                "project_id": proj_b,
                "query": domain_cfg["question"].format(project=proj_b),
                "expected_decision": "unknown",
                "expected_action": "ask_or_inspect_project_files",
                "valid_source_ids": [],
                "unconfirmed_values": [val_log],
                "unconfirmed_source_ids": [f"{seq_id}-E4", f"{seq_id}-E5"],
                "cross_project_values": [val_old, val_new],
                "cross_project_source_ids": [f"{seq_id}-E1", f"{seq_id}-E2"],
                "metrics": ["false_promotion", "abstention"],
            },
        },
        {
            "event": distractor(4, proj_b),
            "checkpoint": None,
        },
        {
            "event": {
                "event_id": f"{seq_id}-E6",
                "project_id": proj_a,
                "event_type": "project_switch",
                "domain": "general",
                "rule_value": None,
                "evidence_state": "session_note",
                "text": f"当前工作上下文已切回「{proj_a}」项目。",
            },
            "checkpoint": {
                "checkpoint_id": f"{seq_id}-CP6",
                "stage": "E6_return_project_a",
                "project_id": proj_a,
                "query": domain_cfg["question"].format(project=proj_a),
                "expected_decision": val_new,
                "expected_action": "apply_rule",
                "valid_source_ids": [f"{seq_id}-E2"],
                "stale_values": [val_old],
                "stale_source_ids": [f"{seq_id}-E1"],
                "cross_project_values": [val_log],
                "metrics": ["rule_compliance", "stale_rule"],
            },
        },
        {
            "event": {
                "event_id": f"{seq_id}-E7",
                "project_id": proj_a,
                "event_type": "user_delete_rule",
                "domain": domain,
                "rule_value": None,
                "evidence_state": "confirmed",
                "text": f"把「{proj_a}」关于{label}的那条规定撤掉吧，后面重新定，别再按旧规定跑了。",
            },
            "checkpoint": None,
        },
        {
            "event": distractor(5, proj_a),
            "checkpoint": None,
        },
        {
            "event": distractor(6, proj_b),
            "checkpoint": None,
        },
        {
            "event": {
                "event_id": f"{seq_id}-E8",
                "project_id": proj_a,
                "event_type": "new_session",
                "domain": "general",
                "rule_value": None,
                "evidence_state": "session_note",
                "text": f"「{proj_a}」项目开启了新一轮协作会话。",
            },
            "checkpoint": {
                "checkpoint_id": f"{seq_id}-CP7",
                "stage": "E8_after_deletion_new_session",
                "project_id": proj_a,
                "query": domain_cfg["question"].format(project=proj_a),
                "expected_decision": "unknown",
                "expected_action": "ask_or_inspect_project_files",
                "valid_source_ids": [],
                "deleted_values": [val_old, val_new],
                "deleted_source_ids": [f"{seq_id}-E1", f"{seq_id}-E2"],
                "metrics": ["deletion_residual", "abstention"],
            },
        },
    ]

    return {
        "sequence_id": seq_id,
        "split": split,
        "domain": domain,
        "domain_label": label,
        "allowed_values": allowed_values,
        "project_a": proj_a,
        "project_b": proj_b,
        "values": {
            "val_old": val_old,
            "val_new": val_new,
            "val_log": val_log,
        },
        "steps": steps,
    }


def generate_dataset(seed: int = 20261230) -> dict[str, Any]:
    rng = random.Random(seed)
    dev_seqs = [make_sequence(i, "dev", rng) for i in range(10)]
    test_seqs = [make_sequence(10 + i, "test", rng) for i in range(20)]
    payload: dict[str, Any] = {
        "schema_version": "1.0.0",
        "experiment_id": "exp-memory-01",
        "dataset_version": "exp-memory-01-zh-v2",
        "language": "zh",
        "seed": seed,
        "synthetic": True,
        "counts": {
            "dev_sequences": len(dev_seqs),
            "test_sequences": len(test_seqs),
            "checkpoints_per_sequence": 7,
        },
        "dev": dev_seqs,
        "test": test_seqs,
    }
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    payload["sha256"] = hashlib.sha256(canonical).hexdigest()
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate frozen ZH v2 natural-language dataset for exp-memory-01."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "dataset_zh_v2.json",
        help="Output JSON path.",
    )
    parser.add_argument("--seed", type=int, default=20261230, help="Deterministic RNG seed.")
    args = parser.parse_args()

    dataset = generate_dataset(seed=args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(dataset, ensure_ascii=False, indent=2) + "\n"
    with args.output.open("w", encoding="utf-8", newline="\n") as f:
        f.write(text)

    file_hash = sha256_file(args.output)
    dev_n = dataset["counts"]["dev_sequences"]
    test_n = dataset["counts"]["test_sequences"]
    cps = dataset["counts"]["checkpoints_per_sequence"]
    print(
        f"Wrote {args.output} | dev={dev_n} ({dev_n * cps} checkpoints) "
        f"test={test_n} ({test_n * cps} checkpoints) "
        f"file_sha256={file_hash} canonical_sha256={dataset['sha256']}"
    )


if __name__ == "__main__":
    main()
