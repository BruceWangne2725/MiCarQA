from __future__ import annotations

import datetime as dt
import hashlib
import html as htmlmod
import json
import mimetypes
import os
import re
import sys
import time
import traceback
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, Optional, Tuple

from lxml import html, etree
from openpyxl import load_workbook

ROOT = Path.cwd()
XLSX = ROOT / '小米汽车答网友问.xlsx'
OUT = ROOT / '答网友问'
CSS_PATH = ROOT / 'work' / 'wechat_rendered_styles.css'

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'
WX_UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 MicroMessenger/8.0.50 Safari/604.1'
HEADERS = {
    'User-Agent': UA,
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

sys.stdout.reconfigure(encoding='utf-8')


def safe_name(s: str, limit: int = 80) -> str:
    s = re.sub(r'[\\/:*?"<>|\r\n\t]+', '_', s).strip(' ._')
    return s[:limit] or '未命名'


def normalize_url(u: str | None, base: str = '') -> Optional[str]:
    if not u:
        return None
    u = htmlmod.unescape(str(u)).strip()
    if not u or u.startswith('data:') or u.startswith('javascript:') or u.startswith('#'):
        return None
    u = u.replace('\\x26amp;', '&').replace('\\x26', '&')
    # Some WeChat attributes are percent-encoded full URLs.
    if re.match(r'^https?%3A%2F%2F', u, re.I):
        u = urllib.parse.unquote(u)
    if u.startswith('//'):
        u = 'https:' + u
    if base and not re.match(r'^https?://', u, re.I):
        u = urllib.parse.urljoin(base, u)
    if not re.match(r'^https?://', u, re.I):
        return None
    return u


def fetch_bytes(url: str, referer: str | None = None, timeout: int = 35, retries: int = 5) -> Tuple[bytes, str, str]:
    last = None
    headers = dict(HEADERS)
    if referer:
        headers['Referer'] = referer
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
                return data, resp.headers.get('content-type', '').split(';')[0].lower(), resp.url
        except Exception as e:
            last = e
            if attempt < retries:
                time.sleep(min(12, 1.5 * attempt))
    raise last  # type: ignore[misc]


def download_to(url: str, dest: Path, referer: str | None = None, timeout: int = 120, retries: int = 3) -> Tuple[str, int]:
    headers = {'User-Agent': UA, 'Accept': '*/*'}
    if referer:
        headers['Referer'] = referer
    last = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                ctype = resp.headers.get('content-type', '').split(';')[0].lower()
                dest.parent.mkdir(parents=True, exist_ok=True)
                total = 0
                with dest.open('wb') as f:
                    while True:
                        chunk = resp.read(1024 * 512)
                        if not chunk:
                            break
                        f.write(chunk)
                        total += len(chunk)
                return ctype, total
        except Exception as e:
            last = e
            if attempt < retries:
                time.sleep(1.2 * attempt)
    raise last  # type: ignore[misc]


def ext_from(url: str, ctype: str = '') -> str:
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    wx_fmt = (q.get('wx_fmt') or q.get('tp') or [''])[0].lower()
    if wx_fmt in {'jpeg', 'jpg'}:
        return '.jpg'
    if wx_fmt in {'png', 'gif', 'webp', 'bmp'}:
        return '.' + wx_fmt
    if 'jpeg' in ctype:
        return '.jpg'
    if 'png' in ctype:
        return '.png'
    if 'gif' in ctype:
        return '.gif'
    if 'webp' in ctype:
        return '.webp'
    if 'mp4' in ctype or url.lower().split('?')[0].endswith('.mp4'):
        return '.mp4'
    path = urllib.parse.urlparse(url).path
    ext = Path(path).suffix.lower()
    if ext and len(ext) <= 6:
        return ext
    guess = mimetypes.guess_extension(ctype or '')
    return guess or '.bin'


def extract_create_time(raw: str, fallback_date=None) -> str:
    m = re.search(r"createTime\s*=\s*['\"]([^'\"]+)['\"]", raw)
    if m:
        val = m.group(1).strip()
        # Already e.g. 2024-03-30 21:42
        try:
            d = dt.datetime.strptime(val, '%Y-%m-%d %H:%M')
            return f'{d.year}年{d.month}月{d.day}日 {d.hour:02d}:{d.minute:02d}'
        except Exception:
            return val
    m = re.search(r'var\s+ct\s*=\s*["\']?(\d{9,})', raw)
    if m:
        d = dt.datetime.fromtimestamp(int(m.group(1)), tz=dt.timezone(dt.timedelta(hours=8)))
        return f'{d.year}年{d.month}月{d.day}日 {d.hour:02d}:{d.minute:02d}'
    if fallback_date:
        if isinstance(fallback_date, dt.datetime):
            return f'{fallback_date.year}年{fallback_date.month}月{fallback_date.day}日 {fallback_date.hour:02d}:{fallback_date.minute:02d}'
        return str(fallback_date)
    return '未知'


def set_text(el, text: str):
    el.text = text
    for child in list(el):
        el.remove(child)


def remove_node(el):
    p = el.getparent()
    if p is not None:
        p.remove(el)


def localizer(assets: Path, article_url: str, log: dict):
    cache: Dict[str, str] = {}
    counts = {'image': 0, 'video': 0, 'file': 0, 'iframe': 0}

    def localize(url: str, kind: str = 'image') -> Optional[str]:
        url = normalize_url(url, article_url)
        if not url:
            return None
        if url in cache:
            return cache[url]
        try:
            # Probe first to choose extension without double-downloading small files? For simplicity stream to .tmp then rename.
            prefix = 'video' if kind == 'video' else 'image' if kind == 'image' else 'file'
            counts[prefix] = counts.get(prefix, 0) + 1
            tmp = assets / f'{prefix}_{counts[prefix]:02d}.tmp'
            ctype, size = download_to(url, tmp, referer=article_url, timeout=180 if kind == 'video' else 60)
            ext = ext_from(url, ctype)
            dest = assets / f'{prefix}_{counts[prefix]:02d}{ext}'
            if dest.exists():
                dest.unlink()
            tmp.rename(dest)
            rel = 'assets/' + dest.name
            cache[url] = rel
            log['assets'].append({'url': url, 'file': rel, 'type': ctype, 'bytes': size})
            return rel
        except Exception as e:
            log['asset_errors'].append({'url': url, 'kind': kind, 'error': repr(e)})
            return url

    def save_text_file(url: str, text: str) -> str:
        counts['iframe'] += 1
        dest = assets / f'iframe_{counts["iframe"]:02d}.html'
        dest.write_text(text, encoding='utf-8')
        rel = 'assets/' + dest.name
        cache[url] = rel
        log['assets'].append({'url': url, 'file': rel, 'type': 'text/html', 'bytes': len(text.encode('utf-8'))})
        return rel

    return localize, save_text_file


def parse_mpvideo_urls(raw: str) -> Dict[str, str]:
    mapping: Dict[str, str] = {}
    for m in re.finditer(r"video_id:\s*'([^']+)'", raw):
        vid = m.group(1)
        seg = raw[m.start():m.start() + 9000]
        urls = re.findall(r"url:\s*'([^']+\.mp4[^']*)'", seg)
        if urls:
            u = urls[0].replace('\\x26amp;', '&').replace('\\x26', '&')
            mapping[vid] = htmlmod.unescape(u)
    return mapping


def make_video_element(src: str | None, poster: str | None, desc: str | None = None, source_url: str | None = None):
    wrap = etree.Element('section')
    wrap.set('class', 'codex-video-card')
    if src:
        v = etree.SubElement(wrap, 'video')
        v.set('controls', 'controls')
        v.set('preload', 'metadata')
        v.set('src', src)
        if poster:
            v.set('poster', poster)
        v.text = '您的浏览器不支持本地视频播放。'
    elif poster:
        img = etree.SubElement(wrap, 'img')
        img.set('src', poster)
        img.set('style', 'width:100%;height:auto;border-radius:6px;')
    strong = etree.SubElement(wrap, 'strong')
    strong.text = '视频/直播组件（离线静态保留）'
    if desc:
        div = etree.SubElement(wrap, 'div')
        div.set('class', 'desc')
        div.text = desc
    if source_url:
        p = etree.SubElement(wrap, 'p')
        a = etree.SubElement(p, 'a')
        a.set('href', source_url)
        a.text = '原始视频链接'
    return wrap


def replace_style_urls(el, localize):
    url_re = re.compile(r'url\(([^)]+)\)')
    for node in el.xpath('.//*[@style]'):
        st = node.attrib.get('style', '')
        def repl(m):
            raw = m.group(1).strip(' \"\'')
            u = normalize_url(raw)
            if not u:
                return m.group(0)
            rel = localize(u, 'image')
            return f'url("{rel}")' if rel else m.group(0)
        node.attrib['style'] = url_re.sub(repl, st)


def localize_content(content, raw: str, article_url: str, assets: Path, log: dict):
    localize, save_text_file = localizer(assets, article_url, log)
    mpvideo = parse_mpvideo_urls(raw)

    # Remove mini program cards/text links (usually bottom purchase/test-drive cards).
    mini_expr = './/*[@data-miniprogram-appid or @data-miniprogram-path or @data-miniprogram-type or contains(concat(" ", normalize-space(@class), " "), " weapp_text_link ") or contains(concat(" ", normalize-space(@class), " "), " mp_miniprogram_iframe ")]'
    for el in list(content.xpath(mini_expr)):
        log['removed_miniprogram'] += 1
        remove_node(el)

    # Replace MP video iframes with local <video> if downloadable, otherwise with a static local iframe/poster card.
    for iframe in list(content.xpath('.//iframe')):
        src = normalize_url(iframe.attrib.get('data-src') or iframe.attrib.get('src'), article_url)
        poster_u = normalize_url(urllib.parse.unquote(iframe.attrib.get('data-cover', '')), article_url)
        poster = localize(poster_u, 'image') if poster_u else None
        vid = iframe.attrib.get('data-mpvid') or ''
        video_src = None
        if vid and vid in mpvideo:
            video_src = localize(mpvideo[vid], 'video')
        if video_src and not str(video_src).startswith('http'):
            new = make_video_element(video_src, poster, desc=f'微信视频 {vid}', source_url=src)
        else:
            # Preserve local HTML shell for the iframe when possible.
            if src:
                try:
                    data, ctype, final = fetch_bytes(src, referer=article_url, timeout=30, retries=1)
                    rel = save_text_file(src, data.decode('utf-8', 'replace'))
                    new = make_video_element(None, poster, desc=f'微信视频 {vid}（未能下载 mp4，已保存 iframe HTML）', source_url=rel)
                except Exception as e:
                    log['asset_errors'].append({'url': src, 'kind': 'iframe', 'error': repr(e)})
                    new = make_video_element(None, poster, desc=f'微信视频 {vid}（未能下载 mp4）', source_url=src)
            else:
                new = make_video_element(None, poster, desc=f'微信视频 {vid}')
        iframe.getparent().replace(iframe, new)
        log['videos'] += 1

    # Replace WeChat Channels/live components with local playable video when possible or static card.
    for snap in list(content.xpath('.//mp-common-videosnap')):
        data_url = normalize_url(snap.attrib.get('data-url'), article_url)
        avatar = normalize_url(snap.attrib.get('data-headimgurl'), article_url)
        avatar_rel = localize(avatar, 'image') if avatar else None
        desc = snap.attrib.get('data-desc') or snap.attrib.get('data-intro') or snap.attrib.get('data-livewording') or '微信视频号/直播组件'
        video_src = localize(data_url, 'video') if data_url else None
        if video_src and not str(video_src).startswith('http'):
            new = make_video_element(video_src, avatar_rel, desc=desc, source_url=data_url)
        else:
            new = make_video_element(None, avatar_rel, desc=desc, source_url=data_url)
            log['static_components'] += 1
        snap.getparent().replace(snap, new)
        log['videos'] += 1

    # Localize images.
    for img in content.xpath('.//img'):
        src = normalize_url(img.attrib.get('data-src') or img.attrib.get('src') or img.attrib.get('data-original'), article_url)
        if src:
            rel = localize(src, 'image')
            if rel:
                img.attrib['src'] = rel
                img.attrib['data-src'] = rel
        img.attrib.pop('srcset', None)
        img.attrib['loading'] = 'eager'
        # Avoid raw WeChat hidden placeholders.
        st = img.attrib.get('style', '')
        if 'height: auto' not in st:
            st += ';height:auto!important;'
        img.attrib['style'] = st

    # Localize SVG href/image hrefs and CSS background URLs.
    for node in content.xpath('.//*[@href or @*[local-name()="href"]]'):
        for attr in ['href', '{http://www.w3.org/1999/xlink}href', 'xlink:href']:
            if attr in node.attrib:
                u = normalize_url(node.attrib.get(attr), article_url)
                if u and (re.search(r'\.(png|jpe?g|gif|webp|svg)(\?|$)', u, re.I) or 'qpic.cn' in u or 'qq.com' in u):
                    rel = localize(u, 'image')
                    if rel:
                        node.attrib[attr] = rel
    replace_style_urls(content, localize)

    # Strip scripts and hidden helper p only.
    for bad in list(content.xpath('.//script')):
        remove_node(bad)
    for p in list(content.xpath('.//p[contains(@style,"display: none") and .//mp-style-type]')):
        remove_node(p)


def row_folder_and_index(row_i: int, std_title: str, extra_counter: int) -> Tuple[str, str, bool]:
    m = re.search(r'第\s*(\d+)\s*集', std_title or '')
    if m:
        n = int(m.group(1))
        return f'第{n:03d}集', f'{n:03d}', True
    return f'未编号{extra_counter:03d}_{safe_name(std_title)}', f'extra{extra_counter:03d}', False


def make_unavailable_html(title: str, std: str, url: str, folder: str, index: str, reason: str, timestamp: str):
    html_text = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1.0,maximum-scale=1.0,user-scalable=0,viewport-fit=cover"><title>{htmlmod.escape(std or title)}</title><style>{BASE_CSS}</style></head><body><div id="js_article" class="rich_media"><div class="rich_media_inner"><h1 class="rich_media_title"><span class="js_title_inner">{htmlmod.escape(title or std)}</span></h1><p class="codex-source-timestamp">发布时间：{htmlmod.escape(timestamp)}</p><div id="js_content"><section class="codex-video-card"><strong>原文不可用</strong><div class="desc">{htmlmod.escape(reason)}\n源链接：{htmlmod.escape(url)}</div></section></div></div></div></body></html>'''
    outdir = OUT / folder
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / 'assets').mkdir(exist_ok=True)
    html_name = f'index{index}.html'
    (outdir / html_name).write_text(html_text, encoding='utf-8')
    return html_name


