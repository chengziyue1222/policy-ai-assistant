import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36', 'Accept-Language': 'zh-CN,zh;q=0.9'}

# Probe Hubei MEE official site
sources = [
    ('hubei-sthjt-list', 'http://sthjt.hubei.gov.cn/fbjd/zcfg/hjbhfg/', 'utf-8'),
    ('hubei-sthjt-tzgg', 'http://sthjt.hubei.gov.cn/fbjd/tzgg/', 'utf-8'),
    ('hubei-sthjt-zfxxgk', 'http://sthjt.hubei.gov.cn/zwgk/zfxxgkml/zcwj/', 'utf-8'),
    ('hubei-gov-hjbh', 'http://www.hubei.gov.cn/hbszf/szfzcl/hjbh/', 'utf-8'),
    ('hberec-cid2-p1', 'https://www.hberec.com/list/2.html', 'gbk'),
    ('hberec-cid2-p2', 'https://www.hberec.com/list/2/page/2.html', 'gbk'),
    ('hberec-cid3-p1', 'https://www.hberec.com/list/3.html', 'gbk'),
    ('hberec-cid3-p5', 'https://www.hberec.com/list/3/page/5.html', 'gbk'),
    ('hberec-cid3-p10', 'https://www.hberec.com/list/3/page/10.html', 'gbk'),
    ('hberec-cid3-p20', 'https://www.hberec.com/list/3/page/20.html', 'gbk'),
    ('hberec-cid4-p5', 'https://www.hberec.com/list/4/page/5.html', 'gbk'),
]

for name, url, enc in sources:
    try:
        r = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(r.content.decode(enc,'replace'), 'lxml')
        all_links = [a.get('href','') for a in soup.find_all('a', href=True)]
        view_links = [l for l in all_links if '/view/' in l]
        article_links = [l for l in all_links if any(x in l for x in ['/article/','/news/','/info/','/zwgk/','/zcwj/','/tzgg/'])]
        print(f'{name}: {r.status_code} view={len(view_links)} article={len(article_links)}')
        if view_links:
            print(f'  sample view: {view_links[0]}')
        if article_links:
            print(f'  sample article: {article_links[0]}')
    except Exception as e:
        print(f'{name}: ERROR {e}')
