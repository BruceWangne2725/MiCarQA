# -*- coding: utf-8 -*-
import urllib.request, urllib.parse, re, ssl, json
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE


def get(url, enc='utf-8', hd=None, data=None):
    h = {'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9', 'Referer': 'https://search.sina.com.cn/'}
    if hd:
        h.update(hd)
    req = urllib.request.Request(url, headers=h, data=data)
    return urllib.request.urlopen(req, timeout=30, context=CTX).read().decode(enc, 'ignore')


js = get('https://search.sina.com.cn/assets/index-B0F1L4Ok.js')
i = js.find('search.sina.com.cn/search')
print(js[max(0, i - 1200):i + 600])
