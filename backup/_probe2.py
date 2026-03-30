import requests
from bs4 import BeautifulSoup

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36', 'Accept-Language': 'zh-CN,zh;q=0.9'}

# 1. Find hberec real pagination
print('=== hberec pagination probe ===')
for fmt in ['list/3/page/{}.html', 'list/3-{}.html', 'list/3/{}.html', 'articlelist/3_{}.html']:
    url = 'https://www.hberec.com/' + fmt.format(2)
    try:
        r = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(r.content.decode('gbk','replace'), 'lxml')
        links = [a.get('href','') for a in soup.find_all('a',href=True) if '/view/' in a.get('href','')]
        print(f'  {url}: {r.status_code} links={len(links)}')
    except Exception as e:
        print(f'  {url}: ERROR {e}')

# 2. Check hberec page 1 for pagination links
print('\n=== hberec page1 pagination links ===')
r = requests.get('https://www.hberec.com/list/3.html', headers=headers, timeout=10)
soup = BeautifulSoup(r.content.decode('gbk','replace'), 'lxml')
for a in soup.find_all('a', href=True):
    href = a.get('href','')
    txt = a.get_text(strip=True)
    if any(x in href for x in ['page','list','_2','_3']) or txt.isdigit():
        print(f'  {txt} -> {href}')

# 3. Probe mee-bz detail pages
print('\n=== mee-bz detail probe ===')
base = 'https://www.mee.gov.cn/ywgz/fgbz/bz/'
r2 = requests.get(base, headers=headers, timeout=10)
soup2 = BeautifulSoup(r2.content.decode('utf-8','replace'), 'lxml')
links2 = []
for a in soup2.find_all('a', href=True):
    href = a.get('href','')
    if href.startswith('./') and ('/202' in href or '/201' in href):
        from urllib.parse import urljoin
        links2.append(urljoin(base, href))
print(f'mee-bz detail links: {len(links2)}')
if links2:
    u = links2[0]
    r3 = requests.get(u, headers=headers, timeout=10)
    r3.encoding = 'utf-8'
    print(f'  detail page: {u} status={r3.status_code} len={len(r3.text)}')
    soup3 = BeautifulSoup(r3.text, 'lxml')
    t = soup3.select_one('h1')
    print('  title:', t.get_text() if t else 'N/A')
    for sel in ['.TRS_Editor','.article-content','#zoom','.content']:
        nd = soup3.select_one(sel)
        if nd:
            print(f'  content sel={sel} len={len(nd.get_text())}')
            break
