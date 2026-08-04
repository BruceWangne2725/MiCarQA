# -*- coding: utf-8 -*-
"""百度搜索：每次使用全新 Cookie 会话，抽取结果标题 + 真实 URL。"""
import urllib.request, urllib.parse, ssl, re, http.cookiejar, time, random
import html as H

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

UAS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36 Edg/121.0.0.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36',
]


def new_session():
    cj = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj),
                                     urllib.request.HTTPSHandler(context=CTX))
    ua = random.choice(UAS)
    return op, ua


def fetch(op, ua, url, ref='https://www.baidu.com/'):
    req = urllib.request.Request(url, headers={
        'User-Agent': ua,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Referer': ref,
        'Upgrade-Insecure-Requests': '1',
    })
    return op.open(req, timeout=35).read().decode('utf-8', 'ignore')


def search(q, rn=20):
    """返回 [{'title':..,'url':..,'src':..}]，url 为真实地址（尽量）。"""
    op, ua = new_session()
    fetch(op, ua, 'https://www.baidu.com/')
    time.sleep(random.uniform(0.6, 1.4))
    d = fetch(op, ua, 'https://www.baidu.com/s?ie=utf-8&wd=' + urllib.parse.quote(q) + '&rn=%d' % rn)
    if '百度安全验证' in d or 'wappass.baidu.com' in d[:4000]:
        raise RuntimeError('BAIDU_CAPTCHA')
    out = []
    # 结果块：<div ... class="result ..." ... mu="真实url" ...>
    for m in re.finditer(r'<div[^>]*\bclass="[^"]*\bresult\b[^"]*"[^>]*>', d):
        start = m.start()
        nxt = d.find('<div class="result', start + 5)
        blk = d[start: nxt if nxt > 0 else start + 12000]
        t = re.search(r'<h3[^>]*>(.*?)</h3>', blk, re.S)
        if not t:
            continue
        title = H.unescape(re.sub(r'<[^>]+>', '', t.group(1))).strip()
        mu = re.search(r'\bmu="([^"]+)"', m.group(0))
        href = re.search(r'<h3[^>]*>\s*<a[^>]*href="([^"]+)"', blk, re.S)
        # 展示域名
        show = re.findall(r'class="[^"]*c-color-gray[^"]*"[^>]*>([^<]{2,60})<', blk)
        out.append({'title': title,
                    'url': (mu.group(1) if mu else (href.group(1) if href else None)),
                    'src': show[0].strip() if show else ''})
    return out, d


def resolve(op, ua, link):
    """展开 baidu.com/link?url= 跳转"""
    try:
        req = urllib.request.Request(link, headers={'User-Agent': ua, 'Referer': 'https://www.baidu.com/'})
        r = op.open(req, timeout=25)
        real = r.geturl()
        if 'baidu.com/link' in real:
            body = r.read().decode('utf-8', 'ignore')
            m = re.search(r'URL=\'([^\']+)\'', body) or re.search(r'replace\("([^"]+)"\)', body)
            if m:
                real = m.group(1)
        return real
    except Exception:
        return None
