"""
app.py — 湖北省生态环境政策智能问答交互入口
支持：关键词检索 / 模糊问答 / 分类浏览
运行：python app.py
"""

from load_data import load_policy
from rag import build_vector_db, get_top_k

BANNER = """
============================================================
  湖北省生态环境政策智能问答系统
  数据来源：湖北省生态环境厅 / 湖北省人民政府 / 湖北省政务服务网
============================================================
  指令说明：
    直接输入问题  -> 智能检索并直接答复
    :cat          -> 按分类浏览所有政策
    :list         -> 列出所有政策标题
    :update       -> 触发增量更新知识库
    :help         -> 显示帮助
    :quit / exit  -> 退出
============================================================"""


def show_help():
    print(BANNER)


def show_categories(df):
    col = "type" if "type" in df.columns else "category" if "category" in df.columns else None
    if col is None:
        print("[INFO] 数据中无分类字段")
        return
    print("\n--- 政策分类统计 ---")
    counts = df[col].value_counts()
    for cat, cnt in counts.items():
        print("  " + str(cat) + ": " + str(cnt) + " 条")
    print("--------------------")


def show_list(df):
    print("\n--- 全部政策列表（共" + str(len(df)) + "条）---")
    for i, row in df.iterrows():
        cat = str(row.get("type", row.get("category", "")))
        date = str(row.get("date", ""))
        print("  " + str(i + 1) + ". [" + cat + "] " + str(row["title"]) + (" | " + date if date else ""))


def do_update():
    print("[APP] 开始增量更新知识库，请稍候...")
    try:
        from update import update
        ok = update(full=False)
        if ok:
            print("[APP] 更新完成，正在重新加载数据...")
            return True
        print("[APP] 更新失败")
        return False
    except Exception as e:
        print("[APP] 更新出错: " + str(e))
        return False


def format_answer(item):
    out = "\n[" + str(item["title"]) + "]\n"

    process = item.get("process", "")
    if isinstance(process, list):
        process = " -> ".join(str(p) for p in process if str(p).strip()) or "未提及"
    out += "\n办理流程: " + str(process or "未提及")

    materials = item.get("materials", [])
    if isinstance(materials, list):
        mats = [str(m) for m in materials if str(m).strip() and str(m) != "未提及"]
        if mats:
            out += "\n\n申请材料:"
            for m in mats:
                out += "\n  - " + m
        else:
            out += "\n\n申请材料: 未提及"
    else:
        out += "\n\n申请材料: " + str(materials or "未提及")

    conditions = item.get("conditions", "")
    if isinstance(conditions, list):
        conditions = "；".join(str(c) for c in conditions if str(c).strip() and str(c) != "未提及")
    if conditions and conditions != "未提及":
        out += "\n\n申请条件: " + conditions[:200] + ("..." if len(conditions) > 200 else "")

    org = item.get("org", "")
    if org and org != "未提及":
        out += "\n\n受理机构: " + org
    t = item.get("legal_time") or item.get("promise_time", "")
    if t and t != "未提及":
        out += "  办理时限: " + t

    return out


def generate_answer(results):
    if not results:
        return "❌ 未找到相关政策"

    chunks = []
    for i, item in enumerate(results[:3], 1):
        title = "\n--- 匹配" + str(i) + "（相似度:" + format(float(item.get("score", 0.0)), ".2f") + "）---\n"
        chunks.append(title + format_answer(item).strip())
    return "\n".join(chunks)


def repl(df, vectorizer, tfidf_matrix):
    print(BANNER)
    print("\n[系统] 已加载 " + str(len(df)) + " 条政策数据")
    print("输入问题开始查询（exit退出）")

    while True:
        try:
            q = input("\n你：").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见！")
            break

        if not q:
            continue

        if q.lower() in (":quit", "exit", "quit", "q"):
            print("再见！")
            break
        if q == ":help":
            show_help()
            continue
        if q == ":cat":
            show_categories(df)
            continue
        if q == ":list":
            show_list(df)
            continue
        if q == ":update":
            ok = do_update()
            if ok:
                df = load_policy()
                df, vectorizer, tfidf_matrix = build_vector_db(df)
                print("[系统] 数据已刷新，共" + str(len(df)) + "条")
            continue

        results = get_top_k(q, df, vectorizer, tfidf_matrix, k=3)
        print(generate_answer(results))


def main():
    print("[系统] 正在加载政策数据...")
    df = load_policy()
    print("[系统] 正在构建向量索引...")
    df, vectorizer, tfidf_matrix = build_vector_db(df)
    repl(df, vectorizer, tfidf_matrix)


if __name__ == "__main__":
    main()
