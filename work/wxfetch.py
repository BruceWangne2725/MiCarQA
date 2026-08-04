# -*- coding: utf-8 -*-
import urllib.request, re, json, os, sys, time, random, datetime, ssl
import html as H

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def get(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9'})
            return urllib.request.urlopen(req, timeout=45, context=CTX).read().decode('utf-8', 'ignore')
        except Exception as e:
            last = e
            time.sleep(3 + 4 * i)
    raise last


def parse(page):
    d = {}
    m = re.search(r'var create_time\s*=\s*"(\d+)"', page) or re.search(r"var oriCreateTime\s*=\s*'(\d+)'", page)
    d['create_time'] = int(m.group(1)) if m else None

    m = re.search(r'<meta property="og:title" content="(.*?)"', page)
    if not m:
        m = re.search(r'var msg_title\s*=\s*[\'"](.*?)[\'"]', page)
    d['title'] = H.unescape(m.group(1)).strip() if m else None

    m = re.search(r'var nickname\s*=\s*htmlDecode\(\s*"(.*?)"\s*\)', page) or re.search(r'var nickname\s*=\s*"(.*?)"', page)
    d['account'] = H.unescape(m.group(1)).strip() if m else None

    m = re.search(r'var msg_link\s*=\s*"(.*?)"', page)
    d['perm_link'] = m.group(1) if m else None

    m = re.search(r'id="js_content".*?(?=<script)', page, re.S)
    body = m.group(0) if m else ''
    d['has_body'] = bool(body)

    imgs = re.findall(r'<img[^>]*>', body)
    real = []
    gif = 0
    for t in imgs:
        s = re.search(r'(?:data-src|src)="([^"]+)"', t)
        s = s.group(1) if s else ''
        if not s:
            continue
        real.append(s)
        if 'wx_fmt=gif' in s or s.lower().endswith('.gif') or 'data-type="gif"' in t:
            gif += 1
    d['img_count'] = len(real)
    d['gif_count'] = gif
    d['video_count'] = len(re.findall(r'class="video_iframe|js_video_poster|mpvideo\.qpic|data-mpvid=', body))
    d['audio_count'] = len(re.findall(r'js_audio|qqmusic|mpvoice', body))
    d['miniprogram'] = len(re.findall(r'weapp_element|js_wx_app_link|data-miniprogram-appid', body))
    d['iframe_count'] = len(re.findall(r'<iframe', body))
    d['table_count'] = len(re.findall(r'<table', body))

    txt = re.sub(r'<br\s*/?>', '\n', body)
    txt = re.sub(r'</(p|div|section|li|h\d)>', '\n', txt)
    txt = re.sub(r'<[^>]+>', '', txt)
    txt = H.unescape(txt)
    txt = re.sub(r'[\u00a0\u2002\u2003\u2009\u200b]', ' ', txt)
    txt = re.sub(r'[ \t]+\n', '\n', txt)
    txt = re.sub(r'\n{2,}', '\n', txt).strip()
    if txt.startswith('id="js_content"'):
        txt = txt.split('\n', 1)[1] if '\n' in txt else ''
    d['text'] = txt.strip()
    d['text_len'] = len(d['text'])
    return d


def main():
    tasks = json.load(open(sys.argv[1], encoding='utf-8'))
    out = sys.argv[2]
    done = set()
    if os.path.exists(out):
        for line in open(out, encoding='utf-8'):
            try:
                j = json.loads(line)
                if not j.get('error'):
                    done.add(j['key'])
            except Exception:
                pass
    f = open(out, 'a', encoding='utf-8')
    for t in tasks:
        if t['key'] in done:
            continue
        try:
            page = get(t['url'])
            d = parse(page)
            d['key'] = t['key']
            d['url'] = t['url']
            d['row'] = t.get('row')
            d['ep'] = t.get('ep')
            if d['create_time']:
                d['pub'] = datetime.datetime.fromtimestamp(d['create_time']).strftime('%Y-%m-%d %H:%M:%S')
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
            f.flush()
            print('OK', t['key'], d.get('pub'), 'img', d['img_count'], 'gif', d['gif_count'],
                  'vid', d['video_count'], 'len', d['text_len'], flush=True)
        except Exception as e:
            f.write(json.dumps({'key': t['key'], 'url': t['url'], 'row': t.get('row'),
                                'ep': t.get('ep'), 'error': repr(e)[:200]}, ensure_ascii=False) + '\n')
            f.flush()
            print('ERR', t['key'], repr(e)[:120], flush=True)
        time.sleep(random.uniform(0.8, 1.8))
    f.close()


if __name__ == '__main__':
    main()
