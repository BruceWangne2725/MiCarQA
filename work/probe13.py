import urllib.request, re
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}), timeout=30).read().decode('utf-8','ignore')
base='https://mp.weixin.qq.com/s?__biz=MzkyNzU3MDI3Nw==&mid=2247486958&idx=1'
for suffix in ['', '&sn=', '&sn=0'*0]:
    u=base+suffix
    try:
        d=get(u)
        t=re.search(r'<title>(.*?)</title>', d, re.S)
        print(repr(suffix), 'len',len(d), 'title', t.group(1).strip()[:60] if t else None)
    except Exception as e:
        print(repr(suffix),'ERR',repr(e)[:80])
