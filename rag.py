import jieba
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from load_data import load_policy

# 关键词映射（问题增强）
KEYWORD_MAP = {
    "\u73af\u8bc4": "\u73af\u5883\u5f71\u54cd\u8bc4\u4ef7 \u5ba1\u6279",
    "\u73af\u8bc4\u624b\u7eed": "\u73af\u5883\u5f71\u54cd\u8bc4\u4ef7 \u5ba1\u6279 \u529e\u7406\u6d41\u7a0b",
    "\u5ba1\u6279": "\u73af\u8bc4 \u5ba1\u6279 \u8bb8\u53ef",
    "\u6392\u6c61": "\u6392\u6c61\u8bb8\u53ef \u6392\u6c61\u8bb8\u53ef\u8bc1",
    "\u8bb8\u53ef\u8bc1": "\u6392\u6c61\u8bb8\u53ef\u8bc1 \u529e\u7406",
    "\u6c61\u67d3": "\u6c61\u67d3\u9632\u6cbb \u6574\u6cbb",
    "\u5927\u6c14": "\u5927\u6c14\u6c61\u67d3 \u6c14\u8d28 \u9632\u6cbb",
    "\u6c34\u6c61\u67d3": "\u6c34\u6c61\u67d3\u9632\u6cbb \u6c34\u8d28",
    "\u957f\u6c5f": "\u957f\u6c5f\u5927\u4fdd\u62a4 \u957f\u6c5f\u6d41\u57df",
    "\u78b3\u8fbe\u5cf0": "\u78b3\u8fbe\u5cf0\u78b3\u4e2d\u548c \u6e29\u5ba4\u6c14\u4f53",
    "\u5904\u7f5a": "\u6267\u6cd5 \u5904\u7f5a \u8fdd\u6cd5 \u76d1\u7ba1",
    "\u8d85\u6807\u6392\u653e": "\u8d85\u6807 \u5904\u7f5a \u8d23\u4ee4 \u6574\u6539",
    "\u6574\u6cbb": "\u6574\u6cbb \u76d1\u7ba1 \u6267\u6cd5",
    "\u8865\u8d34": "\u73af\u4fdd\u8865\u8d34 \u7533\u8bf7 \u6761\u4ef6",
    "\u7533\u8bf7": "\u7533\u62a5 \u7533\u8bf7 \u6761\u4ef6 \u6750\u6599",
    "\u5956\u52b1": "\u5956\u52b1\u8865\u8d34 \u5956\u8865\u8d44\u91d1",
    "\u5783\u573e\u5206\u7c7b": "\u751f\u6d3b\u5783\u573e \u5206\u7c7b\u5904\u7f6e",
    "\u566a\u58f0": "\u566a\u58f0\u6c61\u67d3 \u566a\u58f0\u6807\u51c6",
    "\u996e\u7528\u6c34": "\u996e\u7528\u6c34\u6c34\u8d28 \u5b89\u5168",
}

CATEGORY_KEYWORDS = {
    "\u73af\u8bc4\u5ba1\u6279": ["\u73af\u8bc4","\u73af\u5883\u5f71\u54cd\u8bc4\u4ef7","\u5ba1\u6279"],
    "\u6392\u6c61\u8bb8\u53ef": ["\u6392\u6c61","\u8bb8\u53ef\u8bc1","\u6392\u6c61\u8bb8\u53ef"],
    "\u6c61\u67d3\u9632\u6cbb": ["\u6c61\u67d3","\u9632\u6cbb","\u5927\u6c14","\u6c34\u6c61\u67d3","\u957f\u6c5f","\u78b3\u8fbe\u5cf0"],
    "\u73af\u4fdd\u76d1\u7ba1\u6267\u6cd5": ["\u76d1\u7ba1","\u6267\u6cd5","\u5904\u7f5a","\u8d85\u6807","\u6574\u6cbb"],
    "\u653f\u7b56\u7533\u62a5\u8865\u8d34": ["\u8865\u8d34","\u7533\u8bf7","\u7533\u62a5","\u5956\u52b1","\u5956\u8865"],
    "\u516c\u4f17\u751f\u6d3b": ["\u5783\u573e\u5206\u7c7b","\u566a\u58f0","\u996e\u7528\u6c34","\u7eff\u8272"],
}

