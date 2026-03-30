import requests
from bs4 import BeautifulSoup

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36', 'Accept-Language': 'zh-CN,zh;q=0.9'}

urls = [
    ('hberec-list3-p1', 'https://www.hberec.com/list/3.html', 'gbk'),
    ('hberec-list3-p2', 'https://www.hberec.com/list/3_2.html', 'gbk'),
    ('hberec-list6-p1', 'https://www.hberec.com/list/6.html', 'gbk'),
    ('hberec-list5-p1', 'https://www.hberec.com/list/5.html', 'gbk'),
    ('mee-xywj', 'https://www.mee.gov.cn/ywgz/fgbz/xywj/', 'utf-8'),
    ('mee-bz', 'https://www.mee.gov.cn/ywgz/fgbz/bz/', 'utf-8'),
    ('mee-fg', 'https://www.mee.gov.cn/ywgz/fgbz/fg/', 'utf-8'),
]

for name, url, enc in urls:
    try:
        r = requests.get(url, headers=headers, timeout=15)
        txt = r.content.decode(enc, 'replace')
        soup = BeautifulSoup(txt, 'lxml')
        links = [a.get('href','') for a in soup.find_all('a', href=True) if '/view/' in a.get('href','') or ('/201' in a.get('href','') or '/202' in a.get('href',''))]
        print(f'{name}: STATUS={r.status_code} links={len(links)}')
        if links:
            print('  sample:', links[:3])
    except Exception as e:
        print(f'{name}: ERROR {e}')
