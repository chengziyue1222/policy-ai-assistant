import json
import os
import re
import pandas as pd

INPUT_CSV = os.path.join("data", "policy.csv")
OUTPUT_CSV = os.path.join("data", "policy_hubei_provincial.csv")
OUTPUT_JSON = os.path.join("data", "policy_hubei_provincial.json")

INCLUDE_KW = [
    "湖北", "湖北省", "我省", "全省", "省人民政府", "省政府", "省生态环境厅", "省环保厅"
]

EXCLUDE_KW = [
    "浙江", "福建", "杭州", "绍兴", "北京", "上海", "广东", "江苏", "山东", "湖南", "安徽", "江西", "河南", "河北", "四川", "重庆", "天津",
    "山西", "陕西", "甘肃", "云南", "贵州", "广西", "海南", "内蒙古", "宁夏", "新疆", "西藏", "青海", "辽宁", "吉林", "黑龙江",
    "全国", "生态环境部", "环保部", "最高检", "全国人大",
]

CITY_EXCLUDE_KW = [
    "武汉市", "十堰", "宜昌", "襄阳", "鄂州", "荆门", "孝感", "荆州", "黄冈", "咸宁", "随州", "恩施", "潜江", "天门", "仙桃", "神农架", "竹溪", "广水", "宜都"
]


def is_hubei_provincial(row):
    title = str(row.get("title", "") or "")
    content = str(row.get("content", "") or "")
    source = str(row.get("source", "") or "")
    url = str(row.get("url", "") or "")

    full = (title + " " + content[:300]).strip()

    if any(kw in full for kw in EXCLUDE_KW):
        return False

    if any(kw in full for kw in CITY_EXCLUDE_KW):
        return False

    if any(kw in full for kw in INCLUDE_KW):
        return True

    if False:
        return True

    if False:
        return True

    return False


def main():
    if not os.path.exists(INPUT_CSV):
        print("[ERROR] 未找到输入文件: " + INPUT_CSV)
        return

    df = pd.read_csv(INPUT_CSV, encoding="utf-8-sig")

    if "title" not in df.columns:
        print("[ERROR] policy.csv 缺少 title 列")
        return

    mask = df.apply(is_hubei_provincial, axis=1)
    out = df[mask].copy()

    out = out.drop_duplicates(subset=["title", "content"], keep="first")
    out = out.reset_index(drop=True)

    out.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out.to_dict(orient="records"), f, ensure_ascii=False, indent=2)

    print("原始条目数:", len(df))
    print("过滤后条目数:", len(out))
    print("CSV:", OUTPUT_CSV)
    print("JSON:", OUTPUT_JSON)


if __name__ == "__main__":
    main()
