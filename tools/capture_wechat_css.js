const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const out = process.argv[2] || path.join('work', 'wechat_rendered_styles.css');
const sampleUrl = process.argv[3] || 'https://mp.weixin.qq.com/s/8hz4n5SO6B6wFJY3x7iheQ';
const chromePath = 'C:/Users/Wangqi/AppData/Local/Google/Chrome/Application/chrome.exe';
const ua = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 MicroMessenger/8.0.50 Safari/604.1';

(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: chromePath });
  const page = await browser.newPage({ viewport: { width: 430, height: 900 }, userAgent: ua });
  await page.goto(sampleUrl, { waitUntil: 'networkidle', timeout: 60000 });
  await page.waitForTimeout(1200);
  const result = await page.evaluate(async () => {
    const styleTexts = [...document.querySelectorAll('style')].map((s, i) => `/* inline-style-${i} */\n${s.textContent || ''}`);
    const links = [...document.querySelectorAll('link[rel="stylesheet"][href]')].map(l => l.href);
    return { styleTexts, links };
  });
  const linked = [];
  for (const href of result.links) {
    try {
      const resp = await page.request.get(href, { timeout: 20000 });
      if (resp.ok()) {
        linked.push(`/* linked: ${href} */\n${await resp.text()}`);
      } else {
        linked.push(`/* failed linked css ${resp.status()} ${href} */`);
      }
    } catch (e) {
      linked.push(`/* failed linked css ${href}: ${e.message} */`);
    }
  }
  const css = [
    '/* Captured from rendered WeChat article page for offline archive. */',
    ...result.styleTexts,
    ...linked,
    `\n/* Offline archive fixes */\nhtml,body{margin:0;padding:0;background:#fff;color:#191919;}\nbody{font-family:-apple-system,BlinkMacSystemFont,"Helvetica Neue",Helvetica,"Segoe UI",Arial,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;}\n.rich_media{max-width:677px;margin:0 auto;}\n.rich_media_inner{padding:20px 16px 24px;}\n#js_content{visibility:visible!important;opacity:1!important;}\n#js_content img,#js_content svg{max-width:100%!important;height:auto!important;}\n#js_content video{width:100%;height:auto;border-radius:6px;background:#000;}\n.codex-source-timestamp{font-size:14px;color:#576b95;margin:0 0 12px;line-height:1.5;}\n.codex-video-card{border:1px solid #e5e5e5;border-radius:8px;padding:12px;margin:12px 0;background:#fafafa;color:#333;line-height:1.6;font-size:15px;}\n.codex-video-card .desc{white-space:pre-wrap;margin-top:6px;}\n@page{size:A4;margin:12mm;}\n@media print{body{-webkit-print-color-adjust:exact;print-color-adjust:exact}.rich_media{max-width:677px}.rich_media_inner{padding:0 0 24px}.rich_media_area_primary{padding:0!important}}`,
  ].join('\n\n');
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, css, 'utf8');
  console.log(JSON.stringify({ out: path.resolve(out), inlineStyles: result.styleTexts.length, links: result.links.length, bytes: Buffer.byteLength(css) }, null, 2));
  await browser.close();
})().catch(err => { console.error(err); process.exit(1); });
