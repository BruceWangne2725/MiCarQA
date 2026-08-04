# -*- coding: utf-8 -*-
import urllib.request, urllib.parse, re, ssl, json
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
CTX.set_ciphers('DEFAULT@SECLEVEL=1')
CTX.options |= 0x4  # OP_LEGACY_SERVER_CONNECT


def get(url, enc='utf-8', hd=None):
    h = {'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9'}
    if hd:
        h.update(hd)
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30, context=CTX).read().decode(enc, 'ignore')


kw = '小米汽车答网友问'
tests = [
    ('ithome_so', 'https://so.ithome.com/?keyword=' + urllib.parse.quote(kw), 'utf-8'),
    ('ithome_api', 'https://so.ithome.com/index.php?keyword=' + urllib.parse.quote(kw), 'utf-8'),
    ('mydrivers', 'https://www.mydrivers.com/search.aspx?q=' + urllib.parse.quote(kw), 'utf-8'),
    ('cnbeta', 'https://www.cnbeta.com.tw/search?q=' + urllib.parse.quote(kw), 'utf-8'),
]
for name, u, enc in tests:
    try:
        d = get(u, enc)
        eps = sorted(set(int(x) for x in re.findall(r'第\s*(\d{1,3})\s*集', d)))
        print('###', name, 'len', len(d), 'eps', eps[:40])
    except Exception as e:
        print('###', name, 'ERR', repr(e)[:130])
