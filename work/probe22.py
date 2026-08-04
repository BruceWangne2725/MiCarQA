# -*- coding: utf-8 -*-
import urllib.request, urllib.parse, re, ssl, json
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE


def get(url, enc='utf-8'):
    hd = {'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9'}
    return urllib.request.urlopen(urllib.request.Request(url, headers=hd), timeout=30, context=CTX).read().decode(enc, 'ignore')


d = get('https://quark.sm.cn/s?q=' + urllib.parse.quote('小米汽车答网友问（第191集）'))
open('quark.html', 'w', encoding='utf-8').write(d)
# find titles + urls
items = re.findall(r'"title"\s*:\s*"([^"]{4,80})"[^}]{0,400}?"url"\s*:\s*"([^"]{10,200})"', d)
print('items', len(items))
seen = set()
for t, u in items[:40]:
    t2 = t.encode().decode('unicode_escape', 'ignore') if '\\u' in t else t
    if t2 in seen:
        continue
    seen.add(t2)
    print('-', t2[:60], '|', u[:100])
