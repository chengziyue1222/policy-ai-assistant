import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36', 'Accept-Language': 'zh-CN,zh;q=0.9', 'Referer': 'https://www.google.com/'}

sources = [
    # National policy sources
    ('pkulaw', 'https://www.pkulaw.com/law?key=%E7%8E%AF%E5%A2%83&ft=2', 'utf-8'),
    ('gov-hjbh', 'https://www.gov.cn/zhengce/zhengceku/hjbh/', 'utf-8'),
    ('gov-search', 'https://sousuo.www.gov.cn/search-gov/web?t=zhengce&q=%E7%94%9F%E6%80%81%E7%8E%AF%E5%A2%83&n=10', 'utf-8'),
    # MEE news
    ('mee-news', 'https://www.mee.gov.cn/ywdt/hjywnews/', 'utf-8'),
    ('mee-gzdt', 'https://www.mee.gov.cn/ywdt/gzdt/', 'utf-8'),
    ('mee-hjyw', 'https://www.mee.gov.cn/ywgz/hjyw/', 'utf-8'),
    # 中国环境报
    ('cenews', 'https://www.cenews.com.cn/news/', 'utf-8'),
    ('cenews2', 'http://www.cenews.com.cn/policy/', 'utf-8'),
    # 生态环境部政策
    ('mee-zcwj', 'https://www.mee.gov.cn/xxgk2018/xxgk/xxgk02/', 'utf-8'),
    ('mee-tzgg', 'https://www.mee.gov.cn/xxgk2018/xxgk/xxgk01/', 'utf-8'),
    # 湖北省人大
    ('hbrd', 'http://www.hppc.gov.cn/hbszx/dfxfg/', 'utf-8'),
]

for name, url, enc in sources:
    try:
        r = requests.get(url, headers=headers, timeout=12)
        soup = BeautifulSoup(r.content.decode(enc,'replace'), 'lxml')
        all_a = soup.find_all('a', href=True)
        # count links with year patterns
        year_links = [a.get('href','') for a in all_a if '/202' in a.get('href','') or '/201' in a.get('href','')]
        txt_links = [a for a in all_a if len(a.get_text(strip=True)) > 8]
        print(f'{name}: {r.status_code} year_links={len(year_links)} text_links={len(txt_links)}')
        if year_links:
            print(f'  sample: {year_links[0]}')
    except Exception as e:
        print(f'{name}: ERROR {e}')
