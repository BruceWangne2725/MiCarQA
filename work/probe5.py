import urllib.request, urllib.parse, re, json
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
def fetch(url):
    req=urllib.request.Request(url, headers={'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9'})
    return urllib.request.urlopen(req, timeout=30).read().decode('utf-8','ignore')
d=fetch('https://mp.weixin.qq.com/mp/homepage?__biz=MzkyNzU3MDI3Nw==&hid=1&sn=&scene=1')
open('home.html','w',encoding='utf-8').write(d)
print('答网友问 count', d.count('答网友问'))
for pat in [r'album_id', r'"title"\s*:', r'appmsg_list', r'/s\?__biz', r'sn=\w{20,}']:
    print(pat, len(re.findall(pat,d)))
# find any titles
for m in re.findall(r'"title"\s*:\s*"([^"]{4,60})"', d)[:20]:
    print('T:', m)
i=d.find('答网友问')
print(d[max(0,i-600):i+600])
