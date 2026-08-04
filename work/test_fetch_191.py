# -*- coding: utf-8 -*-
import requests, re, time
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 MicroMessenger/8.0"
H = {"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9", "Accept": "text/html,*/*;q=0.8",
     "Referer": "https://mp.weixin.qq.com/"}

tests = [
    (191, "https://mp.weixin.qq.com/s/TZhwi0YWXe10WOqzLJK9UA"),
    (220, "https://mp.weixin.qq.com/s/2_2kC-fXw7UjneZSrsC9CVQ"),
    (265, "https://mp.weixin.qq.com/s/DGdc7md4WQNHZ7yX3T4rEg"),
    (266, "https://mp.weixin.qq.com/s/MT0Jv_QUVHiuyr5wE1JbcQ"),
]
for ep, url in tests:
    s = requests.Session(); s.headers.update(H)
    try:
        r = s.get(url, timeout=30)
        t = r.text
        has_js = "js_content" in t
        m_ct = re.search(r'var ct = "(\d+)"', t)
        m_og = re.search(r'og:title" content="([^"]+)"', t)
        # title of page
        m_t = re.search(r"<title>(.*?)</title>", t, re.S)
        nwr = "nwr_flag" in r.url
        print(f"ep{ep}: status={r.status_code} len={len(t)} js_content={has_js} nwr={nwr}")
        print(f"   ct={m_ct.group(1) if m_ct else None} og:title={m_og.group(1)[:40] if m_og else None} <title>={(m_t.group(1).strip()[:40] if m_t else None)}")
        if has_js:
            soup = BeautifulSoup(t, "lxml"); js = soup.find(id="js_content")
            imgs = len(js.find_all("img", attrs={"data-src": re.compile(r'mmbiz')})) if js else 0
            mp = len(js.find_all("a", attrs={"data-miniprogram-appid": True})) if js else 0
            print(f"   imgs={imgs} miniprogram_anchors={mp}")
    except Exception as e:
        print(f"ep{ep}: ERROR {e}")
    time.sleep(1.5)
