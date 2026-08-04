import urllib.request, urllib.parse, re, http.cookiejar, time, random, json, os, html as H

UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

def get(url, ref='https://weixin.sogou.com/', tries=3):
    last=None
    for i in range(tries):
        try:
            req=urllib.request.Request(url, headers={
                'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9',
                'Accept':'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Referer':ref})
            return op.open(req, timeout=35).read().decode('utf-8','ignore')
        except Exception as e:
            last=e; time.sleep(2+3*i)
    raise last

def sogou_search(q):
    u='https://weixin.sogou.com/weixin?type=2&query='+urllib.parse.quote(q)
    d=get(u)
    if 'antispider' in d or '\u9a8c\u8bc1\u7801' in d:
        raise RuntimeError('ANTISPIDER')
    out=[]
    for b in re.findall(r'<li id="sogou_vr_11002601_box_\d+".*?</li>', d, re.S):
        mt=re.search(r'<h3>(.*?)</h3>', b, re.S)
        if not mt: continue
        title=H.unescape(re.sub(r'<[^>]+>','',mt.group(1))).strip()
        acct=re.findall(r'class="all-time-y2">(.*?)<', b, re.S)
        acct=H.unescape(re.sub(r'<[^>]+>','',acct[0])).strip() if acct else ''
        lk=re.search(r'href="(/link\?url=[^"]+)"', b)
        out.append({'title':title,'account':acct,'link':('https://weixin.sogou.com'+lk.group(1).replace('&amp;','&')) if lk else None,'q':u})
    return out

def resolve(link, ref):
    p=get(link, ref=ref)
    parts=re.findall(r"url \+= '([^']*)';", p)
    real=''.join(parts).replace('@','')
    return real if real.startswith('http') else None
