import urllib.request, urllib.parse, re
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
def get(url, enc='utf-8'):
    hd={'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9'}
    return urllib.request.urlopen(urllib.request.Request(url,headers=hd), timeout=30).read().decode(enc,'ignore')
u='https://finance.sina.com.cn/roll/2026-04-08/doc-inhtvfcw1411281.shtml'
d=get(u)
open('sina231.html','w',encoding='utf-8').write(d)
print('len',len(d))
m=re.search(r'<h1[^>]*>(.*?)</h1>', d, re.S); print('H1:', re.sub(r'<[^>]+>','',m.group(1)).strip() if m else None)
m=re.search(r'class="date">(.*?)<', d); print('date:', m.group(1) if m else None)
m=re.search(r'class="source[^"]*"[^>]*>(.*?)</a>', d, re.S); print('src:', re.sub(r'<[^>]+>','',m.group(1)).strip() if m else None)
for pat in ['mp.weixin','img src','<img','小米汽车']:
    print(pat, d.count(pat))
# author link
for a in set(re.findall(r'href="(https?://[^"]*(?:author|media|cj\.sina|k\.sina)[^"]*)"', d))[:10]:
    print('A:', a[:130])
