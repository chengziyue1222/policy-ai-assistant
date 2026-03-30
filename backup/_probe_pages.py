# Probe hberec: find max real pages for cid=2,3,4
import requests
from bs4 import BeautifulSoup

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36', 'Accept-Language': 'zh-CN,zh;q=0.9'}

for cid in ['2', '3', '4']:
    print(f'=== cid={cid} ===')
    total_links = []
    for pg in range(1, 30):
        if pg == 1:
            url = f'https://www.hberec.com/list/{cid}.html'
        else:
            url = f'https://www.hberec.com/list/{cid}/page/{pg}.html'
        try:
            r = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(r.content.decode('gbk','replace'), 'lxml')
            links = [a.get('href','') for a in soup.find_all('a', href=True) if '/view/' in a.get('href','')]
            if not links:
                print(f'  p{pg}: empty -> STOP')
                break
            total_links.extend(links)
            print(f'  p{pg}: {len(links)} links (total={len(total_links)})')
        except Exception as e:
            print(f'  p{pg}: ERROR {e}')
            break
    print(f'  CID={cid} TOTAL={len(total_links)}')
