import urllib.request, urllib.parse, re, json, ssl
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1'
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
def get(url, hd=None):
    h={'User-Agent':UA,'Accept':'application/json, text/plain, */*','Accept-Language':'zh-CN,zh;q=0.9','Referer':'https://m.weibo.cn/'}
    if hd: h.update(hd)
    return urllib.request.urlopen(urllib.request.Request(url,headers=h), timeout=30, context=ctx).read().decode('utf-8','ignore')
# 1) find weibo uid for 小米汽车
try:
    d=get('https://m.weibo.cn/api/container/getIndex?containerid=100103type%3D3%26q%3D'+urllib.parse.quote('小米汽车')+'&page_type=searchall')
    j=json.loads(d)
    cards=j.get('data',{}).get('cards',[])
    for c in cards[:3]:
        for u in (c.get('card_group') or []):
            us=u.get('user') or {}
            if us: print('USER', us.get('id'), us.get('screen_name'), us.get('verified_reason','')[:40])
except Exception as e:
    print('weibo search ERR', repr(e)[:150])
