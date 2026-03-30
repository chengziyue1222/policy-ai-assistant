import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_docx import parse_docx

INPUT_DIR = r"C:\Users\Blake\Desktop\政策文件"
OUTPUT_PATH = os.path.join("data", "policies_structured.json")
NA = "未提及"

existing = []
if os.path.exists(OUTPUT_PATH):
    with open(OUTPUT_PATH, "r", encoding="utf-8") as f:
        existing = json.load(f)

seen = set(r["title"] for r in existing if r.get("title") and r["title"] != NA)
new_records = []

files = sorted(f for f in os.listdir(INPUT_DIR)
               if f.lower().endswith(".docx") and not f.startswith("~$"))
print("[INFO] found " + str(len(files)) + " docx files")

for fname in files:
    fpath = os.path.join(INPUT_DIR, fname)
    print("[parse] " + fname)
    try:
        rec = parse_docx(fpath)
        rec["source_file"] = fname
        title = rec.get("title", "")
        if not title or title == NA:
            print("  [SKIP] no title")
            continue
        if title in seen:
            print("  [DUP]  " + title)
            continue
        seen.add(title)
        new_records.append(rec)
        print("  title: " + title)
        print("  type:  " + str(rec.get("type", NA)))
        print("  org:   " + str(rec.get("org", NA)))
        print("  mats:  " + str(len(rec.get("materials", []))))
    except Exception as e:
        print("  [ERROR] " + str(e))

merged = existing + new_records
os.makedirs("data", exist_ok=True)
with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(merged, f, ensure_ascii=False, indent=2)

print("=" * 40)
print("[OK] new:   " + str(len(new_records)))
print("[OK] exist: " + str(len(existing)))
print("[OK] total: " + str(len(merged)))
print("[OK] out:   " + OUTPUT_PATH)