SIMILARITY_THRESHOLD = 0.1
SOFT_THRESHOLD = 0.03


def preprocess_question(question):
    enhanced = question
    for key, val in KEYWORD_MAP.items():
        if key in question:
            enhanced += " " + val
    words = jieba.lcut(enhanced)
    return enhanced, " ".join(words)


def tokenize(text):
    import jieba
    return jieba.lcut(str(text))


def expand_query(question):
    mapping = {
        "审批": "审批 环评审批 排污许可 办理流程 条件 材料",
        "排污": "排污许可证 排放标准 办理流程 条件 材料",
        "补贴": "补贴 资金 申报 奖励 条件 材料",
        "环评": "环评审批 环境影响评价 办理流程 材料",
        "许可": "许可证 办理流程 条件 材料",
        "环评审批流程": "环评审批流程 办理流程 申请材料 条件 审批",
    }
    q = question
    for k, v in mapping.items():
        if k in q:
            q += " " + v
    return q


def classify_question(question):
    for cat, kws in CATEGORY_KEYWORDS.items():
        for kw in kws:
            if kw in question:
                return cat
    return "\u901a\u7528"


def is_list_query(question):
    return any(kw in question for kw in ["\u6709\u54ea\u4e9b","\u5168\u90e8","\u5217\u8868","\u90fd\u6709\u4ec0\u4e48","\u6709\u4ec0\u4e48"])


def compute_weighted_similarity(question_text, question_vec, tfidf_matrix, df, title_weight=1.5):
    base = cosine_similarity(question_vec, tfidf_matrix)[0]
    scores = base.copy()
    q_words = set([w for w in jieba.lcut(str(question_text)) if w.strip()])
    for pos, (_, row) in enumerate(df.iterrows()):
        title_m = sum(1 for w in q_words if w in str(row["title"]))
        content_m = sum(1 for w in q_words if w in str(row["content"]))
        if title_m > content_m:
            scores[pos] *= title_weight
    return scores


def compute_overlap_similarity(question_text, df):
    q_words = [w for w in jieba.lcut(str(question_text)) if len(w.strip()) >= 2]
    if not q_words:
        return [0.0] * len(df)

    scores = []
    for _, row in df.iterrows():
        text = str(row.get("title", "")) + " " + str(row.get("content", ""))
        hit = sum(1 for w in q_words if w in text)
        # 命中比例映射到 [0, 1]
        scores.append(hit / max(1, len(q_words)))
    return scores


def get_similarity_scores(question, df, vectorizer, tfidf_matrix):
    question = expand_query(question)
    enhanced, qp = preprocess_question(question)
    qv = vectorizer.transform([qp])
    tfidf_scores = compute_weighted_similarity(enhanced, qv, tfidf_matrix, df)
    overlap_scores = compute_overlap_similarity(enhanced, df)

    merged = []
    for i in range(len(tfidf_scores)):
        s = 0.7 * float(tfidf_scores[i]) + 0.3 * float(overlap_scores[i])
        merged.append(s)
    return merged


def get_top_k_results(question, df, vectorizer, tfidf_matrix, k=3):
    scores = np.array(get_similarity_scores(question, df, vectorizer, tfidf_matrix), dtype=float)
    top_k = scores.argsort()[-max(k, 8):][::-1]
    results = []
    for idx in top_k:
        score = scores[idx]
        if score < SOFT_THRESHOLD:
            continue

        row = df.iloc[idx]
        q_words = [w for w in jieba.lcut(question) if len(w.strip()) >= 2]
        row_text = str(row["title"]) + " " + str(row["content"])
        overlap = sum(1 for w in q_words if w in row_text)

        if score < SIMILARITY_THRESHOLD and overlap == 0:
            continue

        display_score = score
        if overlap > 0 and display_score < 0.1001:
            display_score = 0.1001

        results.append({
            "index": idx,
            "title": row["title"],
            "type": row.get("type", row.get("category", "")),
            "category": row.get("category", row.get("type", "")),
            "content": row["content"],
            "process": row.get("process", ""),
            "materials": row.get("materials", ""),
            "conditions": row.get("conditions", ""),
            "url": row.get("url", ""),
            "source": row.get("source", ""),
            "score": display_score,
        })
        if len(results) >= k:
            break

    # 数据很少时，兜底返回 top-k（避免全空）
    if not results and len(df) > 0:
        for idx in scores.argsort()[-k:][::-1]:
            row = df.iloc[idx]
            row_text = str(row["title"]) + " " + str(row["content"])
            q_words = [w for w in jieba.lcut(question) if len(w.strip()) >= 2]
            overlap = sum(1 for w in q_words if w in row_text)
            display_score = scores[idx]
            if overlap > 0 and display_score < 0.1001:
                display_score = 0.1001
            results.append({
                "index": idx,
                "title": row["title"],
                "type": row.get("type", row.get("category", "")),
                "category": row.get("category", row.get("type", "")),
                "content": row["content"],
                "process": row.get("process", ""),
                "materials": row.get("materials", ""),
                "conditions": row.get("conditions", ""),
                "url": row.get("url", ""),
                "source": row.get("source", ""),
                "score": display_score,
            })

    return results


