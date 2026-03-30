from flask import Flask, request, jsonify, render_template
from load_data import load_policy
from rag import build_vector_db, get_top_k

app = Flask(__name__)

print("[系统] 加载数据中...")
df = load_policy()
df, vectorizer, tfidf_matrix = build_vector_db(df)
print(f"[系统] 就绪，共{len(df)}条政策")

# 简单内存历史（演示版）
chat_history = []


def fmt_materials(mats):
    if not mats:
        return []
    items = mats if isinstance(mats, list) else str(mats).split("；")
    out = []
    for m in items:
        t = str(m).strip()
        if not t or t == "未提及":
            continue
        if any(b in t for b in ["收费", "服务", "评价", "指南", "窗口"]):
            continue
        out.append(t)
    return out


def fmt_process(item):
    steps = []
    for k in ("accept", "review", "approve", "finish"):
        label = {"accept": "受理", "review": "审核", "approve": "审批", "finish": "办结"}[k]
        v = str(item.get(k, "")).strip()
        if v and v != "未提及":
            steps.append(label + "：" + v)
    if steps:
        return steps
    p = item.get("process", "")
    if isinstance(p, list):
        return [x for x in p if x and x != "未提及"]
    p = str(p).strip()
    return [p] if p and p != "未提及" else []


def ai_rewrite(result):
    title = result.get("title", "未命名事项")
    materials = fmt_materials(result.get("materials", []))
    conditions = str(result.get("conditions", "")).strip()
    process = result.get("process", "")

    text = f"关于【{title}】，为你整理如下：\n\n"

    if materials:
        text += "📄 申请材料：\n"
        for m in materials[:5]:
            text += f"• {m}\n"
    else:
        text += "📄 申请材料：\n一般需提交申请表、资质证明、相关材料（以窗口为准）\n"

    if conditions and conditions != "未提及":
        text += f"\n📌 申请条件：\n{conditions[:120]}...\n"

    if process:
        if isinstance(process, list):
            process = " → ".join(process)
        text += f"\n🔁 办理流程：\n{process}\n"

    text += "\n👉 如需办理入口或更详细说明，可以继续问我 👍"
    text += f"\n\n📚 来源：{title}"
    return text


def make_cards(results):
    cards = []
    for r in results:
        cards.append({
            "title": r.get("title", ""),
            "score": round(float(r.get("score", 0)), 2),
            "desc": str(r.get("conditions", "") or "")[:60],
        })
    return cards


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat-page")
def chat_page():
    return render_template("chat.html")


@app.route("/ask", methods=["POST"])
def ask():
    data = request.json or {}
    q = str(data.get("question", data.get("q", ""))).strip()
    if not q:
        return jsonify({"answer": "请输入问题", "cards": [], "suggestions": []})

    results = get_top_k(q, df, vectorizer, tfidf_matrix, k=3)
    if not results:
        return jsonify({"answer": "未找到相关政策", "cards": [], "suggestions": []})

    return jsonify({
        "answer": ai_rewrite(results[0]),
        "cards": make_cards(results),
        "suggestions": [
            "需要准备哪些材料？",
            "办理流程是怎样的？",
            "多久可以办完？",
        ],
    })


@app.route("/chat", methods=["POST"])
def chat():
    data = request.json or {}
    question = str(data.get("message", "")).strip()
    if not question:
        return jsonify({"answer": "请输入问题", "sources": []})

    context = " ".join(h["q"] for h in chat_history[-3:])
    query = (context + " " + question).strip()
    results = get_top_k(query, df, vectorizer, tfidf_matrix, k=3)
    answer = ai_rewrite(results[0]) if results else "未找到相关政策，请尝试换个问法。"

    chat_history.append({"q": question, "a": answer})

    sources = []
    for r in results:
        sources.append({
            "title": r.get("title", ""),
            "org": r.get("source", r.get("org", "")),
            "materials": fmt_materials(r.get("materials", "")),
            "conditions": str(r.get("conditions", ""))[:200],
            "process": fmt_process(r),
            "score": round(float(r.get("score", 0)), 3),
        })

    return jsonify({"answer": answer, "sources": sources})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
