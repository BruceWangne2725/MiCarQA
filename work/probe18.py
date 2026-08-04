# -*- coding: utf-8 -*-
import urllib.request, urllib.parse, re, ssl, json
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE


def get(url, enc='utf-8', hd=None):
    h = {'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9'}
    if hd:
        h.update(hd)
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30, context=CTX).read().decode(enc, 'ignore')


# 1) sina search app js -> find api
try:
    js = get('https://search.sina.com.cn/assets/index-B0F1L4Ok.js')
    apis = sorted(set(re.findall(r'https?://[a-z0-9.\-]+\.sina\.[a-z.]+/[A-Za-z0-9_/\-.]{3,60}', js)))
    print('### sina js len', len(js))
    for a in apis[:25]:
        print('   ', a)
except Exception as e:
    print('### sina js ERR', repr(e)[:120])

# 2) ithome search
try:
    d = get('https://so.ithome.com/?keyword=' + urllib.parse.quote('小米汽车答网友问'))
    eps = sorted(set(int(x) for x in re.findall(r'第\s*(\d{1,3})\s*集', d)))
    print('### ithome len', len(d), 'eps', eps[:30])
except Exception as e:
    print('### ithome ERR', repr(e)[:120])

# 3) sohu author search
try:
    d = get('https://search.sohu.com/api/search?keyword=' + urllib.parse.quote('小米汽车答网友问') + '&spm=&queryType=outside&page=1&size=20')
    print('### sohu api len', len(d))
    print(d[:500])
except Exception as e:
    print('### sohu api ERR', repr(e)[:120])
