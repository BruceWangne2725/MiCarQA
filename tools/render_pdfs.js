const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const root = process.argv[2] || path.resolve('答网友问');
const manifestPath = path.join(root, 'manifest.json');
const chromePath = 'C:/Users/Wangqi/AppData/Local/Google/Chrome/Application/chrome.exe';

(async () => {
  const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
  const browser = await chromium.launch({ headless: true, executablePath: chromePath });
  const context = await browser.newContext({ viewport: { width: 430, height: 900 }, deviceScaleFactor: 1 });
  let ok = 0, fail = 0;
  for (const item of manifest.items) {
    if (!item.html) continue;
    const htmlPath = path.resolve(root, item.folder, item.html);
    const pdfPath = path.resolve(root, item.folder, item.pdf);
    const page = await context.newPage();
    try {
      await page.goto('file:///' + htmlPath.replace(/\\/g, '/'), { waitUntil: 'load', timeout: 60000 });
      await page.emulateMedia({ media: 'screen' });
      await page.pdf({ path: pdfPath, format: 'A4', printBackground: true, preferCSSPageSize: true, margin: { top: '12mm', right: '12mm', bottom: '12mm', left: '12mm' } });
      ok++;
      console.log(`PDF OK ${ok}: ${pdfPath}`);
    } catch (e) {
      fail++;
      console.error(`PDF FAIL ${htmlPath}: ${e.message}`);
      item.pdf_error = e.message;
    } finally {
      await page.close();
    }
  }
  await browser.close();
  manifest.rendered_at = new Date().toISOString();
  manifest.pdf_ok = ok;
  manifest.pdf_fail = fail;
  fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 2), 'utf8');
  console.log(JSON.stringify({ root: path.resolve(root), pdf_ok: ok, pdf_fail: fail }, null, 2));
  if (fail) process.exitCode = 2;
})().catch(err => { console.error(err); process.exit(1); });

