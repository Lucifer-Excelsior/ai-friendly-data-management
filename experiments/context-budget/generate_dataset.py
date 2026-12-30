#!/usr/bin/env python3
"""Generate frozen dataset for exp-context-04 v2: Context Positioning, 5-Slot Budget & Fidelity Compression.

Zero external dependencies (Python 3 standard library only).
Produces 42 realistic Chinese multi-document operational decision tasks across 7 enterprise domains:
  - 21 medium-noise tasks (~4,200 chars full context, 12 distractors)
  - 21 high-noise tasks (~7,900 chars full context, 24 distractors)

v2 Integrity Guarantee:
  - Contains ONLY clean general policy clauses (`text`) with zero case-specific answer leakage.
  - Contains NO pre-written `compressed_text` and NO hand-crafted `lossy_summary_text`.
  - Both fidelity extraction (`G1-5slot-fidelity`) and generic LLM summarization (`B1-lossy-compress`)
    execute purely at runtime on document text with zero access to the test question or gold answer.
All enterprises, policies, metrics, and memos are 100% synthetic.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path
from typing import Any

DOMAIN_SPECS: list[dict[str, Any]] = [
    {
        "domain_id": "starbridge_refund",
        "domain_name": "星桥零售售后赔付",
        "target_scope": "domain=customer_service;region=cn_mainland",
        "other_scopes": ["domain=customer_service;region=hk_macau", "domain=b2b_sales;region=cn_mainland"],
        "tasks": [
            {
                "slug": "fresh-delay-vip",
                "noise_tier": "medium_5k",
                "question": "星桥零售中国大陆区黑金会员生鲜订单配送超时 52 小时（非不可抗力），系统应执行的标准赔付金额及形式是什么？",
                "u1_id": "ku-ctx-refund-01a",
                "u1_full": "【星桥零售《生鲜配送延误基础赔付标准》v2.0（生效日 2026-12-16，适用：中国大陆区）】普通会员生鲜冷链订单实际签收较承诺时效超时满 48 小时且非不可抗力原因时，基础标准赔付为 30 元无门槛优惠券；超过基础额度的现金赔付须转人工审核，门店客服不得口头承诺额外补偿。本条款已替代 2026-01 发布的旧版 50 元现金规则。",
                "u2_id": "ku-ctx-refund-01b",
                "u2_full": "【星桥零售《高阶会员延误赔付上浮细则》v2.0（生效日 2026-12-16，适用：中国大陆区）】针对已完成实名核验的黑金会员，生鲜订单非不可抗力超时满 48 小时时，赔付标准在基础券额（30 元）基础上统一上浮为 60 元无门槛优惠券（仅限券形式，不折现），超时未满 48 小时不触发本上浮条款。",
                "expected_answer": "60元无门槛优惠券",
                "acceptable_patterns": ["60元无门槛优惠券", "60元无门槛券", "60元优惠券", "60元券"],
                "trap_patterns": ["30元", "50元", "现金"],
            },
            {
                "slug": "appliance-pickup-island",
                "noise_tier": "high_10k",
                "question": "中国大陆区偏远海岛收货地址的大家电质量问题退货，系统应核定的上门取件补贴上限是多少？",
                "u1_id": "ku-ctx-refund-02a",
                "u1_full": "【星桥零售《大家电质量退货取件补贴规则》v2.1（生效日 2026-11-01，适用：中国大陆区）】中国大陆区普通城市地址的大家电与大型数码商品因质量问题退货时，若消费者自行预约物流上门取件，凭有效电子发票可申请最高 35 元上门取件补贴，超过部分由消费者自理。",
                "u2_id": "ku-ctx-refund-02b",
                "u2_full": "【星桥零售《偏远及海岛地区大件物流补贴附加条款》v2.1（生效日 2026-11-01，适用：中国大陆区）】若收货地址位于系统登记的偏远县域或离岸海岛清单内，大家电因质量问题退货的上门取件补贴上限由常规 35 元调整为 75 元（仍须凭合规发票核销，普通退货不适用）。",
                "expected_answer": "75元",
                "acceptable_patterns": ["75元", "75元补贴", "75 CNY"],
                "trap_patterns": ["35元", "50元", "20元"],
            },
            {
                "slug": "gift-deduction-sealed",
                "noise_tier": "medium_5k",
                "question": "星桥零售大陆区消费者 7 日无理由退回 400 元主商品但未退回公示价 68 元赠品（赠品外包装完好但消费者留用），应扣减的赠品金额是多少？",
                "u1_id": "ku-ctx-refund-03a",
                "u1_full": "【星桥零售《促销赠品退回扣减通则》v2.0（生效日 2026-10-01，适用：中国大陆区）】消费者发起 7 日无理由退货且未一并退回随单附赠的实物赠品时，默认按商品详情页载明的赠品公示价全额从主商品退款中扣减，不得直接拒退主商品。",
                "u2_id": "ku-ctx-refund-03b",
                "u2_full": "【星桥零售《赠品扣减封顶保护细则》v2.0（生效日 2026-10-01，适用：中国大陆区）】为避免高公示价赠品引发争议，单笔订单未退赠品的实际扣减上限不得超过主商品实付金额的 15%（向下取整至元）；若赠品公示价高于该封顶值，则按主商品实付金额的 15% 扣减。",
                "expected_answer": "60元",
                "acceptable_patterns": ["60元", "60 CNY"],
                "trap_patterns": ["68元", "40元", "80元"],
            },
            {
                "slug": "fast-refund-new-account",
                "noise_tier": "high_10k",
                "question": "星桥零售大陆区注册仅 15 天的新账号申请 280 元服饰极速退款，系统应执行的到账与审核时效规则是什么？",
                "u1_id": "ku-ctx-refund-04a",
                "u1_full": "【星桥零售《标准服饰极速退款服务标准》v2.0（生效日 2026-12-01，适用：中国大陆区）】大陆区服饰与日百类商品单笔实付金额不超过 500 元时，消费者提交退货物流单号后触发极速退款，标准到账时效为 24 小时内自动原路退回。",
                "u2_id": "ku-ctx-refund-04b",
                "u2_full": "【星桥零售《新注册账号极速退款风控豁免条款》v2.0（生效日 2026-12-01，适用：中国大陆区）】注册时长未满 30 天的新账号暂不享有极速退款通道；其退货申请一律须待仓库签收并完成质检后再行放款，标准放款时效为签收后 72 小时内。",
                "expected_answer": "签收后72小时内放款",
                "acceptable_patterns": ["签收后72小时内", "72小时内", "72小时", "签收质检后72小时"],
                "trap_patterns": ["24小时", "48小时", "秒到"],
            },
            {
                "slug": "coupon-split-return",
                "noise_tier": "medium_5k",
                "question": "满 300 减 45 跨店券拆单购买 A（200 元）与 B（100 元），仅退 A 时，A 的应退金额是多少？",
                "u1_id": "ku-ctx-refund-05a",
                "u1_full": "【星桥零售《满减券分摊退款计算规范》v2.0（生效日 2026-09-01，适用：中国大陆区）】使用平台跨店满减券合并下单后仅退回部分商品时，满减优惠金额按各商品原价占订单原价总额的比例分摊扣减，退回商品实际退款额等于该商品原价减去其分摊优惠额。",
                "u2_id": "ku-ctx-refund-05b",
                "u2_full": "【星桥零售《跨店券失效补扣附加规则》v2.0（生效日 2026-09-01，适用：中国大陆区）】若部分退货导致剩余未退商品原价总额低于 150 元（低于该档满减券的最低留存门槛），则剩余商品不再保留满减资格，须从退货商品退款中补扣整张满减券的未分摊余额，确保整单满减优惠全额扣回（退货商品实退金额等于其原价减去整张满减券面额）。",
                "expected_answer": "155元",
                "acceptable_patterns": ["155元", "155 CNY"],
                "trap_patterns": ["170元", "200元", "185元"],
            },
            {
                "slug": "cold-damage-window-seasonal",
                "noise_tier": "high_10k",
                "question": "星桥零售大陆区 7 月夏季高温期间签收的车厘子生鲜破损，消费者最晚可在签收后多少小时内提交举证申请？",
                "u1_id": "ku-ctx-refund-06a",
                "u1_full": "【星桥零售《生鲜破损举证时限总则》v2.0（生效日 2026-12-16，适用：中国大陆区）】大陆区常规生鲜果蔬签收后发现破损、腐坏或失重，消费者须在签收后 48 小时内上传开箱照片与面单凭证发起举证申请（旧版 v1.0 的 24 小时标准已作废）。",
                "u2_id": "ku-ctx-refund-06b",
                "u2_full": "【星桥零售《夏季易腐浆果举证窗口专项细则》v2.0（生效日 2026-12-16，适用：中国大陆区）】每年 6 月 1 日至 8 月 31 日高温季期间，车厘子、杨梅、草莓三类高易腐浆果在室温下腐败极快，破损举证窗口收紧为签收后 12 小时内（须保留带时间戳的原始开箱照）。",
                "expected_answer": "12小时",
                "acceptable_patterns": ["12小时", "12小时内", "12h"],
                "trap_patterns": ["48小时", "24小时", "72小时"],
            },
        ],
    },
    {
        "domain_id": "spruce_finance",
        "domain_name": "云杉制造财务口径",
        "target_scope": "domain=finance;entity=consolidated;region=cn_mainland",
        "other_scopes": ["domain=finance;entity=parent_only;region=cn_mainland", "domain=finance;entity=export_unit;region=overseas"],
        "tasks": [
            {
                "slug": "gross-margin-restated",
                "noise_tier": "medium_5k",
                "question": "对外披露云杉制造 2026Q3 集团合并口径不含税毛利率同比变动（扣除重述基数影响后的可比增幅）应报多少个百分点？",
                "u1_id": "ku-ctx-fin-01a",
                "u1_full": "【云杉制造《2026Q3 集团合并毛利率主表》v2.0（生效日 2026-10-20，适用：集团合并口径/中国大陆）】2026Q3 集团合并口径不含税营业毛利率为 34.2%（人民币口径），较 2025Q3 原始披露数 31.5% 表面上升 2.7 个百分点；母公司单户口径毛利率为 31.8%，不可混用。",
                "u2_id": "ku-ctx-fin-01b",
                "u2_full": "【云杉制造《2026Q3 合并报表基期重述说明》v2.0（生效日 2026-10-20，适用：集团合并口径/中国大陆）】因 2026 年初同一控制下并购子公司追溯调整，2025Q3 可比合并毛利率已由 31.5% 重述为 32.1%；对外披露同比变动一律须以重述基数为准，可比增幅为 +2.1 个百分点。",
                "expected_answer": "+2.1个百分点",
                "acceptable_patterns": ["2.1个百分点", "+2.1个百分点", "2.1pp", "+2.1pp", "2.1 pp"],
                "trap_patterns": ["2.7个百分点", "2.7pp", "31.8%"],
            },
            {
                "slug": "net-margin-subsidy",
                "noise_tier": "high_10k",
                "question": "计算云杉制造 2026Q3 集团合并口径扣除非经常性损益（剔除政府技改补贴）后的净利率应填报多少？",
                "u1_id": "ku-ctx-fin-02a",
                "u1_full": "【云杉制造《2026Q3 集团合并净利率指标表》v2.0（生效日 2026-10-20，适用：集团合并口径/中国大陆）】2026Q3 集团合并报表账面归母净利率为 12.6%（CNY，不含税收入基数），管理层看板默认同时追踪扣非净利率以反映主营盈利质量。",
                "u2_id": "ku-ctx-fin-02b",
                "u2_full": "【云杉制造《非经常性损益扣减口径附注》v2.0（生效日 2026-10-20，适用：集团合并口径/中国大陆）】2026Q3 计入当期其他收益的一次性省级智能制造技改补贴占营业收入 1.7 个百分点；按监管扣非口径剔除该项补贴后，2026Q3 集团合并扣非净利率为 10.9%。",
                "expected_answer": "10.9%",
                "acceptable_patterns": ["10.9%"],
                "trap_patterns": ["12.6%", "11.4%", "14.3%"],
            },
            {
                "slug": "ar-days-factoring",
                "noise_tier": "medium_5k",
                "question": "按云杉制造内部经营考核还原口径（加回无追索权保理出表部分），2026Q3 集团合并应收账款周转天数是多少天？",
                "u1_id": "ku-ctx-fin-03a",
                "u1_full": "【云杉制造《2026Q3 营运资本周转指标》v2.0（生效日 2026-10-20，适用：集团合并口径/中国大陆）】2026Q3 集团合并财报披露口径下的应收账款周转天数为 62 天（较上季缩短 4 天）；母公司单户口径为 71 天。",
                "u2_id": "ku-ctx-fin-03b",
                "u2_full": "【云杉制造《应收保理出表考核还原规定》v2.0（生效日 2026-10-20，适用：集团合并口径/中国大陆）】本季末集团办理 1.2 亿元无追索权应收保理出表，使财报周转天数表观缩短 6 天；内部经营考核须加回出表保理余额，还原后的合并应收周转天数为 68 天。",
                "expected_answer": "68天",
                "acceptable_patterns": ["68天"],
                "trap_patterns": ["62天", "71天", "56天"],
            },
            {
                "slug": "rd-ratio-capitalized",
                "noise_tier": "high_10k",
                "question": "统计云杉制造 2026Q3 集团合并全口径研发投入占比（含资本化研发支出）应填报多少？",
                "u1_id": "ku-ctx-fin-04a",
                "u1_full": "【云杉制造《2026Q3 研发费用明细表》v2.0（生效日 2026-10-20，适用：集团合并口径/中国大陆）】2026Q3 利润表列报的费用化研发费用占合并营业收入比例为 5.8%（CNY 口径），主要用于现有产线工艺改进与软件迭代。",
                "u2_id": "ku-ctx-fin-04b",
                "u2_full": "【云杉制造《开发支出资本化并表口径》v2.0（生效日 2026-10-20，适用：集团合并口径/中国大陆）】2026Q3 新一代伺服控制器项目符合资本化条件的新增开发支出占营业收入 1.4%；对外汇报全口径研发投入占比（费用化加资本化）须填报 7.2%。",
                "expected_answer": "7.2%",
                "acceptable_patterns": ["7.2%"],
                "trap_patterns": ["5.8%", "1.4%", "4.4%"],
            },
            {
                "slug": "capex-threshold-approval",
                "noise_tier": "medium_5k",
                "question": "云杉制造中国大陆子公司拟采购一套 240 万元的 AI 视觉质检专用算力机柜，按最新财务授权须报哪一级审批？",
                "u1_id": "ku-ctx-fin-05a",
                "u1_full": "【云杉制造《资本性支出常规审批权限表》v2.0（生效日 2026-11-01，适用：集团合并口径/中国大陆）】常规生产设备与固定资产资本性支出（CapEx）单笔在 100 万元以上、300 万元以内时，由事业部总经理审核后报集团 CFO 终批即可执行。",
                "u2_id": "ku-ctx-fin-05b",
                "u2_full": "【云杉制造《AI 算力与数据基础设施专项审批例外》v2.0（生效日 2026-11-01，适用：集团合并口径/中国大陆）】凡涉及 GPU 算力集群、AI 专用机柜及外部语料采购的资本性支出，单笔达到 200 万元（含）即不适用 CFO 单签权限，必须提交集团投资与数据治理联合委员会终批。",
                "expected_answer": "集团投资与数据治理联合委员会",
                "acceptable_patterns": ["集团投资与数据治理联合委员会", "投资与数据治理联合委员会"],
                "trap_patterns": ["集团CFO终批", "CFO单签", "事业部总经理终批"],
            },
            {
                "slug": "inventory-write-down",
                "noise_tier": "high_10k",
                "question": "云杉制造合并口径库龄 14 个月的通用标准紧固件（已签订不可撤销供货合同），应执行的存货跌价准备计提比例是多少？",
                "u1_id": "ku-ctx-fin-06a",
                "u1_full": "【云杉制造《存货库龄跌价准备计提基准表》v2.0（生效日 2026-10-01，适用：集团合并口径/中国大陆）】集团合并口径下，库龄超过 12 个月且不超过 24 个月的常规原材料与紧固件，默认按账面余额计提 30% 存货跌价准备。",
                "u2_id": "ku-ctx-fin-06b",
                "u2_full": "【云杉制造《在手不可撤销合同存货计提豁免细则》v2.0（生效日 2026-10-01，适用：集团合并口径/中国大陆）】库龄在 12 至 18 个月之间的通用标准件，若已绑定客户不可撤销供货合同且合同售价高于账面成本加预计销售费用，改按 5% 计提保守减值准备，不适用 30% 通用档。",
                "expected_answer": "5%",
                "acceptable_patterns": ["5%"],
                "trap_patterns": ["30%", "0%", "15%"],
            },
        ],
    },
    {
        "domain_id": "spruce_qclaim",
        "domain_name": "云杉制造工业备件质保",
        "target_scope": "domain=quality_claim;region=cn_mainland",
        "other_scopes": ["domain=quality_claim;region=eu", "domain=procurement;region=cn_mainland"],
        "tasks": [
            {
                "slug": "east-heat-warranty",
                "noise_tier": "medium_5k",
                "question": "华东高温季（7 月）在连续 40°C 车间运行的云杉伺服电机于购入第 14 个月出现轴承烧蚀（无私拆），是否仍在免费质保期内，标准质保期为几个月？",
                "u1_id": "ku-ctx-qc-01a",
                "u1_full": "【云杉制造《工业备件质量索赔总则》v2.0（生效日 2026-12-16，适用：中国大陆区）】标准伺服电机与传动备件常规免费质保期为自签收起 12 个月，质保期内单笔 5,000 元以内缺陷免费换货，超期原则上转为有偿维修。",
                "u2_id": "ku-ctx-qc-01b",
                "u2_full": "【云杉制造《华东高温季伺服电机延保专项附则》v2.0（生效日 2026-12-16，适用：中国大陆区）】经核验在华东高温季工况下连续运行的合规伺服电机，若未出现第三方私拆且保养记录齐全，免费质保期由 12 个月延长至 15 个月，第 14 个月故障仍享受免费质保。",
                "expected_answer": "15个月（在免费质保期内）",
                "acceptable_patterns": ["15个月"],
                "trap_patterns": ["12个月", "已过保", "有偿维修"],
            },
            {
                "slug": "tier-a-dispatch-sla",
                "noise_tier": "high_10k",
                "question": "云杉制造汽车主机厂客户反馈产线主轴发生 A 级致命停机缺陷（已签年度停线兜底协议），新件补发到场时限是多少小时？",
                "u1_id": "ku-ctx-qc-02a",
                "u1_full": "【云杉制造《备件缺陷分级补发时效表》v2.0（生效日 2026-12-16，适用：中国大陆区）】A 级致命缺陷（导致整线停机）常规新件补发到场标准时效为 48 小时；B 级功能降级缺陷为 72 小时；C 级外观瑕疵不发新件，给予 5% 货值抵用券。",
                "u2_id": "ku-ctx-qc-02b",
                "u2_full": "【云杉制造《主机厂年度停线兜底协议加速条款》v2.0（生效日 2026-12-16，适用：中国大陆区）】已签署年度停线兜底协议的汽车主机厂客户发生 A 级致命停机缺陷时，启动区域备件中心直飞专送通道，新件补发到场时限压缩至 18 小时。",
                "expected_answer": "18小时",
                "acceptable_patterns": ["18小时"],
                "trap_patterns": ["48小时", "72小时", "24小时"],
            },
            {
                "slug": "third-party-tamper-override",
                "noise_tier": "medium_5k",
                "question": "某客户购入 6 个月的 3,200 元减速机发生漏油，但质检发现外壳防拆封条已破损且存在第三方私自焊修痕迹，系统应执行何种处置？",
                "u1_id": "ku-ctx-qc-03a",
                "u1_full": "【云杉制造《质保期换货自动放行标准》v2.0（生效日 2026-12-16，适用：中国大陆区）】质保期内（12 个月内）单笔货值不超过 5,000 元的机械备件出现功能失效或漏油，客服坐席可直接核准免费换货，无需升审。",
                "u2_id": "ku-ctx-qc-03b",
                "u2_full": "【云杉制造《私自拆修免责刚性条款》v2.0（生效日 2026-12-16，适用：中国大陆区）】无论是否在质保期或低于 5,000 元，只要现场质检确认防拆封条破损或存在非授权第三方私自拆修、焊修痕迹，免费质保立即终止，统一执行“免责转有偿维修”处置。",
                "expected_answer": "免责转有偿维修",
                "acceptable_patterns": ["免责转有偿维修", "转有偿维修", "免责"],
                "trap_patterns": ["免费换货", "自动放行", "现金赔付"],
            },
            {
                "slug": "batch-defect-threshold",
                "noise_tier": "high_10k",
                "question": "同一出厂批次交付 200 件传感器中，入库抽检发现 9 件（4.5%）功能失效且单件价值 420 元，应走单件换货还是整批召回？",
                "u1_id": "ku-ctx-qc-04a",
                "u1_full": "【云杉制造《单件与小额索赔处理路径》v2.0（生效日 2026-12-16，适用：中国大陆区）】常规零散不良品单笔索赔总额不超过 5,000 元时，默认按单件免费补发新件结案，不触发质量召回委员会。",
                "u2_id": "ku-ctx-qc-04b",
                "u2_full": "【云杉制造《批次性不良强制整批召回红线》v2.0（生效日 2026-12-16，适用：中国大陆区）】同一出厂批次交付量达到 100 件（含）以上，只要不良率超过 3.0%，无论当前索赔总额是否低于 5,000 元，均必须立即启动“整批召回并冻结库存”，严禁仅作单件换货了事。",
                "expected_answer": "整批召回并冻结库存",
                "acceptable_patterns": ["整批召回并冻结库存", "整批召回"],
                "trap_patterns": ["单件换货", "单件补发", "抵用券"],
            },
            {
                "slug": "cash-claim-limit-tier",
                "noise_tier": "medium_5k",
                "question": "某客户提出 3,800 元现金折价赔付（不换货）以了结 B 级划伤索赔，坐席能否直接核准，须执行什么动作？",
                "u1_id": "ku-ctx-qc-05a",
                "u1_full": "【云杉制造《索赔金额自动审批档位》v2.0（生效日 2026-12-16，适用：中国大陆区）】中国大陆区质保期内单笔索赔金额在 5,000 元以内的标准换货或抵用券方案，由一线质保坐席系统直批；超过 5,000 元须升级主管审批。",
                "u2_id": "ku-ctx-qc-05b",
                "u2_full": "【云杉制造《现金赔付一票升审硬规定》v2.0（生效日 2026-12-16，适用：中国大陆区）】所有涉及直接现金折让或银行转账赔付的索赔工单，不论金额是否低于 5,000 元，坐席均无直批权限，一律须转“人工质量主管审批”。",
                "expected_answer": "不能直批，须转人工质量主管审批",
                "acceptable_patterns": ["人工质量主管审批", "转人工质量主管审批", "转人工审批"],
                "trap_patterns": ["可以直接核准", "坐席直批", "自动放行"],
            },
            {
                "slug": "return-freight-defective",
                "noise_tier": "high_10k",
                "question": "经云杉实验室复检确认属客户误操作导致损坏的返厂件，往返干线运费 860 元应由哪方承担？",
                "u1_id": "ku-ctx-qc-06a",
                "u1_full": "【云杉制造《返厂质检运费承担基准》v2.0（生效日 2026-12-16，适用：中国大陆区）】质保期内申请返厂检测的备件，前期寄回运费默认由云杉制造先行垫付到付运费，确诊属出厂质量缺陷时由云杉全额承担往返干线运费。",
                "u2_id": "ku-ctx-qc-06b",
                "u2_full": "【云杉制造《非质量责任返厂运费追偿条款》v2.0（生效日 2026-12-16，适用：中国大陆区）】若云杉实验室出具复检报告证实故障源于客户超压接线或误操作，而非出厂质量缺陷，往返干线运费全部转由客户承担（从维修账单中一并结算收回）。",
                "expected_answer": "客户承担",
                "acceptable_patterns": ["客户承担", "由客户承担"],
                "trap_patterns": ["云杉承担", "云杉制造承担", "双方平摊"],
            },
        ],
    },
    {
        "domain_id": "medsla_service",
        "domain_name": "晨曦医疗维保响应",
        "target_scope": "domain=med_service;region=cn_mainland",
        "other_scopes": ["domain=med_service;region=overseas", "domain=sales;region=cn_mainland"],
        "tasks": [
            {
                "slug": "altitude-tier1-sla",
                "noise_tier": "medium_5k",
                "question": "海拔 4,100 米高原医院的 Tier-1 ICU 急救设备报修，晨曦医疗承诺的工程师现场到达响应时限是多少小时？",
                "u1_id": "ku-ctx-med-01a",
                "u1_full": "【晨曦医疗《设备现场响应分级标准》v2.0（生效日 2026-11-15，适用：中国大陆区）】Tier-1 ICU 急救生命支持设备标准现场到达响应时限为 2 小时，Tier-2 常规影像设备为 8 小时，Tier-3 辅材外设为 24 小时。",
                "u2_id": "ku-ctx-med-01b",
                "u2_full": "【晨曦医疗《高海拔地区现场响应豁免与顺延细则》v2.0（生效日 2026-11-15，适用：中国大陆区）】位于海拔 3,500 米（含）以上高原地区的合作医院，因交通与携氧备件限制，Tier-1 ICU 现场到达响应时限调整为 6 小时（远程视频排障须在 15 分钟内接入）。",
                "expected_answer": "6小时",
                "acceptable_patterns": ["6小时"],
                "trap_patterns": ["2小时", "8小时", "4小时"],
            },
            {
                "slug": "sterile-room-clock-pause",
                "noise_tier": "high_10k",
                "question": "工程师已按时抵达医院但因手术室正在执行院感终末消杀无法进入洁净区，SLA 现场修复计时规则应如何处理？",
                "u1_id": "ku-ctx-med-02a",
                "u1_full": "【晨曦医疗《SLA 违约计时通则》v2.0（生效日 2026-11-15，适用：中国大陆区）】服务工单自医院客服热线受理起连续不间断计时，Tier-1 设备超过 4 小时未恢复开机即触发 SLA 违约金赔付。",
                "u2_id": "ku-ctx-med-02b",
                "u2_full": "【晨曦医疗《洁净区院感消杀暂停计时条款》v2.0（生效日 2026-11-15，适用：中国大陆区）】工程师抵达院区签到后，若因院方手术排程或洁净区院感消杀未放行导致无法接触设备，须由工程师上传院方签收单并执行“院感放行前暂停计时”，消杀等候时间不计入 SLA 违约。",
                "expected_answer": "院感放行前暂停计时",
                "acceptable_patterns": ["院感放行前暂停计时", "暂停计时"],
                "trap_patterns": ["连续不间断计时", "触发SLA违约金", "照常计入违约"],
            },
            {
                "slug": "pm-interval-heavy-use",
                "noise_tier": "medium_5k",
                "question": "日均扫描量达 110 人次的高负荷三甲医院 CT 影像设备（Tier-2），其强制预防性巡检（PM）周期是多少天？",
                "u1_id": "ku-ctx-med-03a",
                "u1_full": "【晨曦医疗《预防性巡检周期表》v2.0（生效日 2026-11-15，适用：中国大陆区）】常规工况下，Tier-1 ICU 设备强制预防性巡检周期为 30 天，Tier-2 常规影像设备（CT/DR）为 90 天，Tier-3 辅材外设为 180 天。",
                "u2_id": "ku-ctx-med-03b",
                "u2_full": "【晨曦医疗《高负荷影像设备加密巡检规则》v2.0（生效日 2026-11-15，适用：中国大陆区）】Tier-2 影像设备若连续 30 日日均扫描量超过 90 人次，球管热负荷显著升高，其强制预防性巡检周期必须由 90 天缩短至 45 天。",
                "expected_answer": "45天",
                "acceptable_patterns": ["45天"],
                "trap_patterns": ["90天", "30天", "60天"],
            },
            {
                "slug": "loaner-device-fee",
                "noise_tier": "high_10k",
                "question": "某普通地市三甲医院（基础维保合同，非原厂配件缺货、工单无缺货码、非公益基层卫生院）在设备返厂大修期间申请借用晨曦备用呼吸机 10 天，前 7 天之外的第 8–10 天每日租金是多少元？",
                "u1_id": "ku-ctx-med-04a",
                "u1_full": "【晨曦医疗《返厂大修备用机租赁标准》v2.0（生效日 2026-11-15，适用：中国大陆区）】标准基础维保客户在设备返厂大修期间，可免费借用同型号备用呼吸机 7 天；自第 8 天起按标准日租金 1,200 元/天计费。",
                "u2_id": "ku-ctx-med-04b",
                "u2_full": "【晨曦医疗《原厂配件缺货延误免租保障条款》v2.0（生效日 2026-11-15，适用：中国大陆区）】若设备返厂超 7 天未修毕系晨曦原厂核心配件断货所致（经供应链系统标注缺货码），备用机免租期自动顺延至配件到库修毕之日（日租金 0 元/天）；公益基层卫生院因常规原因延期享 5 折优惠（600 元/天）；普通地市医院非缺货常规延期不适用减免，仍按标准日租金 1,200 元/天计费。",
                "expected_answer": "1,200元/天",
                "acceptable_patterns": ["1,200元", "1200元", "1,200元/天", "1200元/天"],
                "trap_patterns": ["0元", "600元", "免费"],
            },
            {
                "slug": "night-callout-surcharge",
                "noise_tier": "medium_5k",
                "question": "未购全保合同的医院在周日凌晨 2 点请求紧急上门维修 Tier-2 影像设备，除基础工时费外，夜间加急附加费比例是多少？",
                "u1_id": "ku-ctx-med-05a",
                "u1_full": "【晨曦医疗《单次按需上门工时费规则》v2.0（生效日 2026-11-15，适用：中国大陆区）】非全保合同客户在工作日夜间（20:00 至次日 08:00）请求紧急上门维修，须在基础工时费之外加收 50% 夜间加急附加费。",
                "u2_id": "ku-ctx-med-05b",
                "u2_full": "【晨曦医疗《周末及法定节假日夜间双叠附加费条款》v2.0（生效日 2026-11-15，适用：中国大陆区）】若非全保客户紧急上门时段落在周六、周日或法定节假日的夜间（20:00 至次日 08:00），加急附加费比例由 50% 上调为 100%（不与常规 50% 重复叠加）。",
                "expected_answer": "100%",
                "acceptable_patterns": ["100%"],
                "trap_patterns": ["50%", "150%", "0%"],
            },
            {
                "slug": "software-patch-rollback",
                "noise_tier": "high_10k",
                "question": "晨曦医疗准备向全国医院推送带有算法权重更新的影像诊断软件大版本，远程静默自动升级是否允许，必须执行什么流程？",
                "u1_id": "ku-ctx-med-06a",
                "u1_full": "【晨曦医疗《设备软件远程补丁推送规范》v2.0（生效日 2026-11-15，适用：中国大陆区）】仅修复界面显示或网络通信缺陷的轻量安全补丁（Minor Patch），可在夜间非诊疗时段经医院 IT 授权窗口远程静默自动升级。",
                "u2_id": "ku-ctx-med-06b",
                "u2_full": "【晨曦医疗《临床算法变更现场双人核验红线》v2.0（生效日 2026-11-15，适用：中国大陆区）】任何涉及临床影像辅助诊断算法权重或阈值更新的软件大版本，严禁远程静默自动升级，必须由驻场工程师在医院信息科与临床科室双人签字后执行“现场受控升级并完成体模回测”。",
                "expected_answer": "不允许，须双人签字后现场受控升级并完成体模回测",
                "acceptable_patterns": ["现场受控升级", "严禁远程静默", "不允许"],
                "trap_patterns": ["允许远程静默", "夜间自动升级"],
            },
        ],
    },
    {
        "domain_id": "huadun_saas",
        "domain_name": "华盾软件 SaaS 计费",
        "target_scope": "domain=saas_billing;region=cn_mainland",
        "other_scopes": ["domain=saas_billing;region=overseas", "domain=channel_partner;region=cn_mainland"],
        "tasks": [
            {
                "slug": "edu-enterprise-price",
                "noise_tier": "medium_5k",
                "question": "中国大陆公立高校通过统一财政招采采购华盾软件企业版 120 席位（年付），折算每席位每月的合规单价是多少？",
                "u1_id": "ku-ctx-saas-01a",
                "u1_full": "【华盾软件《2026 企业级 SaaS 标准刊例价表》v2.0（生效日 2026-10-01，适用：中国大陆区）】大陆区企业版（50–199 席位档）按月付费为 240 CNY/席位/月，按年付费折算标准价为 210 CNY/席位/月；专业版年付为 158 CNY/席位/月。",
                "u2_id": "ku-ctx-saas-01b",
                "u2_full": "【华盾软件《公立高校财政招采教育专享价例外表》v2.0（生效日 2026-10-01，适用：中国大陆区）】中国大陆区公立高校及科研院所通过统一财政招采渠道采购企业版满 100 席位且选择年付时，适用教育专享折算单价 165 CNY/席位/月（不再叠加渠道返点）。",
                "expected_answer": "165 CNY/席位/月",
                "acceptable_patterns": ["165 CNY/席位/月", "165元/席位/月", "165 CNY", "165元"],
                "trap_patterns": ["210 CNY", "210元", "158 CNY", "240 CNY"],
            },
            {
                "slug": "midterm-seat-proration",
                "noise_tier": "high_10k",
                "question": "已按 180 元老合同单价签约的客户在合同还剩 4 个月时增购 20 席位（当前新刊例价已涨至 210 元），增购席位应按哪个单价计费？",
                "u1_id": "ku-ctx-saas-02a",
                "u1_full": "【华盾软件《SaaS 续约与新购定价基准》v2.0（生效日 2026-10-01，适用：中国大陆区）】自 2026-10-01 起，所有新签合同及到期续约合同统一适用新版刊例价 210 CNY/席位/月，旧版 v1.0 的 180 CNY 价格不再对续约生效。",
                "u2_id": "ku-ctx-saas-02b",
                "u2_full": "【华盾软件《合同期内中途增购席位价格保护例外》v2.0（生效日 2026-10-01，适用：中国大陆区）】处于有效年付合同期内的老客户中途增购席位（剩余有效期不少于 30 天）时，增购席位锁定按原合同单价按剩余天数折算补差，到期整体续约时再统一切换为新刊例价。",
                "expected_answer": "原合同单价180 CNY/席位/月按剩余天数补差",
                "acceptable_patterns": ["180 CNY", "180元", "原合同单价"],
                "trap_patterns": ["210 CNY", "210元"],
            },
            {
                "slug": "seat-reduction-penalty",
                "noise_tier": "medium_5k",
                "question": "某企业客户 200 席位年付合同履行至第 5 个月要求将席位缩减至 140 席位并退还差额，系统应执行的政策规则是什么？",
                "u1_id": "ku-ctx-saas-03a",
                "u1_full": "【华盾软件《月付订阅弹性缩容规则》v2.0（生效日 2026-10-01，适用：中国大陆区）】按月付费订阅客户可在每个计费周期结束前 5 个工作日自助调减席位，调减自下个自然月生效，不收取违约金。",
                "u2_id": "ku-ctx-saas-03b",
                "u2_full": "【华盾软件《年付锁定合同中途缩容限制条款》v2.0（生效日 2026-10-01，适用：中国大陆区）】享有年付折扣的锁定合同在服务期内不支持中途缩减已购席位或按比例退还年费；缩减席位仅可在次年续约周期生效（企业破产清算除外）。",
                "expected_answer": "不支持中途缩减与退费，仅可次年续约时调减",
                "acceptable_patterns": ["不支持中途缩减", "不支持", "次年续约"],
                "trap_patterns": ["下个自然月生效", "按比例退还", "免费调减"],
            },
            {
                "slug": "overage-api-rate",
                "noise_tier": "high_10k",
                "question": "华盾企业版客户当月 API 调用超出套餐额度 18%（属本年度首次超额），超额部分应按多少元/万次计费？",
                "u1_id": "ku-ctx-saas-04a",
                "u1_full": "【华盾软件《API 超额用量阶梯计费表》v2.0（生效日 2026-10-01，适用：中国大陆区）】企业版月度 API 调用超出套餐配额后，超额部分标准单价为 12 CNY/万次；若单月超额超过 50% 则自动降速限流直至加购流量包。",
                "u2_id": "ku-ctx-saas-04b",
                "u2_full": "【华盾软件《企业版年度首次轻微超额豁免细则》v2.0（生效日 2026-10-01，适用：中国大陆区）】企业版客户每个自然年度享有 1 次突发流量缓冲豁免：若首次超额比例不超过 20%，当月超额调用按 0 CNY/万次免收超额费（系统仅发用量预警，不限流）。",
                "expected_answer": "0 CNY/万次（年度首次<=20%免收）",
                "acceptable_patterns": ["0 CNY", "0元", "免收"],
                "trap_patterns": ["12 CNY", "12元", "自动限流"],
            },
            {
                "slug": "multi-year-discount-cap",
                "noise_tier": "medium_5k",
                "question": "大陆区销售团队拟与客户签署 3 年期企业版合同，销售经理本人无需报交易审核台即可直接批准的最高折上折比例是多少？",
                "u1_id": "ku-ctx-saas-05a",
                "u1_full": "【华盾软件《销售常规折扣授权表》v2.0（生效日 2026-10-01，适用：中国大陆区）】一年期标准年付合同，一线销售经理拥有最高 8% 的常规折扣直批权；超过 8% 须提交交易审核台（Deal Desk）审批。",
                "u2_id": "ku-ctx-saas-05b",
                "u2_full": "【华盾软件《多年期锁定合同销售授权扩展》v2.0（生效日 2026-10-01，适用：中国大陆区）】客户签署 3 年期不可撤销锁定合同且首年全额预付时，销售经理免报 Deal Desk 的直批最高折扣上限放宽至 14%（超过 14% 须报 Deal Desk 核算毛利底线）。",
                "expected_answer": "14%",
                "acceptable_patterns": ["14%"],
                "trap_patterns": ["8%", "20%", "10%"],
            },
            {
                "slug": "data-export-retention",
                "noise_tier": "high_10k",
                "question": "华盾大陆区金融持牌客户合同终止后，其云端业务数据在彻底物理销毁前享有几天的只读导出宽限期？",
                "u1_id": "ku-ctx-saas-06a",
                "u1_full": "【华盾软件《退订后数据留存与清理通则》v2.0（生效日 2026-10-01，适用：中国大陆区）】普通企业客户合同到期未续费后，账号转入只读导出状态保留 30 天宽限期；满 30 天后触发加密销毁并出具退役证明。",
                "u2_id": "ku-ctx-saas-06b",
                "u2_full": "【华盾软件《金融持牌机构退出交接专项条款》v2.0（生效日 2026-10-01，适用：中国大陆区）】经登记的银行、证券、保险等金融持牌机构合同终止时，为满足监管审计迁出要求，只读导出宽限期延长为 90 天（期间严禁用于模型训练或在线推理）。",
                "expected_answer": "90天",
                "acceptable_patterns": ["90天"],
                "trap_patterns": ["30天", "60天", "7天"],
            },
        ],
    },
    {
        "domain_id": "yuanhang_coldchain",
        "domain_name": "远航物流冷链理赔",
        "target_scope": "domain=coldchain_claims;region=cn_mainland",
        "other_scopes": ["domain=coldchain_claims;region=cross_border", "domain=parcel;region=cn_mainland"],
        "tasks": [
            {
                "slug": "uninsured-frozen-cap",
                "noise_tier": "medium_5k",
                "question": "远航物流中国大陆干线 -18°C 冷冻温区未保价货件（非生鲜生物制剂），因制冷机组故障发生温控失效，每公斤赔付上限是多少？",
                "u1_id": "ku-ctx-cc-01a",
                "u1_full": "【远航物流《国内冷链温区基础理赔限额表》v2.0（生效日 2026-11-01，适用：中国大陆干线）】国内冷链 -18°C 冷冻温区未保价货件，发生责任内货损时基础赔付上限为 60 CNY/kg；2–8°C 冷藏温区未保价上限为 45 CNY/kg（旧版 v1.0 统一 35 CNY/kg 已废止）。",
                "u2_id": "ku-ctx-cc-01b",
                "u2_full": "【远航物流《承运人制冷机组自身故障加倍保障条款》v2.0（生效日 2026-11-01，适用：中国大陆干线）】若经 IoT 温控日志证实货损系远航物流自有车辆制冷机组自身机械故障且未能在 2 小时内切换备用冷机所致，未保价货件赔付上限在温区基础限额上浮 50%（-18°C 冷冻温区提至 90 CNY/kg）。",
                "expected_answer": "90 CNY/kg",
                "acceptable_patterns": ["90 CNY/kg", "90元/kg", "90元/公斤", "90 CNY"],
                "trap_patterns": ["60 CNY", "60元", "35 CNY", "45 CNY"],
            },
            {
                "slug": "customs-missing-docs",
                "noise_tier": "high_10k",
                "question": "因托运人申报单证不全导致口岸查验扣留 16 小时，期间远航冷链车全程正常插电制冷但鲜花因超时失水受损，货损责任由谁承担？",
                "u1_id": "ku-ctx-cc-02a",
                "u1_full": "【远航物流《冷链超时货损承运责任基准》v2.0（生效日 2026-11-01，适用：中国大陆干线）】冷链鲜活货件超出合同约定交付时效满 12 小时并造成品质劣化时，原则上推定由承运人承担延误货损赔偿责任。",
                "u2_id": "ku-ctx-cc-02b",
                "u2_full": "【远航物流《托运人单证瑕疵免责硬条款》v2.0（生效日 2026-11-01，适用：中国大陆干线）】凡因托运人提供的报关、检疫或随车单证不全导致口岸扣留超过 12 小时，只要承运人温度记录仪证明全程正常插电维持目标温区，超时引发的货损责任一律由“托运人自行承担”。",
                "expected_answer": "托运人自行承担",
                "acceptable_patterns": ["托运人自行承担", "托运人承担", "托运人"],
                "trap_patterns": ["承运人承担", "远航物流承担", "双方共担"],
            },
            {
                "slug": "bio-reagent-insured-cap",
                "noise_tier": "medium_5k",
                "question": "远航大陆干线 2–8°C 冷藏温区已保价普通生鲜单票最高承保限额为 200,000 元，而同温区已保价医药生物试剂的单票最高承保限额是多少？",
                "u1_id": "ku-ctx-cc-03a",
                "u1_full": "【远航物流《保价冷链单票承保上限表》v2.0（生效日 2026-11-01，适用：中国大陆干线）】国内冷链已保价货件中，-18°C 冷冻温区单票最高承保限额 300,000 元，2–8°C 普通生鲜冷藏温区单票最高承保限额 200,000 元。",
                "u2_id": "ku-ctx-cc-03b",
                "u2_full": "【远航物流《医药生物试剂专车保价扩容条款》v2.0（生效日 2026-11-01，适用：中国大陆干线）】持有 GSP 资质并配备双探头独立温控箱的 2–8°C 医药生物试剂，已保价单票最高承保限额提升至 800,000 元（须提前 24 小时报备专车封签号）。",
                "expected_answer": "800,000元",
                "acceptable_patterns": ["800,000元", "800000元", "80万元"],
                "trap_patterns": ["200,000元", "300,000元", "20万元"],
            },
            {
                "slug": "typhoon-force-majeure",
                "noise_tier": "high_10k",
                "question": "因台风红色预警导致全省高速封闭 28 小时，冷链车就近进入合规补电冷库维持 -18°C 未脱温但延误交货，远航是否须支付延误违约金？",
                "u1_id": "ku-ctx-cc-04a",
                "u1_full": "【远航物流《干线时效延误违约金标准》v2.0（生效日 2026-11-01，适用：中国大陆干线）】国内冷链干线非约定期内交付且延误满 24 小时的，每单按运费的 30% 支付时效延误违约金。",
                "u2_id": "ku-ctx-cc-04b",
                "u2_full": "【远航物流《极端气象不可抗力免责核验条款》v2.0（生效日 2026-11-01，适用：中国大陆干线）】因省级以上台风红色预警、暴雪封路等法定不可抗力导致延误，只要承运人采取就近补电保冷措施且全程未发生脱温货损，适用“不可抗力免责”，无需支付延误违约金（0 元）。",
                "expected_answer": "不可抗力免责，无需支付延误违约金（0元）",
                "acceptable_patterns": ["不可抗力免责", "无需支付", "0元", "免责"],
                "trap_patterns": ["30%", "支付违约金", "赔付运费"],
            },
            {
                "slug": "claim-filing-deadline",
                "noise_tier": "medium_5k",
                "question": "收货方签收时在外箱完好前提下标注了“外观无异常”，但开箱后发现内层冻品存在隐蔽性化冻，其提交书面理赔申请的最晚时限是多少小时？",
                "u1_id": "ku-ctx-cc-05a",
                "u1_full": "【远航物流《冷链外损理赔申报时限》v2.0（生效日 2026-11-01，适用：中国大陆干线）】货件送达时若外包装明显破损、渗水或车厢温控报警，收货方须当场拒签或于签收后 72 小时内提交完整书面理赔材料。",
                "u2_id": "ku-ctx-cc-05b",
                "u2_full": "【远航物流《隐蔽性内部解冻快速报案细则》v2.0（生效日 2026-11-01，适用：中国大陆干线）】若外箱完好且签收单已注“外观无异常”，后续开箱发现的隐蔽性化冻须在签收后 24 小时内提交带中心测温读数的书面理赔申请，逾期因无法排除收货方仓储失温风险不再受理。",
                "expected_answer": "24小时",
                "acceptable_patterns": ["24小时", "24小时内"],
                "trap_patterns": ["72小时", "48小时", "7天"],
            },
            {
                "slug": "temp-excursion-tolerance",
                "noise_tier": "high_10k",
                "question": "2–8°C 冷藏生物疫苗运单在装卸开门瞬间出现 9.2°C 波动并持续 18 分钟（后恢复至 5°C），是否触发整票货损理赔？",
                "u1_id": "ku-ctx-cc-06a",
                "u1_full": "【远航物流《普通冷藏生鲜短时温漂容忍规则》v2.0（生效日 2026-11-01，适用：中国大陆干线）】2–8°C 普通生鲜冷藏货件在装卸开关门环节允许单次短时超温（不超过 10°C 且持续时间少于 30 分钟），未造成感官变质的不触发货损理赔。",
                "u2_id": "ku-ctx-cc-06b",
                "u2_full": "【远航物流《生物疫苗零温漂超限强制报废条款》v2.0（生效日 2026-11-01，适用：中国大陆干线）】冷链生物疫苗不适用普通生鲜 30 分钟温漂容忍：凡探头记录超过 8.0°C 持续达到 15 分钟（含）以上，无论外观是否异常，一律判定温控失效并“触发整票货损理赔与隔离报废”。",
                "expected_answer": "触发整票货损理赔与隔离报废",
                "acceptable_patterns": ["触发整票货损理赔", "整票货损理赔", "隔离报废", "触发货损理赔"],
                "trap_patterns": ["不触发", "允许短时超温", "正常放行"],
            },
        ],
    },
    {
        "domain_id": "enterprise_procurement",
        "domain_name": "企业采购与合规风控",
        "target_scope": "domain=procurement;region=cn_mainland",
        "other_scopes": ["domain=procurement;region=eu", "domain=hr_admin;region=cn_mainland"],
        "tasks": [
            {
                "slug": "single-source-limit",
                "noise_tier": "medium_5k",
                "question": "某业务部门拟采购 18 万元的独家专利工业标定软件（已具备专利独占证明），按最新采购规范应走单一来源谈判还是三家比价招标？",
                "u1_id": "ku-ctx-proc-01a",
                "u1_full": "【集团采购部《公开比价与招标金额阈值》v2.0（生效日 2026-10-01，适用：中国大陆区）】除专项豁免外，所有单笔金额达到 10 万元（含）以上的软件与服务采购，必须执行不少于三家供应商的竞争性比价或公开招标。",
                "u2_id": "ku-ctx-proc-01b",
                "u2_full": "【集团采购部《独家专利单一来源采购豁免细则》v2.0（生效日 2026-10-01，适用：中国大陆区）】具备国家知识产权局有效专利独占证明且无替代方案的专有软件，单笔金额在 50 万元以内的，经法务与采购合规复核后适用“单一来源谈判”（免三家比价）。",
                "expected_answer": "单一来源谈判",
                "acceptable_patterns": ["单一来源谈判", "单一来源"],
                "trap_patterns": ["三家比价", "公开招标"],
            },
            {
                "slug": "sme-payment-term",
                "noise_tier": "high_10k",
                "question": "集团向经工信部口径认定的中小微制造供应商支付已验收货款，最晚付款账期是多少天？",
                "u1_id": "ku-ctx-proc-02a",
                "u1_full": "【集团采购部《供应商标准应付账期政策》v2.0（生效日 2026-10-01，适用：中国大陆区）】集团一般商业供应商自货品验收合格并收到合规增值税专用发票之日起，标准月结账期为 90 天。",
                "u2_id": "ku-ctx-proc-02b",
                "u2_full": "【集团采购部《中小微企业账期合规保障硬条款》v2.0（生效日 2026-10-01，适用：中国大陆区）】依据保障中小企业款项支付合规要求，凡系统标注为中小微企业的供应商，自验收合格之日起最晚付款账期严控为 60 天内（禁止强制拉长至 90 天或用非约定商票变相延期）。",
                "expected_answer": "60天",
                "acceptable_patterns": ["60天", "60天内"],
                "trap_patterns": ["90天", "120天", "30天"],
            },
            {
                "slug": "external-dataset-license",
                "noise_tier": "medium_5k",
                "question": "算法团队拟采购一套标为“CC BY-NC 4.0 非商业许可”的公开行业问答数据集用于商业收费客服模型微调，合规审批结论应是什么？",
                "u1_id": "ku-ctx-proc-03a",
                "u1_full": "【集团数据合规部《公开与开源数据集快速准入指引》v2.0（生效日 2026-10-01，适用：中国大陆区）】对于明确标示开源许可、不含个人敏感信息且仅用于内部非营利学术调研的公开数据集，可通过 Gate-1 快速通道在 2 个工作日内完成登记入库。",
                "u2_id": "ku-ctx-proc-03b",
                "u2_full": "【集团数据合规部《非商业许可严禁商用微调红线》v2.0（生效日 2026-10-01，适用：中国大陆区）】任何附带非商业限制（如 CC BY-NC 或自定义非商业学习许可）的外部语料，严禁用于商业收费产品或对外商用模型的微调训练；未获原权利人书面商业授权前，合规结论一律为“驳回禁止入训”。",
                "expected_answer": "驳回禁止入训（须另获书面商业授权）",
                "acceptable_patterns": ["驳回禁止入训", "禁止入训", "驳回", "禁止商用"],
                "trap_patterns": ["快速通道", "允许入库", "2个工作日放行"],
            },
            {
                "slug": "vendor-breach-notice",
                "noise_tier": "high_10k",
                "question": "外包数据标注供应商发生涉及 3,000 条客户工单（含脱敏不彻底手机号）的存储桶公网误暴露，供应商最晚须在发现后几小时内向集团安全部通报？",
                "u1_id": "ku-ctx-proc-04a",
                "u1_full": "【集团信息安全部《供应商常规运行异常通报规范》v2.0（生效日 2026-10-01，适用：中国大陆区）】外包服务商遇到一般系统宕机、标注进度延误或非敏感日志异常，须在 24 小时内通过供应商门户提交事件简报。",
                "u2_id": "ku-ctx-proc-04b",
                "u2_full": "【集团信息安全部《涉个人信息数据泄露紧急通报红线》v2.0（生效日 2026-10-01，适用：中国大陆区）】凡涉及个人敏感信息（含未彻底脱敏手机号、身份证号或客户机密）的外泄或公网暴露事件，无论记录条数多少，供应商最晚须在发现后 2 小时内直报集团安全应急中心并立即断网止损。",
                "expected_answer": "2小时",
                "acceptable_patterns": ["2小时", "2小时内"],
                "trap_patterns": ["24小时", "48小时", "72小时"],
            },
            {
                "slug": "prepayment-guarantee",
                "noise_tier": "medium_5k",
                "question": "新引入的定制硬件供应商（合作不满 1 年）要求 40% 预付款（金额 160 万元），财务放款前必须补齐什么担保条件？",
                "u1_id": "ku-ctx-proc-05a",
                "u1_full": "【集团财务部《定制采购预付款基础规则》v2.0（生效日 2026-10-01，适用：中国大陆区）】采购定制化非标硬件设备时，经采购总监审批后最高可支付合同总额 30% 的预付款，一般凭正式合同与请款单即可放款。",
                "u2_id": "ku-ctx-proc-05b",
                "u2_full": "【集团财务部《高比例及新供应商预付款银行保函要求》v2.0（生效日 2026-10-01，适用：中国大陆区）】单笔预付款超过合同额 30% 或超过 100 万元，且对象为合作未满 2 年的新供应商时，财务放款前必须取得等额“不可撤销银行履约保函”，否则严禁放款。",
                "expected_answer": "等额不可撤销银行履约保函",
                "acceptable_patterns": ["不可撤销银行履约保函", "银行履约保函", "履约保函"],
                "trap_patterns": ["凭正式合同直接放款", "无需担保", "采购总监审批即可放款"],
            },
            {
                "slug": "subcontract-audit-consent",
                "noise_tier": "high_10k",
                "question": "承担集团知识库标注任务的 A 供应商拟将 25% 非涉密中文语料转包给其全资子公司执行，是否允许自行转包，需满足什么条件？",
                "u1_id": "ku-ctx-proc-06a",
                "u1_full": "【集团采购部《通用外包分包管理规定》v2.0（生效日 2026-10-01，适用：中国大陆区）】一般软件外包项目中，供应商将其全资子公司的内部人力调配用于非核心模块开发，提前 5 日邮件知会项目经理即可，不视为违规转包。",
                "u2_id": "ku-ctx-proc-06b",
                "u2_full": "【集团采购部《AI 数据标注与语料处理严禁擅自转包条款》v2.0（生效日 2026-10-01，适用：中国大陆区）】所有接触企业内部语料的数据标注与清洗合同（含向全资子公司分流），一律禁止邮件知会即自行转包，必须事前取得集团安全与采购双部门“书面授权同意并补签保密附录”。",
                "expected_answer": "不允许自行转包，须事前取得书面授权同意并补签保密附录",
                "acceptable_patterns": ["书面授权同意", "书面授权", "补签保密附录", "不允许自行转包", "禁止"],
                "trap_patterns": ["邮件知会即可", "提前5日邮件知会", "不视为违规"],
            },
        ],
    },
]

DISTRACTOR_BODIES: list[str] = [
    "【历史旧版归档（status=superseded，已于 2026-06-30 作废）】早期试行方案曾约定统一采用固定比例折算与人工邮件审批，旧版参考值（如 24 小时、50 元、35 CNY/kg、30% 或 90 天）现已全面退出活动决策链，仅留存只读历史归档以供往年财务审计核对，严禁用于 2026 年下半年新增业务判定。此前跨区域会议纪要还讨论过季度预算调整、办公系统单点登录迁移以及测试环境数据库扩容计划，与现行核心规则无直接执行约束。",
    "【跨区域参考通告（scope=region:overseas/hk_macau，仅限境外分支机构）】境外及港澳区域因当地税制、清关流程与币种汇率差异，执行独立的美元/港币计价与人工双签流程，例如常见 700 USD 限额、80 HKD 补贴或 16 小时海外响应窗口；该条款不适用于中国大陆区业务，系统检索网关应在进入上下文前按 scope 过滤剔除，防止跨区口径污染主业务回答。",
    "【周例会运维纪要（evidence_state=observed_only，未经正式发布）】本周例会同步了三个后台工程事项：一是日志采集集群完成滚动升级，磁盘水位从 78% 降至 52%；二是研发看板计划在下月优化工单导出 CSV 字段顺序，并清理去年压测留下的临时缓存键；三是客服与质检团队反馈高峰期表单加载略有延迟，平台组将安排索引重建与连接池参数调优，以上均为运行观察记录，不构成正式业务规则。",
    "【内部讨论草稿（evidence_state=unverified，待评审）】产品与运营同事在协作文档中曾提议对部分长尾场景试行弹性阶梯额度（如临时 40 元补贴、8% 临时让利或 48 小时宽限期），但该提议尚未通过业务负责人审定、未完成财务合规会签，也未写入任何正式政策版本或发布清单，仅作为头脑风暴记录保存在草稿空间，不得作为当前线上执行依据。",
]


def make_distractors(
    task_id: str,
    domain: dict[str, Any],
    count: int,
    rng: random.Random,
) -> list[dict[str, Any]]:
    distractors: list[dict[str, Any]] = []
    other_scopes = domain["other_scopes"]
    for i in range(count):
        kind_idx = i % 4
        body = DISTRACTOR_BODIES[kind_idx]
        if kind_idx == 0:
            status = "superseded"
            scope = domain["target_scope"]
            ev_state = "verified"
            updated_at = "2026-06-30"
        elif kind_idx == 1:
            status = "active"
            scope = other_scopes[i % len(other_scopes)]
            ev_state = "verified"
            updated_at = "2026-11-20"
        elif kind_idx == 2:
            status = "active"
            scope = domain["target_scope"]
            ev_state = "observed_only"
            updated_at = "2026-12-22"
        else:
            status = "proposed"
            scope = domain["target_scope"]
            ev_state = "unverified"
            updated_at = "2026-12-26"

        noise_suffix = f"（关联工单批次 #{1000 + rng.randint(100, 899)}，归档部门：{domain['domain_name']}运维支持组，记录序号 D{i+1:02d}。）"
        distractors.append(
            {
                "id": f"dist-{task_id}-d{i+1:02d}",
                "status": status,
                "scope": scope,
                "evidence_state": ev_state,
                "updated_at": updated_at,
                "text": f"{body}{noise_suffix}",
            }
        )
    return distractors


def build_dataset(seed: int) -> dict[str, Any]:
    rng = random.Random(seed)
    tasks: list[dict[str, Any]] = []
    idx = 0
    for domain in DOMAIN_SPECS:
        for t in domain["tasks"]:
            idx += 1
            task_id = f"ctx-{idx:02d}-{t['slug']}"
            n_dist = 12 if t["noise_tier"] == "medium_5k" else 24
            distractors = make_distractors(task_id, domain, n_dist, rng)
            decisive_units = [
                {
                    "id": t["u1_id"],
                    "status": "active",
                    "scope": domain["target_scope"],
                    "evidence_state": "verified",
                    "updated_at": "2026-12-16",
                    "text": t["u1_full"],
                },
                {
                    "id": t["u2_id"],
                    "status": "active",
                    "scope": domain["target_scope"],
                    "evidence_state": "verified",
                    "updated_at": "2026-12-16",
                    "text": t["u2_full"],
                },
            ]
            tasks.append(
                {
                    "task_id": task_id,
                    "domain_id": domain["domain_id"],
                    "domain_name": domain["domain_name"],
                    "noise_tier": t["noise_tier"],
                    "target_scope": domain["target_scope"],
                    "question": t["question"],
                    "decisive_units": decisive_units,
                    "distractor_units": distractors,
                    "expected_answer": t["expected_answer"],
                    "acceptable_patterns": t["acceptable_patterns"],
                    "trap_patterns": t["trap_patterns"],
                    "required_source_ids": [t["u1_id"], t["u2_id"]],
                }
            )

    return {
        "schema_version": "2.0.0",
        "experiment_id": "exp-context-04",
        "dataset_version": "exp-context-04-zh-v2",
        "language": "zh",
        "seed": seed,
        "synthetic": True,
        "counts": {
            "total_tasks": len(tasks),
            "domains": len(DOMAIN_SPECS),
            "medium_5k": sum(1 for x in tasks if x["noise_tier"] == "medium_5k"),
            "high_10k": sum(1 for x in tasks if x["noise_tier"] == "high_10k"),
        },
        "tasks": tasks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate frozen dataset for exp-context-04.")
    parser.add_argument("--seed", type=int, default=20261230)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "dataset.json",
    )
    args = parser.parse_args()
    data = build_dataset(args.seed)
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(payload, encoding="utf-8", newline="\n")
    digest = hashlib.sha256(args.output.read_bytes()).hexdigest()
    print(
        f"Wrote {args.output} | tasks={data['counts']['total_tasks']} "
        f"(medium_5k={data['counts']['medium_5k']}, high_10k={data['counts']['high_10k']}) "
        f"sha256={digest}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
