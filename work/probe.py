import urllib.request, re, html as H, json, sys
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
def fetch(url):
    req=urllib.request.Request(url, headers={'User-Agent':UA})
    return urllib.request.urlopen(req, timeout=30).read().decode('utf-8','ignore')
url='https://mp.weixin.qq.com/s/4VDBMMHoSIUI8C-qfmQQtw'
h=fetch(url)
m=re.search(r'id="js_content".*?(?=<script)', h, re.S)
body=m.group(0) if m else ''
print('body len', len(body))
print('img count', len(re.findall(r'<img', body)))
print('mpvideo', len(re.findall(r'mpvideo|js_video|video_iframe', body)))
# strip tags
txt=re.sub(r'<[^>]+>','\n',body)
txt=H.unescape(txt)
txt=re.sub(r'\n{2,}','\n',txt).strip()
print('=== TEXT ===')
print(txt[:3000])
print('=== imgs ===')
for i in re.findall(r'<img[^>]*>', body)[:10]:
    print(i[:300])
