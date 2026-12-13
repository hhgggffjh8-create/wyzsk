import { defineConfig } from 'vite'
import { readFileSync, realpathSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { basename, resolve } from 'node:path'
import ts from 'typescript'
import order from '../../packages/order.json'

function assemble() {
  const sync = ts.transpileModule(['packages/sync/client.ts', 'packages/platform-contract/capabilities.ts'].map(p => readFileSync(p, 'utf8')).join('\n'), {
    compilerOptions: {target: ts.ScriptTarget.ES2020}
  }).outputText
  return order.map(path => {
    const raw = readFileSync(path, 'utf8')
    return path.endsWith('.ts') ? ts.transpileModule(raw, {compilerOptions:{target:ts.ScriptTarget.ES2020}}).outputText : raw
  }).join('').replace(/<\/body>(?=\s*<\/html>\s*$)/i, () => '<script>' + sync + '</script></body>')
}
export default defineConfig({
  root: 'apps/web',
  build: { outDir: '../../dist', emptyOutDir: true, copyPublicDir: false, rollupOptions: { input: resolve('apps/web/entry.ts') } },
  plugins: [{
    name: 'knowledge-studio',
    configureServer(server) {
      for (const path of order) server.watcher.add(resolve(path))
      server.middlewares.use((req, res, next) => {
        if (!['/', '/index.html'].includes(req.url || '')) return next()
        res.setHeader('Content-Type', 'text/html; charset=utf-8')
        res.end(assemble())
      })
    },
    generateBundle(_, bundle) {
      for (const name of Object.keys(bundle)) delete bundle[name]
      // Never recursively copy local files from public/ into a distribution.
      for (const input of ['apps/web/public/icon-192.png', 'apps/web/public/icon-512.png',
                           'apps/web/public/manifest.webmanifest', '../LICENSE', '../THIRD_PARTY_NOTICES.md']) {
        const path = resolve(input)
        if (realpathSync(path) !== path) throw new Error('Unexpected asset symlink: ' + input)
        const source = readFileSync(path)
        if (!source.length) throw new Error('Empty distribution file: ' + input)
        this.emitFile({type: 'asset', fileName: basename(path), source})
      }
      const html = assemble().replace('<head>', '<head><link rel="manifest" href="./manifest.webmanifest"><link rel="icon" href="./icon-192.png">').replace(/<\/body>(?=\s*<\/html>\s*$)/i, '<script src="./offline.js"></script></body>')
      const hash = createHash('sha256').update(html).digest('hex')
      this.emitFile({type:'asset',fileName:'index.html',source:html})
      this.emitFile({type:'asset',fileName:'offline.js',source:"if ('serviceWorker' in navigator) navigator.serviceWorker.register('./sw.js').catch(console.warn)"})
      this.emitFile({type:'asset',fileName:'sw.js',source:`
const cacheName='ks-'+self.registration.scope+'-'+'${hash}';
self.addEventListener('install',e=>e.waitUntil(caches.open(cacheName).then(c=>c.addAll(['./index.html','./offline.js','./manifest.webmanifest','./icon-192.png','./icon-512.png']))));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('ks-'+self.registration.scope+'-')&&k!==cacheName).map(k=>caches.delete(k))))));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method==='GET'&&[new URL('./',self.registration.scope).href,new URL('index.html',self.registration.scope).href,...['offline.js','manifest.webmanifest','icon-192.png','icon-512.png'].map(p=>new URL(p,self.registration.scope).href)].includes(u.href))e.respondWith(caches.open(cacheName).then(c=>c.match(u.pathname.endsWith('/')?'./index.html':e.request)).then(r=>r||fetch(e.request)))});
`})
    }
  }]
})
