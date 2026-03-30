import json
import os
import pandas as pd

DATA_JSON = os.path.join("data", "policies_from_docx.json")
DATA_JSON_FALLBACK = os.path.join("data", "policies_structured.json")
DATA_CSV = os.path.join("data", "policy.csv")


def load_from_json(path):
    with open(path, "r", encoding="utf-8") as f:
        records = json.load(f)
    rows = []
    for r in records:
        title = str(r.get("title", "")).strip()
        category = str(r.get("category") or r.get("type") or "未分类").strip()
        conditions = str(r.get("conditions", "")).strip()
        mats_raw = r.get("materials", [])
        if isinstance(mats_raw, list):
            materials = "；".join(str(m) for m in mats_raw if str(m).strip() and str(m).strip() != "未提及")
        else:
            materials = str(mats_raw).strip()
        legal = str(r.get("legal_basis", "")).strip()
        org = str(r.get("org", "")).strip()
        steps = [str(r.get(s, "")).strip() for s in ["accept", "review", "approve", "finish"]]
        process = "；".join(s for s in steps if s)
        text = str(r.get("text", "")).strip() or "；".join(x for x in [title, org, conditions, materials] if x)
        content = "；".join(x for x in [conditions, materials, process, legal] if x)
        rows.append({"title": title, "content": content, "text": title + " " + title + " " + text,
                     "type": str(r.get("type") or category), "category": category,
                     "date": "", "source": org, "url": "",
                     "process": process, "materials": materials, "conditions": conditions,
                     "org": org, "legal_time": str(r.get("legal_time", "")).strip(),
                     "promise_time": str(r.get("promise_time", "")).strip(),
                     "accept": str(r.get("accept", "")).strip(),
                     "review": str(r.get("review", "")).strip(),
                     "approve": str(r.get("approve", "")).strip(),
                     "finish": str(r.get("finish", "")).strip(),
                     })
    df = pd.DataFrame(rows)
    return df[df["title"].str.strip().str.len() > 0].reset_index(drop=True)


def load_from_csv(path):
    df = pd.read_csv(path, encoding="utf-8-sig")
    if "type" not in df.columns and "category" in df.columns:
        df["type"] = df["category"]
    if "category" not in df.columns and "type" in df.columns:
        df["category"] = df["type"]
    for col, default in [("type", "未分类"), ("category", "未分类"), ("content", ""),
                         ("title", ""), ("date", ""), ("source", ""), ("url", ""),
                         ("process", ""), ("materials", ""), ("conditions", "")]:
        if col not in df.columns:
            df[col] = default
    for col in ["title", "content", "type", "category", "date", "source", "url", "process", "materials", "conditions"]:
        df[col] = df[col].fillna("").astype(str)
    df["text"] = df["title"] + " " + df["title"] + " " + df["content"]
    return df


def load_policy(path=None):
    if path:
        return load_from_json(path) if path.endswith(".json") else load_from_csv(path)
    if os.path.exists(DATA_JSON):
        print("[load_data] JSON: " + DATA_JSON)
        df = load_from_json(DATA_JSON)
    elif os.path.exists(DATA_JSON_FALLBACK):
        print("[load_data] JSON fallback: " + DATA_JSON_FALLBACK)
        df = load_from_json(DATA_JSON_FALLBACK)
    elif os.path.exists(DATA_CSV):
        print("[load_data] CSV: " + DATA_CSV)
        df = load_from_csv(DATA_CSV)
    else:
        raise FileNotFoundError("No data file found")
    print("[load_data] Loaded " + str(len(df)) + " records")
    return df


if __name__ == "__main__":
    data = load_policy()
    print(data[["title", "category", "source"]].head(10).to_string())
