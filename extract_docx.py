"""
extract_docx.py
基于结构分块的 DOCX 事项信息提取脚本
用法:
  python extract_docx.py
  python extract_docx.py "C:\\path\\to\\file.docx"
"""

import json
import os
import re
import sys
from typing import Any

from docx import Document

DEFAULT_VALUE = "未提及"
DEFAULT_DOCX = r"C:\Users\Blake\Desktop\政策文件\危险废物跨省转移审批.docx"

SECTION_TITLES = {
    "基本信息": ["基本信息", "事项基本信息"],
    "窗口办理": ["窗口办理", "窗口受理", "办理地点", "办理窗口"],
    "受理条件": ["受理条件", "申请条件", "办理条件"],
    "办理流程": ["办理流程", "办理程序", "审批流程", "流程图"],
    "申请材料": ["申请材料", "材料清单", "提交材料", "申报材料"],
    "许可收费": ["许可收费", "收费", "收费依据", "是否收费"],
    "设定依据": ["设定依据", "法律依据", "政策依据", "法规依据"],
    "其他信息": ["其他信息", "常见问题", "咨询方式", "备注"],
}

OUTPUT_KEYS = [
    "标题", "事项类型", "受理机构", "办理时限", "法定时限", "服务对象",
    "是否收费", "申请条件", "办理流程", "申请材料", "设定依据",
    "办理地点", "咨询电话", "办理方式",
]


