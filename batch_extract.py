# batch_extract.py - 批量解析政策文件目录下所有 .docx
import json
import os
import sys

INPUT_DIR = r"C:\Users\Blake\Desktop\政策文件"
OUTPUT_PATH = os.path.join("data", "policies_structured.json")
NA = "未提及"


def load_existing(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from parse_docx import parse_docx

    if not os.path.isdir(INPUT_DIR):
        print("[ERROR] not found: " + INPUT_DIR)
        return

    files = [
        f for f in os.listdir(INPUT_DIR)
        if f.lower().endswith(".docx") and not f.startswith("~$")
    ]
    if not files:
        print("[WARN] no .docx files")
        return

    print("[INFO] found " + str(len(files)) + " docx files")

    existing = load_existing(OUTPUT_PATH)
    seen = set(r["title"] for r in existing if r.get("title") and r["title"] != NA)
    new_records = []

    for fname in sorted(files):
        fpath = os.path.join(INPUT_DIR, fname)
        print("\n[parse] " + fname)
        try:
            rec = parse_docx(fpath)
            rec["source_file"] = fname
            title = rec.get("title", "")
            if not title or title == NA:
                print("  [SKIP] no title")
                continue
            if title in seen:
                print("  [DUP] " + title)
                continue
            seen.add(title)
            new_records.append(rec)
            print("  title: " + title)
            print("  type:  " + rec.get("type", NA))
            print("  org:   " + rec.get("org", NA))
            print("  mats:  " + str(len(rec.get("materials", []))))
        except Exception as e:
            print("  [ERROR] " + str(e))

    merged = existing + new_records
    os.makedirs("data", exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 40)
    print("[OK] new:   " + str(len(new_records)))
    print("[OK] exist: " + str(len(existing)))
    print("[OK] total: " + str(len(merged)))
    print("[OK] out:   " + OUTPUT_PATH)


if __name__ == "__main__":
    main()
