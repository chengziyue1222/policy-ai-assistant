import requests
from bs4 import BeautifulSoup

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36', 'Accept-Language': 'zh-CN,zh;q=0.9'}

urls = [
    'https://www.mee.gov.cn/ywdt/hjywnews/202603/t20260321_1147410.shtml',
    'https://www.mee.gov.cn/ywdt/gzdt/201911/t20191118_743079.shtml',
]

for u in urls:
    r = requests.get(u, headers=headers, timeout=15)
    print(f'URL: {u}')
    print(f'  r.encoding={r.encoding}  apparent={r.apparent_encoding}')
    # Check meta charset
    raw_head = r.content[:2000].decode('ascii', errors='ignore')
    import re
    m = re.search(r'charset=["\']?([\w-]+)', raw_head, re.I)
    print(f'  meta charset={m.group(1) if m else "not found"}')
    # try encodings
    for enc in ['utf-8', 'gbk', 'gb2312', 'gb18030']:
        try:
            txt = r.content.decode(enc)
            soup = BeautifulSoup(txt, 'lxml')
            t = soup.select_one('h1')
            title = t.get_text(strip=True)[:50] if t else ''
            nd = soup.select_one('.TRS_Editor')
            clen = len(nd.get_text(strip=True)) if nd else 0
            nd2 = soup.select_one('.content')
            clen2 = len(nd2.get_text(strip=True)) if nd2 else 0
            print(f'  [{enc}] title={repr(title)} TRS={clen} .content={clen2}')
        except Exception as e:
            print(f'  [{enc}] ERROR: {e}')
