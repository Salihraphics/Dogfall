import { build } from 'esbuild'; import { cpSync, mkdirSync } from 'fs';
const dev = process.argv.includes('--dev'); mkdirSync('dist', { recursive: true }); cpSync('public', 'dist', { recursive: true });
await build({ entryPoints: dev ? ['src/main.js', 'src/viewer.js', 'src/glbview.js'] : ['src/main.js'], bundle: true, minify: !dev, format: 'iife', target: 'chrome90', outdir: 'dist', logLevel: 'warning' });
