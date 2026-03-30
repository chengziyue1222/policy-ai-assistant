path = r'C:\Users\Blake\Desktop\policy-ai\parse_docx.py'

append_code = '''

def parse_docx(file_path):
    doc = Document(file_path)
    table_data = extract_from_tables(doc)
    print("  [Table fields]: " + str(list(table_data.keys())))
    full_text, supplement = extract_from_paragraphs(doc)
    all_fields = set(list(table_data.keys()) + list(supplement.keys()))
    merged = {}
    for f in all_fields:
        merged[f] = table_data.get(f) or supplement.get(f, "")

    title = nonempty(merged.get("title") or extract_title_fallback(full_text))
    item_type = guess_type(title, merged.get("type", ""))
    org = nonempty(merged.get("org"))
    service_target = nonempty(merged.get("service_target"), "\u4f01\u4e1a/\u4e2a\u4eba")
    legal_time = nonempty(merged.get("legal_time"))
    promise_time = nonempty(merged.get("promise_time"))
    fee = parse_fee(merged.get("fee_raw", ""), full_text)
    address = nonempty(merged.get("address"))
    phone = nonempty(merged.get("phone"))
    handle_method = nonempty(merged.get("handle_method"))

    conditions_raw = merged.get("conditions", "")
    if not norm(conditions_raw):
        import re as _re
        hits = _re.findall(r"(?:\u5e94\u5f53|\u5fc5\u987b|\u5177\u5907|\u7b26\u5408|\u987b)[^\u3002\uff1b\n]{8,80}[\u3002\uff1b]", full_text)
        conditions_raw = "\uff1b".join(hits)
    conditions = nonempty(conditions_raw)

    process = parse_process(merged.get("process_raw", ""))
    materials = parse_materials(merged.get("materials_raw", ""))
    legal_basis = parse_legal_basis(merged.get("legal_basis_raw", ""))

    return {
        "title": title, "type": item_type, "org": org,
        "service_target": service_target, "legal_time": legal_time,
        "promise_time": promise_time, "fee": fee, "conditions": conditions,
        "accept": process["\u53d7\u7406"], "review": process["\u5ba1\u6838"],
        "approve": process["\u5ba1\u6279"], "finish": process["\u529e\u7ed3"],
        "materials": materials, "legal_basis": legal_basis,
        "address": address, "phone": phone, "handle_method": handle_method,
        "raw_text": full_text,
    }


def batch_parse(folder, output_json):
    import os as _os, json as _json
    files = [_os.path.join(folder, f) for f in _os.listdir(folder)
             if f.lower().endswith(".docx") and not f.startswith("~$")]
    if not files:
        print("[WARN] No .docx files in: " + folder)
        return
    records = []
    for p in files:
        name = _os.path.basename(p)
        print("\n[Processing] " + name)
        try:
            rec = parse_docx(p)
            rec["source_file"] = name
            records.append(rec)
            print("  Title: " + str(rec["title"]))
        except Exception as e:
            print("  [ERROR] " + str(e))
    out_dir = _os.path.dirname(output_json)
    if out_dir:
        _os.makedirs(out_dir, exist_ok=True)
    with open(output_json, "w", encoding="utf-8") as f:
        _json.dump(records, f, ensure_ascii=False, indent=2)
    print("[Done] " + str(len(records)) + " -> " + output_json)


if __name__ == "__main__":
    import sys as _sys, json as _json
    arg = _sys.argv[1] if len(_sys.argv) > 1 else DEFAULT_DOCX
    import os as _os
    if _os.path.isdir(arg):
        batch_parse(arg, "data/policies_from_docx.json")
    else:
        data = parse_docx(arg)
        print(_json.dumps(data, ensure_ascii=False, indent=2))
'''

with open(path, 'a', encoding='utf-8') as f:
    f.write(append_code)
print('Appended successfully.')
