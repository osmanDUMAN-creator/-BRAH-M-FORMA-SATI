// npm install && npm run build  ->  ../oyun3d.html (tek dosya, internetsiz calisir)
import {build} from 'esbuild';
import {readFileSync, writeFileSync} from 'node:fs';
const r = await build({entryPoints: ['main.js'], bundle: true, minify: true, format: 'esm', write: false, target: 'es2022', loader: {'.avif': 'dataurl'}, legalComments: 'inline'});
const f = (k, w) => readFileSync(`node_modules/@fontsource/baloo-2/files/baloo-2-${k}-${w}-normal.woff2`).toString('base64');
const uni = {latin: 'U+0000-00FF,U+2000-206F', 'latin-ext': 'U+0100-02BA,U+1E00-1EFF'};
const font = [500, 700].flatMap(w => Object.keys(uni).map(k =>
  `@font-face{font-family:Baloo;font-weight:${w};src:url(data:font/woff2;base64,${f(k, w)}) format("woff2");unicode-range:${uni[k]}}`)).join('');
const js = r.outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
writeFileSync('../oyun3d.html', readFileSync('sablon.html', 'utf8').replace('/*FONT*/', () => font).replace('/*JS*/', () => js));
