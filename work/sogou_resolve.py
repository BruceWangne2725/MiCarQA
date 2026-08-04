# -*- coding: utf-8 -*-
"""Search sogou WeChat articles and resolve redirect links to real mp.weixin.qq.com URLs."""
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
    """Return list of dicts: title, account, link(redirect)."""
    url = "https://weixin.sogou.com/weixin"
    params = {"type": "2", "query": query, "ie": "utf8"}
    r = sess.get(url, params=params, headers=HEADERS, timeout=20)
    r.encoding = "utf-8"
    soup = BeautifulSoup(r.text, "lxml")
    results = []
    for box in soup.select("div.txt-box"):
        a = box.select_one("h3 a")
        if not a:
            continue
        link = a.get("href", "")
        if link.startswith("//"):
            link = "https:" + link
        title = a.get_text(strip=True)
        acct = ""
        acc_tag = box.select_one("div.s-p a")
        if acc_tag:
            acct = acc_tag.get_text(strip=True)
        results.append({"title": title, "account": acct, "link": link})
    # anti-bot check
    if "antispider" in r.url or "用户您好" in r.text or "验证" in r.text and "搜索" in r.text:
        return None  # blocked
    return results

def resolve_link(sess, link):
    """Follow sogou redirect link to get real mp.weixin.qq.com URL."""
    if link.startswith("/"):
        link = "https://weixin.sogou.com" + link
    link = link.replace(" ", "%20")  # fix literal spaces in query param
    try:
        r = sess.get(link, headers=HEADERS, timeout=20, allow_redirects=True)
    except Exception as e:
        return None, str(e)
    final = r.url
    # Sometimes the real url is embedded in the page
    if "mp.weixin.qq.com" in final:
        return final, None
    # try to find mp.weixin url in text
    m = re.search(r'(https?://mp\.weixin\.qq\.com/s[^\s"\'<>]+)', r.text)
    if m:
        return m.group(1), None
    # check for expired
    if "链接已过期" in r.text or "过期" in r.text:
        return None, "expired"
    return None, final[:120]

def main():
    test_eps = [220]
    if len(sys.argv) > 1:
        test_eps = [int(x) for x in sys.argv[1:]]
    out = {}
    for ep in test_eps:
        sess = requests.Session()
        q = "小米汽车答网友问 第%d集" % ep
        print("=== ep%d search: %s ===" % (ep, q), flush=True)
        res = search_sogou(sess, q)
        if res is None:
            print("  BLOCKED by antispider", flush=True)
            out[ep] = {"blocked": True}
            time.sleep(3)
            continue
        print("  results: %d" % len(res), flush=True)
        # pick best match: title contains 第{ep}集 and account contains 小米
        best = None
        for it in res:
            if ("第%d集" % ep) in it["title"] and ("小米" in it["account"] or "小米" in it["title"]):
                best = it
                break
        if not best and res:
            # fallback: first with 第{ep}集
            for it in res:
                if "第%d集" % ep in it["title"]:
                    best = it
                    break
        if not best:
            print("  no match found", flush=True)
            out[ep] = {"matches": len(res), "found": False}
            continue
        print("  best: %s | %s" % (best["title"][:40], best["account"]), flush=True)
        print("  resolving redirect...", flush=True)
        real, err = resolve_link(sess, best["link"])
        print("  real: %s | err: %s" % (real, err), flush=True)
        out[ep] = {"title": best["title"], "account": best["account"], "real": real, "err": err}
        time.sleep(2)
    print(json.dumps(out, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
