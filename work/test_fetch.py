# -*- coding: utf-8 -*-
import requests, re

url = "https://mp.weixin.qq.com/s/8hz4n5SO6B6wFJY3x7iheQ"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 MicroMessenger/8.0",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9",
}
r = requests.get(url, headers=headers, timeout=30)
r.encoding = "utf-8"
html = r.text
print("STATUS", r.status_code, "LEN", len(html))
with open(r"D:\source\Repos\MiCarQA\work\test_ep002.html", "w", encoding="utf-8") as f:
    f.write(html)

# Inspect key elements
import re as _re
def find(label, pat, flags=_re.IGNORECASE|_re.DOTALL):
    m = _re.search(pat, html, flags)
    print(f"\n=== {label} ===")
    if m:
        s = m.group(0)
        print(s[:600])
    else:
        print("(not found)")

find("title meta", r'<meta property="og:title"[^>]*>')
find("js_content start", r'<div[^>]*id="js_content"[^>]*>')
find("activity-name", r'<h1[^>]*id="activity-name"[^>]*>.*?</h1>')
find("publish_time", r'id="publish_time"[^>]*>')
find("var ct", r'var ct = "[^"]*";')
find("var nickname", r'var nickname = "[^"]*";')
find("img data-src sample", r'<img[^>]*data-src="[^"]*"[^>]*>')
find("video iframe", r'<iframe[^>]*video[^>]*>')
find("videosnap", r'<mp-common-videosnap[^>]*>')
find("mpcard", r'<mp-common-mpcard[^>]*>')
find("miniprogram", r'data-miniprogram-appid')
print("\n--- counts ---")
print("data-src imgs:", len(_re.findall(r'data-src="https://mmbiz', html)))
print("video_iframe:", len(_re.findall(r'video_iframe', html)))
print("videosnap:", len(_re.findall(r'mp-common-videosnap', html)))
print("mpcard:", len(_re.findall(r'mp-common-mpcard', html)))
print("miniprogram:", len(_re.findall(r'miniprogram', html)))
print("style blocks:", len(_re.findall(r'<style[^>]*>', html)))
