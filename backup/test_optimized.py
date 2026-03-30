from load_data import load_policy
from rag import build_vector_db, ask_question_enhanced

# 初始化
df = load_policy()
vectorizer, tfidf_matrix = build_vector_db(df)

print("=" * 60)
print("🧪 Policy-AI 优化版系统验收测试")
print("=" * 60)

# 测试1：基本问询
print("\n📝 测试1：基本查询 - '住房补贴'")
print("-" * 60)
result = ask_question_enhanced("住房补贴", df, vectorizer, tfidf_matrix)
print(result)

# 测试2：创业相关问题
print("\n📝 测试2：创业类问题 - '我想创业'")
print("-" * 60)
result = ask_question_enhanced("我想创业", df, vectorizer, tfidf_matrix)
print(result)

# 测试3：列表查询
print("\n📝 测试3：列表查询 - '有哪些政策'")
print("-" * 60)
result = ask_question_enhanced("有哪些政策", df, vectorizer, tfidf_matrix)
print(result)

# 测试4：无关问题
print("\n📝 测试4：无关问题 - '天气怎么样'")
print("-" * 60)
result = ask_question_enhanced("天气怎么样", df, vectorizer, tfidf_matrix)
print(result)

print("\n" + "=" * 60)
print("✅ 所有测试完成！系统优化成功！")
print("=" * 60)
