import requests, time
from bs4 import BeautifulSoup

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36',
    'Accept-Language': 'zh-CN,zh;q=0.9',
}
sess = requests.Session()

urls = [
    'https://www.hberec.com/list/3.html',
    'https://www.hberec.com/list/2.html',
    'https://www.hberec.com/list/4.html',
    'https://www.hberec.com/',
]

for url in urls:
    try:
        r = sess.get(url, headers=headers, timeout=10)
        if r.encoding in (None, 'ISO-8859-1'):
            r.encoding = r.apparent_encoding or 'utf-8'
        print('\n=== ' + url + ' STATUS=' + str(r.status_code))
        soup = BeautifulSoup(r.text, 'lxml')
        for sel in ['li a', '.list a', '.news a', 'ul.list li a', '.article-list a', 'td a', '.item a']:
            items = soup.select(sel)
            if items:
                print('  selector=' + sel + ' count=' + str(len(items)))
                for a in items[:5]:
                    print('    href=' + str(a.get('href',''))[:80] + ' text=' + a.get_text(strip=True)[:40])
                break
        # also dump first 500 chars of body
        body = soup.find('body')
        if body:
            print('  BODY preview: ' + body.get_text(' ', strip=True)[:300])
    except Exception as e:
        print(url + ' ERR: ' + str(e))
    time.sleep(0.5)
