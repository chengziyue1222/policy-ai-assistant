import re, requests

headers = {'User-Agent':'Mozilla/5.0','Accept-Language':'zh-CN,zh;q=0.9'}
urls = [
    'http://zwfw.hubei.gov.cn/js/index/indexXys3.js?_v=20250401',
    'http://zwfw.hubei.gov.cn/common/js/common_api.js',
    'http://zwfw.hubei.gov.cn/common/js/common_data.js',
]
patterns = [r'https?://[^\"\']+', r'/[A-Za-z0-9_./?=&%-]+' ]
keywords = ['api', 'query', 'service', 'item', 'theme', 'guide', 'list', 'detail', 'search', 'bszn', '事项', 'theme']
for u in urls:
    r = requests.get(u, headers=headers, timeout=20)
    txt = r.content.decode('utf-8', 'replace')
    print('\n=== FILE:', u, 'STATUS', r.status_code, 'LEN', len(txt), '===')
    seen = set()
    for pat in patterns:
        for m in re.finditer(pat, txt):
            s = m.group(0)
            if s in seen:
                continue
            low = s.lower()
            if any(k.lower() in low for k in keywords):
                print(s)
                seen.add(s)
    print('--- ajax lines ---')
    for line in txt.splitlines():
        low = line.lower()
        if any(x in low for x in ['ajax', 'axios', 'fetch(', '$.get', '$.post', 'url:', 'api', 'service']):
            print(line[:300])
