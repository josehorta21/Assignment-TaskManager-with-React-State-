import { mkdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { build } from 'vite';

const root = fileURLToPath(new URL('../', import.meta.url));
const result = await build({
  root,
  base: './',
  build: {
    write: false,
    cssCodeSplit: false,
    modulePreload: false,
    rollupOptions: { output: { inlineDynamicImports: true } },
  },
});
const files = new Map(result.output.map(file => [file.fileName, file]));
const entry = result.output.find(file => file.type === 'chunk' && file.isEntry);
const css = result.output.find(file => file.fileName.endsWith('.css'));
const html = files.get('index.html');
if (!entry || !css || !html || entry.imports.length || entry.dynamicImports.length) {
  throw new Error('The portable demo requires one self-contained application entry and a stylesheet.');
}

function embedSvg(url, sourceFile) {
  if (url.startsWith('data:')) return url;
  const name = path.posix.join(path.posix.dirname(sourceFile), url);
  const asset = files.get(name);
  if (!asset || asset.type !== 'asset' || !name.endsWith('.svg')) {
    throw new Error('Cannot embed asset ' + url + ' from ' + sourceFile);
  }
  return 'data:image/svg+xml;base64,' + Buffer.from(asset.source).toString('base64');
}

const style = String(css.source).replace(/url\((["']?)(.*?)\1\)/g, (_, quote, url) =>
  'url("' + embedSvg(url, css.fileName) + '")');
const document = String(html.source)
  .replace(/(<link\b[^>]*\brel="icon"[^>]*href=")([^"]+)(")/, (_, start, url, end) =>
    start + embedSvg(url, html.fileName) + end)
  .replace(/<script\b[^>]*\bsrc="[^"]+"[^>]*><\/script>/, () =>
    '<script type="module">' + entry.code.replace(/<\/script/gi, '<\\/script') + '</script>')
  .replace(/<link\b[^>]*\brel="stylesheet"[^>]*>/, () =>
    '<style>' + style.replace(/<\/style/gi, '<\\/style') + '</style>');
const destination = path.join(root, 'dist', 'task-manager-demo.html');
await mkdir(path.dirname(destination), { recursive: true });
await writeFile(destination, document);
console.log('Portable app written to dist/task-manager-demo.html');
