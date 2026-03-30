with open('spider.py', 'r', encoding='utf-8') as f:
    txt = f.read()

# Find and fix the broken get_text line
bad  = 'content = clean(nd2.get_text("\n",strip=True))'
good = 'content = clean(nd2.get_text("\\n",strip=True))'

# The actual broken bytes in file: get_text("<newline>",strip=True)
import re
fixed = re.sub(
    r'content = clean\(nd2\.get_text\("\n"',
    'content = clean(nd2.get_text("\\n"',
    txt
)

if fixed != txt:
    with open('spider.py', 'w', encoding='utf-8') as f:
        f.write(fixed)
    print('FIXED')
else:
    print('NOT FOUND, trying byte replacement...')
    with open('spider.py', 'rb') as f:
        raw = f.read()
    bad_bytes  = b'content = clean(nd2.get_text("\n",strip=True))'
    good_bytes = b'content = clean(nd2.get_text("\\n",strip=True))'
    raw2 = raw.replace(bad_bytes, good_bytes)
    if raw2 != raw:
        with open('spider.py', 'wb') as f:
            f.write(raw2)
        print('FIXED via bytes')
    else:
        print('STILL NOT FOUND')
        # print the problematic area
        idx = raw.find(b'get_text')
        while idx != -1:
            print(repr(raw[idx:idx+60]))
            idx = raw.find(b'get_text', idx+1)
