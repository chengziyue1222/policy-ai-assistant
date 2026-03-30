# parse_docx.py - 表格优先 + 段落补充 + 精准字段映射
import json
import os
import re
import sys
from docx import Document

DEFAULT_DOCX = r"C:\Users\Blake\Desktop\政策文件\危险废物跨省转移审批.docx"
NA = "未提及"

SECTION_HINTS = {
    "conditions":      ["受理条件", "申请条件", "办理条件"],
    "process_raw":     ["办理流程", "审批流程", "办理程序"],
    "materials_raw":   ["申请材料", "材料清单", "提交材料"],
    "legal_basis_raw": ["设定依据", "法律依据"],
    "fee_raw":         ["收费情况", "是否收费"],
}


def norm(text):
    if text is None:
        return ""
    text = str(text)
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("\u3000", " ")
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"详情请见网址\S*", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def nonempty(value, fallback=NA):
    v = norm(value)
    return v if v else fallback


NOISE_WORDS = [
    "许可收费", "中介服务", "查看评价",
    "办件服务", "办事指南", "窗口端", "窗体底端",
]


def clean_text(text):
    for n in NOISE_WORDS:
        text = text.replace(n, "")
    return text.strip()


def split_items(text):
    items = re.split(r"(?:[；;\n])|(?:\s+[（(]?\d+[）)]?[、.]\s*)", text)
    cleaned = []
    for i in items:
        t = i.strip()
        if not t:
            continue
        t = re.sub(r"^[（(]?\d+[）)]?[、.]?\s*", "", t)
        t = clean_text(t)
        if len(t) > 2:
            cleaned.append(t)
    return cleaned


def is_real_material(text):
    text = clean_text(text)
    strong_noise = ["收费","服务","评价","指南","窗口","查看","办理","流程","点击","进入","事项"]
    if any(n in text for n in strong_noise):
        return False
    kws = ["申请表","备案表","证明","材料","文件","证书","执照","合同","报告","方案","说明","清单","批复","复印件","原件","计划","申请函"]
    return any(k in text for k in kws)


def is_fake_material_block(text):
    fake_kws = ["许可收费","中介服务","查看评价","办件服务","办事指南","窗口端"]
    return sum(1 for k in fake_kws if k in text) >= 2


def extract_materials(text):
    if not text:
        return [NA]
    items = re.split(r"(?:[；。\n])|(?:\s+[（(]?\d+[）)]?[、.]\s*)", text)
    results = []
    for item in items:
        item = item.strip()
        if not item:
            continue
        item = re.sub(r"^[（(]?\d+[）)]?[、.]?\s*", "", item)
        item = clean_text(item)
        if is_real_material(item):
            results.append(item)
    deduped = list(dict.fromkeys(results))
    return deduped if deduped else [NA]


def fallback_extract(full_text):
    if not full_text:
        return []
    patterns = [
        r"(?:申请材料|提交材料|申报材料)[:：]([\s\S]{20,800})",
        r"(?:需提交以下材料)[:：]?([\s\S]{20,800})",
        r"(?:材料如下)[:：]?([\s\S]{20,800})"
    ]
    for p in patterns:
        m = re.search(p, full_text)
        if m:
            items = extract_materials(m.group(1))
            if items and items != [NA]:
                return items
    return []


def extract_from_paragraphs(doc):
    paragraphs = [norm(p.text) for p in doc.paragraphs if norm(p.text)]
    full_text = "\n".join(paragraphs)
    sections = {k: [] for k in SECTION_HINTS}
    current = None
    for line in paragraphs:
        matched = False
        for field, hints in SECTION_HINTS.items():
            if any(h in line for h in hints) and len(line) <= 20:
                current = field
                matched = True
                break
        if not matched and current:
            sections[current].append(line)
    supplement = {f: "\n".join(ls) for f, ls in sections.items() if ls}
    return full_text, supplement
    paragraphs = [norm(p.text) for p in doc.paragraphs if norm(p.text)]
    full_text = "\n".join(paragraphs)
    sections = {k: [] for k in SECTION_HINTS}
    current = None
    for line in paragraphs:
        matched = False
        for field, hints in SECTION_HINTS.items():
            if any(h in line for h in hints) and len(line) <= 20:
                current = field
                matched = True
                break
        if not matched and current:
            sections[current].append(line)
    supplement = {f: "\n".join(ls) for f, ls in sections.items() if ls}
    return full_text, supplement


def guess_type(title, raw_type):
    if raw_type and raw_type != NA:
        return raw_type
    if "备案" in title:
        return "行政备案"
    if any(k in title for k in ["审批", "许可", "验收"]):
        return "行政许可"
    return "行政许可"


