import urllib.request, urllib.parse, re
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
def fetch(url):
    req=urllib.request.Request(url, headers={'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9','Referer':'https://weixin.sogou.com/'})
    return urllib.request.urlopen(req, timeout=30).read().decode('utf-8','ignore')
u='https://weixin.sogou.com/weixin?type=2&query='+urllib.parse.quote('小米汽车答网友问 第265集')
d=fetch(u)
open('sogou.html','w',encoding='utf-8').write(d)
print('has 答网友问:', d.count('答网友问'))
print('has 验证码/antispider:', 'antispider' in d, 'verify' in d)
for m in re.findall(r'<h3>(.*?)</h3>', d, re.S)[:10]:
    print('H:', re.sub(r'<[^>]+>','',m).strip()[:90])
for m in re.findall(r'href="(/link\?url=[^"]+)"', d)[:5]:
    print('L:', m[:120])
