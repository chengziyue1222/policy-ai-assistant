import requests, json

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36',
    'Accept-Language': 'zh-CN,zh;q=0.9',
    'Content-Type': 'application/x-www-form-urlencoded',
    'Referer': 'http://zwfw.hubei.gov.cn/',
    'Origin': 'http://zwfw.hubei.gov.cn',
}
sess = requests.Session()
sess.headers.update(headers)

# Step1: get homepage cookie
print('Step1: homepage')
r0 = sess.get('http://zwfw.hubei.gov.cn/', timeout=15)
print('  status:', r0.status_code, 'cookies:', dict(sess.cookies))

# Step2: item_project API
print('\nStep2: item_project API')
data = {
    'grade': '', 'orgCode': '', 'isOnline': '', 'serviceGr': '1', 'serviceFr': '',
    'subjectIdsGr': '', 'subjectIdsFr': '', 'taskType': '',
    'regionCode': '420000000000', 'areaGrade': '2',
    'currentPage': 1, 'pageSize': 20,
    'onlyLocalLevel': '1', 'onlyGrfRSearch': '1'
}
r = sess.post('http://zwfw.hubei.gov.cn/web/bszn/item_project', data=data, timeout=20)
print('  status:', r.status_code, 'len:', len(r.text))
print('  preview:', r.text[:500])

# Step3: tsItemList API (popular services)
print('\nStep3: tsItemList API')
r2 = sess.post('http://zwfw.hubei.gov.cn/web/bmfw/tsfw_item/tsItemList.jspc',
               data={'regionCode': '420000000000', 'areaGrade': '2'}, timeout=20)
print('  status:', r2.status_code, 'len:', len(r2.text))
print('  preview:', r2.text[:500])

# Step4: try a known service detail page
print('\nStep4: service detail page')
r3 = sess.get('http://zwfw.hubei.gov.cn/webview/bmfw/bmfw_check.html?bmfwId=B0501', timeout=20)
r3.encoding = 'utf-8'
print('  status:', r3.status_code, 'len:', len(r3.text))
print('  preview:', r3.text[:800])
