"""
修复rag.py文件 - 删除重复和混乱代码
"""

# 干净的rag.py内容
clean_content = '''"""
Policy-AI 智能政策问答系统
基于TF-IDF向量化和余弦相似度的语义匹配系统
"""
import jieba
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from load_data import load_policy


# 关键词增强映射表
keyword_map = {
    "住房": "住房补贴",
    "租房": "住房补贴",
    "房租": "住房补贴",
    "创业": "大学生创业补贴",
    "开店": "大学生创业补贴",
    "就业": "就业补贴",
    "找工作": "就业补贴",
    "科技": "科技创新支持",
    "创新": "科技创新支持"
}


def build_vector_db(df):
    """
    构建TF-IDF向量数据库
    
    参数：
        df (DataFrame): 包含 text 字段的数据框
    
    返回：
        tuple: (vectorizer, tfidf_matrix)
               vectorizer: TfidfVectorizer 对象
               tfidf_matrix: 稀疏矩阵，shape (n_policies, n_features)
    """
    vectorizer = TfidfVectorizer(tokenizer=jieba.lcut)
    tfidf_matrix = vectorizer.fit_transform(df["text"])
    return vectorizer, tfidf_matrix


def ask_question(question, df, vectorizer, tfidf_matrix):
    """
    核心问答函数 - 基于相似度匹配返回最相关政策
    
    参数：
        question (str): 用户问题
        df (DataFrame): 政策数据框
        vectorizer: TfidfVectorizer 对象
        tfidf_matrix: TF-IDF矩阵
    
    返回：
        str: 格式化的政策答案或未找到提示
    """
    
    # ✅ 1. 关键词增强
    for key in keyword_map:
        if key in question:
            question += " " + keyword_map[key]
    
    # ✅ 2. 中文分词
    words = jieba.lcut(question)
    question_processed = " ".join(words)
    
    # ✅ 3. 向量化问题
    question_vec = vectorizer.transform([question_processed])
    
    # ✅ 4. 计算相似度（余弦相似度）
    scores = cosine_similarity(question_vec, tfidf_matrix)[0]
    
    # ✅ 5. 获取最优匹配
    best_idx = scores.argmax()
    best_score = scores[best_idx]
    
    # ✅ 6. 阈值控制
    if best_score < 0.1:
        return "❌ 未找到相关政策"
    
    # ✅ 7. 格式化返回结果
    policy = df.iloc[best_idx]
    result = f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 匹配结果
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
政策名称：{policy['title']}
政策类型：{policy['type']}
相似度：{best_score:.4f}
具体内容：{policy['content']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    return result


def get_top_k(question, df, vectorizer, tfidf_matrix, k=3):
    """
    获取Top-K相关政策（扩展接口）
    
    参数：
        question (str): 用户问题
        df (DataFrame): 政策数据框
        vectorizer: TfidfVectorizer 对象
        tfidf_matrix: TF-IDF矩阵
        k (int): 返回结果数量，默认为3
    
    返回：
        list: 包含最相关的k条政策及相似度
    """
    
    # 关键词增强
    for key in keyword_map:
        if key in question:
            question += " " + keyword_map[key]
    
    # 分词和向量化
    words = jieba.lcut(question)
    question_processed = " ".join(words)
    question_vec = vectorizer.transform([question_processed])
    
    # 计算所有相似度
    scores = cosine_similarity(question_vec, tfidf_matrix)[0]
    
    # 获取Top-K索引
    top_k_indices = scores.argsort()[-k:][::-1]
    
    results = []
    for idx in top_k_indices:
        if scores[idx] < 0.1:
            continue
        policy = df.iloc[idx]
        results.append({
            'title': policy['title'],
            'type': policy['type'],
            'content': policy['content'],
            'score': scores[idx]
        })
    
    return results


if __name__ == "__main__":
    # 加载数据
    df = load_policy()
    
    # 构建向量库
    vectorizer, tfidf_matrix = build_vector_db(df)
    
    print("🚀 Policy-AI 智能政策问答系统已启动")
    print("=" * 50)
    
    # 命令行交互循环
    while True:
        question = input("\\n💬 请输入问题（输入 'exit' 退出）：").strip()
        
        if question.lower() == "exit":
            print("\\n👋 谢谢使用，再见！")
            break
        
        if not question:
            print("⚠️  请输入有效的问题")
            continue
        
        # 获取答案
        answer = ask_question(question, df, vectorizer, tfidf_matrix)
        print(answer)
'''

# 写入文件
with open('c:/Users/Blake/Desktop/policy-ai/rag.py', 'w', encoding='utf-8') as f:
    f.write(clean_content)

print("✅ rag.py 已修复！")