def parse_fee(fee_raw, full_text):
    merged = fee_raw + " " + full_text[:500]
    if re.search(r"不收费|免费|无需缴费|免收", merged):
        return "否"
    if re.search(r"收费|缴纳|费用", merged):
        return "是"
    return "否"


def parse_process(process_raw):
    result = {"受理": "", "审核": "", "审批": "", "办结": ""}
    if not process_raw:
        return {k: NA for k in result}
    key_map = {
        "受理": ["受理", "收件", "提交"],
        "审核": ["审核", "审查", "技术", "形式"],
        "审批": ["审批", "决定", "批准", "核准"],
        "办结": ["办结", "发证", "制证", "送达", "领取"],
    }
    sentences = [norm(s) for s in re.split(r"[\n；。]", process_raw) if norm(s)]
    unmatched = []
    for s in sentences:
        matched = False
        for key, hints in key_map.items():
            if any(h in s for h in hints):
                if not result[key]:
                    result[key] = s
                matched = True
                break
        if not matched:
            unmatched.append(s)
    cursor = 0
    for key in ["受理", "审核", "审批", "办结"]:
        if not result[key] and cursor < len(unmatched):
            result[key] = unmatched[cursor]
            cursor += 1
    return {k: nonempty(v) for k, v in result.items()}


def parse_materials(materials_raw):
    if not materials_raw:
        return [NA]
    numbered = r"^(?:\d+[、.]|[（(][一二三四五六七八九十\d]+[）)]|[一二三四五六七八九十]+、)\s*(.+)$"
    items = []
    for line in re.split(r"[\n；]", materials_raw):
        line = norm(line)
        if not line:
            continue
        m = re.match(numbered, line)
        item = norm(m.group(1)) if m else line
        if item and len(item) >= 3:
            items.append(item)
    return items if items else [nonempty(materials_raw)]


def parse_legal_basis(legal_raw):
    if not legal_raw:
        return NA
    laws = re.findall(r"《[^》]{2,60}》", legal_raw)
    return "；".join(laws) if laws else nonempty(legal_raw)


def extract_title_fallback(full_text):
    for line in full_text.split("\n")[:12]:
        line = norm(line)
        if not line:
            continue
        if 4 <= len(line) <= 40 and re.search(r"[\u4e00-\u9fff]", line):
            if any(k in line for k in ["审批", "许可", "备案", "登记", "验收", "评价"]):
                return line
    return norm(full_text.split("\n")[0]) if full_text else NA


