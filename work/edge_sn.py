# -*- coding: utf-8 -*-
"""Test: get fresh sogou temp URL, render with Edge headless --dump-dom, extract sn/msg_link."""
import requests, re, subprocess, time
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
HEADERS = {"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9", "Referer": "https://weixin.sogou.com/"}
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

def get_temp_url(ep):
    s = requests.Session()
    r = s.get("https://weixin.sogou.com/weixin", params={"type": "2", "query": "小米汽车答网友问 第%d集" % ep, "ie": "utf8"}, headers=HEADERS, timeout=20)
    r.encoding = "utf-8"
    soup = BeautifulSoup(r.text, "lxml")
    a = soup.select_one("div.txt-box h3 a")
    if not a:
        return None
    link = a.get("href", "")
    if link.startswith("/"):
        link = "https://weixin.sogou.com" + link
    link = link.replace(" ", "%20")
    r2 = s.get(link, headers=HEADERS, timeout=20)
    frags = re.findall(r"url\s*\+=\s*'([^']*)'", r2.text)
    return "".join(frags).replace("@", "") if frags else None

def render_dom(url):
    cmd = [EDGE, "--headless=new", "--disable-gpu", "--no-sandbox", "--virtual-time-budget=8000", "--dump-dom", url]
    p = subprocess.run(cmd, capture_output=True, timeout=60)
    return p.stdout.decode("utf-8", errors="ignore")

def extract(html):
    out = {}
    for key, pat in [
        ("biz", r'var\s+biz\s*=\s*"([^"]+)"'),
        ("mid", r'var\s+mid\s*=\s*"([^"]+)"'),
        ("idx", r'var\s+idx\s*=\s*"([^"]+)"'),
        ("sn", r'var\s+sn\s*=\s*"([^"]+)"'),
        ("sn2", r'window\.sn\s*=\s*"([^"]+)"'),
        ("msg_link", r'msg_link\s*=\s*["\']([^"\']+)["\']'),
        ("title", r'msg_title\s*=\s*[\x27\"]([^\x27\"]+)'),
    ]:
        m = re.search(pat, html)
        out[key] = m.group(1) if m else None
    return out

temp = get_temp_url(220)
print("temp url:", temp[:80] if temp else None)
if temp:
    print("rendering with Edge...", flush=True)
    dom = render_dom(temp)
    print("dom len:", len(dom))
    info = extract(dom)
    print("extracted:", info)
    if info.get("sn"):
        url = "https://mp.weixin.qq.com/s?__biz=%s&mid=%s&idx=%s&sn=%s" % (info["biz"], info["mid"], info["idx"] or "1", info["sn"])
        print("PERM URL:", url)
    else:
        # try to find sn anywhere in rendered dom
        sns = re.findall(r'sn["\']?\s*[:=]\s*["\']([0-9a-f]{20,})', dom)
        print("sn hex found in dom:", sns[:5])
