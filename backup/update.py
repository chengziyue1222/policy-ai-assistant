"""
update.py — 政策知识库动态更新模块
支持手动触发增量爬取和向量库重建
运行：python update.py
"""

import os
import sys
import time
import pandas as pd

DATA_CSV = os.path.join("data", "policy.csv")


def load_existing():
    """加载现有数据。"""
    if not os.path.exists(DATA_CSV):
        print("[INFO] 未找到现有数据文件，将全量抓取。")
        return pd.DataFrame()
    try:
        df = pd.read_csv(DATA_CSV, encoding="utf-8-sig")
        print("[INFO] 已加载现有数据 " + str(len(df)) + " 条")
        return df
    except Exception as e:
        print("[WARN] 加载现有数据失败: " + str(e))
        return pd.DataFrame()


def run_spider():
    """触发爬虫抓取最新数据。"""
    print("[UPDATE] 开始抓取最新政策数据...")
    try:
        import spider
        spider.main()
        print("[UPDATE] 爬虫完成")
        return True
    except Exception as e:
        print("[ERROR] 爬虫运行失败: " + str(e))
        return False


def merge_data(old_df, new_csv):
    """增量合并：新数据与旧数据去重合并。"""
    if not os.path.exists(new_csv):
        print("[WARN] 新数据文件不存在: " + new_csv)
        return old_df

    try:
        new_df = pd.read_csv(new_csv, encoding="utf-8-sig")
        if old_df.empty:
            return new_df

        # 合并并去重（以 url 为主键）
        combined = pd.concat([old_df, new_df], ignore_index=True)
        if "url" in combined.columns:
            combined = combined.drop_duplicates(subset=["url"], keep="last")
        elif "title" in combined.columns:
            combined = combined.drop_duplicates(subset=["title"], keep="last")

        combined = combined.reset_index(drop=True)
        combined.to_csv(DATA_CSV, index=False, encoding="utf-8-sig")
        added = len(combined) - len(old_df)
        print("[UPDATE] 合并完成：旧" + str(len(old_df)) + " + 新" + str(len(new_df)) + " = " + str(len(combined)) + " 条（新增" + str(max(added,0)) + "条）")
        return combined
    except Exception as e:
        print("[ERROR] 合并数据失败: " + str(e))
        return old_df


def rebuild_index(df):
    """重建 TF-IDF 向量索引（验证 rag.py 可正常加载）。"""
    print("[UPDATE] 重建向量索引...")
    try:
        from load_data import load_policy
        from rag import build_vector_db
        data = load_policy()
        vectorizer, matrix = build_vector_db(data)
        print("[UPDATE] 向量索引重建完成，共 " + str(len(data)) + " 条政策，" + str(matrix.shape[1]) + " 维特征")
        return vectorizer, matrix, data
    except Exception as e:
        print("[ERROR] 向量索引重建失败: " + str(e))
        return None, None, None


def update(full=False):
    """
    主更新流程。
    full=True  全量更新（清空旧数据）
    full=False 增量更新（保留旧数据，合并新数据）
    """
    print("\n" + "="*50)
    print("政策知识库更新 - " + ("全量" if full else "增量") + "模式")
    print("="*50)
    start = time.time()

    if full and os.path.exists(DATA_CSV):
        os.remove(DATA_CSV)
        print("[UPDATE] 已清空旧数据")

    old_df = load_existing()

    ok = run_spider()
    if not ok:
        print("[UPDATE] 爬虫失败，更新中止")
        return False

    if not full:
        new_csv = os.path.join("data", "policy.csv")
        merge_data(old_df, new_csv)

    vectorizer, matrix, data = rebuild_index(None)

    elapsed = round(time.time() - start, 1)
    print("\n[UPDATE] 更新完成，耗时 " + str(elapsed) + " 秒")
    return True


if __name__ == "__main__":
    full_mode = "--full" in sys.argv
    update(full=full_mode)
