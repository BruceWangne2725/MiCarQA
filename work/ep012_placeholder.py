# -*- coding: utf-8 -*-
import os, subprocess
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
BASE = """
*{box-sizing:border-box}html,body{margin:0;padding:0;background:#f5f5f5}
body{font-family:-apple-system,BlinkMacSystemFont,"Helvetica Neue","PingFang SC","Microsoft YaHei",Arial,sans-serif}
.page-wrap{max-width:677px;margin:0 auto;background:#fff;min-height:100vh}
.wx-header{padding:18px 22px;border-bottom:1px solid #ececec;background:#fafafa;font-size:13px;color:#888;line-height:1.7}
.wx-header a{color:#576b95}
.wx-title{font-size:22px;font-weight:bold;color:#000;padding:20px 22px 6px}
.notice{margin:30px 22px;padding:20px;border:1px solid #f0d0a0;background:#fff8e8;border-radius:8px;color:#8a6d3b;font-size:15px;line-height:1.8}
@page{size:A4;margin:12mm}
"""
url = "https://mp.weixin.qq.com/s/_FOl9pXnbQxX4Czc1pUsZQ"
html = (
    '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1">'
    f'<title>小米SU7答网友问（第十二集）</title><style>{BASE}</style></head><body><div class="page-wrap">'
    f'<div class="wx-header"><div>原文链接：<a href="{url}" target="_blank">{url}</a></div>'
    '<div>发布时间：原文链接已失效，发布时间未知</div></div>'
    '<h1 class="wx-title">小米SU7答网友问（第十二集）</h1>'
    '<div class="notice">⚠️ 原文链接已失效，无法获取正文内容。<br><br>'
    '该文章的微信原文链接在原始数据源（xlsx）中即已标注为「原文链接已失效，无法核验正文」，'
    '正文内容为空、发布时间缺失。多次尝试抓取均返回微信「链接失效」提示页，故本集仅保留目录结构与说明，'
    '无法还原原文排版与内容。<br><br>如需本集内容，请尝试通过小米汽车官方公众号历史消息或其他渠道获取。</div>'
    '</div></body></html>'
)
d = r"D:\source\Repos\MiCarQA\小米汽车答网友问\第012集"
os.makedirs(os.path.join(d, "assets"), exist_ok=True)
hp = os.path.join(d, "index012.html")
with open(hp, "w", encoding="utf-8") as f:
    f.write(html)
pp = os.path.join(d, "index012.pdf")
file_url = "file:///" + os.path.abspath(hp).replace("\\", "/").lstrip("/")
subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                "--virtual-time-budget=5000", f"--print-to-pdf={pp}", file_url],
               timeout=60, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("ep012 placeholder. pdf:", os.path.exists(pp), os.path.getsize(pp) if os.path.exists(pp) else 0)
