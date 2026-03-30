import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36', 'Accept-Language': 'zh-CN,zh;q=0.9'}

# 1. Confirm hberec pagination with page/N format
print('=== hberec page/N format ===')
for cid in ['1','2','3','4','5','6']:
    total = 0
    for pg in range(1, 4):
        if pg == 1:
            url = f'https://www.hberec.com/list/{cid}.html'
        else:
            url = f'https://www.hberec.com/list/{cid}/page/{pg}.html'
        try:
            r = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(r.content.decode('gbk','replace'), 'lxml')
            links = [a.get('href','') for a in soup.find_all('a',href=True) if '/view/' in a.get('href','')]
            total += len(links)
            if pg == 1:
                print(f'  cid={cid} p1: {r.status_code} links={len(links)}')
        except Exception as e:
            print(f'  cid={cid} p{pg}: ERROR {e}')
            break
    print(f'  cid={cid} total_3pages={total}')

# 2. mee-bz detail
print('\n=== mee-bz ===')
base = 'https://www.mee.gov.cn/ywgz/fgbz/bz/'
r2 = requests.get(base, headers=headers, timeout=10)
soup2 = BeautifulSoup(r2.content.decode('utf-8','replace'), 'lxml')
links2 = []
for a in soup2.find_all('a', href=True):
    href = a.get('href','')
    if href.startswith('./') and ('/202' in href or '/201' in href):
        links2.append(urljoin(base, href))
print(f'links found: {len(links2)}')
if links2:
    u = links2[0]
    r3 = requests.get(u, headers=headers, timeout=10)
    soup3 = BeautifulSoup(r3.content.decode('utf-8','replace'), 'lxml')
    title = soup3.select_one('h1')
    print('title:', title.get_text(strip=True) if title else 'N/A')
    for sel in ['.TRS_Editor','.article-content','#zoom','.content','.con']:
        nd = soup3.select_one(sel)
        if nd:
            print(f'content({sel}): {len(nd.get_text())} chars')
            break
