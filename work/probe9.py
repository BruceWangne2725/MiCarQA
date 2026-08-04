import urllib.request, urllib.parse, re, json
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
def get(url, ref=None, enc=None):
    hd={'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9'}
    if ref: hd['Referer']=ref
    raw=urllib.request.urlopen(urllib.request.Request(url,headers=hd), timeout=30).read()
    return raw.decode(enc or 'utf-8','ignore')
# sina search
for name,u,enc in [
 ('sina_search','https://search.sina.com.cn/?q='+urllib.parse.quote('小米汽车答网友问')+'&c=news&from=index','utf-8'),
 ('sina_api','https://interface.sina.cn/homepage/search.d.json?q='+urllib.parse.quote('小米汽车答网友问'),'utf-8'),
]:
    try:
        d=get(u,enc=enc)
        print('###',name,len(d))
        print(d[:600].replace('\n',' '))
    except Exception as e:
        print('###',name,'ERR',repr(e)[:100])
    print()
