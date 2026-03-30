import pandas as pd
from collections import Counter

df = pd.read_csv(r'C:\Users\Blake\Desktop\policy-ai\data\policy.csv', encoding='utf-8-sig')
print('总行数:', len(df))
print('\n来源分布:')
for src, cnt in Counter(df['source'].fillna('未知').tolist()).most_common():
    print(f'  {src}: {cnt}')
print('\n分类分布:')
col = 'category' if 'category' in df.columns else 'type'
for cat, cnt in Counter(df[col].fillna('未知').tolist()).most_common():
    print(f'  {cat}: {cnt}')
