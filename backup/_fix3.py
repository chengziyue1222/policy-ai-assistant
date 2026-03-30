with open('spider.py', 'rb') as f:
    raw = f.read()

# Fix all occurrences of print("<CRLF> by replacing the literal CRLF inside strings
import re

# Replace patterns like b'"\r\n' inside print strings with b'"\\n'
# Strategy: fix any string literal that contains a raw CRLF
# Find: b'"\r\n' followed by content -> replace \r\n with \\n
count = 0
result = bytearray()
i = 0
raw = bytearray(raw)
while i < len(raw):
    # look for '"' followed by \r\n inside what looks like a string
    if raw[i:i+3] == bytearray(b'"\r\n'):
        result.extend(b'"\\n')
        i += 3
        count += 1
    else:
        result.append(raw[i])
        i += 1

print('fixed occurrences:', count)
with open('spider.py', 'wb') as f:
    f.write(bytes(result))
print('DONE')
