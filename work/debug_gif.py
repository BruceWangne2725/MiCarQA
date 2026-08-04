# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"D:\source\Repos\MiCarQA\work")
os.chdir(r"D:\source\Repos\MiCarQA")
import wxbuild, json, re
from bs4 import BeautifulSoup

eps = json.load(open(r"work\episodes_1_190.json", encoding="utf-8"))
ep = next(e for e in eps if e["ep"]==144)
raw = r"work\rawl\ep144.html"
html = open(raw, encoding="utf-8").read()
soup = BeautifulSoup(html, "lxml")
js = soup.find(id="js_content")
if js.get("style"):
    js["style"] = re.sub(r'visibility\s*:\s*hidden|opacity\s*:\s*0','',js["style"],flags=re.I)
# no miniprogram removal needed (none), but replicate
url_datatype = {}
for im in js.find_all("img"):
    dsrc = im.get("data-src") or ""; src = im.get("src") or ""
    real = dsrc if dsrc.startswith("http") else (src if src.startswith("http") else "")
    if real:
        im["src"]=real
        dt=im.get("data-type")
        if dt: url_datatype[real]=dt
print("url_datatype:", url_datatype)
ch = str(js)
allu = set(re.findall(r'https?://mmbiz\.qpic\.cn/[^\s"\'()<>]+', ch))
print("urls in content:", len(allu))
for u in allu:
    print("  ", wxbuild.ext_from_url(u, url_datatype.get(u)), "<-", u[:80], "dt=", url_datatype.get(u))
