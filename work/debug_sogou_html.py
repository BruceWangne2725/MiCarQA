# -*- coding: utf-8 -*-
"""Dump raw sogou search HTML for ep220, look for permanent mp.weixin URL or sn."""
import requests, re
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
H={'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9','Referer':'https://weixin.sogou.com/'}
s=requests.Session()
r=s.get('https://weixin.sogou.com/weixin',params={'type':'2','query':'小米汽车答网友问 第220集','ie':'utf8'},headers=H,timeout=20)
r.encoding='utf-8'
t=r.text
print('search html len:', len(t))
# look for mp.weixin URLs
wx=re.findall(r'(https?://mp\.weixin\.qq\.com/s[^\s"\'<>]+)', t)
print('mp.weixin urls in search html:', wx[:5])
# look for __biz / mid / sn in data attributes
biz=re.findall(r'__biz[=:]([\w%]+)', t)
print('__biz:', set(biz))
sn=re.findall(r'\bsn[=:][\'"]([0-9a-f]{20,})', t)
print('sn:', sn[:5])
# look for data attributes on result items
import re as R
# the result link href pattern
hrefs=re.findall(r'href="(https?://weixin\.sogou\.com/link[^"]+)"', t)
print('num sogou link hrefs:', len(hrefs))
# check for any "url" data field
for m in R.finditer(r'data-[a-z]+="[^"]*mp\.weixin[^"]*"', t):
    print('DATA-ATTR:', m.group(0)[:120])
