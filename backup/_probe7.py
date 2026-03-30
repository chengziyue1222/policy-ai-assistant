import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36', 'Accept-Language': 'zh-CN,zh;q=0.9'}

def probe_list(base_url, label):
    r = requests.get(base_url, headers=headers, timeout=15)
    soup = BeautifulSoup(r.content.decode('utf-8','replace'), 'lxml')
    links = []
    for a in soup.find_all('a', href=True):
        href = a.get('href','')
        txt = a.get_text(strip=True)
        if len(txt) < 6: continue
        if href.startswith('./'):
            u = urljoin(base_url, href)
            links.append(u)
        elif href.startswith('/') and ('/202' in href or '/201' in href):
            u = 'https://www.mee.gov.cn' + href
            links.append(u)
    print(f'{label}: {len(links)} links')
    return links

# Test mee-news and mee-gzdt detail pages
for label, base in [('mee-news','https://www.mee.gov.cn/ywdt/hjywnews/'), ('mee-gzdt','https://www.mee.gov.cn/ywdt/gzdt/')]:
    links = probe_list(base, label)
    for u in links[:3]:
        try:
            r2 = requests.get(u, headers=headers, timeout=15)
            soup2 = BeautifulSoup(r2.content.decode('utf-8','replace'), 'lxml')
            title = ''
            for sel in ['h1','.article-title']:
                nd = soup2.select_one(sel)
                if nd:
                    title = nd.get_text(strip=True)[:60]
                    break
            best_len, best_sel = 0, ''
            for sel in ['.TRS_Editor','.article-content','#zoom','.content','.con','.main','article']:
                nd = soup2.select_one(sel)
                if nd:
                    l = len(nd.get_text(strip=True))
                    if l > best_len:
                        best_len, best_sel = l, sel
            print(f'  {u}')
            print(f'    title={title}')
            print(f'    best={best_sel}({best_len})')
        except Exception as e:
            print(f'  ERROR: {e}')
