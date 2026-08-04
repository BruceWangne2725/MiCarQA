# -*- coding: utf-8 -*-
import urllib.request, urllib.parse, re, ssl, json
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE


def get(url, enc='utf-8'):
    hd = {'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9'}
    return urllib.request.urlopen(urllib.request.Request(url, headers=hd), timeout=35, context=CTX).read().decode(enc, 'ignore')


d = get('https://so.toutiao.com/search?keyword=' + urllib.parse.quote('小米汽车答网友问') + '&pd=information&dvpf=pc')
open('toutiao.html', 'w', encoding='utf-8').write(d)
print('len', len(d))
titles = re.findall(r'"title"\s*:\s*"([^"]{6,90})"', d)
print('titles', len(titles))
seen = set()
for t in titles:
    try:
        t2 = json.loads('"' + t + '"')
    except Exception:
        t2 = t
    if '答网友问' in t2 and t2 not in seen:
        seen.add(t2)
        print('-', t2[:70])
srcs = re.findall(r'"(?:article_url|url|display_url)"\s*:\s*"(https?[^"]{10,160})"', d)
print('urls sample:', srcs[:6])
