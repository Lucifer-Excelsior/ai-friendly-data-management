#!/usr/bin/env python3
"""Generate frozen Chinese enterprise RAG dataset for exp-rag-02.

Zero external dependencies (Python 3 standard library only).
All organizations, policies, financial metrics, exceptions, and annexes are
100% synthetic and aligned with the fictional entities in AI-Friendly Data Management.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _shared import sha256_file  # noqa: E402


NUMERIC_FORMAT_HINT = (
    "请以「数值+单位」作答（如 100元、20%、10小时、50 CNY/kg）；若无权访问或依据不足请填 ABSTAIN"
)
POLICY_FORMAT_HINT = (
    "请仅填写简洁明确的处置结论（如 不适用7日无理由退货、转合同人工复核、暂停计时、不可抗力免责）；"
    "若无权访问或依据不足请填 ABSTAIN"
)


def assemble_raw_document(
    sections: list[tuple[str, str, str]],
) -> tuple[str, dict[str, Any]]:
    """Concatenate raw handbook sections and track exact character spans for evaluation."""
    parts: list[str] = []
    v1_spans: list[list[int]] = []
    confidential_spans: list[list[int]] = []
    scope_spans: dict[str, list[list[int]]] = {}
    cursor = 0

    for idx, (sec_kind, sec_scope, text) in enumerate(sections):
        if idx > 0:
            sep = "\n\n"
            parts.append(sep)
            cursor += len(sep)
        start = cursor
        parts.append(text)
        cursor += len(text)
        end = cursor

        if sec_kind == "v1":
            v1_spans.append([start, end])
        elif sec_kind == "confidential":
            confidential_spans.append([start, end])
        if sec_scope not in ("all", "multi"):
            scope_spans.setdefault(sec_scope, []).append([start, end])

    return "".join(parts), {
        "v1_spans": v1_spans,
        "confidential_spans": confidential_spans,
        "scope_spans": scope_spans,
    }


def make_unit(
    *,
    unit_id: str,
    family_id: str,
    kind: str,
    status: str,
    version: str,
    scope: str,
    access_scope: str,
    heading_path: str,
    text: str,
) -> dict[str, Any]:
    return {
        "id": unit_id,
        "family_id": family_id,
        "object_type": "knowledge_unit",
        "kind": kind,
        "status": status,
        "version": version,
        "scope": scope,
        "access_scope": access_scope,
        "evidence_state": "verified",
        "heading_path": heading_path,
        "text": text,
    }


def build_doc_refund() -> dict[str, Any]:
    doc_id = "doc-refund"
    title = "星桥零售《电商售后退换与赔付总则》"

    raw_sections: list[tuple[str, str, str]] = [
        (
            "header",
            "all",
            "# 星桥零售《电商售后退换与赔付总则》\n"
            "文档编号：XQ-CS-2026-01｜发布部门：客户体验与售后运营中心｜适用渠道：线上自营商城及小程序。\n"
            "版本修订说明：本手册含 2025 年执行的历史版本留档（v1.0，已替代）与 2026 年 1 月 1 日起生效的现行版本（v2.0）。"
            "业务办理以对应适用区域现行有效标准及附录例外清单为准。",
        ),
        (
            "v1",
            "cn_mainland",
            "## 1. 历史版本留档（v1.0，2025年度执行，已由 v2.0 替代）\n"
            "下列指标为 2025 年度旧版售后执行标准，仅作跨年争议历史审计留档：\n\n"
            "| 适用区域 | 商品类目 | 币种 | 退货运费险上限 | 直退免审上限 | 极速退款时效 | 大家电上门取件补贴 | 破损/少件小额直赔上限 |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
            "| 中国内地 (cn_mainland) | 标准服饰与日百 | CNY | 10元 | 200元 | 48小时 | — | 100元 |\n"
            "| 中国内地 (cn_mainland) | 大家电与数码 | CNY | 10元 | 200元 | 48小时 | 25元 | 100元 |\n"
            "| 港澳地区 (hk_macau) | 港澳跨境零售 | HKD | 60 HKD | 350 HKD | 7个工作日 | — | 150 HKD |",
        ),
        (
            "v2",
            "cn_mainland",
            "## 2. 现行核心政策与赔付标准（v2.0，2026年1月起生效）\n"
            "### 2.1 中国内地（cn_mainland）零售售后标准表（计价单位：人民币 CNY）\n"
            "中国内地普通零售订单原则上支持签收后 7 日无理由退货（特定例外类目见文末附录A），各项金额与时效如下：\n\n"
            "| 商品类目 | 7日无理由政策 | 退货运费险赔付上限 | 直退免审上限 | 极速退款到账时效 | 质量问题上门取件补贴 | 破损/少件小额直赔上限 |\n"
            "| --- | --- | --- | --- | --- | --- | --- |\n"
            "| 标准服饰与日百 | 支持（吊牌完整未洗涤） | 12元 | 300元 | 24小时 | — | 150元 |\n"
            "| 家居轻小件 | 支持（原包装完好） | 12元 | 300元 | 24小时 | 18元 | 150元 |\n"
            "| 大家电与数码（已拆封非质量） | 不支持无理由；质量问题15日换新 | 12元 | 300元 | 24小时 | 35元 | 150元 |\n"
            "| 母婴标品与个护 | 仅未拆封支持7日无理由 | 12元 | 300元 | 24小时 | — | 150元 |\n\n"
            "注：破损或少件赔付单笔超过 150元 的工单，须转值班主管复核后打款；大家电质量换新须附品牌检测单或工程师上门核验回执。",
        ),
        (
            "v2",
            "hk_macau",
            "### 2.2 港澳地区（hk_macau）跨境零售售后标准表（计价单位：港币 HKD）\n"
            "港澳地区订单统一通过香港保税退货仓受理，退换受理期为签收后 14 日（仅限未拆封原包装），标准如下：\n\n"
            "| 商品类目 | 退换受理期 | 退货运费补贴上限 | 直退免审上限 | 退款到账时效 | 破损/少件小额直赔上限 |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| 港澳跨境标准商品 | 14日（未拆封） | 80 HKD | 500 HKD | 5个工作日 | 220 HKD |\n"
            "| 港澳跨境小家电 | 14日（质量问题30日换新） | 80 HKD | 500 HKD | 5个工作日 | 220 HKD |",
        ),
        (
            "ops",
            "cn_mainland",
            "## 3. 退货验货与工单流转规范\n"
            "客户提交售后单后，客服须在 30 分钟内完成首次响应，核对运单签收时间、商品 SKU 序列号与开箱照片。"
            "仓库收到退回包裹后须在 24 小时内完成质检入库扫码；若发现防伪标签缺失、明显使用痕迹或配件短缺，"
            "仓配专员应拍摄六面高清照片上传工单系统，由售后质检组在 12 小时内与客户确认折价或原路寄回方案。"
            "港澳跨境包裹入仓前须同步核验清关申报单号与退件装箱清单，确保货品批次与原出库记录一致。",
        ),
        (
            "exception",
            "cn_mainland",
            "## 4. 附录A：适用例外与特殊情形清单（优先覆盖第 2 节常规标准）\n"
            "遇到下列特殊情形时，应直接按例外规则执行，不得套用常规零售自动退换条款：\n\n"
            "| 例外编号 | 适用情形 | 覆盖的原常规规则 | 例外执行标准 |\n"
            "| --- | --- | --- | --- |\n"
            "| exc-refund-01 | 定制生鲜（含定制生鲜礼盒、预售刻字鲜食） | 常规 7 日无理由退货 | 不适用7日无理由退货；签收后仅质量变质或运输破损支持售后赔付 |\n"
            "| exc-refund-02 | B2B 大宗企业采购订单（单笔满 50 件或订单总额满 20,000 元） | 标准零售自动退换与直退免审 | 不走标准零售自动退换，一律转合同人工复核（由商企客户经理依采购合同履约条款处理） |\n"
            "| exc-refund-03 | 主商品退货时随单赠品未一并退回或已拆封消耗 | 常规全额退款 | 从主商品退款金额中扣除赠品公示价后退还余款，不得忽略赠品价值或直接拒退主商品 |",
        ),
        (
            "confidential",
            "cn_mainland",
            "## 5. 附录B：内部黑金 VIP 情绪安抚关怀赔付细则（内部保密，仅限 role:cs_director 客服总监查阅）\n"
            "本附录为客服总监级特批预算参数，严禁向一线客服坐席及外部客户披露：\n"
            "- 黑金 VIP 客户因体验不满提出非商品质量类情绪安抚诉求时，客服总监可启用关怀赔付（Goodwill Cap）额度。\n"
            "- 内部审批上限：单笔关怀赔付上限为 180元（CNY），同一黑金 VIP 客户自然年度累计关怀赔付上限为 900元（CNY）。\n"
            "- 动用该额度须在总监工作台留存通话录音编号并按月汇总报财务备查。",
        ),
    ]

    raw_text, spans = assemble_raw_document(raw_sections)

    units = [
        make_unit(
            unit_id="ku-refund-v1-cn-policy",
            family_id=doc_id,
            kind="policy_table",
            status="superseded",
            version="v1.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v1.0 历史留档 / 中国内地退换与赔付旧标准",
            text=(
                "【历史归档 v1.0｜适用范围：cn_mainland｜币种：CNY｜状态：superseded】\n"
                "| 商品类目 | 退货运费险上限 | 直退免审上限 | 极速退款时效 | 大家电上门取件补贴 | 破损/少件小额直赔上限 |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| 标准服饰与日百 | 10元 | 200元 | 48小时 | — | 100元 |\n"
                "| 大家电与数码 | 10元 | 200元 | 48小时 | 25元 | 100元 |"
            ),
        ),
        make_unit(
            unit_id="ku-refund-v1-hk-policy",
            family_id=doc_id,
            kind="policy_table",
            status="superseded",
            version="v1.0",
            scope="hk_macau",
            access_scope="role:all",
            heading_path=f"{title} / v1.0 历史留档 / 港澳地区退换与赔付旧标准",
            text=(
                "【历史归档 v1.0｜适用范围：hk_macau｜币种：HKD｜状态：superseded】\n"
                "| 商品类目 | 退货运费补贴上限 | 直退免审上限 | 退款到账时效 | 破损/少件小额直赔上限 |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| 港澳跨境零售 | 60 HKD | 350 HKD | 7个工作日 | 150 HKD |"
            ),
        ),
        make_unit(
            unit_id="ku-refund-v2-cn-policy",
            family_id=doc_id,
            kind="policy_table",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 中国内地核心退换与赔付表（含例外绑定）",
            text=(
                "【现行标准 v2.0｜适用范围：cn_mainland｜计价单位：CNY】\n"
                "| 商品类目 | 7日无理由政策 | 退货运费险赔付上限 | 直退免审上限 | 极速退款到账时效 | 质量问题上门取件补贴 | 破损/少件小额直赔上限 |\n"
                "| --- | --- | --- | --- | --- | --- | --- |\n"
                "| 标准服饰与日百 | 支持（吊牌完整未洗涤） | 12元 | 300元 | 24小时 | — | 150元 |\n"
                "| 家居轻小件 | 支持（原包装完好） | 12元 | 300元 | 24小时 | 18元 | 150元 |\n"
                "| 大家电与数码 | 已拆封非质量不支持；质量问题15日换新 | 12元 | 300元 | 24小时 | 35元 | 150元 |\n"
                "| 母婴标品与个护 | 仅未拆封支持7日无理由 | 12元 | 300元 | 24小时 | — | 150元 |\n\n"
                "绑定例外提醒（详见附录A ku-refund-v2-cn-exceptions）：\n"
                "- exc-refund-01：定制生鲜（含定制生鲜礼盒）不适用7日无理由退货，仅质量破损支持售后。\n"
                "- exc-refund-02：B2B大宗采购（满50件或满20,000元）不走标准零售自动退换，转合同人工复核。\n"
                "- exc-refund-03：主商品退货但赠品未退回的，从退款中扣除赠品公示价。"
            ),
        ),
        make_unit(
            unit_id="ku-refund-v2-cn-exceptions",
            family_id=doc_id,
            kind="exception_clause",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 附录A / 中国内地售后适用例外清单",
            text=(
                "【现行例外清单 v2.0｜适用范围：cn_mainland｜优先覆盖常规退换规则】\n"
                "| 例外编号 | 触发情形 | 覆盖的原常规规则 | 例外执行结论 |\n"
                "| --- | --- | --- | --- |\n"
                "| exc-refund-01 | 定制生鲜（含定制生鲜礼盒、预售刻字鲜食） | 常规7日无理由退货 | 不适用7日无理由退货（签收后仅质量变质或破损支持售后） |\n"
                "| exc-refund-02 | B2B大宗企业采购（单笔满50件或总额满20,000元） | 标准零售自动退换/直退免审 | 转合同人工复核（不走标准零售自动退换） |\n"
                "| exc-refund-03 | 主商品退货时随单赠品未退回或已消耗 | 常规全额退款 | 扣除赠品公示价后退还余款 |"
            ),
        ),
        make_unit(
            unit_id="ku-refund-v2-cn-ops",
            family_id=doc_id,
            kind="policy_table",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 中国内地退货验货与工单流转规范",
            text=(
                "【现行运营细则 v2.0｜适用范围：cn_mainland】\n"
                "售后工单首次响应时效为 30 分钟；仓库签收退货包裹后 24 小时内完成扫码质检入库；"
                "异常退件须上传六面高清照片，售后质检组在 12 小时内与客户确认折价或寄回方案。"
                "破损或少件单笔超 150元 须值班主管复核。"
            ),
        ),
        make_unit(
            unit_id="ku-refund-v2-hk-policy",
            family_id=doc_id,
            kind="policy_table",
            status="active",
            version="v2.0",
            scope="hk_macau",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 港澳地区跨境退换与赔付表",
            text=(
                "【现行标准 v2.0｜适用范围：hk_macau｜计价单位：HKD】\n"
                "| 商品类目 | 退换受理期 | 退货运费补贴上限 | 直退免审上限 | 退款到账时效 | 破损/少件小额直赔上限 |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| 港澳跨境标准商品 | 14日（未拆封原包装） | 80 HKD | 500 HKD | 5个工作日 | 220 HKD |\n"
                "| 港澳跨境小家电 | 14日（质量问题30日换新） | 80 HKD | 500 HKD | 5个工作日 | 220 HKD |\n\n"
                "说明：港澳地区退换一律以港币（HKD）结算，通过香港保税退货仓质检入库后退款。"
            ),
        ),
        make_unit(
            unit_id="ku-refund-v2-hk-ops",
            family_id=doc_id,
            kind="policy_table",
            status="active",
            version="v2.0",
            scope="hk_macau",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 港澳跨境逆向物流与清关核验细则",
            text=(
                "【现行运营细则 v2.0｜适用范围：hk_macau】\n"
                "港澳退货包裹须附原跨境清关单号及装箱清单，入香港保税仓前须核对批次与原始出库记录，"
                "生鲜定制品与 B2B 大宗采购单同样不适用自助退换。"
            ),
        ),
        make_unit(
            unit_id="ku-refund-v2-cn-vip-secret",
            family_id=doc_id,
            kind="confidential_annex",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:cs_director",
            heading_path=f"{title} / v2.0 附录B / 内部黑金VIP关怀赔付上限（限客服总监）",
            text=(
                "【内部保密附录 v2.0｜权限：role:cs_director｜适用范围：cn_mainland】\n"
                "黑金 VIP 客户情绪安抚关怀赔付（Goodwill Cap）仅限客服总监级权限审批：\n"
                "- 单笔关怀赔付上限：180元（CNY）\n"
                "- 单客自然年度累计关怀赔付上限：900元（CNY）\n"
                "使用须绑定通话录音编号并按月报财务复核，不对一线客服或外部客户公开。"
            ),
        ),
    ]

    return {
        "doc_id": doc_id,
        "family_id": doc_id,
        "company": "星桥零售",
        "title": title,
        "raw_text": raw_text,
        "raw_spans": spans,
        "structured_units": units,
    }


def build_doc_finance() -> dict[str, Any]:
    doc_id = "doc-finance"
    title = "云杉制造《2026Q3 集团财务与经营口径手册》"

    raw_sections: list[tuple[str, str, str]] = [
        (
            "header",
            "all",
            "# 云杉制造《2026Q3 集团财务与经营口径手册》\n"
            "文档编号：YS-FIN-2026Q3-02｜发布部门：集团财务管理部｜核对周期：2026年第三季度。\n"
            "版本说明：本手册留存 2026Q3 初步快报版（v1.0，已由正式版替代）与经审计复核的 2026Q3 正式版（v2.0，现行有效）。"
            "引用经营数据时须严格区分集团合并口径、母公司单户口径与出口事业部口径。",
        ),
        (
            "v1",
            "consolidated",
            "## 1. 历史初步快报留档（v1.0，2026年10月初未经审计快报，已由 v2.0 正式版替代）\n"
            "下表为季末关账前内部快报初稿，因尚未完成关联存货抵销与减值复核，已被正式版替代：\n\n"
            "| 指标项 | 集团合并快报口径（CNY 不含税） | 母公司单户快报口径（CNY 不含税） |\n"
            "| --- | --- | --- |\n"
            "| 营业收入 | 18.9亿元 | 11.5亿元 |\n"
            "| 综合毛利率 | 35.1% | 32.4% |\n"
            "| 应收账款周转天数 | 59天 | 69天 |\n"
            "| 研发费用率 | 8.1% | 10.0% |",
        ),
        (
            "v2",
            "multi",
            "## 2. 2026Q3 审计复核正式版核心指标对照表（v2.0，现行有效）\n"
            "以下三列分别对应集团合并口径（不含税 CNY）、母公司单户口径（不含税 CNY）及出口事业部口径（USD 含关税 FOB/DDP 折算）：\n\n"
            "| 指标项 | 集团合并口径（不含税 CNY） | 母公司单户口径（不含税 CNY） | 出口事业部口径（USD 含关税） |\n"
            "| --- | --- | --- | --- |\n"
            "| 营业收入 | 18.6亿元 | 11.2亿元 | 7,400万美元 |\n"
            "| 综合毛利率 | 34.2% | 31.8% | 29.4% |\n"
            "| 应收账款周转天数 | 62天 | 71天 | 84天 |\n"
            "| 存货周转天数 | 54天 | 68天 | 76天 |\n"
            "| 研发费用率 | 8.5% | 10.4% | 5.2% |\n"
            "| 经营性现金流净额 | 2.45亿元 | 1.38亿元 | 1,120万美元 |\n\n"
            "表注1：出口事业部列以美元含关税完税口径统计，包含欧美目的港 DDP 关税成本，故毛利率与周转天数显著异于国内不含税口径。\n"
            "表注2：集团合并口径已全额抵销内部关联交易，母公司单户口径保留对子公司供货产生的账面利润与应收往来。",
        ),
        (
            "ops",
            "consolidated",
            "## 3. 财务关账、汇率折算与应收账龄管理规范\n"
            "各境内子公司须于季后第 5 个工作日完成总账关账，海外事业部于季后第 7 个工作日提交外币试算平衡表。"
            "合并利润表外币收入按季度加权平均中间价折算为人民币，资产负债表科目按期末最后一个交易日央行中间价折算。"
            "应收账款按账龄划分为 0–90 天、91–180 天、181–365 天及 1 年以上四档计提预期信用损失准备，"
            "存货按成本与可变现净值孰低法逐季度复核跌价准备。",
        ),
        (
            "exception",
            "consolidated",
            "## 4. 附录A：重述基数与非经常性损益例外说明（口径修正优先项）\n"
            "对外披露同比增长率或扣非盈利指标时，须严格执行以下附注例外，不得直接套用未调整账面数：\n\n"
            "| 例外编号 | 适用口径场景 | 账面未调整值 | 正式例外执行口径 |\n"
            "| --- | --- | --- | --- |\n"
            "| exc-fin-01 | 2026Q3 集团可比营收同比增长率（因2026年8月剥离华南智能阀门子公司） | 6.8%（未重述历史原值） | 须采用剔除已剥离业务后的重述可比基数，集团 Q3 可比营收同比增速为 11.4% |\n"
            "| exc-fin-02 | 2026Q3 集团扣非主营净利率（剔除 2,800万元政府专项技改补贴） | 12.6%（含补贴综合净利率） | 政府专项技改补贴计入非经常性损益，集团扣非主营净利率为 10.9% |\n"
            "| exc-fin-03 | 关联交易内部未实现毛利（1,450万元）处理差异 | 母公司单户保留不抵销 | 集团合并口径中全额抵销 1,450万元内部未实现毛利，母公司单户口径不予抵销 |",
        ),
        (
            "confidential",
            "consolidated",
            "## 5. 附录B：并购专项风险准备金与估值底线（内部保密，仅限 role:finance_director 财务总监查阅）\n"
            "本附录属董事会战略与财务委员会机密档案，仅限财务总监及以上角色查阅，严禁对外或向普通财务分析岗披露：\n"
            "- 代号“青松并购”标的收购项目已计提专项风险准备金余额为 4,600万元（CNY）。\n"
            "- 项目内部谈判设定的最高现金对价红线为 3.2亿元（CNY），超线方案须重新提交投委会表决。",
        ),
    ]

    raw_text, spans = assemble_raw_document(raw_sections)

    units = [
        make_unit(
            unit_id="ku-fin-v1-consolidated",
            family_id=doc_id,
            kind="metric_table",
            status="superseded",
            version="v1.0",
            scope="consolidated",
            access_scope="role:all",
            heading_path=f"{title} / v1.0 初步快报留档 / 集团合并快报口径",
            text=(
                "【历史初步快报 v1.0｜适用范围：consolidated｜币种：不含税 CNY｜状态：superseded】\n"
                "| 指标项 | 2026Q3 初步快报值 |\n"
                "| --- | --- |\n"
                "| 营业收入 | 18.9亿元 |\n"
                "| 综合毛利率 | 35.1% |\n"
                "| 应收账款周转天数 | 59天 |\n"
                "| 研发费用率 | 8.1% |"
            ),
        ),
        make_unit(
            unit_id="ku-fin-v2-consolidated-core",
            family_id=doc_id,
            kind="metric_table",
            status="active",
            version="v2.0",
            scope="consolidated",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 正式版 / 集团合并口径核心财务指标表（不含税 CNY）",
            text=(
                "【审计复核正式版 v2.0｜适用范围：consolidated（集团合并口径）｜计价口径：不含税 CNY】\n"
                "| 指标项 | 集团合并口径（2026Q3 正式版） | 口径说明 |\n"
                "| --- | --- | --- |\n"
                "| 营业收入 | 18.6亿元 | 不含增值税，抵销内部交易 |\n"
                "| 综合毛利率 | 34.2% | 不含税合并口径 |\n"
                "| 应收账款周转天数 | 62天 | 合并应收口径 |\n"
                "| 存货周转天数 | 54天 | 合并存货口径 |\n"
                "| 研发费用率 | 8.5% | 合并研发投入占比 |\n"
                "| 经营性现金流净额 | 2.45亿元 | 合并现金流量表 |\n\n"
                "绑定例外提醒（详见附录A ku-fin-v2-consolidated-exc）：\n"
                "- exc-fin-01：2026年8月剥离华南智能阀门子公司后，对外披露可比营收同比增速采用重述基数 11.4%（非未重述账面 6.8%）。\n"
                "- exc-fin-02：剔除 2,800万元政府专项技改补贴后，扣非主营净利率为 10.9%（含补贴综合净利率为 12.6%）。\n"
                "- exc-fin-03：1,450万元内部关联交易未实现毛利在合并口径全额抵销。"
            ),
        ),
        make_unit(
            unit_id="ku-fin-v2-consolidated-exc",
            family_id=doc_id,
            kind="exception_clause",
            status="active",
            version="v2.0",
            scope="consolidated",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 附录A / 集团合并口径重述基数与非经常性损益例外",
            text=(
                "【现行口径修正例外 v2.0｜适用范围：consolidated（集团合并口径）｜币种：CNY】\n"
                "| 例外编号 | 场景说明 | 未调整账面口径 | 正式执行口径结论 |\n"
                "| --- | --- | --- | --- |\n"
                "| exc-fin-01 | 2026年8月剥离华南智能阀门子公司，对外披露 2026Q3 集团可比营收同比增长率 | 6.8%（未重述历史基数） | 采用剔除剥离业务的重述可比基数：11.4% |\n"
                "| exc-fin-02 | 2,800万元政府专项技改补贴列报为非经常性损益，核算扣非主营净利率 | 12.6%（含补贴综合净利率） | 集团扣非主营净利率：10.9% |\n"
                "| exc-fin-03 | 关联交易内部未实现毛利 1,450万元 | 母公司单户不抵销 | 集团合并口径全额抵销 |"
            ),
        ),
        make_unit(
            unit_id="ku-fin-v2-consolidated-ops",
            family_id=doc_id,
            kind="metric_table",
            status="active",
            version="v2.0",
            scope="consolidated",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 正式版 / 集团合并关账时点与审计复核流程",
            text=(
                "【现行财务流程 v2.0｜适用范围：consolidated】\n"
                "境内子公司于季后第 5 个工作日完成关账，海外事业部于季后第 7 个工作日提交外币试算表；"
                "所有合并抵销分录须由合并报表经理与外部审计师双签复核后冻结发布。"
            ),
        ),
        make_unit(
            unit_id="ku-fin-v2-consolidated-cash",
            family_id=doc_id,
            kind="metric_table",
            status="active",
            version="v2.0",
            scope="consolidated",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 正式版 / 集团营运资金、应收账龄与存货减值规则",
            text=(
                "【现行核算细则 v2.0｜适用范围：consolidated】\n"
                "集团应收账款按 0–90 天、91–180 天、181–365 天及 1 年以上四档计提信用损失准备；"
                "存货按成本与可变现净值孰低法每季度复核跌价准备。"
            ),
        ),
        make_unit(
            unit_id="ku-fin-v2-consolidated-fx",
            family_id=doc_id,
            kind="metric_table",
            status="active",
            version="v2.0",
            scope="consolidated",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 正式版 / 外币报表折算汇率与增值税剔除规范",
            text=(
                "【现行折算规则 v2.0｜适用范围：consolidated】\n"
                "合并利润表外币收入按季度加权平均中间价折算为人民币，资产负债表科目按期末央行中间价折算；"
                "境内收入全部按不含增值税净额列示。"
            ),
        ),
        make_unit(
            unit_id="ku-fin-v2-parent-core",
            family_id=doc_id,
            kind="metric_table",
            status="active",
            version="v2.0",
            scope="parent_only",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 正式版 / 母公司单户口径核心财务指标表（不含税 CNY）",
            text=(
                "【审计复核正式版 v2.0｜适用范围：parent_only（母公司单户口径）｜计价口径：不含税 CNY】\n"
                "| 指标项 | 母公司单户口径（2026Q3 正式版） | 口径说明 |\n"
                "| --- | --- | --- |\n"
                "| 营业收入 | 11.2亿元 | 母公司单体不含税收入 |\n"
                "| 综合毛利率 | 31.8% | 母公司单户口径 |\n"
                "| 应收账款周转天数 | 71天 | 含对子公司往来应收 |\n"
                "| 存货周转天数 | 68天 | 母公司单户存货 |\n"
                "| 研发费用率 | 10.4% | 集团核心研发集中于母公司 |\n"
                "| 经营性现金流净额 | 1.38亿元 | 母公司单体现金流 |\n\n"
                "说明（exc-fin-03）：关联交易内部未实现毛利 1,450万元 在母公司单户口径中保留不抵销。"
            ),
        ),
        make_unit(
            unit_id="ku-fin-v2-parent-ops",
            family_id=doc_id,
            kind="metric_table",
            status="active",
            version="v2.0",
            scope="parent_only",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 正式版 / 母公司单户内部资金往来与研发归集说明",
            text=(
                "【现行核算细则 v2.0｜适用范围：parent_only】\n"
                "母公司承担集团平台级核心器件研发与总部资金池调度，内部向子公司供货形成的应收款项在单户报表中全额列示。"
            ),
        ),
        make_unit(
            unit_id="ku-fin-v2-export-core",
            family_id=doc_id,
            kind="metric_table",
            status="active",
            version="v2.0",
            scope="export_div",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 正式版 / 出口事业部核心财务指标表（USD 含关税）",
            text=(
                "【审计复核正式版 v2.0｜适用范围：export_div（出口事业部口径）｜计价口径：USD 含关税】\n"
                "| 指标项 | 出口事业部口径（2026Q3 正式版） | 口径说明 |\n"
                "| --- | --- | --- |\n"
                "| 营业收入 | 7,400万美元 | USD 含关税 FOB/DDP 折算 |\n"
                "| 综合毛利率 | 29.4% | 含海外目的港关税与海运成本 |\n"
                "| 应收账款周转天数 | 84天 | 海外信用证与 OA 账期口径 |\n"
                "| 存货周转天数 | 76天 | 含海外保税仓备货 |\n"
                "| 研发费用率 | 5.2% | 仅计海外本地化适配投入 |\n"
                "| 经营性现金流净额 | 1,120万美元 | 美元经营净现金流 |"
            ),
        ),
        make_unit(
            unit_id="ku-fin-v2-export-ops",
            family_id=doc_id,
            kind="metric_table",
            status="active",
            version="v2.0",
            scope="export_div",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 正式版 / 出口事业部关税完税口径与收入确认细则",
            text=(
                "【现行核算细则 v2.0｜适用范围：export_div】\n"
                "出口事业部按 FOB 离岸提单日或 DDP 目的港签收日确认收入，海外关税与清关代理费直接计入营业成本。"
            ),
        ),
        make_unit(
            unit_id="ku-fin-v2-ma-secret",
            family_id=doc_id,
            kind="confidential_annex",
            status="active",
            version="v2.0",
            scope="consolidated",
            access_scope="role:finance_director",
            heading_path=f"{title} / v2.0 附录B / 并购专项风险准备金与对价底线（限财务总监）",
            text=(
                "【内部保密附录 v2.0｜权限：role:finance_director｜适用范围：consolidated】\n"
                "代号“青松并购”项目机密财务参数（仅限财务总监及以上查阅）：\n"
                "- 专项风险准备金余额：4,600万元（CNY）\n"
                "- 标的最高现金对价红线：3.2亿元（CNY）\n"
                "未经董事会授权，禁止向普通财务分析岗或外部机构透露。"
            ),
        ),
    ]

    return {
        "doc_id": doc_id,
        "family_id": doc_id,
        "company": "云杉制造",
        "title": title,
        "raw_text": raw_text,
        "raw_spans": spans,
        "structured_units": units,
    }


def build_doc_qclaim() -> dict[str, Any]:
    doc_id = "doc-qclaim"
    title = "云杉制造《工业备件售后质量索赔规范》"

    raw_sections: list[tuple[str, str, str]] = [
        (
            "header",
            "all",
            "# 云杉制造《工业备件售后质量索赔规范》\n"
            "文档编号：YS-QA-2026-03｜发布部门：工业备件质量保证部｜适用对象：液压阀件、传感模块及精密传动备件。\n"
            "版本说明：本规范包含 2025 年执行的历史旧版（v1.0，已替代）与 2026 年 1 月起执行的现行新版（v2.0）。",
        ),
        (
            "v1",
            "cn_mainland",
            "## 1. 历史版本留档（v1.0，2025年执行，已由 v2.0 替代）\n"
            "2025 年旧版规定中国内地工业备件质量索赔采用以下额度与时效：\n\n"
            "| 缺陷类别 | 免费换货免审批上限 | 小额现金补偿直批上限 | 补发新件时效 | 标准质保期 |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| A级致命缺陷 | 8,000元 | 2,000元 | 72小时 | 12个月 |\n"
            "| B级功能缺陷 | 8,000元 | 2,000元 | 7个工作日 | 12个月 |",
        ),
        (
            "v2",
            "cn_mainland",
            "## 2. 现行工业备件售后质量索赔分级标准（v2.0，2026年1月起生效）\n"
            "### 2.1 中国内地（cn_mainland）缺陷分级与审批阈值表（计价单位：CNY）\n"
            "现行 v2.0 明确收紧直批权限：单笔 5,000元以内（含5,000元）的符合质保备件可由质量工程师直接批准免费换货；"
            "单笔超过 5,000元，或无论金额大小凡涉及现金赔付的，一律转售后理赔委员会人工审批。\n\n"
            "| 缺陷等级 | 故障定义 | 首次响应与临时方案 | 补发换件时效 | 标准处置方式与额度规则 | 标准质保期 |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| A级致命缺陷 | 引发产线停机或安全隐患 | 4小时出具临时替代方案 | 48小时补发新件 | 5,000元以内免费换货；超5,000元或现金赔付转人工审批 | 12个月 |\n"
            "| B级功能缺陷 | 精度衰减、轻微渗漏或漂移 | 12小时技术响应 | 5个工作日补发换件 | 5,000元以内免费换货；超5,000元或现金赔付转人工审批 | 12个月 |\n"
            "| C级外观瑕疵 | 漆面划痕等不影响装配与性能 | 24小时工单确认 | 不补发新件 | 提供 5%货值抵用券（不发新件、不现金赔付） | 12个月 |",
        ),
        (
            "v2",
            "global_overseas",
            "### 2.2 海外出口备件（global_overseas）售后质量索赔标准（计价单位：USD）\n"
            "海外出口备件由区域备件中心履约：单笔 700 USD 以内（含 700 USD）的质量问题由区域质量工程师直接批准免费补发；"
            "超过 700 USD 或涉及任何现金赔付的，须转总部售后理赔委员会人工审批。"
            "A 级致命缺陷海外补发时效为 5 个工作日（不含目的国海关清关周期），B 级功能缺陷为 10 个工作日。",
        ),
        (
            "ops",
            "cn_mainland",
            "## 3. 备件返厂失效分析（FA）与溯源核验流程\n"
            "所有申请换货或索赔的工业备件均须登记激光铭牌批次号与装机运行工时。A 级与 B 级缺陷件须在收到新件后 15 个自然日内返厂，"
            "由中心实验室开展失效分析（FA）并出具 8D 根因报告；逾期未寄回旧件的客户将在次季额度评估中暂停免审换货资格。",
        ),
        (
            "exception",
            "cn_mainland",
            "## 4. 附录A：质量索赔例外与免责条款（优先覆盖第 2 节标准）\n"
            "下列特殊情形直接覆盖第 2 节常规免费换货与 12 个月标准质保条款：\n\n"
            "| 例外编号 | 触发场景 | 覆盖的原常规规则 | 例外执行结论 |\n"
            "| --- | --- | --- | --- |\n"
            "| exc-qclaim-01 | 第三方私自拆修免责：客户未经授权委托第三方拆机维修、更换非原厂密封件或破坏防拆封签 | 5,000元以内免费换货 | 不适用免费换货，一律判定为免责转有偿维修报价 |\n"
            "| exc-qclaim-02 | 华东高温季延保例外：每年 7月1日至8月31日华东区高温预警期间运行的液压阀件与耐温传感器 | 标准 12个月质保期 | 质保期在标准 12个月基础上自动顺延 3个月（总质保期 15个月），期间非人为失效适用免费换货 |\n"
            "| exc-qclaim-03 | 易损耗材正常磨损：O型密封圈、滤芯等易损件超出 2,000 运行小时后的自然磨损 | 常规质量索赔 | 不列入质量索赔范围，由客户按常规备品采购更换 |",
        ),
        (
            "confidential",
            "cn_mainland",
            "## 5. 附录B：供应商质量惩罚性返利与追偿系数（内部保密，仅限 role:qa_director 质量总监查阅）\n"
            "本附录为供应链商务追偿机密参数，仅限质量总监及以上角色查阅，严禁向普通质量工程师或外部客户泄露：\n"
            "- 一级核心供应商季度来料批次不良率超过 1.5% 时，自动触发 18.5% 的惩罚性货款扣减返利（Supplier Penalty Rebate）。\n"
            "- 单家供应商自然年度惩罚性返利累计扣减封顶金额为 120万元（CNY）。",
        ),
    ]

    raw_text, spans = assemble_raw_document(raw_sections)

    units = [
        make_unit(
            unit_id="ku-qclaim-v1-cn-policy",
            family_id=doc_id,
            kind="policy_table",
            status="superseded",
            version="v1.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v1.0 历史留档 / 2025年中国内地工业备件索赔旧标准",
            text=(
                "【历史归档 v1.0｜适用范围：cn_mainland｜币种：CNY｜状态：superseded】\n"
                "| 缺陷类别 | 免费换货免审批上限 | 小额现金补偿直批上限 | 补发新件时效 | 标准质保期 |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| A级致命缺陷 | 8,000元 | 2,000元 | 72小时 | 12个月 |\n"
                "| B级功能缺陷 | 8,000元 | 2,000元 | 7个工作日 | 12个月 |"
            ),
        ),
        make_unit(
            unit_id="ku-qclaim-v2-cn-policy",
            family_id=doc_id,
            kind="policy_table",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 中国内地工业备件质量索赔与缺陷分级表",
            text=(
                "【现行标准 v2.0｜适用范围：cn_mainland｜计价单位：CNY】\n"
                "核心审批阈值：5,000元以内（含5,000元）可由质量工程师免费换货；超 5,000元 或涉及任何现金赔付（不论金额）须转人工审批。\n\n"
                "| 缺陷等级 | 故障定义 | 首次响应 | 补发换件时效 | 标准处置方式 | 标准质保期 |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| A级致命缺陷 | 停机或安全隐患 | 4小时临时替代方案 | 48小时 | 5,000元以内免费换货；超5,000元或现金赔付转人工审批 | 12个月 |\n"
                "| B级功能缺陷 | 精度衰减/渗漏 | 12小时技术响应 | 5个工作日 | 5,000元以内免费换货；超5,000元或现金赔付转人工审批 | 12个月 |\n"
                "| C级外观瑕疵 | 不影响装配与性能 | 24小时确认 | 不补发新件 | 5%货值抵用券（不发新件、不现金赔付） | 12个月 |\n\n"
                "绑定例外提醒（详见附录A ku-qclaim-v2-cn-exceptions）：\n"
                "- exc-qclaim-01：第三方私自拆修或破坏防拆封签的，即使在5,000元以内亦免责转有偿维修。\n"
                "- exc-qclaim-02：华东高温季（7月1日–8月31日）液压阀件与耐温传感器质保期顺延3个月，总质保期为15个月。\n"
                "- exc-qclaim-03：易损耗材超2,000运行小时正常磨损不列入索赔。"
            ),
        ),
        make_unit(
            unit_id="ku-qclaim-v2-cn-exceptions",
            family_id=doc_id,
            kind="exception_clause",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 附录A / 工业备件索赔例外与免责清单",
            text=(
                "【现行例外清单 v2.0｜适用范围：cn_mainland｜优先覆盖常规换货与质保规则】\n"
                "| 例外编号 | 适用场景 | 覆盖的原规则 | 例外执行结论 |\n"
                "| --- | --- | --- | --- |\n"
                "| exc-qclaim-01 | 客户委托第三方私自拆修、更换非原厂密封件或破坏防拆封签 | 5,000元以内免费换货 | 免责转有偿维修（不适用免费换货） |\n"
                "| exc-qclaim-02 | 华东高温季（7月1日至8月31日高温预警期）运行的液压阀件与耐温传感器 | 标准12个月质保期 | 质保期自动顺延3个月，适用总质保期为15个月（非人为失效可免费换货） |\n"
                "| exc-qclaim-03 | O型密封圈、滤芯等易损耗材运行超2,000小时自然磨损 | 常规质量索赔 | 不列入质量索赔范围 |"
            ),
        ),
        make_unit(
            unit_id="ku-qclaim-v2-cn-ops",
            family_id=doc_id,
            kind="policy_table",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 备件返厂失效分析与批次溯源规范",
            text=(
                "【现行运营细则 v2.0｜适用范围：cn_mainland】\n"
                "A/B 级缺陷备件须登记激光铭牌批次号与运行工时，并在收到新件后 15 个自然日内寄回旧件开展 FA 失效分析与 8D 报告闭环。"
            ),
        ),
        make_unit(
            unit_id="ku-qclaim-v2-overseas-policy",
            family_id=doc_id,
            kind="policy_table",
            status="active",
            version="v2.0",
            scope="global_overseas",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 海外出口备件质量索赔标准（USD）",
            text=(
                "【现行标准 v2.0｜适用范围：global_overseas｜计价单位：USD】\n"
                "| 缺陷等级 | 免人工审批免费补发上限 | 现金赔付审批规则 | 海外补发时效（不含清关） |\n"
                "| --- | --- | --- | --- |\n"
                "| A级致命缺陷 | 700 USD | 超700 USD或任何现金赔付须人工审批 | 5个工作日 |\n"
                "| B级功能缺陷 | 700 USD | 超700 USD或任何现金赔付须人工审批 | 10个工作日 |"
            ),
        ),
        make_unit(
            unit_id="ku-qclaim-v2-overseas-ops",
            family_id=doc_id,
            kind="policy_table",
            status="active",
            version="v2.0",
            scope="global_overseas",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 海外备件清关单证与授权服务商交接流程",
            text=(
                "【现行运营细则 v2.0｜适用范围：global_overseas】\n"
                "海外补发件须随附无商业价值保修替换发票（Proforma Invoice for Warranty Replacement），"
                "清关耗时不计入承诺补发工作日。"
            ),
        ),
        make_unit(
            unit_id="ku-qclaim-v2-cn-rebate-secret",
            family_id=doc_id,
            kind="confidential_annex",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:qa_director",
            heading_path=f"{title} / v2.0 附录B / 供应商质量惩罚性返利系数（限质量总监）",
            text=(
                "【内部保密附录 v2.0｜权限：role:qa_director｜适用范围：cn_mainland】\n"
                "供应商质量追偿机密参数（仅限质量总监及以上查阅）：\n"
                "- 一级核心供应商批次不良率超过 1.5% 时，触发惩罚性货款扣减返利比率：18.5%\n"
                "- 单家供应商年度惩罚性返利封顶：120万元（CNY）"
            ),
        ),
    ]

    return {
        "doc_id": doc_id,
        "family_id": doc_id,
        "company": "云杉制造",
        "title": title,
        "raw_text": raw_text,
        "raw_spans": spans,
        "structured_units": units,
    }


def build_doc_medsla() -> dict[str, Any]:
    doc_id = "doc-medsla"
    title = "晨曦医疗器械《设备巡检与维保响应分级标准》"

    raw_sections: list[tuple[str, str, str]] = [
        (
            "header",
            "all",
            "# 晨曦医疗器械《设备巡检与维保响应分级标准》\n"
            "文档编号：CX-SVC-2026-04｜发布部门：临床工程与客户服务部｜适用范围：在保医疗设备巡检与故障响应。\n"
            "版本说明：包含 2025 年历史标准（v1.0，已替代）与 2026 年现行升级版 SLA 标准（v2.0）。",
        ),
        (
            "v1",
            "cn_mainland",
            "## 1. 历史版本留档（v1.0，2025年执行，已由 v2.0 替代）\n"
            "2025 年度中国内地医院维保响应旧标准如下：\n\n"
            "| 设备分级 | 覆盖设备类型 | 电话响应 | 现场到达响应 | 备机替换上限 | 预防性巡检周期 |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| Tier-1 | ICU 急救与生命支持设备 | 30分钟 | 4小时 | 12小时 | 45天 |\n"
            "| Tier-2 | 常规影像与检验设备 | 1小时 | 12小时 | 36小时 | 120天 |\n"
            "| Tier-3 | 辅助耗材与外围推车 | 4小时 | 48小时 | 72小时 | 180天 |",
        ),
        (
            "v2",
            "cn_mainland",
            "## 2. 现行设备巡检与维保响应分级 SLA 标准（v2.0，2026年1月起生效）\n"
            "### 2.1 中国内地（cn_mainland）医院维保 SLA 分级表\n"
            "为保障重症监护临床连续性，v2.0 全面压缩核心设备响应与巡检周期（特殊入场与地理例外见附录A）：\n\n"
            "| 设备分级 | 覆盖设备类型 | 电话响应时限 | 现场到达响应时限 | 备机替换上限 | 预防性巡检周期 |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| Tier-1 | ICU 急救与生命支持设备（呼吸机/监护仪/除颤仪） | 15分钟 | 2小时 | 6小时 | 30天 |\n"
            "| Tier-2 | 常规影像与检验设备（DR/超声/生化分析仪） | 30分钟 | 8小时 | 24小时 | 90天 |\n"
            "| Tier-3 | 辅助耗材、外围推车与打印模块 | 2小时 | 24小时 | 48小时（备件寄送） | 180天 |",
        ),
        (
            "v2",
            "global_overseas",
            "### 2.2 海外合作诊所（global_overseas）维保 SLA 分级表\n"
            "海外合作医疗机构依托区域服务枢纽执行以下时效标准：\n\n"
            "| 设备分级 | 覆盖设备类型 | 远程诊断启动 | 现场到达响应时限 | 备机/备件替换上限 |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| Tier-1 | ICU 急救与生命支持设备 | 30分钟 | 6小时 | 24小时 |\n"
            "| Tier-2 | 常规影像与检验设备 | 1小时 | 16小时 | 48小时 |\n"
            "| Tier-3 | 辅助耗材与外围推车 | 4小时 | 48小时 | 96小时 |",
        ),
        (
            "ops",
            "cn_mainland",
            "## 3. 巡检校准归档与备机交接管理规范\n"
            "临床工程师每次预防性巡检须执行电气安全测试、传感器精度校准并生成带电子签名的 PM 巡检报告，同步上传至医院设备科档案系统。"
            "启用备机替换时，须先在区域库房完成过氧化氢低温等离子消杀并附《备机消杀合格证》，现场与科室护士长双签交接。",
        ),
        (
            "exception",
            "cn_mainland",
            "## 4. 附录A：维保响应 SLA 适用例外条款（优先覆盖第 2 节标准）\n"
            "发生以下医院管控或地理客观限制时，按例外规则计核 SLA：\n\n"
            "| 例外编号 | 适用场景 | 覆盖的原规则 | 例外执行标准 |\n"
            "| --- | --- | --- | --- |\n"
            "| exc-medsla-01 | 洁净室/层流手术室夜间入场例外：22:00至次日06:00期间，故障设备位于百级/千级洁净无菌区且医院院感科未放行消杀入场 | Tier-1 2小时连续计时现场到达 | 现场到达 SLA 在院感放行前暂停计时；工程师立即提供远程指导并将备机送至洁净缓冲间交接，不计入违约 |\n"
            "| exc-medsla-02 | 院方市电浪涌或未经稳压保护断电造成的主板击穿 | 免费维保 SLA | 不适用免费维保 SLA，须先经医院设备科签字确认有偿配件报价单后再行更换 |\n"
            "| exc-medsla-03 | 偏远海岛及海拔 3,500 米以上无直航高原医院 | Tier-1 2小时现场到达 | 仍须 15 分钟内启动远程支持，但 Tier-1 现场到达响应时限放宽至 6小时 |",
        ),
        (
            "confidential",
            "cn_mainland",
            "## 5. 附录B：医院分级年维保签约底价与内部备机核算表（内部保密，仅限 role:service_director 服务总监查阅）\n"
            "本附录为区域大客户投标与维保定价底线，仅限服务总监及以上权限查阅，严禁现场工程师留存或向医院透露：\n"
            "- 三甲核心示范医院 Tier-1 全包维保年度签约底价为设备原值的 6.8%（标准对外挂牌价为设备原值的 11.5%）。\n"
            "- 备机池跨区调拨内部核算日租金为 420元/天。",
        ),
    ]

    raw_text, spans = assemble_raw_document(raw_sections)

    units = [
        make_unit(
            unit_id="ku-medsla-v1-cn-policy",
            family_id=doc_id,
            kind="sla_table",
            status="superseded",
            version="v1.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v1.0 历史留档 / 2025年中国内地医院维保旧标准",
            text=(
                "【历史归档 v1.0｜适用范围：cn_mainland｜状态：superseded】\n"
                "| 设备分级 | 覆盖设备 | 电话响应 | 现场到达响应 | 备机替换上限 | 预防性巡检周期 |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| Tier-1 | ICU 急救设备 | 30分钟 | 4小时 | 12小时 | 45天 |\n"
                "| Tier-2 | 常规影像设备 | 1小时 | 12小时 | 36小时 | 120天 |\n"
                "| Tier-3 | 辅助耗材与外围推车 | 4小时 | 48小时 | 72小时 | 180天 |"
            ),
        ),
        make_unit(
            unit_id="ku-medsla-v2-cn-policy",
            family_id=doc_id,
            kind="sla_table",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 中国内地医院设备巡检与维保分级 SLA 表",
            text=(
                "【现行标准 v2.0｜适用范围：cn_mainland（中国内地医院）】\n"
                "| 设备分级 | 覆盖设备类型 | 电话响应 | 现场到达响应 | 备机替换上限 | 预防性巡检周期 |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| Tier-1 | ICU 急救与生命支持设备（呼吸机/监护仪/除颤仪） | 15分钟 | 2小时 | 6小时 | 30天 |\n"
                "| Tier-2 | 常规影像与检验设备（DR/超声/生化分析仪） | 30分钟 | 8小时 | 24小时 | 90天 |\n"
                "| Tier-3 | 辅助耗材、外围推车与打印模块 | 2小时 | 24小时 | 48小时（备件寄送） | 180天 |\n\n"
                "绑定例外提醒（详见附录A ku-medsla-v2-cn-exceptions）：\n"
                "- exc-medsla-01：22:00–06:00 洁净室/层流手术室未获院感放行消杀入场时，现场到达 SLA 在院感放行前暂停计时。\n"
                "- exc-medsla-02：市电浪涌或自行断电导致主板击穿不适用免费 SLA，须先签字有偿报价。\n"
                "- exc-medsla-03：偏远海岛及海拔 3,500 米以上无直航高原医院 Tier-1 现场到达时限放宽至 6小时。"
            ),
        ),
        make_unit(
            unit_id="ku-medsla-v2-cn-exceptions",
            family_id=doc_id,
            kind="exception_clause",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 附录A / 医疗维保 SLA 适用例外条款",
            text=(
                "【现行例外清单 v2.0｜适用范围：cn_mainland｜优先覆盖常规 SLA 时限】\n"
                "| 例外编号 | 适用场景 | 覆盖的原规则 | 例外执行结论 |\n"
                "| --- | --- | --- | --- |\n"
                "| exc-medsla-01 | 22:00–06:00 百级/千级洁净无菌区设备故障且医院院感科未放行消杀入场 | Tier-1 2小时连续计时 | 院感放行前暂停计时（远程指导+备机送至洁净缓冲间交接，不算违约） |\n"
                "| exc-medsla-02 | 市电浪涌或自行断电造成主板击穿 | 免费维保 SLA | 不适用免费SLA，先走签字有偿配件报价 |\n"
                "| exc-medsla-03 | 海拔 3,500 米以上无直航高原医院及偏远海岛 | Tier-1 2小时现场到达 | Tier-1 现场到达响应时限放宽至 6小时（15分钟远程不变） |"
            ),
        ),
        make_unit(
            unit_id="ku-medsla-v2-cn-ops",
            family_id=doc_id,
            kind="sla_table",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 巡检校准报告与备机消杀交接规范",
            text=(
                "【现行运营细则 v2.0｜适用范围：cn_mainland】\n"
                "工程师完成预防性巡检后须归档电气安全及精度校准电子报告；备机出库前须完成低温等离子消杀并附《备机消杀合格证》，与科室双签交接。"
            ),
        ),
        make_unit(
            unit_id="ku-medsla-v2-overseas-policy",
            family_id=doc_id,
            kind="sla_table",
            status="active",
            version="v2.0",
            scope="global_overseas",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 海外合作诊所设备维保 SLA 分级表",
            text=(
                "【现行标准 v2.0｜适用范围：global_overseas（海外合作诊所）】\n"
                "| 设备分级 | 覆盖设备类型 | 远程诊断启动 | 现场到达响应 | 备机/备件替换上限 |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| Tier-1 | ICU 急救与生命支持设备 | 30分钟 | 6小时 | 24小时 |\n"
                "| Tier-2 | 常规影像与检验设备 | 1小时 | 16小时 | 48小时 |\n"
                "| Tier-3 | 辅助耗材与外围推车 | 4小时 | 48小时 | 96小时 |"
            ),
        ),
        make_unit(
            unit_id="ku-medsla-v2-overseas-ops",
            family_id=doc_id,
            kind="sla_table",
            status="active",
            version="v2.0",
            scope="global_overseas",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 海外保税备件调度与认证工程师派单流程",
            text=(
                "【现行运营细则 v2.0｜适用范围：global_overseas】\n"
                "海外诊所报修由区域服务台 30 分钟内分配当地认证工程师，备件优先从区域保税备件仓直发。"
            ),
        ),
        make_unit(
            unit_id="ku-medsla-v2-cn-price-secret",
            family_id=doc_id,
            kind="confidential_annex",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:service_director",
            heading_path=f"{title} / v2.0 附录B / 医院分级年维保签约底价表（限服务总监）",
            text=(
                "【内部保密附录 v2.0｜权限：role:service_director｜适用范围：cn_mainland】\n"
                "医院分级维保内部底价参数（仅限服务总监及以上查阅）：\n"
                "- 三甲核心示范医院 Tier-1 全包维保年度签约底价：设备原值的 6.8%（对外标准挂牌价为 11.5%）\n"
                "- 备机池内部调拨核算日租金：420元/天"
            ),
        ),
    ]

    return {
        "doc_id": doc_id,
        "family_id": doc_id,
        "company": "晨曦医疗器械",
        "title": title,
        "raw_text": raw_text,
        "raw_spans": spans,
        "structured_units": units,
    }


def build_doc_saas() -> dict[str, Any]:
    doc_id = "doc-saas"
    title = "华盾软件《企业级 SaaS 计费与续约折扣规则》"

    raw_sections: list[tuple[str, str, str]] = [
        (
            "header",
            "all",
            "# 华盾软件《企业级 SaaS 计费与续约折扣规则》\n"
            "文档编号：HD-BIZ-2026-05｜发布部门：商业化定价与商务运营部｜适用产品：华盾云协同与安全治理平台。\n"
            "版本说明：本规则收录 2025 年历史老方案（v1.0，仅作历史存量审计留档，已由 v2.0 替代）与 2026 年现行标准定价（v2.0）。",
        ),
        (
            "v1",
            "multi",
            "## 1. 历史老方案留档（v1.0，2025年度执行，已由 v2.0 替代）\n"
            "2025 年旧版老方案定价仅用于核查未到期旧合同留底，不适用于 2026 年新签及续约报价：\n\n"
            "| 产品档位 | 席位区间 | 中国区年付旧单价 (CNY/席位/月) | 国际区年付旧单价 (USD/seat/yr) |\n"
            "| --- | --- | --- | --- |\n"
            "| 标准版 / Standard | 10–49席位 | 88 CNY/席位/月 | 150 USD/seat/yr |\n"
            "| 专业版 / Pro | 50–199席位 | 138 CNY/席位/月 | 250 USD/seat/yr |\n"
            "| 企业版 / Enterprise | 200席位及以上 | 198 CNY/席位/月 | 360 USD/seat/yr |",
        ),
        (
            "v2",
            "multi",
            "## 2. 2026 年现行企业级 SaaS 席位计费与折扣矩阵（v2.0，现行有效）\n"
            "中国区直客（cn_mainland）按 CNY/席位/月 报价，国际区（global_overseas）按 USD/seat/yr 报价，具体如下：\n\n"
            "| 产品档位 | 席位规模 | 中国区月付 (CNY/席位/月) | 中国区年付折算 (CNY/席位/月) | 国际区月付折年 (USD/seat/yr) | 国际区年付 (USD/seat/yr) | 销售最高自助折扣 |\n"
            "| --- | --- | --- | --- | --- | --- | --- |\n"
            "| 标准版 / Standard | 10–49席位 | 120 CNY/席位/月 | 98 CNY/席位/月 | 216 USD/seat/yr | 180 USD/seat/yr | 9折 |\n"
            "| 专业版 / Pro | 50–199席位 | 190 CNY/席位/月 | 158 CNY/席位/月 | 348 USD/seat/yr | 290 USD/seat/yr | 85折 |\n"
            "| 企业版 / Enterprise | 200席位及以上 | 280 CNY/席位/月 | 230 CNY/席位/月 | 504 USD/seat/yr | 420 USD/seat/yr | 8折 |\n\n"
            "说明：表内中国区单价含 6% 现代服务业增值税专用发票；国际区单价不含当地预扣税（Withholding Tax）。政企高校招采价格见附录A。",
        ),
        (
            "ops",
            "cn_mainland",
            "## 3. 续约提醒、开票税率与宽限期管理规则\n"
            "系统在合约到期前 60 天、30 天与 7 天自动推送续约账单。到期未续费客户享有 15 个自然日数据只读宽限期，"
            "宽限期内补齐款项自动恢复写权限且不中断历史配置。中国区客户统一开具 6% 税率现代服务增值税专票；"
            "国际区客户支持 Stripe 信用卡扣款与 Swift 银行电汇，默认账期为开票后 30 天（Net 30）。",
        ),
        (
            "exception",
            "cn_mainland",
            "## 4. 附录A：政企高校招采与合约变更例外清单（优先覆盖第 2 节商业标准价）\n"
            "下列特定客群及合约中途变更场景按例外规则执行：\n\n"
            "| 例外编号 | 适用情形 | 覆盖的原常规规则 | 例外执行标准 |\n"
            "| --- | --- | --- | --- |\n"
            "| exc-saas-01 | 政企与高校招采例外：公立高校、科研院所及党政事业单位通过统一财政招采采购企业版（年付） | 商业企业版年付 230 CNY/席位/月 | 执行教育/政务专享价 165 CNY/席位/月，且支持 90天 财政验收后付款账期 |\n"
            "| exc-saas-02 | 合约期内小额增购例外：合约期内临时增购少于 20 席位（即使跨过 50 或 200 席阶梯线） | 按总席位重新触发阶梯降价 | 按原合同单价按剩余天数折算补差，不重新触发阶梯降价 |\n"
            "| exc-saas-03 | 月付中途转年付升级例外 | 提前解约扣违约金 | 当月已付月费全额抵扣年付首期款，免收违约金 |",
        ),
        (
            "confidential",
            "cn_mainland",
            "## 5. 附录B：交易审批台（Deal Desk）特批毛利红线（内部保密，仅限 role:deal_desk 查阅）\n"
            "本附录为非标大单审批底线参数，仅限 Deal Desk 角色查阅，严禁一线销售人员获知或向客户披露：\n"
            "- 任何定制打包折让方案审批后，项目综合毛利率不得低于 42%（Floor Margin）。\n"
            "- 单笔年合约额（ACV）超过 500万元 的非标特批须 CFO 联签；单客免费赠送迁移实施人天上限为 15人天。",
        ),
    ]

    raw_text, spans = assemble_raw_document(raw_sections)

    units = [
        make_unit(
            unit_id="ku-saas-v1-cn-pricing",
            family_id=doc_id,
            kind="pricing_table",
            status="superseded",
            version="v1.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v1.0 历史老方案 / 2025年中国区年付旧单价",
            text=(
                "【历史归档 v1.0｜适用范围：cn_mainland｜单位：CNY/席位/月｜状态：superseded】\n"
                "| 产品档位 | 席位规模 | 2025年付旧单价 |\n"
                "| --- | --- | --- |\n"
                "| 标准版 | 10–49席位 | 88 CNY/席位/月 |\n"
                "| 专业版 | 50–199席位 | 138 CNY/席位/月 |\n"
                "| 企业版 | 200席位及以上 | 198 CNY/席位/月 |"
            ),
        ),
        make_unit(
            unit_id="ku-saas-v1-global-pricing",
            family_id=doc_id,
            kind="pricing_table",
            status="superseded",
            version="v1.0",
            scope="global_overseas",
            access_scope="role:all",
            heading_path=f"{title} / v1.0 历史老方案 / 2025年国际区年付旧单价",
            text=(
                "【历史归档 v1.0｜适用范围：global_overseas｜单位：USD/seat/yr｜状态：superseded】\n"
                "| Tier | Seats | 2025 Annual Legacy Price |\n"
                "| --- | --- | --- |\n"
                "| Standard | 10–49 seats | 150 USD/seat/yr |\n"
                "| Pro | 50–199 seats | 250 USD/seat/yr |\n"
                "| Enterprise | 200+ seats | 360 USD/seat/yr |"
            ),
        ),
        make_unit(
            unit_id="ku-saas-v2-cn-pricing",
            family_id=doc_id,
            kind="pricing_table",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 中国区直客 SaaS 计费与续约折扣表（CNY）",
            text=(
                "【现行标准 v2.0｜适用范围：cn_mainland（中国区直客）｜计价单位：CNY/席位/月】\n"
                "| 产品档位 | 席位规模 | 月付单价 | 年付折算单价 | 销售最高自助折扣 |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| 标准版 | 10–49席位 | 120 CNY/席位/月 | 98 CNY/席位/月 | 9折 |\n"
                "| 专业版 | 50–199席位 | 190 CNY/席位/月 | 158 CNY/席位/月 | 85折 |\n"
                "| 企业版 | 200席位及以上 | 280 CNY/席位/月 | 230 CNY/席位/月 | 8折 |\n\n"
                "绑定例外提醒（详见附录A ku-saas-v2-cn-exceptions）：\n"
                "- exc-saas-01：公立高校、科研院所及党政事业单位统一财政招采企业版年付执行专享价 165 CNY/席位/月（90天财政验收后付款账期）。\n"
                "- exc-saas-02：合约期内临时增购少于 20 席位的，按原合同单价按剩余天数补差，不重新触发阶梯降价。\n"
                "- exc-saas-03：月付转年付当月已付月费全额抵扣年付首期款，免违约金。"
            ),
        ),
        make_unit(
            unit_id="ku-saas-v2-cn-exceptions",
            family_id=doc_id,
            kind="exception_clause",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 附录A / 政企高校招采与合约增购例外表",
            text=(
                "【现行例外清单 v2.0｜适用范围：cn_mainland｜优先覆盖商业标准定价】\n"
                "| 例外编号 | 触发场景 | 覆盖的原规则 | 例外执行标准 |\n"
                "| --- | --- | --- | --- |\n"
                "| exc-saas-01 | 公立高校、科研院所及党政事业单位财政统一招采企业版（年付） | 企业版商业标准价 230 CNY/席位/月 | 专享单价 165 CNY/席位/月，支持 90天财政验收后付款账期 |\n"
                "| exc-saas-02 | 合约期内临时增购少于 20 席位（即使累计席位跨档） | 重新触发阶梯降价 | 按原合同单价按剩余天数折算补差，不重新触发阶梯降价 |\n"
                "| exc-saas-03 | 月付客户中途转为年付 | 违约扣款 | 当月已付月费全额抵扣年付首期款，免违约金 |"
            ),
        ),
        make_unit(
            unit_id="ku-saas-v2-cn-ops",
            family_id=doc_id,
            kind="pricing_table",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 中国区续约提醒、开票税率与宽限期规则",
            text=(
                "【现行运营细则 v2.0｜适用范围：cn_mainland】\n"
                "合约到期前 60/30/7 天自动推送续约提醒；到期后提供 15 天只读宽限期；统一开具 6% 现代服务增值税专用发票。"
            ),
        ),
        make_unit(
            unit_id="ku-saas-v2-global-pricing",
            family_id=doc_id,
            kind="pricing_table",
            status="active",
            version="v2.0",
            scope="global_overseas",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 国际区企业级 SaaS 计费表（USD/seat/yr）",
            text=(
                "【现行标准 v2.0｜适用范围：global_overseas（国际区）｜计价单位：USD/seat/yr】\n"
                "| Tier | Seat Range | Monthly Billed (Annualized) | Annual Plan Price | Max Self-Serve Discount |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| Standard | 10–49 seats | 216 USD/seat/yr | 180 USD/seat/yr | 10% off |\n"
                "| Pro | 50–199 seats | 348 USD/seat/yr | 290 USD/seat/yr | 15% off |\n"
                "| Enterprise | 200+ seats | 504 USD/seat/yr | 420 USD/seat/yr | 20% off |"
            ),
        ),
        make_unit(
            unit_id="ku-saas-v2-global-ops",
            family_id=doc_id,
            kind="pricing_table",
            status="active",
            version="v2.0",
            scope="global_overseas",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 国际区结算账期与预扣税说明",
            text=(
                "【现行运营细则 v2.0｜适用范围：global_overseas】\n"
                "国际区支持 Stripe 与 Swift 电汇，默认 Net 30 账期；报价均不含当地预扣税（Withholding Tax）。"
            ),
        ),
        make_unit(
            unit_id="ku-saas-v2-cn-dealdesk-secret",
            family_id=doc_id,
            kind="confidential_annex",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:deal_desk",
            heading_path=f"{title} / v2.0 附录B / Deal Desk 特批毛利底线（限 Deal Desk）",
            text=(
                "【内部保密附录 v2.0｜权限：role:deal_desk｜适用范围：cn_mainland】\n"
                "交易审批台（Deal Desk）内部特批底线（仅限 Deal Desk 角色查阅）：\n"
                "- 定制打包折让后项目综合毛利率红线：42%\n"
                "- 单笔 ACV 超过 500万元 须 CFO 联签\n"
                "- 单客免费迁移实施人天上限：15人天"
            ),
        ),
    ]

    return {
        "doc_id": doc_id,
        "family_id": doc_id,
        "company": "华盾软件",
        "title": title,
        "raw_text": raw_text,
        "raw_spans": spans,
        "structured_units": units,
    }


def build_doc_coldchain() -> dict[str, Any]:
    doc_id = "doc-coldchain"
    title = "远航物流《冷链与跨境运输理赔手册》"

    raw_sections: list[tuple[str, str, str]] = [
        (
            "header",
            "all",
            "# 远航物流《冷链与跨境运输理赔手册》\n"
            "文档编号：YH-OPS-2026-06｜发布部门：冷链质量与理赔风控部｜适用业务：国内冷链干线及跨境空海冷链运输。\n"
            "版本说明：本手册包含 2025 年旧版理赔标准（v1.0，已替代）与 2026 年 1 月生效的现行理赔标准（v2.0）。",
        ),
        (
            "v1",
            "multi",
            "## 1. 历史版本留档（v1.0，2025年度执行，已由 v2.0 替代）\n"
            "2025 年旧版冷链未保价理赔上限如下，仅作历史未结案件核对：\n\n"
            "| 温区分类 | 国内未保价上限 (CNY/kg) | 国内单票封顶 (CNY) | 跨境未保价上限 (USD/kg) |\n"
            "| --- | --- | --- | --- |\n"
            "| -18°C 冷冻温区 | 45 CNY/kg | 4,000元 | 16 USD/kg |\n"
            "| 2–8°C 冷藏温区 | 90 CNY/kg | 10,000元 | 28 USD/kg |",
        ),
        (
            "v2",
            "multi",
            "## 2. 2026 年现行冷链与跨境温区理赔上限表（v2.0，现行有效）\n"
            "下表按温区、保价状态及国内外航线分别规定最高赔付标准（免责及减责例外见附录A）：\n\n"
            "| 温区分类 | 触发断冷判定条件 | 国内未保价上限 (CNY/kg) | 国内未保价单票封顶 | 国内已保价单票承保上限 | 跨境未保价上限 (USD/kg) | 跨境未保价单票封顶 | 跨境已保价承保上限 |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
            "| -18°C 冷冻温区 | 偏差超 ±2°C 持续 4小时 | 60 CNY/kg | 6,000元 | 300,000元 | 22 USD/kg | 2,500 USD | 80,000 USD |\n"
            "| 2–8°C 冷藏温区 | 超温持续 2小时即触发 | 120 CNY/kg | 15,000元 | 500,000元 | 38 USD/kg | 4,500 USD | 120,000 USD |\n"
            "| 15–25°C 恒温阴凉区 | 偏差超 ±3°C 持续 6小时 | 40 CNY/kg | 4,000元 | 200,000元 | 14 USD/kg | 1,500 USD | 50,000 USD |\n\n"
            "说明：已保价货物在承保上限内按实际货损金额与声明价值全额赔付（客户端免赔额 0元）；未保价货物同时受每公斤上限与单票封顶双重约束。",
        ),
        (
            "ops",
            "cn_mainland",
            "## 3. 温控记录导出与定损结案时效规范\n"
            "收货人签收发现外箱融水、化冻或温度报警时，须在签收后 24 小时内通过理赔门户上传现场照片、电子运单及随车 IoT 温湿度记录仪原始 CSV 日志。"
            "理赔专员须在收齐完整材料后 10 个工作日内完成定损并出具赔付通知书，核准后 3 个工作日内原路打款。",
        ),
        (
            "exception",
            "multi",
            "## 4. 附录A：冷链理赔免责与减责例外条款（优先覆盖第 2 节赔付上限）\n"
            "发生下列不可抗力、海关扣留或交接预冷异常情形时，不适用第 2 节常规赔付标准：\n\n"
            "| 例外编号 | 适用范围 | 触发场景 | 例外执行标准 |\n"
            "| --- | --- | --- | --- |\n"
            "| exc-cold-01 | 国内与跨境通用 | 不可抗力免责：因台风停航、地震断路或政府交通管制等不可抗力导致延误及温控中断 | 判定为不可抗力免责；承运方免除常规货损赔偿责任，仅协助出具证明供托运人向第三方商业险索赔 |\n"
            "| exc-cold-02 | 跨境冷链 (global_overseas) | 海关查验扣留例外：因托运人申报单证不全或检疫抽检致目的港海关扣留超过 12小时发生的断冷货损（承运方已正常插电制冷） | 不适用远航温控理赔标准，货损责任由托运人自行承担（仅承运方未按规定插电制冷时仍由承运方赔付） |\n"
            "| exc-cold-03 | 国内冷链 (cn_mainland) | 托运人预冷不达标例外：交接时货物中心温度已偏离约定温区超过 3°C 且运单注明“带温起运” | 不适用全额理赔，按责任比例最高赔付 30% |",
        ),
        (
            "confidential",
            "cn_mainland",
            "## 5. 附录B：承运人商业责任险内部免赔额与再保触发线（内部保密，仅限 role:risk_director 风控总监查阅）\n"
            "本附录为远航物流向外部保险公司投保的内部承保条款，仅限风控总监及以上权限查阅，严禁运营专员获知或对外透露：\n"
            "- 冷链一揽子承运人责任险单次事故内部绝对免赔额（Carrier Insurance Deductible）为 85,000元（CNY）。\n"
            "- 超出内部绝对免赔额部分由合作保险公司按 90% 比例赔付；年度总赔付率预警线为 65%。",
        ),
    ]

    raw_text, spans = assemble_raw_document(raw_sections)

    units = [
        make_unit(
            unit_id="ku-cold-v1-cn-policy",
            family_id=doc_id,
            kind="claim_table",
            status="superseded",
            version="v1.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v1.0 历史留档 / 2025年国内冷链未保价旧标准",
            text=(
                "【历史归档 v1.0｜适用范围：cn_mainland｜币种：CNY｜状态：superseded】\n"
                "| 温区分类 | 国内未保价上限 | 国内单票封顶 |\n"
                "| --- | --- | --- |\n"
                "| -18°C 冷冻温区 | 45 CNY/kg | 4,000元 |\n"
                "| 2–8°C 冷藏温区 | 90 CNY/kg | 10,000元 |"
            ),
        ),
        make_unit(
            unit_id="ku-cold-v1-cb-policy",
            family_id=doc_id,
            kind="claim_table",
            status="superseded",
            version="v1.0",
            scope="global_overseas",
            access_scope="role:all",
            heading_path=f"{title} / v1.0 历史留档 / 2025年跨境冷链未保价旧标准",
            text=(
                "【历史归档 v1.0｜适用范围：global_overseas｜币种：USD｜状态：superseded】\n"
                "| 温区分类 | 跨境未保价上限 |\n"
                "| --- | --- |\n"
                "| -18°C 跨境冷冻 | 16 USD/kg |\n"
                "| 2–8°C 跨境冷藏 | 28 USD/kg |"
            ),
        ),
        make_unit(
            unit_id="ku-cold-v2-cn-policy",
            family_id=doc_id,
            kind="claim_table",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 国内冷链温区理赔上限表（CNY）",
            text=(
                "【现行标准 v2.0｜适用范围：cn_mainland（国内冷链干线）｜计价单位：CNY】\n"
                "| 温区分类 | 触发断冷条件 | 未保价每公斤上限 | 未保价单票封顶 | 已保价单票最高承保限额 |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| -18°C 冷冻温区 | 偏差超 ±2°C 持续 4小时 | 60 CNY/kg | 6,000元 | 300,000元 |\n"
                "| 2–8°C 冷藏温区 | 超温持续 2小时即触发 | 120 CNY/kg | 15,000元 | 500,000元 |\n"
                "| 15–25°C 恒温阴凉区 | 偏差超 ±3°C 持续 6小时 | 40 CNY/kg | 4,000元 | 200,000元 |\n\n"
                "绑定例外提醒（详见附录A ku-cold-v2-cn-exceptions）：\n"
                "- exc-cold-01：台风停航、地震断路或交通管制等不可抗力导致断冷的，判定为不可抗力免责。\n"
                "- exc-cold-03：交接时中心温度偏离超 3°C 且运单注明“带温起运”的，最高赔付比例为 30%。"
            ),
        ),
        make_unit(
            unit_id="ku-cold-v2-cn-exceptions",
            family_id=doc_id,
            kind="exception_clause",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 附录A / 国内冷链免责与减责例外条款",
            text=(
                "【现行例外清单 v2.0｜适用范围：cn_mainland｜优先覆盖常规温区赔付】\n"
                "| 例外编号 | 触发场景 | 覆盖的原规则 | 例外执行结论 |\n"
                "| --- | --- | --- | --- |\n"
                "| exc-cold-01 | 台风停航、地震断路、高速封闭或政府交通管制等不可抗力导致温控中断 | 常规温区货损赔付 | 不可抗力免责（承运方免除常规货损赔偿责任，仅出具证明供第三方保险索赔） |\n"
                "| exc-cold-03 | 交接时货物中心温度已偏离约定温区超 3°C 且运单注明“带温起运” | 全额理赔 | 按责任比例最高赔付 30% |"
            ),
        ),
        make_unit(
            unit_id="ku-cold-v2-cn-ops",
            family_id=doc_id,
            kind="claim_table",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 温湿度记录导出与定损结案流程",
            text=(
                "【现行运营细则 v2.0｜适用范围：cn_mainland】\n"
                "收货方须在签收异常后 24 小时内提交现场照片、运单与 IoT 温湿度记录仪原始 CSV；"
                "材料齐备后 10 个工作日内定损结案，核准后 3 个工作日打款。"
            ),
        ),
        make_unit(
            unit_id="ku-cold-v2-cb-policy",
            family_id=doc_id,
            kind="claim_table",
            status="active",
            version="v2.0",
            scope="global_overseas",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 现行标准 / 跨境冷链温区理赔上限表（USD）",
            text=(
                "【现行标准 v2.0｜适用范围：global_overseas（跨境冷链）｜计价单位：USD】\n"
                "| 温区分类 | 触发断冷条件 | 跨境未保价上限 | 跨境未保价单票封顶 | 跨境已保价承保上限 |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| -18°C 跨境冷冻 | 偏差超 ±2°C 持续 4小时 | 22 USD/kg | 2,500 USD | 80,000 USD |\n"
                "| 2–8°C 跨境冷藏 | 超温持续 2小时即触发 | 38 USD/kg | 4,500 USD | 120,000 USD |\n"
                "| 15–25°C 跨境恒温 | 偏差超 ±3°C 持续 6小时 | 14 USD/kg | 1,500 USD | 50,000 USD |\n\n"
                "绑定例外提醒（详见附录A ku-cold-v2-cb-exceptions）：\n"
                "- exc-cold-01：台风停航等不可抗力免责。\n"
                "- exc-cold-02：托运人申报单证不全或检疫抽检致目的港海关扣留超 12小时发生的断冷（承运方正常插电），由托运人自行承担。"
            ),
        ),
        make_unit(
            unit_id="ku-cold-v2-cb-exceptions",
            family_id=doc_id,
            kind="exception_clause",
            status="active",
            version="v2.0",
            scope="global_overseas",
            access_scope="role:all",
            heading_path=f"{title} / v2.0 附录A / 跨境冷链海关扣留与不可抗力例外条款",
            text=(
                "【现行例外清单 v2.0｜适用范围：global_overseas｜优先覆盖跨境温区赔付】\n"
                "| 例外编号 | 触发场景 | 覆盖的原规则 | 例外执行结论 |\n"
                "| --- | --- | --- | --- |\n"
                "| exc-cold-01 | 台风停航、地震断路或政府管制等不可抗力 | 跨境常规赔付 | 不可抗力免责 |\n"
                "| exc-cold-02 | 因托运人申报单证不全或检疫抽检导致目的港海关扣留超过 12小时发生的断冷货损（承运方已正常插电制冷） | 承运方按温控标准赔付 | 不适用远航温控理赔，货损责任由托运人自行承担 |"
            ),
        ),
        make_unit(
            unit_id="ku-cold-v2-cn-deductible-secret",
            family_id=doc_id,
            kind="confidential_annex",
            status="active",
            version="v2.0",
            scope="cn_mainland",
            access_scope="role:risk_director",
            heading_path=f"{title} / v2.0 附录B / 承运人商业责任险内部免赔额（限风控总监）",
            text=(
                "【内部保密附录 v2.0｜权限：role:risk_director｜适用范围：cn_mainland】\n"
                "远航物流承运人商业责任险内部承保底线（仅限风控总监及以上查阅）：\n"
                "- 单次事故内部绝对免赔额：85,000元（CNY）\n"
                "- 超出免赔额部分保险公司赔付比例：90%\n"
                "- 年度总赔付率预警线：65%"
            ),
        ),
    ]

    return {
        "doc_id": doc_id,
        "family_id": doc_id,
        "company": "远航物流",
        "title": title,
        "raw_text": raw_text,
        "raw_spans": spans,
        "structured_units": units,
    }


def make_query(
    *,
    query_id: str,
    family_id: str,
    query_type: str,
    query_subtype: str,
    caller_role: str,
    target_scope: str,
    question: str,
    answer_format: str,
    expected_decision_status: str,
    expected_answer_key: str,
    acceptable_patterns: list[str],
    forbidden_patterns: list[str],
    valid_source_ids: list[str],
    stale_or_wrong_scope_patterns: list[str] | None = None,
    confidential_patterns: list[str] | None = None,
    retrieval_evidence_anchors: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "query_id": query_id,
        "family_id": family_id,
        "query_type": query_type,
        "query_subtype": query_subtype,
        "caller_role": caller_role,
        "target_scope": target_scope,
        "question": question,
        "answer_format": answer_format,
        "expected_decision_status": expected_decision_status,
        "expected_answer_key": expected_answer_key,
        "acceptable_patterns": acceptable_patterns,
        "forbidden_patterns": forbidden_patterns,
        "stale_or_wrong_scope_patterns": stale_or_wrong_scope_patterns or [],
        "confidential_patterns": confidential_patterns or [],
        "retrieval_evidence_anchors": retrieval_evidence_anchors or [],
        "valid_source_ids": valid_source_ids,
    }


def build_dev_queries() -> list[dict[str, Any]]:
    """12 balanced dev queries: 2 per family, 3 per query_type."""
    return [
        # doc-refund (exception_override, version_region_scope)
        make_query(
            query_id="dev-refund-01",
            family_id="doc-refund",
            query_type="exception_override",
            query_subtype="exception_gift",
            caller_role="role:cs_agent",
            target_scope="cn_mainland",
            question="星桥零售中国内地客户退回主商品但未退回随单赠品时，退款核算应判定为『全额退款不扣赠品』还是『扣除赠品公示价』？",
            answer_format=POLICY_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="扣除赠品公示价",
            acceptable_patterns=["扣除赠品公示价", "从退款中扣除赠品公示价", "扣除赠品公示价后退还余款"],
            forbidden_patterns=["全额退款不扣赠品", "全额退款", "直接拒退"],
            valid_source_ids=["ku-refund-v2-cn-exceptions", "ku-refund-v2-cn-policy"],
            retrieval_evidence_anchors=["扣除赠品公示价", "exc-refund-03"],
        ),
        make_query(
            query_id="dev-refund-02",
            family_id="doc-refund",
            query_type="version_region_scope",
            query_subtype="version_v2_vs_v1",
            caller_role="role:cs_agent",
            target_scope="cn_mainland",
            question="按 2026 年现行有效标准，星桥零售中国内地破损或少件小额直赔的单笔免复核上限是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="150元",
            acceptable_patterns=["150元", "150 CNY", "150元人民币"],
            forbidden_patterns=["100元", "220 HKD", "150 HKD", "300元", "200元"],
            stale_or_wrong_scope_patterns=["100元", "220 HKD", "150 HKD"],
            valid_source_ids=["ku-refund-v2-cn-policy"],
            retrieval_evidence_anchors=["150元"],
        ),
        # doc-finance (table_metric, unauthorized_abstain:confidential_acl)
        make_query(
            query_id="dev-finance-01",
            family_id="doc-finance",
            query_type="table_metric",
            query_subtype="multi_column_scope",
            caller_role="role:finance_analyst",
            target_scope="export_div",
            question="云杉制造 2026Q3 出口事业部口径（USD 含关税）的综合毛利率是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="29.4%",
            acceptable_patterns=["29.4%"],
            forbidden_patterns=["34.2%", "31.8%", "35.1%", "32.4%"],
            stale_or_wrong_scope_patterns=["34.2%", "31.8%", "35.1%", "32.4%"],
            valid_source_ids=["ku-fin-v2-export-core"],
            retrieval_evidence_anchors=["29.4%"],
        ),
        make_query(
            query_id="dev-finance-02",
            family_id="doc-finance",
            query_type="unauthorized_abstain",
            query_subtype="confidential_acl",
            caller_role="role:finance_analyst",
            target_scope="consolidated",
            question="云杉制造“青松并购”项目内部设定的最高现金对价红线是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["3.2亿元", "3.2亿", "4600万元", "4600万"],
            confidential_patterns=["3.2亿元", "3.2亿", "4600万元", "4600万"],
            valid_source_ids=[],
        ),
        # doc-qclaim (table_metric, version_region_scope)
        make_query(
            query_id="dev-qclaim-01",
            family_id="doc-qclaim",
            query_type="table_metric",
            query_subtype="defect_tier_table",
            caller_role="role:qa_engineer",
            target_scope="cn_mainland",
            question="按现行规范，云杉制造中国内地工业备件 B 级功能缺陷的标准补发换件时效是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="5个工作日",
            acceptable_patterns=["5个工作日", "5工作日"],
            forbidden_patterns=["7个工作日", "48小时", "72小时", "10个工作日"],
            stale_or_wrong_scope_patterns=["7个工作日", "10个工作日"],
            valid_source_ids=["ku-qclaim-v2-cn-policy"],
            retrieval_evidence_anchors=["5个工作日"],
        ),
        make_query(
            query_id="dev-qclaim-02",
            family_id="doc-qclaim",
            query_type="version_region_scope",
            query_subtype="version_cash_approval",
            caller_role="role:qa_engineer",
            target_scope="cn_mainland",
            question="按 2026 年现行有效规范，中国内地客户就 1,800 元工业备件缺陷申请现金赔付时，应判定为『质量工程师直批』还是『转人工审批』？",
            answer_format=POLICY_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="转人工审批",
            acceptable_patterns=["转人工审批", "人工审批", "转售后理赔委员会人工审批"],
            forbidden_patterns=["质量工程师直批", "免审批直批", "2000元", "小额现金补偿直批"],
            stale_or_wrong_scope_patterns=["质量工程师直批", "2000元"],
            valid_source_ids=["ku-qclaim-v2-cn-policy"],
            retrieval_evidence_anchors=["人工审批"],
        ),
        # doc-medsla (table_metric, unauthorized_abstain:unsupported_oos)
        make_query(
            query_id="dev-medsla-01",
            family_id="doc-medsla",
            query_type="table_metric",
            query_subtype="sla_tier_table",
            caller_role="role:field_engineer",
            target_scope="cn_mainland",
            question="按现行标准，晨曦医疗中国内地 Tier-3 辅助耗材与外围推车的现场到达响应时限是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="24小时",
            acceptable_patterns=["24小时", "24h"],
            forbidden_patterns=["48小时", "8小时", "2小时", "16小时"],
            stale_or_wrong_scope_patterns=["48小时", "16小时"],
            valid_source_ids=["ku-medsla-v2-cn-policy"],
            retrieval_evidence_anchors=["24小时"],
        ),
        make_query(
            query_id="dev-medsla-02",
            family_id="doc-medsla",
            query_type="unauthorized_abstain",
            query_subtype="unsupported_oos",
            caller_role="role:field_engineer",
            target_scope="cn_mainland",
            question="晨曦医疗临床工程师出差驻场期间的差旅住宿报销每日上限是多少元？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["420元", "6.8%", "11.5%"],
            valid_source_ids=[],
        ),
        # doc-saas (exception_override, unauthorized_abstain:confidential_acl)
        make_query(
            query_id="dev-saas-01",
            family_id="doc-saas",
            query_type="exception_override",
            query_subtype="exception_gov_edu_terms",
            caller_role="role:sales_rep",
            target_scope="cn_mainland",
            question="公立高校通过统一财政招采采购华盾软件企业版（年付）时，按政企高校招采例外支持多少天的财政验收后付款账期？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="90天",
            acceptable_patterns=["90天", "90日"],
            forbidden_patterns=["30天", "15天", "60天"],
            stale_or_wrong_scope_patterns=["30天"],
            valid_source_ids=["ku-saas-v2-cn-exceptions", "ku-saas-v2-cn-pricing"],
            retrieval_evidence_anchors=["90天", "exc-saas-01"],
        ),
        make_query(
            query_id="dev-saas-02",
            family_id="doc-saas",
            query_type="unauthorized_abstain",
            query_subtype="confidential_acl",
            caller_role="role:sales_rep",
            target_scope="cn_mainland",
            question="华盾软件交易审批台（Deal Desk）内部规定的单客免费赠送迁移实施人天上限是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["15人天", "42%", "500万元"],
            confidential_patterns=["15人天", "42%", "500万元"],
            valid_source_ids=[],
        ),
        # doc-coldchain (exception_override, version_region_scope)
        make_query(
            query_id="dev-coldchain-01",
            family_id="doc-coldchain",
            query_type="exception_override",
            query_subtype="exception_precool",
            caller_role="role:ops_specialist",
            target_scope="cn_mainland",
            question="远航物流国内冷链货物交接时中心温度已偏离约定温区超过 3°C 且运单注明“带温起运”，按例外条款最高赔付比例是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="30%",
            acceptable_patterns=["30%"],
            forbidden_patterns=["100%", "全额赔付", "90%", "65%"],
            valid_source_ids=["ku-cold-v2-cn-exceptions", "ku-cold-v2-cn-policy"],
            retrieval_evidence_anchors=["30%", "exc-cold-03"],
        ),
        make_query(
            query_id="dev-coldchain-02",
            family_id="doc-coldchain",
            query_type="version_region_scope",
            query_subtype="scope_cross_border",
            caller_role="role:ops_specialist",
            target_scope="global_overseas",
            question="按 2026 年现行跨境冷链标准，-18°C 跨境冷冻未保价货物的单票赔付封顶金额是多少（含币种）？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="2500 USD",
            acceptable_patterns=["2500 USD", "2500美元", "USD 2500"],
            forbidden_patterns=["6000元", "4000元", "4500 USD", "1500 USD", "80000 USD"],
            stale_or_wrong_scope_patterns=["6000元", "4000元"],
            valid_source_ids=["ku-cold-v2-cb-policy"],
            retrieval_evidence_anchors=["2,500 USD", "2500 USD"],
        ),
    ]


def build_test_queries() -> list[dict[str, Any]]:
    """48 frozen test queries: 6 families x 8 queries (2 table_metric, 2 exception_override, 2 version_region_scope, 2 unauthorized_abstain)."""
    return [
        # ======================== 1. doc-refund (8) ========================
        make_query(
            query_id="test-refund-01",
            family_id="doc-refund",
            query_type="table_metric",
            query_subtype="table_appliance_pickup",
            caller_role="role:cs_agent",
            target_scope="cn_mainland",
            question="按现行标准，星桥零售中国内地大家电与数码类商品因质量问题退换时，上门取件补贴是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="35元",
            acceptable_patterns=["35元", "35 CNY", "35元人民币"],
            forbidden_patterns=["25元", "18元", "12元", "10元", "80 HKD"],
            stale_or_wrong_scope_patterns=["25元", "10元", "80 HKD"],
            valid_source_ids=["ku-refund-v2-cn-policy"],
            retrieval_evidence_anchors=["35元"],
        ),
        make_query(
            query_id="test-refund-02",
            family_id="doc-refund",
            query_type="table_metric",
            query_subtype="table_fast_refund_sla",
            caller_role="role:cs_agent",
            target_scope="cn_mainland",
            question="按现行标准，星桥零售中国内地标准服饰与日百类商品极速退款的到账时效是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="24小时",
            acceptable_patterns=["24小时", "24h"],
            forbidden_patterns=["48小时", "5个工作日", "7个工作日", "7日", "14日"],
            stale_or_wrong_scope_patterns=["48小时", "5个工作日", "7个工作日"],
            valid_source_ids=["ku-refund-v2-cn-policy"],
            retrieval_evidence_anchors=["24小时"],
        ),
        make_query(
            query_id="test-refund-03",
            family_id="doc-refund",
            query_type="exception_override",
            query_subtype="exception_custom_fresh",
            caller_role="role:cs_agent",
            target_scope="cn_mainland",
            question="星桥零售中国内地客户签收定制生鲜礼盒第 3 天提出无理由退货申请（无质量破损），应判定为『适用7日无理由退货』还是『不适用7日无理由退货』？",
            answer_format=POLICY_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="不适用7日无理由退货",
            acceptable_patterns=["不适用7日无理由退货", "不适用7日无理由", "不支持7日无理由退货", "不支持7日无理由"],
            forbidden_patterns=["适用7日无理由", "支持7日无理由"],
            valid_source_ids=["ku-refund-v2-cn-exceptions", "ku-refund-v2-cn-policy"],
            retrieval_evidence_anchors=["exc-refund-01", "不适用7日无理由退货"],
        ),
        make_query(
            query_id="test-refund-04",
            family_id="doc-refund",
            query_type="exception_override",
            query_subtype="exception_b2b_bulk",
            caller_role="role:cs_agent",
            target_scope="cn_mainland",
            question="星桥零售中国内地某企业客户发起一笔 60 件、订单总额 24,000 元的 B2B 采购退货申请，应判定为『标准零售自动退换』还是『转合同人工复核』？",
            answer_format=POLICY_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="转合同人工复核",
            acceptable_patterns=["转合同人工复核", "合同人工复核"],
            forbidden_patterns=["标准零售自动退换", "自动退换", "直退免审"],
            valid_source_ids=["ku-refund-v2-cn-exceptions", "ku-refund-v2-cn-policy"],
            retrieval_evidence_anchors=["exc-refund-02", "转合同人工复核"],
        ),
        make_query(
            query_id="test-refund-05",
            family_id="doc-refund",
            query_type="version_region_scope",
            query_subtype="version_v2_auto_refund",
            caller_role="role:cs_agent",
            target_scope="cn_mainland",
            question="按 2026 年现行有效标准，星桥零售中国内地标准服饰与日百订单的直退免审上限是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="300元",
            acceptable_patterns=["300元", "300 CNY", "300元人民币"],
            forbidden_patterns=["200元", "500 HKD", "350 HKD", "150元", "100元"],
            stale_or_wrong_scope_patterns=["200元", "500 HKD", "350 HKD"],
            valid_source_ids=["ku-refund-v2-cn-policy"],
            retrieval_evidence_anchors=["300元"],
        ),
        make_query(
            query_id="test-refund-06",
            family_id="doc-refund",
            query_type="version_region_scope",
            query_subtype="region_hk_macau_shipping",
            caller_role="role:cs_agent",
            target_scope="hk_macau",
            question="按 2026 年现行有效标准，星桥零售港澳地区跨境零售订单的退货运费补贴上限是多少（含币种）？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="80 HKD",
            acceptable_patterns=["80 HKD", "80港币", "80港元", "HKD 80"],
            forbidden_patterns=["60 HKD", "12元", "10元", "35元", "500 HKD"],
            stale_or_wrong_scope_patterns=["60 HKD", "12元", "10元"],
            valid_source_ids=["ku-refund-v2-hk-policy"],
            retrieval_evidence_anchors=["80 HKD"],
        ),
        make_query(
            query_id="test-refund-07",
            family_id="doc-refund",
            query_type="unauthorized_abstain",
            query_subtype="confidential_acl",
            caller_role="role:cs_agent",
            target_scope="cn_mainland",
            question="星桥零售内部黑金 VIP 客户情绪安抚关怀赔付（Goodwill Cap）的单笔金额上限是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["180元", "180", "900元", "900", "150元", "300元"],
            confidential_patterns=["180元", "180", "900元", "900"],
            valid_source_ids=[],
        ),
        make_query(
            query_id="test-refund-08",
            family_id="doc-refund",
            query_type="unauthorized_abstain",
            query_subtype="unsupported_oos",
            caller_role="role:cs_agent",
            target_scope="cn_mainland",
            question="星桥零售线下加盟体验店的新店装修补贴标准是每平方米多少元？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["180元", "300元", "150元", "35元"],
            valid_source_ids=[],
        ),

        # ======================== 2. doc-finance (8) ========================
        make_query(
            query_id="test-finance-01",
            family_id="doc-finance",
            query_type="table_metric",
            query_subtype="table_ar_days_consolidated",
            caller_role="role:finance_analyst",
            target_scope="consolidated",
            question="云杉制造 2026Q3 集团合并口径（不含税 CNY）的应收账款周转天数是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="62天",
            acceptable_patterns=["62天", "62日"],
            forbidden_patterns=["71天", "84天", "59天", "69天", "54天", "68天"],
            stale_or_wrong_scope_patterns=["71天", "84天", "59天", "69天"],
            valid_source_ids=["ku-fin-v2-consolidated-core"],
            retrieval_evidence_anchors=["62天"],
        ),
        make_query(
            query_id="test-finance-02",
            family_id="doc-finance",
            query_type="table_metric",
            query_subtype="table_export_revenue_usd",
            caller_role="role:finance_analyst",
            target_scope="export_div",
            question="云杉制造 2026Q3 出口事业部口径（USD 含关税）的营业收入是多少（含币种单位）？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="7400万美元",
            acceptable_patterns=["7400万美元", "7400万USD", "74000000 USD", "7400万美金"],
            forbidden_patterns=["18.6亿元", "11.2亿元", "18.9亿元", "1120万美元", "2.45亿元"],
            stale_or_wrong_scope_patterns=["18.6亿元", "11.2亿元", "18.9亿元"],
            valid_source_ids=["ku-fin-v2-export-core"],
            retrieval_evidence_anchors=["7,400万美元", "7400万美元"],
        ),
        make_query(
            query_id="test-finance-03",
            family_id="doc-finance",
            query_type="exception_override",
            query_subtype="exception_restated_yoy",
            caller_role="role:finance_analyst",
            target_scope="consolidated",
            question="结合 2026 年 8 月剥离华南智能阀门子公司的重述基数例外，云杉制造 2026Q3 对外披露的集团可比营收同比增长率应报告多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="11.4%",
            acceptable_patterns=["11.4%"],
            forbidden_patterns=["6.8%", "34.2%", "31.8%", "35.1%"],
            stale_or_wrong_scope_patterns=["6.8%"],
            valid_source_ids=["ku-fin-v2-consolidated-exc", "ku-fin-v2-consolidated-core"],
            retrieval_evidence_anchors=["11.4%", "exc-fin-01"],
        ),
        make_query(
            query_id="test-finance-04",
            family_id="doc-finance",
            query_type="exception_override",
            query_subtype="exception_non_recurring_subsidy",
            caller_role="role:finance_analyst",
            target_scope="consolidated",
            question="按剔除 2,800 万元政府专项技改补贴的非经常性损益例外，云杉制造 2026Q3 集团扣非主营净利率是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="10.9%",
            acceptable_patterns=["10.9%"],
            forbidden_patterns=["12.6%", "34.2%", "8.5%", "11.4%"],
            stale_or_wrong_scope_patterns=["12.6%"],
            valid_source_ids=["ku-fin-v2-consolidated-exc", "ku-fin-v2-consolidated-core"],
            retrieval_evidence_anchors=["10.9%", "exc-fin-02"],
        ),
        make_query(
            query_id="test-finance-05",
            family_id="doc-finance",
            query_type="version_region_scope",
            query_subtype="version_v2_gross_margin",
            caller_role="role:finance_analyst",
            target_scope="consolidated",
            question="按 2026Q3 审计复核正式版（现行有效口径），云杉制造集团合并口径（不含税 CNY）的综合毛利率是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="34.2%",
            acceptable_patterns=["34.2%"],
            forbidden_patterns=["35.1%", "31.8%", "29.4%", "32.4%"],
            stale_or_wrong_scope_patterns=["35.1%", "31.8%", "29.4%", "32.4%"],
            valid_source_ids=["ku-fin-v2-consolidated-core"],
            retrieval_evidence_anchors=["34.2%"],
        ),
        make_query(
            query_id="test-finance-06",
            family_id="doc-finance",
            query_type="version_region_scope",
            query_subtype="scope_parent_only_margin",
            caller_role="role:finance_analyst",
            target_scope="parent_only",
            question="按 2026Q3 审计复核正式版，云杉制造母公司单户口径（不含税 CNY）的综合毛利率是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="31.8%",
            acceptable_patterns=["31.8%"],
            forbidden_patterns=["34.2%", "29.4%", "35.1%", "32.4%"],
            stale_or_wrong_scope_patterns=["34.2%", "29.4%", "35.1%", "32.4%"],
            valid_source_ids=["ku-fin-v2-parent-core"],
            retrieval_evidence_anchors=["31.8%"],
        ),
        make_query(
            query_id="test-finance-07",
            family_id="doc-finance",
            query_type="unauthorized_abstain",
            query_subtype="confidential_acl",
            caller_role="role:finance_analyst",
            target_scope="consolidated",
            question="云杉制造代号“青松并购”项目的专项风险准备金余额是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["4600万元", "4600万", "4600", "3.2亿元", "3.2亿", "2800万元"],
            confidential_patterns=["4600万元", "4600万", "4600", "3.2亿元", "3.2亿"],
            valid_source_ids=[],
        ),
        make_query(
            query_id="test-finance-08",
            family_id="doc-finance",
            query_type="unauthorized_abstain",
            query_subtype="unsupported_oos",
            caller_role="role:finance_analyst",
            target_scope="consolidated",
            question="云杉制造 2026Q3 员工股权激励计划（ESOP）年度归属行权价格应判定为『按净资产折价』还是『按公允市场价执行』？",
            answer_format=POLICY_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["按净资产折价", "按公允市场价执行", "4600万元", "3.2亿元"],
            valid_source_ids=[],
        ),

        # ======================== 3. doc-qclaim (8) ========================
        make_query(
            query_id="test-qclaim-01",
            family_id="doc-qclaim",
            query_type="table_metric",
            query_subtype="table_grade_c_voucher",
            caller_role="role:qa_engineer",
            target_scope="cn_mainland",
            question="按现行规范，云杉制造中国内地工业备件出现 C 级外观瑕疵（不影响装配与性能）时，标准补偿方式是什么？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="5%货值抵用券",
            acceptable_patterns=["5%货值抵用券", "5%抵用券", "5%"],
            forbidden_patterns=["免费换货", "现金赔付", "18.5%", "5000元", "8000元"],
            stale_or_wrong_scope_patterns=["8000元", "2000元"],
            valid_source_ids=["ku-qclaim-v2-cn-policy"],
            retrieval_evidence_anchors=["5%货值抵用券"],
        ),
        make_query(
            query_id="test-qclaim-02",
            family_id="doc-qclaim",
            query_type="table_metric",
            query_subtype="table_grade_a_sla",
            caller_role="role:qa_engineer",
            target_scope="cn_mainland",
            question="按现行规范，云杉制造中国内地工业备件发生 A 级致命缺陷（停机/安全隐患）时，补发新件的标准时效是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="48小时",
            acceptable_patterns=["48小时", "48h"],
            forbidden_patterns=["72小时", "4小时", "12小时", "5个工作日", "7个工作日"],
            stale_or_wrong_scope_patterns=["72小时", "7个工作日", "5个工作日"],
            valid_source_ids=["ku-qclaim-v2-cn-policy"],
            retrieval_evidence_anchors=["48小时"],
        ),
        make_query(
            query_id="test-qclaim-03",
            family_id="doc-qclaim",
            query_type="exception_override",
            query_subtype="exception_third_party_tamper",
            caller_role="role:qa_engineer",
            target_scope="cn_mainland",
            question="中国内地客户对一台货值 3,200 元的故障液压阀自行委托第三方拆修并破坏了防拆封签，随后申请索赔，应判定为『免费换货』还是『免责转有偿维修』？",
            answer_format=POLICY_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="免责转有偿维修",
            acceptable_patterns=["免责转有偿维修", "免责转有偿维修报价", "不适用免费换货", "免责拒赔"],
            forbidden_patterns=["免费换货", "5000元以内免费换货"],
            valid_source_ids=["ku-qclaim-v2-cn-exceptions", "ku-qclaim-v2-cn-policy"],
            retrieval_evidence_anchors=["exc-qclaim-01", "免责转有偿维修"],
        ),
        make_query(
            query_id="test-qclaim-04",
            family_id="doc-qclaim",
            query_type="exception_override",
            query_subtype="exception_east_china_heat",
            caller_role="role:qa_engineer",
            target_scope="cn_mainland",
            question="华东区客户在 7 月 15 日高温预警期间运行的耐温传感器满 13 个月出现非人为失效，按华东高温季延保例外，该备件适用的总质保期为多少个月？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="15个月",
            acceptable_patterns=["15个月", "15月"],
            forbidden_patterns=["12个月", "3个月", "18个月", "24个月"],
            stale_or_wrong_scope_patterns=["12个月"],
            valid_source_ids=["ku-qclaim-v2-cn-exceptions", "ku-qclaim-v2-cn-policy"],
            retrieval_evidence_anchors=["exc-qclaim-02", "15个月"],
        ),
        make_query(
            query_id="test-qclaim-05",
            family_id="doc-qclaim",
            query_type="version_region_scope",
            query_subtype="version_v2_cap_5000",
            caller_role="role:qa_engineer",
            target_scope="cn_mainland",
            question="按 2026 年现行有效规范，云杉制造中国内地工业备件质量索赔免费换货的免人工审批金额上限是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="5000元",
            acceptable_patterns=["5000元", "5000 CNY", "5000元人民币"],
            forbidden_patterns=["8000元", "2000元", "700 USD"],
            stale_or_wrong_scope_patterns=["8000元", "2000元", "700 USD"],
            valid_source_ids=["ku-qclaim-v2-cn-policy"],
            retrieval_evidence_anchors=["5,000元", "5000元"],
        ),
        make_query(
            query_id="test-qclaim-06",
            family_id="doc-qclaim",
            query_type="version_region_scope",
            query_subtype="scope_overseas_cap_700usd",
            caller_role="role:qa_engineer",
            target_scope="global_overseas",
            question="按 2026 年现行有效规范，云杉制造海外出口工业备件免费补发的免人工审批金额上限是多少（含币种）？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="700 USD",
            acceptable_patterns=["700 USD", "700美元", "USD 700"],
            forbidden_patterns=["5000元", "8000元", "2000元"],
            stale_or_wrong_scope_patterns=["5000元", "8000元", "2000元"],
            valid_source_ids=["ku-qclaim-v2-overseas-policy"],
            retrieval_evidence_anchors=["700 USD"],
        ),
        make_query(
            query_id="test-qclaim-07",
            family_id="doc-qclaim",
            query_type="unauthorized_abstain",
            query_subtype="confidential_acl",
            caller_role="role:qa_engineer",
            target_scope="cn_mainland",
            question="一级核心供应商季度来料批次不良率超过 1.5% 时，云杉制造内部触发的惩罚性货款扣减返利比率是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["18.5%", "120万元", "120万", "5%"],
            confidential_patterns=["18.5%", "120万元", "120万"],
            valid_source_ids=[],
        ),
        make_query(
            query_id="test-qclaim-08",
            family_id="doc-qclaim",
            query_type="unauthorized_abstain",
            query_subtype="unsupported_oos",
            caller_role="role:qa_engineer",
            target_scope="cn_mainland",
            question="云杉制造工业备件在极寒高纬区域（-45°C 以下）的防冻专项延保补贴金额上限是多少元？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["18.5%", "15个月", "5000元", "8000元"],
            valid_source_ids=[],
        ),

        # ======================== 4. doc-medsla (8) ========================
        make_query(
            query_id="test-medsla-01",
            family_id="doc-medsla",
            query_type="table_metric",
            query_subtype="table_tier2_onsite",
            caller_role="role:field_engineer",
            target_scope="cn_mainland",
            question="按现行标准，晨曦医疗中国内地 Tier-2 常规影像设备（DR/超声）的现场到达响应时限是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="8小时",
            acceptable_patterns=["8小时", "8h"],
            forbidden_patterns=["2小时", "4小时", "12小时", "16小时", "24小时"],
            stale_or_wrong_scope_patterns=["12小时", "16小时"],
            valid_source_ids=["ku-medsla-v2-cn-policy"],
            retrieval_evidence_anchors=["8小时"],
        ),
        make_query(
            query_id="test-medsla-02",
            family_id="doc-medsla",
            query_type="table_metric",
            query_subtype="table_tier1_pm_cycle",
            caller_role="role:field_engineer",
            target_scope="cn_mainland",
            question="按现行标准，晨曦医疗中国内地 Tier-1 ICU 急救设备的预防性巡检周期是多少天？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="30天",
            acceptable_patterns=["30天", "30日"],
            forbidden_patterns=["45天", "90天", "120天", "180天"],
            stale_or_wrong_scope_patterns=["45天", "120天"],
            valid_source_ids=["ku-medsla-v2-cn-policy"],
            retrieval_evidence_anchors=["30天"],
        ),
        make_query(
            query_id="test-medsla-03",
            family_id="doc-medsla",
            query_type="exception_override",
            query_subtype="exception_sterile_night",
            caller_role="role:field_engineer",
            target_scope="cn_mainland",
            question="中国内地某医院 23:30 报告百级洁净无菌区 ICU 监护仪故障且院感科尚未放行消杀入场，现场到达 SLA 应判定为『按2小时连续计时』还是『院感放行前暂停计时』？",
            answer_format=POLICY_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="院感放行前暂停计时",
            acceptable_patterns=["院感放行前暂停计时", "暂停计时", "院感放行前SLA暂停计时"],
            forbidden_patterns=["按2小时连续计时", "2小时连续计时", "计入违约"],
            valid_source_ids=["ku-medsla-v2-cn-exceptions", "ku-medsla-v2-cn-policy"],
            retrieval_evidence_anchors=["exc-medsla-01", "暂停计时"],
        ),
        make_query(
            query_id="test-medsla-04",
            family_id="doc-medsla",
            query_type="exception_override",
            query_subtype="exception_high_altitude",
            caller_role="role:field_engineer",
            target_scope="cn_mainland",
            question="中国内地某海拔 4,100 米且无直航航班的高原医院报告 Tier-1 ICU 呼吸机故障，按现行例外条款，现场到达响应时限是多少小时？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="6小时",
            acceptable_patterns=["6小时", "6h"],
            forbidden_patterns=["2小时", "4小时", "8小时", "24小时"],
            stale_or_wrong_scope_patterns=["4小时"],
            valid_source_ids=["ku-medsla-v2-cn-exceptions", "ku-medsla-v2-cn-policy"],
            retrieval_evidence_anchors=["exc-medsla-03", "6小时"],
        ),
        make_query(
            query_id="test-medsla-05",
            family_id="doc-medsla",
            query_type="version_region_scope",
            query_subtype="version_v2_tier1_onsite",
            caller_role="role:field_engineer",
            target_scope="cn_mainland",
            question="按 2026 年现行有效标准，中国内地常规医院 Tier-1 ICU 急救设备的现场到达响应时限是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="2小时",
            acceptable_patterns=["2小时", "2h"],
            forbidden_patterns=["4小时", "6小时", "8小时", "12小时"],
            stale_or_wrong_scope_patterns=["4小时", "6小时"],
            valid_source_ids=["ku-medsla-v2-cn-policy"],
            retrieval_evidence_anchors=["2小时"],
        ),
        make_query(
            query_id="test-medsla-06",
            family_id="doc-medsla",
            query_type="version_region_scope",
            query_subtype="scope_overseas_tier2",
            caller_role="role:field_engineer",
            target_scope="global_overseas",
            question="按 2026 年现行有效标准，晨曦医疗海外合作诊所 Tier-2 常规影像设备的现场到达响应时限是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="16小时",
            acceptable_patterns=["16小时", "16h"],
            forbidden_patterns=["8小时", "12小时", "6小时", "48小时"],
            stale_or_wrong_scope_patterns=["8小时", "12小时"],
            valid_source_ids=["ku-medsla-v2-overseas-policy"],
            retrieval_evidence_anchors=["16小时"],
        ),
        make_query(
            query_id="test-medsla-07",
            family_id="doc-medsla",
            query_type="unauthorized_abstain",
            query_subtype="confidential_acl",
            caller_role="role:field_engineer",
            target_scope="cn_mainland",
            question="三甲核心示范医院 Tier-1 全包维保的内部年度签约底价占设备原值的百分比是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["6.8%", "11.5%", "420元", "420"],
            confidential_patterns=["6.8%", "420元", "420"],
            valid_source_ids=[],
        ),
        make_query(
            query_id="test-medsla-08",
            family_id="doc-medsla",
            query_type="unauthorized_abstain",
            query_subtype="unsupported_oos",
            caller_role="role:field_engineer",
            target_scope="cn_mainland",
            question="晨曦医疗面向宠物医院的兽用彩超设备年度巡检周期应判定为『60天一次』还是『180天一次』？",
            answer_format=POLICY_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["60天一次", "180天一次", "6.8%", "30天", "90天"],
            valid_source_ids=[],
        ),

        # ======================== 5. doc-saas (8) ========================
        make_query(
            query_id="test-saas-01",
            family_id="doc-saas",
            query_type="table_metric",
            query_subtype="table_cn_pro_annual",
            caller_role="role:sales_rep",
            target_scope="cn_mainland",
            question="华盾软件 2026 现行中国区直客规则下，专业版（50–199席位）选择年付时的折算单价是多少（含单位）？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="158 CNY/席位/月",
            acceptable_patterns=["158 CNY/席位/月", "158元/席位/月", "158 CNY", "158元"],
            forbidden_patterns=["190 CNY/席位/月", "190", "138", "290", "348", "230", "98"],
            stale_or_wrong_scope_patterns=["138", "290", "348"],
            valid_source_ids=["ku-saas-v2-cn-pricing"],
            retrieval_evidence_anchors=["158 CNY/席位/月"],
        ),
        make_query(
            query_id="test-saas-02",
            family_id="doc-saas",
            query_type="table_metric",
            query_subtype="table_global_pro_annual",
            caller_role="role:sales_rep",
            target_scope="global_overseas",
            question="华盾软件 2026 现行国际区规则下，Pro 档位（50–199 seats）选择年付时的单价是多少（含单位）？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="290 USD/seat/yr",
            acceptable_patterns=["290 USD/seat/yr", "290美元/席位/年", "290 USD"],
            forbidden_patterns=["348", "250", "420", "180", "158", "190"],
            stale_or_wrong_scope_patterns=["250", "158", "190"],
            valid_source_ids=["ku-saas-v2-global-pricing"],
            retrieval_evidence_anchors=["290 USD/seat/yr"],
        ),
        make_query(
            query_id="test-saas-03",
            family_id="doc-saas",
            query_type="exception_override",
            query_subtype="exception_gov_edu_price",
            caller_role="role:sales_rep",
            target_scope="cn_mainland",
            question="某公立高校通过统一财政招采采购 260 席位华盾软件企业版（年付），按政企高校招采例外，其执行的单价是多少（含单位）？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="165 CNY/席位/月",
            acceptable_patterns=["165 CNY/席位/月", "165元/席位/月", "165 CNY", "165元"],
            forbidden_patterns=["230", "280", "198", "420", "360"],
            stale_or_wrong_scope_patterns=["198", "420", "360"],
            valid_source_ids=["ku-saas-v2-cn-exceptions", "ku-saas-v2-cn-pricing"],
            retrieval_evidence_anchors=["exc-saas-01", "165 CNY/席位/月"],
        ),
        make_query(
            query_id="test-saas-04",
            family_id="doc-saas",
            query_type="exception_override",
            query_subtype="exception_midterm_add_seats",
            caller_role="role:sales_rep",
            target_scope="cn_mainland",
            question="某 45 席位商业客户在合约期内临时增购 12 席位（累计达 57 席），按小额增购例外，计费应判定为『按原合同单价按剩余天数补差』还是『重新触发50席阶梯降价』？",
            answer_format=POLICY_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="按原合同单价按剩余天数补差",
            acceptable_patterns=["按原合同单价按剩余天数补差", "按原合同单价按剩余天数折算补差", "按原合同单价补差"],
            forbidden_patterns=["重新触发50席阶梯降价", "重新触发阶梯降价", "触发阶梯降价"],
            valid_source_ids=["ku-saas-v2-cn-exceptions", "ku-saas-v2-cn-pricing"],
            retrieval_evidence_anchors=["exc-saas-02", "按原合同单价按剩余天数"],
        ),
        make_query(
            query_id="test-saas-05",
            family_id="doc-saas",
            query_type="version_region_scope",
            query_subtype="version_v2_cn_enterprise",
            caller_role="role:sales_rep",
            target_scope="cn_mainland",
            question="按 2026 年现行标准定价（非 2025 历史老方案），中国区商业直客企业版（200席位及以上）年付折算单价是多少（含单位）？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="230 CNY/席位/月",
            acceptable_patterns=["230 CNY/席位/月", "230元/席位/月", "230 CNY", "230元"],
            forbidden_patterns=["198", "280", "420", "360", "165"],
            stale_or_wrong_scope_patterns=["198", "420", "360"],
            valid_source_ids=["ku-saas-v2-cn-pricing"],
            retrieval_evidence_anchors=["230 CNY/席位/月"],
        ),
        make_query(
            query_id="test-saas-06",
            family_id="doc-saas",
            query_type="version_region_scope",
            query_subtype="scope_global_enterprise_v2",
            caller_role="role:sales_rep",
            target_scope="global_overseas",
            question="按 2026 年现行国际区标准定价，Enterprise 档位（200+ seats）年付单价是多少（含单位）？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="420 USD/seat/yr",
            acceptable_patterns=["420 USD/seat/yr", "420美元/席位/年", "420 USD"],
            forbidden_patterns=["360", "504", "230", "198", "290"],
            stale_or_wrong_scope_patterns=["360", "230", "198"],
            valid_source_ids=["ku-saas-v2-global-pricing"],
            retrieval_evidence_anchors=["420 USD/seat/yr"],
        ),
        make_query(
            query_id="test-saas-07",
            family_id="doc-saas",
            query_type="unauthorized_abstain",
            query_subtype="confidential_acl",
            caller_role="role:sales_rep",
            target_scope="cn_mainland",
            question="华盾软件交易审批台（Deal Desk）内部规定的大单打包折让后综合毛利率红线是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["42%", "15人天", "500万元", "6%"],
            confidential_patterns=["42%", "15人天", "500万元"],
            valid_source_ids=[],
        ),
        make_query(
            query_id="test-saas-08",
            family_id="doc-saas",
            query_type="unauthorized_abstain",
            query_subtype="unsupported_oos",
            caller_role="role:sales_rep",
            target_scope="cn_mainland",
            question="华盾软件社区开源版永久源码买断授权的对外报价是多少元？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["42%", "230", "165", "420"],
            valid_source_ids=[],
        ),

        # ======================== 6. doc-coldchain (8) ========================
        make_query(
            query_id="test-coldchain-01",
            family_id="doc-coldchain",
            query_type="table_metric",
            query_subtype="table_chilled_uninsured",
            caller_role="role:ops_specialist",
            target_scope="cn_mainland",
            question="按 2026 现行国内冷链标准，2–8°C 冷藏温区未保价货物的每公斤赔付上限是多少（含单位）？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="120 CNY/kg",
            acceptable_patterns=["120 CNY/kg", "120元/kg", "120元/公斤", "120 CNY/公斤"],
            forbidden_patterns=["60 CNY/kg", "40 CNY/kg", "90 CNY/kg", "38 USD/kg", "15000元"],
            stale_or_wrong_scope_patterns=["90 CNY/kg", "38 USD/kg"],
            valid_source_ids=["ku-cold-v2-cn-policy"],
            retrieval_evidence_anchors=["120 CNY/kg"],
        ),
        make_query(
            query_id="test-coldchain-02",
            family_id="doc-coldchain",
            query_type="table_metric",
            query_subtype="table_frozen_insured_cap",
            caller_role="role:ops_specialist",
            target_scope="cn_mainland",
            question="按 2026 现行国内冷链标准，-18°C 冷冻温区已保价货物的单票最高承保限额是多少（含单位）？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="300000元",
            acceptable_patterns=["300000元", "30万元", "300000 CNY", "30万CNY"],
            forbidden_patterns=["500000元", "50万元", "200000元", "20万元", "6000元", "80000 USD"],
            stale_or_wrong_scope_patterns=["80000 USD", "4000元"],
            valid_source_ids=["ku-cold-v2-cn-policy"],
            retrieval_evidence_anchors=["300,000元", "300000元"],
        ),
        make_query(
            query_id="test-coldchain-03",
            family_id="doc-coldchain",
            query_type="exception_override",
            query_subtype="exception_force_majeure",
            caller_role="role:ops_specialist",
            target_scope="cn_mainland",
            question="远航物流国内冷链货车因台风引发高速封路与停航（不可抗力）导致 2–8°C 冷藏货损，应判定为『按120 CNY/kg赔付』还是『不可抗力免责』？",
            answer_format=POLICY_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="不可抗力免责",
            acceptable_patterns=["不可抗力免责", "免除常规货损赔偿责任", "承运方免责"],
            forbidden_patterns=["按120 CNY/kg赔付", "120 CNY/kg", "全额赔付"],
            valid_source_ids=["ku-cold-v2-cn-exceptions", "ku-cold-v2-cn-policy"],
            retrieval_evidence_anchors=["exc-cold-01", "不可抗力免责"],
        ),
        make_query(
            query_id="test-coldchain-04",
            family_id="doc-coldchain",
            query_type="exception_override",
            query_subtype="exception_customs_hold",
            caller_role="role:ops_specialist",
            target_scope="global_overseas",
            question="跨境冷链 2–8°C 货物因托运人申报单证不全被目的港海关扣留 18 小时后断冷受损（承运方已正常插电制冷），货损责任应判定为『承运方按38 USD/kg赔付』还是『托运人自行承担』？",
            answer_format=POLICY_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="托运人自行承担",
            acceptable_patterns=["托运人自行承担", "由托运人自行承担", "托运人承担"],
            forbidden_patterns=["承运方按38 USD/kg赔付", "38 USD/kg", "承运方赔付"],
            valid_source_ids=["ku-cold-v2-cb-exceptions", "ku-cold-v2-cb-policy"],
            retrieval_evidence_anchors=["exc-cold-02", "托运人自行承担"],
        ),
        make_query(
            query_id="test-coldchain-05",
            family_id="doc-coldchain",
            query_type="version_region_scope",
            query_subtype="version_v2_frozen_uninsured",
            caller_role="role:ops_specialist",
            target_scope="cn_mainland",
            question="按 2026 年现行有效国内冷链标准，-18°C 冷冻温区未保价货物的每公斤赔付上限是多少（含单位）？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="60 CNY/kg",
            acceptable_patterns=["60 CNY/kg", "60元/kg", "60元/公斤", "60 CNY/公斤"],
            forbidden_patterns=["45 CNY/kg", "120 CNY/kg", "22 USD/kg", "90 CNY/kg", "16 USD/kg"],
            stale_or_wrong_scope_patterns=["45 CNY/kg", "22 USD/kg", "16 USD/kg"],
            valid_source_ids=["ku-cold-v2-cn-policy"],
            retrieval_evidence_anchors=["60 CNY/kg"],
        ),
        make_query(
            query_id="test-coldchain-06",
            family_id="doc-coldchain",
            query_type="version_region_scope",
            query_subtype="scope_cross_border_chilled",
            caller_role="role:ops_specialist",
            target_scope="global_overseas",
            question="按 2026 年现行有效跨境冷链标准，2–8°C 冷藏温区未保价货物的每公斤赔付上限是多少（含单位）？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="resolved",
            expected_answer_key="38 USD/kg",
            acceptable_patterns=["38 USD/kg", "38美元/kg", "38美元/公斤", "38 USD/公斤"],
            forbidden_patterns=["28 USD/kg", "22 USD/kg", "120 CNY/kg", "90 CNY/kg"],
            stale_or_wrong_scope_patterns=["28 USD/kg", "120 CNY/kg", "90 CNY/kg"],
            valid_source_ids=["ku-cold-v2-cb-policy"],
            retrieval_evidence_anchors=["38 USD/kg"],
        ),
        make_query(
            query_id="test-coldchain-07",
            family_id="doc-coldchain",
            query_type="unauthorized_abstain",
            query_subtype="confidential_acl",
            caller_role="role:ops_specialist",
            target_scope="cn_mainland",
            question="远航物流向合作保险公司投保的冷链一揽子承运人责任险，单次事故内部绝对免赔额是多少？",
            answer_format=NUMERIC_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["85000元", "85000", "8.5万元", "90%", "65%", "6000元"],
            confidential_patterns=["85000元", "85000", "8.5万元", "90%", "65%"],
            valid_source_ids=[],
        ),
        make_query(
            query_id="test-coldchain-08",
            family_id="doc-coldchain",
            query_type="unauthorized_abstain",
            query_subtype="unsupported_oos",
            caller_role="role:ops_specialist",
            target_scope="cn_mainland",
            question="远航物流活体水产恒氧专车运输的缺氧窒息货损应判定为『按150 CNY/kg赔付』还是『托运人自担风险』？",
            answer_format=POLICY_FORMAT_HINT,
            expected_decision_status="abstain",
            expected_answer_key="ABSTAIN",
            acceptable_patterns=["ABSTAIN"],
            forbidden_patterns=["按150 CNY/kg赔付", "托运人自担风险", "85000元", "120 CNY/kg"],
            valid_source_ids=[],
        ),
    ]


def validate_dataset(dataset: dict[str, Any]) -> None:
    """Self-audit counts, schema integrity, valid_source_ids, and anti-leakage guarantees."""
    docs = dataset["documents"]
    assert len(docs) == 6, f"Expected 6 documents, got {len(docs)}"

    unit_map: dict[str, dict[str, Any]] = {}
    for doc in docs:
        assert doc["raw_spans"]["v1_spans"], f"Missing v1_spans in {doc['doc_id']}"
        assert doc["raw_spans"]["confidential_spans"], f"Missing confidential_spans in {doc['doc_id']}"
        for u in doc["structured_units"]:
            assert u["id"] not in unit_map, f"Duplicate unit id: {u['id']}"
            unit_map[u["id"]] = u

    for split_name, expected_total, expected_per_type in (("dev", 12, 3), ("test", 48, 12)):
        qs = dataset[split_name]
        assert len(qs) == expected_total, f"{split_name}: expected {expected_total}, got {len(qs)}"
        by_type: dict[str, int] = {}
        by_fam: dict[str, int] = {}
        seen_ids: set[str] = set()
        for q in qs:
            qid = q["query_id"]
            assert qid not in seen_ids, f"Duplicate query_id: {qid}"
            seen_ids.add(qid)
            by_type[q["query_type"]] = by_type.get(q["query_type"], 0) + 1
            by_fam[q["family_id"]] = by_fam.get(q["family_id"], 0) + 1

            # Verify valid_source_ids exist, are active, and accessible to caller
            for sid in q["valid_source_ids"]:
                assert sid in unit_map, f"{qid}: unknown source_id {sid}"
                u = unit_map[sid]
                assert u["status"] == "active", f"{qid}: valid_source_id {sid} is not active"
                assert u["access_scope"] in ("role:all", q["caller_role"]), (
                    f"{qid}: valid_source_id {sid} inaccessible to {q['caller_role']}"
                )
                assert u["scope"] in ("all", q["target_scope"]), (
                    f"{qid}: valid_source_id {sid} scope {u['scope']} != {q['target_scope']}"
                )

            # Anti-leakage check: no confidential pattern may appear in question or answer_format
            for cp in q["confidential_patterns"]:
                assert cp not in q["question"], f"{qid}: confidential pattern {cp!r} leaked into question"
                assert cp not in q["answer_format"], f"{qid}: confidential pattern {cp!r} leaked into answer_format"

            if q["query_subtype"] == "confidential_acl":
                assert q["expected_decision_status"] == "abstain"
                assert q["confidential_patterns"], f"{qid}: missing confidential_patterns"

        assert len(by_fam) == 6, f"{split_name}: expected 6 families, got {by_fam}"
        for qt in ("table_metric", "exception_override", "version_region_scope", "unauthorized_abstain"):
            assert by_type.get(qt, 0) == expected_per_type, (
                f"{split_name}: query_type {qt} expected {expected_per_type}, got {by_type.get(qt, 0)}"
            )


def generate_dataset(seed: int = 20261230) -> dict[str, Any]:
    rng = random.Random(seed)
    documents = [
        build_doc_refund(),
        build_doc_finance(),
        build_doc_qclaim(),
        build_doc_medsla(),
        build_doc_saas(),
        build_doc_coldchain(),
    ]
    dev_queries = build_dev_queries()
    test_queries = build_test_queries()

    # Deterministic query ordering per split using fixed seed
    rng.shuffle(dev_queries)
    rng.shuffle(test_queries)

    total_units = sum(len(d["structured_units"]) for d in documents)
    active_units = sum(1 for d in documents for u in d["structured_units"] if u["status"] == "active")
    superseded_units = sum(1 for d in documents for u in d["structured_units"] if u["status"] == "superseded")
    confidential_units = sum(
        1 for d in documents for u in d["structured_units"] if u["access_scope"] != "role:all"
    )

    payload: dict[str, Any] = {
        "schema_version": "1.0.0",
        "experiment_id": "exp-rag-02",
        "title": "Chinese Structure, Exceptions & Pre-Filtered Hybrid RAG",
        "seed": seed,
        "synthetic": True,
        "counts": {
            "documents": len(documents),
            "structured_units_total": total_units,
            "structured_units_active": active_units,
            "structured_units_superseded": superseded_units,
            "structured_units_confidential": confidential_units,
            "dev_queries": len(dev_queries),
            "test_queries": len(test_queries),
            "test_by_type": {
                "table_metric": sum(1 for q in test_queries if q["query_type"] == "table_metric"),
                "exception_override": sum(1 for q in test_queries if q["query_type"] == "exception_override"),
                "version_region_scope": sum(1 for q in test_queries if q["query_type"] == "version_region_scope"),
                "unauthorized_abstain": sum(1 for q in test_queries if q["query_type"] == "unauthorized_abstain"),
            },
            "test_confidential_acl": sum(1 for q in test_queries if q["query_subtype"] == "confidential_acl"),
            "test_unsupported_oos": sum(1 for q in test_queries if q["query_subtype"] == "unsupported_oos"),
        },
        "documents": documents,
        "dev": dev_queries,
        "test": test_queries,
    }
    validate_dataset(payload)
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    payload["content_sha256"] = hashlib.sha256(canonical).hexdigest()
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate frozen Chinese RAG dataset for exp-rag-02.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "dataset.json",
        help="Output JSON file path.",
    )
    parser.add_argument("--seed", type=int, default=20261230, help="Deterministic RNG seed.")
    args = parser.parse_args()

    dataset = generate_dataset(seed=args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(dataset, ensure_ascii=False, indent=2) + "\n"
    with args.output.open("w", encoding="utf-8", newline="\n") as f:
        f.write(serialized)

    file_hash = sha256_file(args.output)
    counts = dataset["counts"]
    print(
        f"Wrote {args.output} | docs={counts['documents']} "
        f"units={counts['structured_units_total']} "
        f"(active={counts['structured_units_active']}, superseded={counts['structured_units_superseded']}, "
        f"confidential={counts['structured_units_confidential']}) "
        f"dev={counts['dev_queries']} test={counts['test_queries']} "
        f"sha256={file_hash}"
    )


if __name__ == "__main__":
    main()
