// Reproduce raster derivatives from the approved SVG. sharp is supplied by Next.js.
import sharp from 'sharp';
import { readFile, writeFile } from 'node:fs/promises';
const directory = new URL('../apps/web/public/brand/', import.meta.url);
const svg = await readFile(new URL('logo.svg', directory), 'utf8');
await sharp(Buffer.from(svg)).resize(1200, 1020).png().toFile(new URL('logo.png', directory).pathname);
for (const size of [180,192,512]) {
  await sharp({create:{width:size,height:size,channels:4,background:'#080D19'}})
    .composite([{input:await sharp(Buffer.from(svg)).resize(Math.round(size*.8),Math.round(size*.68)).png().toBuffer(),gravity:'centre'}])
    .png().toFile(new URL(`icon-${size}.png`,directory).pathname);
}
const symbol=svg.replace('<svg ', '<svg x="840" y="184" width="250" height="213" ');
const social=`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><rect width="1200" height="630" fill="#080D19"/><path d="M64 520H1136" stroke="#243047"/><rect x="64" y="70" width="190" height="30" rx="15" fill="#111827"/><text x="81" y="90" font-family="Arial" font-size="12" fill="#A5F3FC" letter-spacing="2">BUSINESS INTELLIGENCE</text><text x="64" y="194" font-family="Arial" font-size="30" fill="#F8FAFC">StockSense AI</text><text x="64" y="286" font-family="Arial" font-weight="700" font-size="65" fill="#F8FAFC">Stop guessing.</text><text x="64" y="362" font-family="Arial" font-weight="700" font-size="65" fill="#A5F3FC">Start predicting.</text><text x="64" y="430" font-family="Arial" font-size="20" fill="#94A3B8">Demand forecasting. Inventory intelligence.</text><text x="64" y="562" font-family="Arial" font-size="16" fill="#94A3B8">Predict. Optimize. Grow.</text><text x="920" y="562" font-family="Arial" font-size="14" fill="#94A3B8">DEVELOPMENT PREVIEW</text>${symbol}</svg>`;
await writeFile(new URL('social.svg',directory),social);
await sharp(Buffer.from(social)).png().toFile(new URL('social.png',directory).pathname);
console.log('Canonical logo derivatives generated.');
