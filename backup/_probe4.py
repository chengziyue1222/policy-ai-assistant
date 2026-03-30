# Probe mee-bz content extraction options
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36', 'Accept-Language': 'zh-CN,zh;q=0.9'}

base = 'https://www.mee.gov.cn/ywgz/fgbz/bz/'
r = requests.get(base, headers=headers, timeout=15)
soup = BeautifulSoup(r.content.decode('utf-8','replace'), 'lxml')
links = []
for a in soup.find_all('a', href=True):
    href = a.get('href','')
    if href.startswith('./') and ('/202' in href or '/201' in href):
        links.append(urljoin(base, href))
print(f'Total links: {len(links)}')

# Test first 5 detail pages
for u in links[:5]:
    try:
        r2 = requests.get(u, headers=headers, timeout=15)
        soup2 = BeautifulSoup(r2.content.decode('utf-8','replace'), 'lxml')
        title = ''
        for sel in ['h1','.article-title','.title']:
            nd = soup2.select_one(sel)
            if nd:
                title = nd.get_text(strip=True)[:50]
                break
        best_len = 0
        best_sel = ''
        for sel in ['.TRS_Editor','.article-content','#zoom','.content','.con','.main','article','#content']:
            nd = soup2.select_one(sel)
            if nd:
                l = len(nd.get_text(strip=True))
                if l > best_len:
                    best_len = l
                    best_sel = sel
        # also try body text
        body_len = len(soup2.get_text(strip=True))
        print(f'URL: {u}')
        print(f'  title: {title}')
        print(f'  best_sel: {best_sel} ({best_len} chars), body: {body_len}')
    except Exception as e:
        print(f'  ERROR: {e}')
