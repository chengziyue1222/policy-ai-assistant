with open('spider.py', 'rb') as f:
    raw = f.read()

bad  = b'get_text("\r\n",strip=True))'
good = b'get_text("\\n",strip=True))'

count = raw.count(bad)
print('occurrences:', count)
raw2 = raw.replace(bad, good)

with open('spider.py', 'wb') as f:
    f.write(raw2)
print('DONE')
