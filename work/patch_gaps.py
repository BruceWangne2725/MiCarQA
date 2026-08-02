# -*- coding: utf-8 -*-
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(HERE, 'new_eps.jsonl')
recs = {}
order = []
for line in open(p, encoding='utf-8'):
    line = line.strip()
    if not line:
        continue
    r = json.loads(line)
    recs[int(r['ep'])] = r
    order.append(int(r['ep']))

# ep196 十一出行篇：据官方新闻转述整理（原始推文逐字问答未检索到）
ep196_text = (
"小米汽车答网友问（第196集）——十一出行篇\n\n"
"01 十一假期期间，如果车辆抛锚或事故导致无法行驶，小米汽车提供什么服务？\n"
"即日起至10月10日，因各类原因导致车辆无法正常行驶（包括抛锚或交通事故），小米汽车提供24小时全天候免费道路救援服务，不限救援次数、不限里程、不限救援形式。"
"参与救援的用户还将获赠500元高德VIP打车券一份；若在活动期间送修且车辆维修完成时间晚于10月10日，可申请将车辆免费送返指定城市。\n\n"
"02 十一假期除了道路救援，还有什么用车关怀服务？\n"
"即日起至10月18日，小米汽车推出“秋季用车关怀服务”，为全国车主提供共计10项安全与健康检查，涵盖全车灯光、制动片厚度、轮胎胎压、全车摄像头等关键项目；"
"同时服务中心还提供前风挡清洁、座椅清洁及免费洗车等专属养护服务，全国200家小米汽车服务中心同步开启。\n\n"
"03 十一假期高速免费通行的时段是怎样的？\n"
"根据国务院办公厅安排，2025年国庆节与中秋节相连，形成8天长假（10月1日至10月8日）。期间全国收费公路（含机场高速、桥梁及隧道）对小型客车免收通行费，"
"免费时段为10月1日0时起至10月8日24时结束，10月9日0时起恢复正常收费。"
)
recs[196] = {
    'ep': 196,
    'title': '小米汽车答网友问(第196集)',
    'url': 'https://auto.zol.com.cn/1055/10559369.html',
    'pub_date': '2025-10-01',
    'text': ep196_text,
    'pure': '否',
    'note': '正文据官方新闻转述整理（原始推文逐字问答未检索到）',
}

# ep244：未检索到原文，标记为待补充（推测发布于2026-05-22或05-23）
recs[244] = {
    'ep': 244,
    'title': '小米汽车答网友问(第244集)',
    'url': '',
    'pub_date': '',
    'text': '',
    'pure': '',
    'note': '未检索到原文，待补充（推测发布于2026-05-22或05-23，介于第243集05-21与第245集05-24之间）',
}

with open(p, 'w', encoding='utf-8') as f:
    for ep in sorted(recs):
        f.write(json.dumps(recs[ep], ensure_ascii=False) + '\n')
print('patched. total', len(recs))
print('196 len', len(recs[196]['text']), '| 244 text empty:', recs[244]['text'] == '')