def parse_docx(file_path):
    doc = Document(file_path)
    data = {
        "title": "", "type": "", "org": "",
        "service_target": "企业/个人",
        "legal_time": NA, "promise_time": NA, "fee": "否",
        "process": "", "accept": NA, "review": NA, "approve": NA, "finish": NA,
        "materials": [], "conditions": "",
        "legal_basis": "", "address": NA, "phone": NA, "handle_method": NA,
        "raw_sections": {}, "text": "", "raw_text": "",
    }

    full_text, supplement = extract_from_paragraphs(doc)
    data["raw_text"] = full_text

    for p in doc.paragraphs:
        t = norm(p.text)
        if len(t) > 4:
            data["title"] = t
            break

    for table in doc.tables:
        for row in table.rows:
            if len(row.cells) < 2:
                continue
            key = norm(row.cells[0].text)
            val = norm(row.cells[1].text)
            if not key or not val:
                continue
            data["raw_sections"][key] = val
            if "事项名称" in key or "项目名称" in key:
                data["title"] = val
            elif any(k in key for k in ["实施机构", "办理机构", "受理机构", "实施机关", "承办机构"]):
                data["org"] = val
            elif "服务对象" in key or "适用对象" in key:
                data["service_target"] = val
            elif "法定办结" in key or "法定时限" in key:
                data["legal_time"] = val
            elif "承诺办结" in key or "承诺时限" in key:
                data["promise_time"] = val
            elif "是否收费" in key:
                data["fee"] = "否" if re.search(r"不|免", val) else "是"
            elif "办理流程" in key:
                data["process"] = val
            elif "申请材料" in key or "提交材料" in key:
                data["materials"] = split_items(val)
            elif "申请条件" in key or "受理条件" in key:
                data["conditions"] = val
            elif "设定依据" in key or "法律依据" in key:
                data["legal_basis"] = val
            elif any(k in key for k in ["咨询", "联系", "电话"]):
                data["phone"] = val
            elif any(k in key for k in ["地点", "地址"]):
                data["address"] = val
            elif "办理方式" in key:
                data["handle_method"] = val
            elif "事项类型" in key:
                data["type"] = val

    for field, content in supplement.items():
        if field == "conditions" and not data["conditions"]:
            data["conditions"] = content
        elif field == "process_raw" and not data["process"]:
            data["process"] = content
        elif field == "materials_raw" and not data["materials"]:
            data["materials"] = split_items(content)
        elif field == "legal_basis_raw" and not data["legal_basis"]:
            data["legal_basis"] = content

    if not data["conditions"]:
        m = re.search(
            r"(?:申请条件|受理条件|条件说明)[:：](.{10,600}?)(?:申请材料|提交材料|办理流程|设定依据|收费|\Z)",
            full_text, re.S)
        if m:
            data["conditions"] = "；".join(
                norm(i) for i in re.split(r"[；;。\n]", m.group(1)) if len(norm(i)) > 5)
        else:
            hits = re.findall(r"(?:应当|必须|具备|符合|须)[^。；\n]{8,80}[。；]", full_text)
            data["conditions"] = "；".join(hits)

    if not data["materials"]:
        m = re.search(
            r"(?:申请材料|提交材料|申报材料)[:：](.{10,800}?)(?:办理流程|申请条件|设定依据|收费|\Z)",
            full_text, re.S)
        if m:
            data["materials"] = split_items(m.group(1))

    if not data["title"]:
        data["title"] = extract_title_fallback(full_text)
    if not data["type"]:
        data["type"] = guess_type(data["title"], "")
    data["org"] = nonempty(data["org"])
    data["conditions"] = nonempty(data["conditions"])
    data["legal_basis"] = parse_legal_basis(data["legal_basis"])

    # 材料清洗链（顺序关键）
    # 1. 过滤垃圾词
    data["materials"] = [m for m in data["materials"] if is_real_material(m)]
    # 2. fallback：从全文正则提取
    if not data["materials"]:
        data["materials"] = fallback_extract(full_text)
    # 3. 终极兜底：从 conditions 里识别材料（网页快照型文档）
    if not data["materials"]:
        cond_parts = []
        for x in re.split(r"[；;\n]", data.get("conditions", "")):
            t = norm(x)
            t = re.sub(r"^[（(]?\d+[）)]?[、.]?\s*", "", t)
            t = clean_text(t)
            if is_real_material(t):
                cond_parts.append(t)
        if cond_parts:
            data["materials"] = list(dict.fromkeys(cond_parts))
    # 4. 彻底没有
    if not data["materials"]:
        data["materials"] = [NA]
    data["fee"] = parse_fee(str(data["fee"]), full_text)

    proc = parse_process(data["process"])
    data["accept"] = proc["受理"]
    data["review"] = proc["审核"]
    data["approve"] = proc["审批"]
    data["finish"] = proc["办结"]

    mat_str = "；".join(data["materials"]) if data["materials"] and data["materials"][0] != NA else NA
    data["text"] = (
        "事项名称：" + data["title"] + "\n"
        + "事项类型：" + data["type"] + "\n"
        + "受理机构：" + data["org"] + "\n"
        + "服务对象：" + data["service_target"] + "\n"
        + "是否收费：" + data["fee"] + "\n"
        + "申请条件：" + data["conditions"] + "\n"
        + "办理流程：受理：" + data["accept"] + "；审核：" + data["review"]
        + "；审批：" + data["approve"] + "；办结：" + data["finish"] + "\n"
        + "申请材料：" + mat_str + "\n"
        + "设定依据：" + data["legal_basis"]
    )
    return data


def parse_tables(doc):
    data = {}
    for table in doc.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells if c.text.strip()]
            if len(cells) < 2:
                continue
            key = cells[0]
            value = " ".join(cells[1:])
            if "申请材料" in key:
                data["materials"] = value
            elif "办理流程" in key:
                data["process"] = value
            elif "申请条件" in key:
                data["conditions"] = value
    return data


def batch_parse(folder, output_json):
    files = [
        os.path.join(folder, f) for f in os.listdir(folder)
        if f.lower().endswith(".docx") and not f.startswith("~$")
    ]
    if not files:
        print("[WARN] No .docx files in: " + folder)
        return
    records = []
    seen = set()
    for path in files:
        name = os.path.basename(path)
        print("[Processing] " + name)
        try:
            rec = parse_docx(path)
            rec["source_file"] = name
            key = rec["title"]
            if key in seen or key == NA:
                print("  [DUP/SKIP] " + key)
                continue
            seen.add(key)
            records.append(rec)
            print("  title:     " + rec["title"])
            print("  materials: " + str(len(rec["materials"])))
            print("  conditions:" + rec["conditions"][:50])
        except Exception as e:
            print("  [ERROR] " + str(e))
    out_dir = os.path.dirname(output_json)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    print("[Done] " + str(len(records)) + " -> " + output_json)


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DOCX
    if os.path.isdir(arg):
        batch_parse(arg, os.path.join("data", "policies_from_docx.json"))
    else:
        data = parse_docx(arg)
        safe = {k: v for k, v in data.items() if k not in ("raw_text", "raw_sections")}
        print(json.dumps(safe, ensure_ascii=False, indent=2))