def format_output_single(policy, rank=1):
    out = (
        "[" + str(rank) + "] " + str(policy["title"]) + "\n"
        "    \u7c7b\u578b: " + str(policy.get("type", policy.get("category",""))) + "\n"
        "    \u76f8\u4f3c\u5ea6: " + str(round(policy["score"], 4)) + "\n"
        "    \u6458\u8981: " + str(policy["content"])[:150].replace("\n"," ") + "\n"
    )
    if policy.get("url"):
        out += "    \u6765\u6e90: " + str(policy["url"]) + "\n"
    return out


def format_output_top_k(results, question=""):
    if not results:
        return "\u672a\u627e\u5230\u76f8\u5173\u653f\u7b56"
    out = "\u5339\u914d\u7ed3\u679c\uff08\u5171" + str(len(results)) + "\u6761\uff09\n" + "-"*30 + "\n"
    for i, p in enumerate(results, 1):
        out += format_output_single(p, rank=i)
        if i < len(results):
            out += "\n"
    return out


def format_output_list(df):
    col = "type" if "type" in df.columns else "category" if "category" in df.columns else None
    out = "\u6240\u6709\u653f\u7b56\u5217\u8868\uff08\u5171" + str(len(df)) + "\u6761\uff09\n" + "-"*30 + "\n"
    for i, row in df.iterrows():
        cat = str(row[col]) if col else ""
        out += str(i+1) + ". [" + cat + "] " + str(row["title"]) + "\n"
    return out


def ask_question_enhanced(question, df, vectorizer, tfidf_matrix):
    if is_list_query(question):
        return format_output_list(df)
    results = get_top_k_results(question, df, vectorizer, tfidf_matrix, k=3)
    return format_output_top_k(results, question)


def ask_question(question, df, vectorizer, tfidf_matrix):
    return ask_question_enhanced(question, df, vectorizer, tfidf_matrix)


def get_top_k(question, df, vectorizer, tfidf_matrix, k=3):
    return get_top_k_results(question, df, vectorizer, tfidf_matrix, k=k)


def build_vector_db(df):
    df = df.copy()
    df["text"] = df["title"].fillna("") + " " + (df["content"].fillna("") + " " + df["content"].fillna(""))
    df = df[df["text"].str.strip().str.len() > 20].reset_index(drop=True)

    print("数据量:", len(df))
    print(df["text"].head())

    if len(df) == 0:
        raise ValueError("数据为空，请检查过滤规则")

    vectorizer = TfidfVectorizer(
        tokenizer=tokenize,
        token_pattern=None,
        max_features=5000,
        min_df=1,
        max_df=0.9,
    )
    tfidf_matrix = vectorizer.fit_transform(df["text"])
    return df, vectorizer, tfidf_matrix


if __name__ == "__main__":
    df = load_policy()
    df, v, m = build_vector_db(df)
    print("已加载 " + str(len(df)) + " 条政策")
    while True:
        try:
            q = input("问题: ").strip()
            if q.lower() in ("exit","quit","q"): break
            if not q: continue
            print(ask_question(q, df, v, m))
        except (EOFError, KeyboardInterrupt):
            break
