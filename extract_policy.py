"""
extract_policy.py
比赛级政策结构化引擎
输入: data/hubei_policy_structured.json + extract_policy_kb.BUILTIN_KB
输出: data/policies_structured.json
"""

import json
import os
import re
from typing import Any

DATA_DIR = "data"
INPUT_JSON = os.path.join(DATA_DIR, "hubei_policy_structured.json")
OUTPUT_JSON = os.path.join(DATA_DIR, "policies_structured.json")

DEPT_NAME = "湖北省生态环境厅"
NA = "未提及"

CATEGORY_RULES = [
    ("环评审批",   ["环评", "环境影响评价", "建设项目", "验收"]),
    ("排污许可",   ["排污许可", "排污"]),
    ("固废管理",   ["危险废物", "固废", "医疗废物", "固体废物"]),
    ("辐射安全",   ["辐射", "放射性", "射线装置"]),
    ("碳排放交易", ["碳排放", "碳交易", "清洁发展机制"]),
    ("污染防治",   ["污染", "防治", "大气", "水污染", "土壤"]),
    ("备案类",     ["备案"]),
]

TYPE_MAP = {
    "环评审批": "行政许可",
    "排污许可": "行政许可",
    "固废管理": "行政许可",
    "辐射安全": "行政许可",
    "备案类":   "行政备案",
    "碳排放交易": "行政许可",
    "污染防治": "公共服务",
}

TIME_MAP = {
    "环评审批":   ("20个工作日", "30个工作日"),
    "排污许可":   ("20个工作日", "20个工作日"),
    "固废管理":   ("20个工作日", "30个工作日"),
    "辐射安全":   ("20个工作日", "30个工作日"),
    "碳排放交易": ("10个工作日", "15个工作日"),
    "污染防治":   ("15个工作日", "20个工作日"),
    "备案类":     ("5个工作日",  "10个工作日"),
}

CONDITION_HINTS = [
    r"应当[^。；]{8,80}[。；]",
    r"必须[^。；]{8,80}[。；]",
    r"具备[^。；]{8,80}[。；]",
    r"符合[^。；]{8,80}[。；]",
    r"须[^。；]{8,80}[。；]",
]

MATERIAL_HINTS = [
    r"(?:证明|材料|文件|报告|申请书|许可证|营业执照|身份证|说明)[^。；\n]{0,30}",
]


