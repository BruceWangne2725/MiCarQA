import urllib.request, re
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
def fetch(url):
    req=urllib.request.Request(url, headers={'User-Agent':UA})
    return urllib.request.urlopen(req, timeout=30).read().decode('utf-8','ignore')
h=fetch('https://mp.weixin.qq.com/s/4VDBMMHoSIUI8C-qfmQQtw')
for pat in ['album_id','albumId','appmsgalbum','__biz','var biz','tid=','sn=']:
    ms=re.findall(re.escape(pat)+r'.{0,120}', h)
    print('###',pat, len(ms))
    for m in ms[:4]:
        print('   ', m.replace('\n',' ')[:160])
