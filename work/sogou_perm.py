# -*- coding: utf-8 -*-
"""Full pipeline: sogou search -> resolve redirect -> extract permanent msg_link from WeChat article."""
import re, json, time, sys
import requests
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
HEADERS = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Referer": "https://weixin.sogou.com/",
}

def search_sogou(sess, query):
    url = "https://weixin.sogou.com/weixin"
    params = {"type": "2", "query": query, "ie": "utf8"}
    r = sess.get(url, params=params, headers=HEADERS, timeout=20)
    r.encoding = "utf-8"
    if "antispider" in r.url or ("用户您好" in r.text and "验证" in r.text):
        return None
    soup = BeautifulSoup(r.text, "lxml")
    results = []
    for box in soup.select("div.txt-box"):
        a = box.select_one("h3 a")
        if not a:
            continue
        link = a.get("href", "")
        if link.startswith("/"):
            link = "https://weixin.sogou.com" + link
        link = link.replace(" ", "%20")
        title = a.get_text(strip=True)
        results.append({"title": title, "link": link})
    return results

def extract_temp_url(html):
    """Reconstruct mp.weixin URL from sogou JS fragments: url += '...';"""
    frags = re.findall(r"url\s*\+=\s*'([^']*)'", html)
    if frags:
        return "".join(frags).replace("@", "")
    m = re.search(r'(https?://mp\.weixin\.qq\.com/s[^\s"\'<>]+)', html)
    return m.group(1) if m else None

def get_permanent_url(sess, temp_url):
    """Fetch the (sogou-wrapped) mp.weixin URL, extract permanent msg_link."""
    try:
        r = sess.get(temp_url, headers={**HEADERS, "Referer": "https://weixin.sogou.com/"}, timeout=20, allow_redirects=True)
    except Exception as e:
        return None, "fetch err: " + str(e)
    r.encoding = "utf-8"
    txt = r.text
    # 1) msg_link (permanent __biz&mid&idx&sn)
    m = re.search(r'msg_link\s*=\s*["\']([^"\']+)["\']', txt)
    if m:
        return m.group(1).replace("&amp;", "&"), None
    # 2) og:url
    m = re.search(r'property="og:url"\s+content="([^"]+)"', txt)
    if m:
        return m.group(1), None
    # 3) canonical
    m = re.search(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"', txt)
    if m:
        return m.group(1), None
    # 4) any mp.weixin short link in text
    m = re.search(r'(https?://mp\.weixin\.qq\.com/s\?__biz=[^\s"\'<>]+)', txt)
    if m:
        return m.group(1), None
    return None, "no msg_link (len=%d, final=%s)" % (len(txt), r.url[:80])

def process_ep(ep):
    sess = requests.Session()
    q = "小米汽车答网友问 第%d集" % ep
    res = search_sogou(sess, q)
    if res is None:
        return {"ep": ep, "blocked": True}
    best = None
    for it in res:
        if ("第%d集" % ep) in it["title"]:
            best = it
            break
    if not best:
        return {"ep": ep, "found": False, "n_results": len(res)}
    # fetch redirect page
    try:
        r = sess.get(best["link"], headers=HEADERS, timeout=20, allow_redirects=True)
    except Exception as e:
        return {"ep": ep, "err": "redirect fetch: " + str(e)}
    temp = extract_temp_url(r.text)
    if not temp:
        return {"ep": ep, "err": "no temp url in redirect page", "title": best["title"]}
    perm, perr = get_permanent_url(sess, temp)
    return {"ep": ep, "title": best["title"], "temp": temp, "permanent": perm, "err": perr}

def main():
    eps = [int(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else [220]
    out = {}
    for ep in eps:
        print("ep%d ..." % ep, end=" ", flush=True)
        o = process_ep(ep)
        out[ep] = o
        perm = o.get("permanent")
        print("OK" if perm else "FAIL", perm[:60] if perm else o.get("err"), flush=True)
        time.sleep(1.5)
    print(json.dumps(out, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
