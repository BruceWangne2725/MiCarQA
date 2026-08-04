# -*- coding: utf-8 -*-
import urllib.request, urllib.parse, re, ssl, json, http.cookiejar
UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1'
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
cj = http.cookiejar.CookieJar()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj), urllib.request.HTTPSHandler(context=CTX))
opnr = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj), NoRedirect, urllib.request.HTTPSHandler(context=CTX))

# 1) resolve t.cn
for t in ['http://t.cn/AXhpARLp', 'http://t.cn/AX72iqrj']:
    try:
        r = op.open(urllib.request.Request(t, headers={'User-Agent': UA}), timeout=25)
        print('t.cn', t, '->', r.geturl()[:150])
    except Exception as e:
        print('t.cn', t, 'ERR', repr(e)[:120])

# 2) weibo mobile API with cookie bootstrap
try:
    op.open(urllib.request.Request('https://m.weibo.cn/u/6014513352', headers={'User-Agent': UA}), timeout=25).read()
    print('cookies:', [c.name for c in cj])
    api = 'https://m.weibo.cn/api/container/getIndex?type=uid&value=6014513352&containerid=1076036014513352&page=1'
    d = op.open(urllib.request.Request(api, headers={'User-Agent': UA, 'Referer': 'https://m.weibo.cn/u/6014513352',
                                                     'X-Requested-With': 'XMLHttpRequest',
                                                     'Accept': 'application/json'}), timeout=25).read().decode('utf-8', 'ignore')
    j = json.loads(d)
    cards = j.get('data', {}).get('cards', [])
    print('cards', len(cards))
    for c in cards[:5]:
        mb = c.get('mblog') or {}
        if mb:
            txt = re.sub(r'<[^>]+>', '', mb.get('text', ''))
            print(' -', mb.get('created_at'), '|', txt[:60].replace('\n', ' '), '| pics', len(mb.get('pics') or []))
except Exception as e:
    print('weibo ERR', repr(e)[:200])
