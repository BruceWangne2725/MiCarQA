# -*- coding: utf-8 -*-
"""Extract escaped JSON blobs with sn values and find which mid they pair with."""
import requests, re
from bs4 import BeautifulSoup

UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
H={'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9','Referer':'https://weixin.sogou.com/'}
s=requests.Session()
r=s.get('https://weixin.sogou.com/weixin',params={'type':'2','query':'小米汽车答网友问 第220集','ie':'utf8'},headers=H,timeout=20)
r.encoding='utf-8'
a=BeautifulSoup(r.text,'lxml').select_one('div.txt-box h3 a')
link=a.get('href','')
if link.startswith('/'): link='https://weixin.sogou.com'+link
link=link.replace(' ','%20')
r2=s.get(link,headers=H,timeout=20)
frags=re.findall(r"url\s*\+=\s*'([^']*)'", r2.text)
temp=''.join(frags).replace('@','')
r3=s.get(temp,headers=H,timeout=20)
r3.encoding='utf-8'
t=r3.text

# find escaped \x22sn\x22:\x22...\x22 with 300 chars before
pat = re.compile(r'.{0,300}sn\\x22:\\x22([0-9a-fA-F]+)\\x22')
for m in pat.finditer(t):
    ctx = m.group(0)
    sn = m.group(1)
    # decode \x22 to " for readability
    decoded = ctx.replace('\\x22', '"')
    print("SN:", sn)
    print("CTX(decoded):", decoded[-280:])
    print("===")
