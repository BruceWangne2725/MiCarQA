# -*- coding: utf-8 -*-
"""Final verification: check all 190 episodes have html+pdf+assets, report issues."""
import os, re

ROOT = r"D:\source\Repos\MiCarQA\小米汽车答网友问"
issues = []
stats = {"total":0, "ok":0, "no_html":0, "no_pdf":0, "small_pdf":0, "no_assets_dir":0, "remote_refs":0}
sizes = []
for n in range(1, 191):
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
        issues.append(f"第{tag}集: PDF small {os.path.getsize(p)}"); stats["small_pdf"]+=1; continue
    if not os.path.isdir(a):
        issues.append(f"第{tag}集: no assets dir"); stats["no_assets_dir"]+=1
    # check remote refs in html
    html = open(h, encoding="utf-8", errors="ignore").read()
    rem = len(re.findall(r'src="https?://mmbiz', html))
    if rem > 0:
        issues.append(f"第{tag}集: {rem} remote mmbiz img refs"); stats["remote_refs"]+=1
    # check miniprogram
    if 'miniprogram-appid' in html:
        issues.append(f"第{tag}集: miniprogram-appid present")
    sizes.append(os.path.getsize(p))
    stats["ok"] += 1

print("=== STATS ===")
for k,v in stats.items(): print(f"  {k}: {v}")
if sizes:
    print(f"  pdf size: avg={sum(sizes)//len(sizes)//1024}KB min={min(sizes)//1024}KB max={max(sizes)//1024}KB")
print(f"\n=== ISSUES ({len(issues)}) ===")
for x in issues[:50]: print("  ", x)
if len(issues)>50: print(f"  ... and {len(issues)-50} more")
