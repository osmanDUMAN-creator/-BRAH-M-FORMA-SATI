// npm install && npm run build  ->  ../oyun.html (tek dosya, internetsiz calisir)
import {build} from 'esbuild';
import {readFileSync, writeFileSync} from 'node:fs';
const r = await build({entryPoints: ['main.js'], bundle: true, minify: true, format: 'esm', write: false, target: 'es2022', loader: {'.avif': 'dataurl'}, legalComments: 'inline'});
const uni = {latin: 'U+0000-00FF,U+2000-206F', 'latin-ext': 'U+0100-02BA,U+1E00-1EFF'}, F = [['Barlow', 'barlow', [500]], ['Barlow Condensed', 'barlow-condensed', [500, 700]]];
const font = F.flatMap(([ad, k, w]) => w.flatMap(v => Object.keys(uni).map(u => `@font-face{font-family:"${ad}";font-weight:${v};src:url(data:font/woff2;base64,${readFileSync(`node_modules/@fontsource/${k}/files/${k}-${u}-${v}-normal.woff2`).toString('base64')}) format("woff2");unicode-range:${uni[u]}}`))).join('');
const h = readFileSync('sablon.html', 'utf8').replace('/*FONT*/', () => font).replace('/*JS*/', () => r.outputFiles[0].text.replace(/<\/script/gi, '<\\/script'));
writeFileSync('../oyun.html', h); console.log('oyun.html', (h.length / 1e6).toFixed(1), 'MB');
