import urllib.request, urllib.parse, re, json
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
def fetch(url, extra=None):
    hd={'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9'}
    if extra: hd.update(extra)
    req=urllib.request.Request(url, headers=hd)
    return urllib.request.urlopen(req, timeout=30).read()

tests = {
 'homepage': 'https://mp.weixin.qq.com/mp/homepage?__biz=MzkyNzU3MDI3Nw==&hid=1&sn=&scene=1',
 'profile': 'https://mp.weixin.qq.com/mp/profile_ext?action=home&__biz=MzkyNzU3MDI3Nw==&scene=124',
 'sogou': 'https://weixin.sogou.com/weixin?type=2&query=' + urllib.parse.quote('小米汽车答网友问 第265集'),
}
for k,u in tests.items():
    try:
        d=fetch(u).decode('utf-8','ignore')
        print('###',k,'len',len(d))
        print(d[:400].replace('\n',' '))
    except Exception as e:
        print('###',k,'ERR',e)
    print()
