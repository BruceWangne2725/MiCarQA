import urllib.request, urllib.parse, re
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
def get(url, enc='utf-8'):
    hd={'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9'}
    return urllib.request.urlopen(urllib.request.Request(url,headers=hd), timeout=30).read().decode(enc,'ignore')
q='小米汽车答网友问'
tests=[
 ('sina_news_gbk','https://search.sina.com.cn/news?q='+urllib.parse.quote(q,encoding='gbk')+'&range=all&c=news&sort=time&num=20&page=1','gbk'),
 ('sohu','https://search.sohu.com/outer_search?keyword='+urllib.parse.quote(q),'utf-8'),
 ('qq','https://so.news.cn/','utf-8'),
]
for name,u,enc in tests:
    try:
        d=get(u,enc)
        ep=sorted(set(int(x) for x in re.findall(r'第(\d{1,3})集', d)))
        print('###',name,'len',len(d),'episodes',ep[:40])
    except Exception as e:
        print('###',name,'ERR',repr(e)[:100])
