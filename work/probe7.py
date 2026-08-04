import urllib.request, urllib.parse, re, http.cookiejar
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def fetch(url, ref='https://weixin.sogou.com/'):
    req=urllib.request.Request(url, headers={'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9','Referer':ref})
    return op.open(req, timeout=30).read().decode('utf-8','ignore')
u='https://weixin.sogou.com/weixin?type=2&query='+urllib.parse.quote('小米汽车答网友问(第265集)')
d=fetch(u)
# parse result blocks
blocks=re.findall(r'<li id="sogou_vr_11002601_box_\d+".*?</li>', d, re.S)
print('blocks', len(blocks))
if not blocks:
    blocks=re.findall(r'<li id=[^>]*>.*?</li>', d, re.S)
    print('generic blocks', len(blocks))
for b in blocks[:4]:
    title=re.sub(r'<[^>]+>','',re.search(r'<h3>(.*?)</h3>',b,re.S).group(1)).strip()
    acct=re.findall(r'account_name[^>]*>(.*?)</a>', b, re.S)
    acct2=re.findall(r'class="all-time-y2">(.*?)<', b, re.S)
    link=re.search(r'href="(/link\?url=[^"]+)"',b)
    print('T:',title[:60],'| acct:', [re.sub(r'<[^>]+>','',a).strip() for a in acct][:2], acct2[:2])
    if link:
        lu='https://weixin.sogou.com'+link.group(1).replace('&amp;','&')
        p=fetch(lu, ref=u)
        parts=re.findall(r"url \+= '([^']*)';", p)
        real=''.join(parts).replace('@','')
        print('   REAL:', real[:160])
