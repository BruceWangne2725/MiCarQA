# -*- coding: utf-8 -*-
from bs4 import BeautifulSoup
import re

for ep in [80, 144]:
    tag = f"{ep:03d}"
    p = rf"D:\source\Repos\MiCarQA\work\rawl\ep{tag}.html"
    html = open(p, encoding="utf-8").read()
    soup = BeautifulSoup(html, "lxml")
    js = soup.find(id="js_content")
    print(f"\n========== EP{tag} ==========")
    # iframes
    ifrs = js.find_all("iframe")
    print("iframes:", len(ifrs))
    for fr in ifrs[:6]:
        print("  iframe class=", fr.get("class"), "data-src=", (fr.get("data-src") or "")[:80], "src=", (fr.get("src") or "")[:60])
    # videosnap / mpvoice / video tags
    for t in ["mp-common-videosnap","mpvoice","mpvideo","video","mp-common-videosnap-nav","mp-common-videosnapsession"]:
        n = js.find_all(t)
        if n:
            print(f"<{t}>:", len(n))
            for e in n[:3]:
                print("   attrs:", {k:(v[:50] if isinstance(v,str) else v) for k,v in list(e.attrs.items())[:8]})
    # img data-type distribution
    dts = {}
    for im in js.find_all("img", attrs={"data-src": re.compile(r'mmbiz')}):
        dt = im.get("data-type") or "?"
        dts[dt] = dts.get(dt,0)+1
    print("img data-types:", dts)
    # gifs: data-src containing gif
    gifs = [im.get("data-src") for im in js.find_all("img", attrs={"data-src": re.compile(r'gif', re.I)})]
    print("gif-ish data-src:", len(gifs))
    for g in gifs[:4]: print("  ", g[:90])
    # any v.qq.com
    vq = re.findall(r'https?://v\.qq\.com/[^\s"\'<>]+', str(js))
    print("v.qq.com urls:", len(set(vq)))
    for u in list(set(vq))[:3]: print("  ", u[:90])
    # background-image mmbiz in style attrs
    bgs = re.findall(r'url\((["\']?)(https://mmbiz[^)"\']+)\1', str(js))
    print("bg-image mmbiz:", len(set(bgs)))
