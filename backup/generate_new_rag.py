"""
generate_new_rag.py

用途：重新构建向量库并验证 RAG 问答流程可以正常工作。
运行：python generate_new_rag.py
"""

from load_data import load_policy
from rag import build_vector_db, ask_question, get_top_k


def main():
    print("[1/3] 加载政策数据...")
    df = load_policy()
    print(f"      已加载 {len(df)} 条政策")

    print("[2/3] 构建 TF-IDF 向量库...")
    vectorizer, tfidf_matrix = build_vector_db(df)
    print("      向量库构建完成")

    print("[3/3] 验证问答流程...")
    test_questions = [
        "\u6709\u54ea\u4e9b\u4f4f\u623f\u8865\u8d34\u653f\u7b56",   # 有哪些住房补贴政策
        "\u521b\u4e1a\u652f\u6301",                                   # 创业支持
        "\u5c31\u4e1a\u8865\u8d34",                                   # 就业补贴
    ]
    for q in test_questions:
        print(f"\n  Q: {q}")
        ans = ask_question(q, df, vectorizer, tfidf_matrix)
        # 只打印前 200 字符避免刷屏
        print("  A:", str(ans)[:200])

    print("\n[OK] generate_new_rag.py 运行完成。")
    print("     后续可直接运行 python test.py 进行完整测试。")


if __name__ == "__main__":
    main()
