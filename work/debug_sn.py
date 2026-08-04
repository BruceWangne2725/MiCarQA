# -*- coding: utf-8 -*-
import requests, re
from bs4 import BeautifulSoup

UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
H={'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9','Referer':'https://weixin.sogou.com/'}
s=requests.Session()
r=s.get('https://weixin.sogou.com/weixin',params={'type':'2','query':'小米汽车答网友问 第220集','ie':'utf8'},headers=H,timeout=20)
r.encoding='utf-8'
soup=BeautifulSoup(r.text,'lxml')
a=soup.select_one('div.txt-box h3 a')
link=a.get('href','')
if link.startswith('/'): link='https://weixin.sogou.com'+link
link=link.replace(' ','%20')
r2=s.get(link,headers=H,timeout=20)
frags=re.findall(r"url\s*\+=\s*'([^']*)'", r2.text)
temp=''.join(frags).replace('@','')
r3=s.get(temp,headers=H,timeout=20)
r3.encoding='utf-8'
t=r3.text

# Look for the literal backslash-x-22 pattern
pat = re.compile(r'sn\\x22:\\x22([0-9a-fA-F]+)')
matches = pat.findall(t)
print("escaped sn matches:", len(matches))
for mm in matches:
    print("  sn:", mm)

# Also try: the data might use actual quotes in a JSON within a script
# Find all "sn":"..." with real quotes
pat2 = re.compile(r'"sn"\s*:\s*"([0-9a-fA-F]{20,})"')
m2 = pat2.findall(t)
print("real-quote sn matches:", len(m2))
for mm in m2[:10]:
    print("  sn:", mm)

# find context: search for 'mid' near 'sn' in a data array
# print any line containing both 'mid' and 'sn'
for m in re.finditer(r'.{0,200}mid.{0,200}sn.{0,200}', t):
    seg = m.group(0)
    if '2247512987' in seg or 'mid' in seg and 'sn' in seg and ('\\x22' in seg or '"' in seg):
        print("MID+SN SEG:", repr(seg[:400]))
        print("===")
