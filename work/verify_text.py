# -*- coding: utf-8 -*-
import re, openpyxl, sys
from bs4 import BeautifulSoup

# load xlsx text by ep
wb = openpyxl.load_workbook(r"D:\source\Repos\MiCarQA\小米汽车答网友问.xlsx", data_only=True)
ws = wb[wb.sheetnames[0]]
xlsx_text = {}
for r in range(2, ws.max_row+1):
    norm = ws.cell(row=r, column=5).value
    body = ws.cell(row=r, column=8).value or ""
    if not norm: continue
    m = re.search(r'第(\d+)集', str(norm))
    if m: xlsx_text[int(m.group(1))] = str(body)

def norm_text(s):
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'\s+', '', s)
    return s

for ep in [2, 80, 144]:
    tag = f"{ep:03d}"
    p = rf"D:\source\Repos\MiCarQA\小米汽车答网友问\第{tag}集\index{tag}.html"
    html = open(p, encoding="utf-8").read()
    soup = BeautifulSoup(html, "lxml")
    js = soup.find(id="js_content")
    gen = norm_text(js.get_text()) if js else ""
    orig = norm_text(xlsx_text.get(ep, ""))
    # check containment both ways (gen should contain orig's content; gen may have header/footer/title extra)
    # compute how much of orig is in gen
    if orig:
        # find longest common substring ratio via simple: count orig chars present in order
        contained = sum(1 for c in orig if c in gen)  # rough
        # better: check orig is substring of gen
        is_sub = orig in gen
        print(f"EP{tag}: orig_len={len(orig)} gen_len={len(gen)} orig_is_substring_of_gen={is_sub}")
        if not is_sub:
            # find first divergence
            for i in range(min(len(orig),len(gen))):
                if orig[i]!=gen[i]:
                    print(f"  diverge@{i}: orig=...{orig[max(0,i-15):i+15]!r} gen=...{gen[max(0,i-15):i+15]!r}")
                    break
    else:
        print(f"EP{tag}: no xlsx text")