def process_row(row: dict, extra_counter: int) -> dict:
    std = row['std_title'] or row['title'] or ''
    folder, index, numbered = row_folder_and_index(row['rownum'], std, extra_counter)
    outdir = OUT / folder
    assets = outdir / 'assets'
    assets.mkdir(parents=True, exist_ok=True)
    log = {
        'rownum': row['rownum'], 'seq': row['seq'], 'folder': folder, 'index': index,
        'standard_title': row['std_title'], 'source_title': row['title'], 'url': row['url'],
        'status': 'ok', 'assets': [], 'asset_errors': [], 'removed_miniprogram': 0,
        'videos': 0, 'static_components': 0,
    }
    try:
        data, ctype, final_url = fetch_bytes(row['url'], timeout=45)
        raw = data.decode('utf-8', 'replace')
        log['fetched_bytes'] = len(data)
        log['final_url'] = final_url
        timestamp = extract_create_time(raw, row.get('published'))
        log['published'] = timestamp
        if '该内容已被发布者删除' in raw and 'js_content' not in raw:
            log['status'] = 'unavailable'
            log['error'] = '微信返回：该内容已被发布者删除，页面不含 js_content。'
            html_name = make_unavailable_html(row['title'], std, row['url'], folder, index, log['error'], timestamp)
            log['html'] = html_name
            log['pdf'] = f'index{index}.pdf'
            return log

        doc = html.fromstring(raw)
        title_text = (doc.xpath('normalize-space(//h1[@id="activity-name"])') or row['title'] or std).strip()
        nickname = (doc.xpath('normalize-space(//*[@id="js_name"])') or '小米汽车').strip()
        content = doc.get_element_by_id('js_content')
        content.attrib['style'] = re.sub(r'visibility\s*:\s*hidden\s*;?', '', content.attrib.get('style', ''), flags=re.I)
        content.attrib['style'] = re.sub(r'opacity\s*:\s*0\s*;?', '', content.attrib.get('style', ''), flags=re.I) + ';visibility:visible!important;opacity:1!important;'

        localize_content(content, raw, final_url, assets, log)
        content_html = html.tostring(content, encoding='unicode', method='html')
        source_html = f'<p class="codex-original-url">原文链接：<a href="{htmlmod.escape(row["url"])}">{htmlmod.escape(row["url"])}</a></p>'
        full = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0,maximum-scale=1.0,user-scalable=0,viewport-fit=cover">
