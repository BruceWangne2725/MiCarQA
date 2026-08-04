# -*- coding: utf-8 -*-
import os, re

ROOT = r"D:\source\Repos\MiCarQA\小米汽车答网友问"
issues = []
stats = {"total":0,"ok":0,"no_html":0,"no_pdf":0,"small_pdf":0,"remote_refs":0,"miniprogram":0,"no_pubtime":0}
sizes = []
pubtimes = []
for n in range(191, 267):
    tag = f"{n:03d}"
    d = os.path.join(ROOT, f"第{tag}集")
    stats["total"] += 1
    h = os.path.join(d, f"index{tag}.html")
    p = os.path.join(d, f"index{tag}.pdf")
    a = os.path.join(d, "assets")
    if not os.path.exists(h) or os.path.getsize(h) < 2000:
        issues.append(f"第{tag}集: HTML missing/small"); stats["no_html"]+=1; continue
    if not os.path.exists(p):
        issues.append(f"第{tag}集: PDF missing"); stats["no_pdf"]+=1; continue
    if os.path.getsize(p) < 5000:
        issues.append(f"第{tag}集: PDF small"); stats["small_pdf"]+=1; continue
    if not os.path.isdir(a):
        issues.append(f"第{tag}集: no assets dir")
    html = open(h, encoding="utf-8", errors="ignore").read()
    rem = len(re.findall(r'src="https?://mmbiz', html))
    if rem > 0:
        issues.append(f"第{tag}集: {rem} remote mmbiz img"); stats["remote_refs"]+=1
    if "miniprogram-appid" in html:
        issues.append(f"第{tag}集: miniprogram-appid present"); stats["miniprogram"]+=1
    # publish time check
    m = re.search(r'发布时间：([^<]+)', html)
    pt = m.group(1).strip() if m else ""
    pubtimes.append((n, pt))
    if not pt or "未标注" in pt or "未知" in pt:
        issues.append(f"第{tag}集: no/unknown pubtime '{pt}'"); stats["no_pubtime"]+=1
    sizes.append(os.path.getsize(p))
    stats["ok"] += 1

print("=== STATS (191-266) ===")
for k,v in stats.items(): print(f"  {k}: {v}")
if sizes:
    print(f"  pdf size: avg={sum(sizes)//len(sizes)//1024}KB min={min(sizes)//1024}KB max={max(sizes)//1024}KB")
print(f"\n=== pubtime samples ===")
for n,pt in pubtimes[:3]+pubtimes[-3:]: print(f"  ep{n}: {pt}")
print(f"\n=== ISSUES ({len(issues)}) ===")
for x in issues[:30]: print("  ", x)
if len(issues)>30: print(f"  ... +{len(issues)-30} more")
