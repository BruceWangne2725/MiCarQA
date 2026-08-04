# -*- coding: utf-8 -*-
from bs4 import BeautifulSoup
import re

with open(r"D:\source\Repos\MiCarQA\work\test_ep002.html", encoding="utf-8") as f:
    html = f.read()
soup = BeautifulSoup(html, "lxml")

print("=== <link rel=stylesheet> ===")
for l in soup.find_all("link", rel="stylesheet"):
    print(" ", l.get("href"))
print("\n=== <style> blocks content ===")
for i, s in enumerate(soup.find_all("style")):
    print(f"--- style[{i}] ---")
    print(s.get_text()[:1200])
    print()

# Check js_content inline style and the autoTypeSetting class
js = soup.find(id="js_content")
print("js_content class:", js.get("class"))
print("js_content style:", js.get("style"))

# Look for external css referenced in head that matters
print("\n=== head scripts (src) ===")
for sc in soup.find_all("script", src=True):
    print(" ", sc.get("src")[:100])

# Check the mp-links / cards structure around miniprogram anchors
mpa = js.find_all("a", attrs={"data-miniprogram-appid": True})
for a in mpa:
    print("\n=== miniprogram anchor parent chain ===")
    p = a
    for _ in range(4):
        p = p.parent
        if p is None: break
        print(" parent:", p.name, "class:", p.get("class"), "style:", (p.get("style") or '')[:50])

# Sample a paragraph with inline style to see typical styling
for sec in js.find_all("section", style=True)[:3]:
    print("\nSECTION sample:", sec.get("style")[:120])