<meta name="color-scheme" content="light">
<title>{htmlmod.escape(title_text)}</title>
<style>
{BASE_CSS}
.codex-original-url{{font-size:12px;color:#999;word-break:break-all;margin-top:24px;}}
</style>
</head>
<body ontouchstart="">
<div id="js_article" style="position:relative;" class="rich_media">
  <div id="js_base_container" class="rich_media_inner">
    <div id="page-content" class="rich_media_area_primary">
      <div class="rich_media_area_primary_inner">
        <div id="img-content" class="rich_media_wrp">
          <h1 class="rich_media_title" id="activity-name"><span class="js_title_inner">{htmlmod.escape(title_text)}</span></h1>
          <div id="meta_content" class="rich_media_meta_list">
            <span class="rich_media_meta rich_media_meta_nickname" id="profileBt"><a class="wx_tap_link" id="js_name">{htmlmod.escape(nickname)}</a></span>
            <span id="meta_content_hide_info"><em id="publish_time" class="rich_media_meta rich_media_meta_text">{htmlmod.escape(timestamp)}</em></span>
          </div>
          <p class="codex-source-timestamp">发布时间：{htmlmod.escape(timestamp)}</p>
          {content_html}
          {source_html}
        </div>
      </div>
    </div>
  </div>
</div>
</body>
</html>'''
        html_name = f'index{index}.html'
        pdf_name = f'index{index}.pdf'
        (outdir / html_name).write_text(full, encoding='utf-8')
        log['html'] = html_name
        log['pdf'] = pdf_name
        log['title'] = title_text
        return log
    except Exception as e:
        log['status'] = 'error'
        log['error'] = repr(e)
        log['traceback'] = traceback.format_exc(limit=8)
        timestamp = str(row.get('published') or '未知')
        html_name = make_unavailable_html(row['title'], std, row['url'], folder, index, f'处理失败：{repr(e)}', timestamp)
        log['html'] = html_name
        log['pdf'] = f'index{index}.pdf'
        return log


def read_rows():
    wb = load_workbook(XLSX, data_only=True)
    ws = wb['Sheet1']
    rows = []
    extra = 0
    for rownum, vals in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        seq, title, url, published, std = vals[:5]
        if not url:
            continue
        if not re.search(r'第\s*\d+\s*集', str(std or '')):
            extra += 1
            extra_idx = extra
        else:
            extra_idx = 0
        rows.append({'rownum': rownum, 'seq': seq, 'title': title or '', 'url': url, 'published': published, 'std_title': std or '', 'extra_idx': extra_idx})
    return rows


if __name__ == '__main__':
    if not CSS_PATH.exists():
        BASE_CSS = '/* CSS capture missing; using fallback. */\n' + 'body{font-family:-apple-system,BlinkMacSystemFont,"Helvetica Neue","Microsoft YaHei",sans-serif}.rich_media{max-width:677px;margin:0 auto}.rich_media_inner{padding:20px 16px 24px}#js_content{visibility:visible!important;opacity:1!important}img{max-width:100%;height:auto}'
    else:
        BASE_CSS = CSS_PATH.read_text(encoding='utf-8')

    OUT.mkdir(parents=True, exist_ok=True)
    rows = read_rows()
    manifest = {
        'source_xlsx': str(XLSX),
        'generated_at': dt.datetime.now().isoformat(timespec='seconds'),
        'item_count': len(rows),
        'items': [],
    }
    extra_counter = 0
    for i, row in enumerate(rows, 1):
        if row['extra_idx']:
            extra_counter += 1
            use_extra = extra_counter
        else:
            use_extra = 0
        print(f'[{i}/{len(rows)}] {row["std_title"] or row["title"]}')
        item = process_row(row, use_extra)
        manifest['items'].append(item)
        if i % 10 == 0 or item.get('status') != 'ok':
            (OUT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    (OUT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({
        'out': str(OUT.resolve()),
        'items': len(manifest['items']),
        'ok': sum(1 for x in manifest['items'] if x.get('status') == 'ok'),
        'unavailable': sum(1 for x in manifest['items'] if x.get('status') == 'unavailable'),
        'errors': sum(1 for x in manifest['items'] if x.get('status') == 'error'),
        'asset_errors': sum(len(x.get('asset_errors', [])) for x in manifest['items']),
    }, ensure_ascii=False, indent=2))
