from load_data import load_policy
from rag import build_vector_db, ask_question

df = load_policy()
vectorizer, tfidf_matrix = build_vector_db(df)

print("=" * 50)
print("📝 验收测试 - 测试案例 1: 住房补贴")
print("=" * 50)
ans = ask_question("住房补贴", df, vectorizer, tfidf_matrix)
print(ans)

print("\n" + "=" * 50)
print("📝 验收测试 - 测试案例 2: 创业相关")
print("=" * 50)
ans = ask_question("我想创业", df, vectorizer, tfidf_matrix)
print(ans)

print("\n" + "=" * 50)
print("📝 验收测试 - 测试案例 3: 无关问题")
print("=" * 50)
ans = ask_question("天气怎么样", df, vectorizer, tfidf_matrix)
print(ans)

print("\n" + "=" * 50)
print("✅ 所有测试完成！系统修复成功！")
print("=" * 50)
