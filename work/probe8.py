import urllib.request, urllib.parse, re
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
PAT = re.compile(r"https?://mp\.weixin\.qq\.com/s[/?][A-Za-z0-9_=\-&;%.]{5,120}")
def get(url):
    hd={'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9'}
    return urllib.request.urlopen(urllib.request.Request(url,headers=hd), timeout=30).read().decode('utf-8','ignore')
q='小米汽车答网友问(第191集)'
for name,u in [
  ('bing','https://www.bing.com/search?q='+urllib.parse.quote('site:mp.weixin.qq.com '+q)),
  ('bing2','https://cn.bing.com/search?q='+urllib.parse.quote(q)),
  ('baidu','https://www.baidu.com/s?wd='+urllib.parse.quote(q)),
]:
    try:
        d=get(u)
        links=set(PAT.findall(d))
        print('###',name,'len',len(d),'wx',len(links))
        for l in list(links)[:8]: print('   ',l[:110])
        # titles
        for t in re.findall(r'<h2[^>]*>(.*?)</h2>', d, re.S)[:5]:
            print('   T:', re.sub(r'<[^>]+>','',t).strip()[:70])
    except Exception as e:
        print('###',name,'ERR',repr(e)[:120])