def norm(text: Any) -> str:
    if text is None:
        return ""
    text = str(text)
    text = text.replace("\u3000", " ")
    text = re.sub(r"https?://\S+|www\.\S+", "", text)
    text = re.sub(r"详情请见网址[:：]?\s*\S*", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def ensure_value(value: Any) -> Any:
    if isinstance(value, list):
        cleaned = [norm(v) for v in value if norm(v)]
        return cleaned if cleaned else [DEFAULT_VALUE]
    if isinstance(value, dict):
        return {k: ensure_value(v) for k, v in value.items()}
    text = norm(value)
    return text if text else DEFAULT_VALUE


def load_paragraphs(docx_path: str) -> list[str]:
    doc = Document(docx_path)
    paragraphs: list[str] = []
    for p in doc.paragraphs:
        text = norm(p.text)
        if text:
            paragraphs.append(text)
    return paragraphs


def canonical_section(title: str) -> str | None:
    text = norm(title)
    for canonical, aliases in SECTION_TITLES.items():
        if any(alias in text for alias in aliases):
            return canonical
    return None


def is_section_heading(text: str) -> bool:
    canonical = canonical_section(text)
    if not canonical:
        return False
    return len(text) <= 20 or text.endswith("：") or text.endswith(":")


def split_sections(paragraphs: list[str]) -> dict[str, str]:
    positions: list[tuple[str, int]] = []
    for idx, paragraph in enumerate(paragraphs):
        if is_section_heading(paragraph):
            canonical = canonical_section(paragraph)
            if canonical and (not positions or positions[-1][0] != canonical):
                positions.append((canonical, idx))

    sections: dict[str, str] = {}
    if not positions:
        sections["基本信息"] = "\n".join(paragraphs)
        print("已识别模块：", list(sections.keys()))
        return sections

    for i, (name, start_idx) in enumerate(positions):
        end_idx = positions[i + 1][1] if i + 1 < len(positions) else len(paragraphs)
        body = paragraphs[start_idx + 1:end_idx]
        sections[name] = norm("\n".join(body))

    print("已识别模块：", sections.keys())
    return sections


def first_chinese_title(paragraphs: list[str]) -> str:
    for line in paragraphs[:12]:
        text = norm(line)
        if not text:
            continue
        if re.search(r"https?://|www\.", text):
            continue
        if 4 <= len(text) <= 40 and re.search(r"[\u4e00-\u9fff]", text):
            if not canonical_section(text):
                return text
    return paragraphs[0] if paragraphs else DEFAULT_VALUE


def extract_labeled_value(text: str, labels: list[str], max_len: int = 80) -> str:
    block = norm(text)
    for label in labels:
        pattern = rf"{re.escape(label)}[：:]?\s*([^\n；。]{{1,{max_len}}})"
        match = re.search(pattern, block)
        if match:
            return norm(match.group(1))
    return ""


def extract_title(paragraphs: list[str], base_text: str) -> str:
    title = extract_labeled_value(base_text, ["事项名称", "名称", "事项名"], 60)
    if title and not re.search(r"https?://|www\.", title):
        return title
    return first_chinese_title(paragraphs)


def extract_item_type(basic_info: str) -> str:
    value = extract_labeled_value(basic_info, ["事项类型"], 30)
    if value:
        return value
    for candidate in ["行政许可", "其他行政权力", "行政确认", "行政备案", "公共服务"]:
        if candidate in basic_info:
            return candidate
    return DEFAULT_VALUE


def extract_org(basic_info: str, window_text: str, other_text: str) -> str:
    for block in [basic_info, window_text, other_text]:
        value = extract_labeled_value(block, ["受理机构", "受理单位", "实施机关", "承办机构", "办理机构"], 80)
        if value:
            return value
    return DEFAULT_VALUE


def extract_time(block: str, labels: list[str]) -> str:
    value = extract_labeled_value(block, labels, 50)
    if value:
        return value
    match = re.search(r"(\d+\s*(?:个)?工作日)", block)
    return norm(match.group(1)) if match else DEFAULT_VALUE


def extract_target(basic_info: str, other_text: str) -> str:
    for block in [basic_info, other_text]:
        value = extract_labeled_value(block, ["服务对象", "适用对象", "申请对象", "申请人"], 80)
        if value:
            return value
    return DEFAULT_VALUE


def extract_fee(fee_text: str, basic_info: str) -> str:
    merged = norm(fee_text + "\n" + basic_info)
    if re.search(r"不收费|免收费|免费|无需缴费", merged):
        return "不收费"
    if re.search(r"收费|缴费|费用", merged):
        return "收费"
    return DEFAULT_VALUE


def extract_conditions(section_text: str) -> str:
    text = norm(section_text)
    if not text:
        return DEFAULT_VALUE
    parts = [norm(p) for p in re.split(r"\n+", text) if norm(p)]
    parts = [re.sub(r"^[（(]?[一二三四五六七八九十\d]+[）).、]\s*", "", p) for p in parts]
    joined = "；".join([p for p in parts if p])
    return joined if joined else DEFAULT_VALUE


def split_sentences(text: str) -> list[str]:
    text = norm(text)
    if not text:
        return []
    items = re.split(r"[；。\n]+", text)
    return [norm(x) for x in items if norm(x)]


def extract_process(section_text: str) -> dict[str, str]:
    text = norm(section_text)
    result = {"受理": "", "审核": "", "审批": "", "办结": ""}

    labeled_map = {
        "受理": ["受理"],
        "审核": ["审核", "审查"],
        "审批": ["审批", "决定", "批准"],
        "办结": ["办结", "送达", "发证", "出件"],
    }

    for key, labels in labeled_map.items():
        for label in labels:
            match = re.search(rf"{label}[：:]?\s*([^\n]+)", text)
            if match:
                result[key] = norm(match.group(1))
                break

    if all(result.values()):
        return {k: ensure_value(v) for k, v in result.items()}

    sentences = split_sentences(text)
    if not sentences:
        return {k: DEFAULT_VALUE for k in result}

    ordered_keys = ["受理", "审核", "审批", "办结"]
    cursor = 0
    for key in ordered_keys:
        if not result[key] and cursor < len(sentences):
            result[key] = sentences[cursor]
            cursor += 1

    if len(sentences) > cursor and result["办结"]:
        result["办结"] = "；".join([result["办结"]] + sentences[cursor:])

    return {k: ensure_value(v) for k, v in result.items()}


def extract_materials(section_text: str) -> list[str]:
    text = norm(section_text)
    if not text:
        return [DEFAULT_VALUE]

    lines = [norm(x) for x in text.split("\n") if norm(x)]
    materials: list[str] = []
    numbered_pattern = r"^(?:\d+[、.]|[（(][一二三四五六七八九十\d]+[）)]|[一二三四五六七八九十]+、)\s*(.+)$"

    for line in lines:
        match = re.match(numbered_pattern, line)
        if match:
            item = norm(match.group(1))
            if item:
                materials.append(item)

    if not materials:
        chunks = re.split(r"(?:\d+[、.]|[（(][一二三四五六七八九十\d]+[）)]|[一二三四五六七八九十]+、)", text)
        extracted = [norm(x) for x in chunks if norm(x)]
        if len(extracted) > 1:
            materials = extracted

    if not materials:
        materials = [text]

    return ensure_value(materials)


def extract_legal_basis(section_text: str) -> list[str]:
    text = norm(section_text)
    if not text:
        return [DEFAULT_VALUE]
    laws = re.findall(r"《[^》]{2,60}》", text)
    deduped: list[str] = []
    for law in laws:
        if law not in deduped:
            deduped.append(law)
    return deduped if deduped else [text]


def extract_address_and_phone(window_text: str, other_text: str) -> tuple[str, str]:
    merged = norm(window_text + "\n" + other_text)
    address = extract_labeled_value(merged, ["办理地点", "办理地址", "窗口地址", "受理地址", "地址"], 120)
    phone_match = re.search(r"(?:咨询电话|联系电话|电话)[：:]?\s*([0-9\-]{7,20})", merged)
    phone = norm(phone_match.group(1)) if phone_match else ""
    return ensure_value(address), ensure_value(phone)


def extract_handle_method(window_text: str, basic_info: str, other_text: str) -> str:
    merged = norm(window_text + "\n" + basic_info + "\n" + other_text)
    methods: list[str] = []
    for method in ["窗口办理", "网上办理", "快递申请"]:
        if method in merged:
            methods.append(method)
    return " / ".join(methods) if methods else DEFAULT_VALUE


def parse_docx(docx_path: str) -> dict[str, Any]:
    paragraphs = load_paragraphs(docx_path)
    sections = split_sections(paragraphs)

    basic_info = sections.get("基本信息", "")
    window_text = sections.get("窗口办理", "")
    conditions_text = sections.get("受理条件", "")
    process_text = sections.get("办理流程", "")
    materials_text = sections.get("申请材料", "")
    fee_text = sections.get("许可收费", "")
    legal_text = sections.get("设定依据", "")
    other_text = sections.get("其他信息", "")

    base_text = "\n".join(paragraphs[:20])

    result = {
        "标题": extract_title(paragraphs, basic_info + "\n" + base_text),
        "事项类型": extract_item_type(basic_info),
        "受理机构": extract_org(basic_info, window_text, other_text),
        "办理时限": extract_time(basic_info + "\n" + other_text, ["承诺办结时限", "承诺时限"]),
        "法定时限": extract_time(basic_info + "\n" + other_text, ["法定办结时限", "法定时限"]),
        "服务对象": extract_target(basic_info, other_text),
        "是否收费": extract_fee(fee_text, basic_info),
        "申请条件": extract_conditions(conditions_text),
        "办理流程": extract_process(process_text),
        "申请材料": extract_materials(materials_text),
        "设定依据": extract_legal_basis(legal_text),
        "办理地点": DEFAULT_VALUE,
        "咨询电话": DEFAULT_VALUE,
        "办理方式": extract_handle_method(window_text, basic_info, other_text),
    }

    address, phone = extract_address_and_phone(window_text, other_text)
    result["办理地点"] = address
    result["咨询电话"] = phone

    return ensure_value(result)


def batch_process(folder: str, output_json: str) -> None:
    docx_files = [
        os.path.join(folder, f)
        for f in os.listdir(folder)
        if f.lower().endswith('.docx') and not f.startswith('~$')
    ]
    if not docx_files:
        print('[WARN] No .docx files found in: ' + folder)
        return

    records = []
    for fpath in docx_files:
        name = os.path.basename(fpath)
        print('
[Processing] ' + name)
        try:
            record = parse_docx(fpath)
            record['source_file'] = name
            records.append(record)
            print('  Title: ' + str(record.get('标题')))
            mat = record.get('申请材料', [])
            count = len(mat) if isinstance(mat, list) else 1
            print('  Materials count: ' + str(count))
        except Exception as e:
            print('  [ERROR] ' + name + ': ' + str(e))

    out_dir = os.path.dirname(output_json)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(output_json, 'w', encoding='utf-8') as out_f:
        json.dump(records, out_f, ensure_ascii=False, indent=2)

    print('
[Done] Processed ' + str(len(records)) + ' files')
    print('[Done] Saved to: ' + output_json)


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DOCX
    if os.path.isdir(arg):
        out = os.path.join('data', 'policies_from_docx.json')
        batch_process(arg, out)
    else:
        data = parse_docx(arg)
        print(json.dumps(data, ensure_ascii=False, indent=2))
