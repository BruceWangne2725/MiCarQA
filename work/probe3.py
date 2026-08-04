import urllib.request, re
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
def fetch(url):
    req=urllib.request.Request(url, headers={'User-Agent':UA})
    return urllib.request.urlopen(req, timeout=30).read().decode('utf-8','ignore')
h=fetch('https://mp.weixin.qq.com/s/4VDBMMHoSIUI8C-qfmQQtw')
open('a190.html','w',encoding='utf-8').write(h)
for pat in [r'album_id\s*[:=]\s*["\']?\d{5,}', r'albumId\s*[:=]\s*["\']?\d{5,}', r'"album_id"\s*:\s*"?\d+', r'appmsgalbuminfo\s*=', r'window\.appmsgalbum']:
    ms=re.findall(pat, h)
    print(pat, ms[:6])
i=h.find('appmsgalbuminfo =')
print('idx', i)
if i>0: print(h[i-200:i+800])
