path = r'C:\Users\Blake\Desktop\policy-ai\parse_docx.py'

code = """

def parse_docx(file_path):
    from docx import Document
    doc = Document(file_path)
    table_data = extract_from_tables(doc)
    print('  [Table fields]: ' + str(list(table_data.keys())))
    full_text, supplement = extract_from_paragraphs(doc)
    merged = {}
    for f in set(list(table_data.keys()) + list(supplement.keys())):
        merged[f] = table_data.get(f) or supplement.get(f, '')
    title = nonempty(merged.get('title') or extract_title_fallback(full_text))
    item_type = guess_type(title, merged.get('type', ''))
    org = nonempty(merged.get('org'))
    service_target = nonempty(merged.get('service_target'), '企业/个人')
    legal_time = nonempty(merged.get('legal_time'))
    promise_time = nonempty(merged.get('promise_time'))
    fee = parse_fee(merged.get('fee_raw', ''), full_text)
    conditions_raw = merged.get('conditions', '')
    if not norm(conditions_raw):
        import re as _r
        hits = _r.findall(r'(?:应当|必须|具备|符合|须)[^。；\\n]{8,80}[。；]', full_text)
        conditions_raw = '；'.join(hits)
    conditions = nonempty(conditions_raw)
    process = parse_process(merged.get('process_raw', ''))
    materials = parse_materials(merged.get('materials_raw', ''))
    legal_basis = parse_legal_basis(merged.get('legal_basis_raw', ''))
    return {
        'title': title, 'type': item_type, 'org': org,
        'service_target': service_target, 'legal_time': legal_time,
        'promise_time': promise_time, 'fee': fee, 'conditions': conditions,
        'accept': process['受理'], 'review': process['审核'],
        'approve': process['审批'], 'finish': process['办结'],
        'materials': materials, 'legal_basis': legal_basis,
        'address': nonempty(merged.get('address')),
        'phone': nonempty(merged.get('phone')),
        'handle_method': nonempty(merged.get('handle_method')),
        'raw_text': full_text,
    }


def batch_parse(folder, output_json):
    import os as _o, json as _j
    files = [_o.path.join(folder, f) for f in _o.listdir(folder)
             if f.lower().endswith('.docx') and not f.startswith('~$')]
    if not files:
        print('[WARN] No .docx: ' + folder)
        return
    records = []
    for p in files:
        name = _o.path.basename(p)
        print('\\n[Processing] ' + name)
        try:
            rec = parse_docx(p)
            rec['source_file'] = name
            records.append(rec)
            print('  Title: ' + str(rec['title']))
        except Exception as e:
            print('  [ERROR] ' + str(e))
    out_dir = _o.path.dirname(output_json)
    if out_dir:
        _o.makedirs(out_dir, exist_ok=True)
    with open(output_json, 'w', encoding='utf-8') as f:
        _j.dump(records, f, ensure_ascii=False, indent=2)
    print('[Done] ' + str(len(records)) + ' -> ' + output_json)


if __name__ == '__main__':
    import sys as _s, json as _j, os as _o
    arg = _s.argv[1] if len(_s.argv) > 1 else DEFAULT_DOCX
    if _o.path.isdir(arg):
        batch_parse(arg, 'data/policies_from_docx.json')
    else:
        print(_j.dumps(parse_docx(arg), ensure_ascii=False, indent=2))
"""

with open(path, 'a', encoding='utf-8') as f:
    f.write(code)
print('done')