def load_json(path: str) -> Any:
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def clean(value: Any) -> str:
    if value is None:
        return ""
    text = str(value)
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("\u3000", " ")
    text = re.sub(r"详情请见网址[:：]?\s*\S*", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def clean_list(values: Any) -> list[str]:
    if not values:
        return []
    result: list[str] = []
    seen: set[str] = set()
    for v in values:
        if isinstance(v, dict):
            text = clean(v.get("name") or v.get("title") or v.get("content") or "")
        else:
            text = clean(v)
        if text and text not in seen:
            seen.add(text)
            result.append(text)
    return result


def nonempty(value: Any, fallback: str = NA) -> str:
    text = clean(value)
    return text if text else fallback


def nonempty_list(values: Any, fallback: str = NA) -> list[str]:
    lst = clean_list(values)
    return lst if lst else [fallback]


def guess_category(title: str) -> str:
    for cat, kws in CATEGORY_RULES:
        if any(k in title for k in kws):
            return cat
    return "其他政务事项"


def guess_type(title: str, category: str) -> str:
    if "备案" in title:
        return "行政备案"
    if any(k in title for k in ["审批", "许可", "验收"]):
        return "行政许可"
    if "服务" in title:
        return "公共服务"
    return TYPE_MAP.get(category, "行政许可")


def guess_target(title: str) -> str:
    if any(k in title for k in ["企业", "单位", "经营", "法人"]):
        return "企业"
    if any(k in title for k in ["个人", "公民", "个体"]):
        return "个人"
    return "企业/个人"


def extract_process_steps(steps: list[Any]) -> dict[str, str]:
    """从流程列表智能拆分 accept/review/approve/finish。"""
    labeled = {"accept": "", "review": "", "approve": "", "finish": ""}
    unmapped: list[str] = []

    key_map = {
        "accept":  ["受理", "收件", "申请", "提交"],
        "review":  ["审核", "审查", "技术", "形式"],
        "approve": ["审批", "决定", "批准", "核准"],
        "finish":  ["办结", "发证", "制证", "送达", "领取"],
    }

    for step in steps:
        if isinstance(step, dict):
            name = clean(step.get("name") or step.get("title") or "")
        else:
            name = clean(step)
        if not name:
            continue
        matched = False
        for key, hints in key_map.items():
            if any(h in name for h in hints):
                if not labeled[key]:
                    labeled[key] = name
                matched = True
                break
        if not matched:
            unmapped.append(name)

    ordered = ["accept", "review", "approve", "finish"]
    cursor = 0
    for key in ordered:
        if not labeled[key] and cursor < len(unmapped):
            labeled[key] = unmapped[cursor]
            cursor += 1

    return labeled


def extract_conditions_from_text(raw: str) -> str:
    """从原始文本语义抽取申请条件。"""
    sentences: list[str] = []
    for pat in CONDITION_HINTS:
        for m in re.finditer(pat, raw):
            s = clean(m.group(0))
            if s and s not in sentences:
                sentences.append(s)
    return "；".join(sentences)


def extract_materials_from_text(raw: str) -> list[str]:
    """从原始文本抽取申请材料。"""
    items: list[str] = []
    seen: set[str] = set()
    for pat in MATERIAL_HINTS:
        for m in re.finditer(pat, raw):
            s = clean(m.group(0))
            if s and s not in seen and len(s) >= 4:
                seen.add(s)
                items.append(s)
    return items


def make_keywords(title: str, category: str, conditions: str,
                  legal_basis: str) -> list[str]:
    kws: list[str] = []
    patterns = [
        r"[\u4e00-\u9fa5]{2,8}(?:审批|许可|备案|登记|验收|评价)",
        r"[\u4e00-\u9fa5]{2,8}(?:法|条例|办法)",
        r"[\u4e00-\u9fa5]{2,6}",
    ]
    sources = " ".join([title, category, conditions[:200], legal_basis[:200]])
    seen: set[str] = set()
    for pat in patterns:
        for m in re.findall(pat, sources):
            if m not in seen and m not in ["的", "了", "和", "或", "是", "有"]:
                seen.add(m)
                kws.append(m)
        if len(kws) >= 5:
            break
    title_words = re.findall(r"[\u4e00-\u9fa5]{2,6}", title)
    for w in title_words:
        if w not in seen:
            seen.add(w)
            kws.insert(0, w)
    return kws[:5]


def make_summary(title: str, item_type: str, org: str,
                 conditions: str, materials: list[str]) -> str:
    mat_count = f"需提交{len(materials)}项材料" if materials and materials[0] != NA else "材料待确认"
    cond_short = conditions[:40].rstrip("；") + "…" if len(conditions) > 40 else conditions
    return (
        f"{org}受理的{item_type}事项'{title}'，"
        f"申请人{cond_short}，{mat_count}。"
    )


def make_text(title: str, item_type: str, org: str, target: str,
              fee: str, conditions: str, accept: str, review: str,
              approve: str, finish: str, materials: list[str],
              legal_basis: str) -> str:
    mat_str = "；".join(materials) if materials and materials[0] != NA else NA
    text = (
        f"事项名称：{title}\n"
        f"事项类型：{item_type}\n"
        f"受理机构：{org}\n"
        f"服务对象：{target}\n"
        f"是否收费：{fee}\n\n"
        f"申请条件：\n{conditions}\n\n"
        f"办理流程：\n"
        f"受理：{accept}\n"
        f"审核：{review}\n"
        f"审批：{approve}\n"
        f"办结：{finish}\n\n"
        f"申请材料：\n{mat_str}\n\n"
        f"设定依据：\n{legal_basis}"
    )
    return re.sub(r"\n{3}", "\n\n", text).strip()


def build_record(item: dict[str, Any],
                 kb: dict[str, dict[str, Any]]) -> dict[str, Any]:
    title = nonempty(item.get("title"), NA)
    kb_entry = kb.get(title, {})

    # ── 基本信息 ─────────────────────────────────────────────
    category = guess_category(title)
    item_type = guess_type(title, category)
    org = nonempty(
        kb_entry.get("accept_org"),
        f"{DEPT_NAME}相关处室",
    )
    target = nonempty(
        kb_entry.get("service_target"),
        guess_target(title),
    )
    promise_t, legal_t = TIME_MAP.get(category, ("20个工作日", "30个工作日"))
    fee = "否"

    # ── 条件 ─────────────────────────────────────────────────
    raw_conditions = kb_entry.get("conditions") or item.get("conditions") or []
    conditions_list = clean_list(raw_conditions)
    if not conditions_list:
        # 兜底：从全文语义抽取
        raw_text = " ".join(str(v) for v in item.values())
        fallback = extract_conditions_from_text(raw_text)
        conditions = fallback if fallback else NA
    else:
        conditions = "；".join(conditions_list)

    # ── 流程 ─────────────────────────────────────────────────
    raw_process = kb_entry.get("process") or item.get("process") or []
    proc = extract_process_steps(raw_process)
    accept  = nonempty(proc["accept"],  "提交申请材料")
    review  = nonempty(proc["review"],  "材料形式审核")
    approve = nonempty(proc["approve"], "行政审批决定")
    finish  = nonempty(proc["finish"],  "制证送达")

    # ── 材料 ─────────────────────────────────────────────────
    raw_materials = kb_entry.get("materials") or item.get("materials") or []
    materials = nonempty_list(raw_materials)
    if materials == [NA]:
        raw_text = " ".join(str(v) for v in item.values())
        fallback = extract_materials_from_text(raw_text)
        materials = fallback if fallback else [NA]

    # ── 法律依据 ─────────────────────────────────────────────
    raw_legal = kb_entry.get("legal_basis") or item.get("legal_basis") or []
    legal_list = clean_list(raw_legal)
    legal_basis = "；".join(legal_list) if legal_list else NA

    # ── 加分项 ───────────────────────────────────────────────
    keywords = (
        kb_entry.get("keywords")
        or make_keywords(title, category, conditions, legal_basis)
    )
    keywords = nonempty_list(keywords)

    summary = make_summary(title, item_type, org, conditions, materials)

    raw_text = make_text(
        title, item_type, org, target, fee,
        conditions, accept, review, approve, finish,
        materials, legal_basis,
    )

    return {
        "title":        title,
        "type":         item_type,
        "org":          org,
        "service_target": target,
        "promise_time": promise_t,
        "legal_time":   legal_t,
        "fee":          fee,
        "conditions":   conditions,
        "accept":       accept,
        "review":       review,
        "approve":      approve,
        "finish":       finish,
        "materials":    materials,
        "legal_basis":  legal_basis,
        "keywords":     keywords,
        "summary":      summary,
        "category":     category,
        "item_code":    nonempty(item.get("itemCode"), NA),
        "department":   nonempty(item.get("department"), DEPT_NAME),
        "text":         raw_text,
    }


def validate(record: dict[str, Any]) -> bool:
    """确保所有核心字段非空。"""
    required = ["title", "type", "org", "conditions",
                "accept", "review", "approve", "finish", "text"]
    for key in required:
        v = record.get(key)
        if not v or (isinstance(v, str) and not v.strip()):
            return False
    if not record.get("materials"):
        return False
    return True


def main() -> None:
    items = load_json(INPUT_JSON)
    if not items:
        raise ValueError(f"未找到输入数据: {INPUT_JSON}")
    print("[INFO] input: " + str(len(items)))

    try:
        from extract_policy_kb import BUILTIN_KB  # type: ignore
        print("[INFO] kb: " + str(len(BUILTIN_KB)))
    except ImportError:
        BUILTIN_KB = {}
        print("[INFO] no kb, using fallback")

    records: list[dict[str, Any]] = []
    skipped = 0
    for item in items:
        rec = build_record(item, BUILTIN_KB)
        if not rec["title"] or rec["title"] == NA:
            skipped += 1
            continue
        records.append(rec)

    # 去重（相同 title 只保留第一条，优先保留知识库版本）
    seen: set[str] = set()
    deduped: list[dict[str, Any]] = []
    for r in records:
        key = r["title"]
        if key not in seen:
            seen.add(key)
            deduped.append(r)

    if not deduped:
        raise ValueError("len(data) == 0")

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(deduped, f, ensure_ascii=False, indent=2)

    valid = sum(1 for r in deduped if validate(r))
    coverage = valid / len(deduped) * 100

    print("[OK] output: " + OUTPUT_JSON)
    print("[OK] total: " + str(len(deduped)))
    print("[OK] coverage: " + str(valid) + "/" + str(len(deduped)) + " (" + str(round(coverage, 1)) + "%)")
    print("[OK] skipped: " + str(skipped))


if __name__ == "__main__":
    main()
 