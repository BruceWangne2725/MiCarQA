# -*- coding: utf-8 -*-
import urllib.request, urllib.parse, re, ssl
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
PAT = re.compile(r"mp\.weixin\.qq\.com/s[/?][A-Za-z0-9_=%\-&;.]{5,140}")

def get(url, enc='utf-8', ref=None):
    hd = {'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9'}
    if ref:
        hd['Referer'] = ref
    return urllib.request.urlopen(urllib.request.Request(url, headers=hd), timeout=30, context=CTX).read().decode(enc, 'ignore')

q = '小米汽车答网友问（第191集）'
tests = [
    ('sogou_web', 'https://www.sogou.com/web?query=' + urllib.parse.quote(q), 'utf-8'),
    ('so360', 'https://www.so.com/s?q=' + urllib.parse.quote(q), 'utf-8'),
    ('toutiao', 'https://so.toutiao.com/search?keyword=' + urllib.parse.quote(q), 'utf-8'),
    ('quark', 'https://quark.sm.cn/s?q=' + urllib.parse.quote(q), 'utf-8'),
]
for name, u, enc in tests:
    try:
        d = get(u, enc)
        hits = set(PAT.findall(d))
        eps = sorted(set(re.findall(r'第(\d{1,3})集', d)))
        print('###', name, 'len', len(d), 'wx', len(hits), 'eps', eps[:15])
        for h in list(hits)[:6]:
            print('    ', h[:120])
    except Exception as e:
        print('###', name, 'ERR', repr(e)[:110])
