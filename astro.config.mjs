// @ts-check
import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import sitemap from '@astrojs/sitemap';
import tailwindcss from '@tailwindcss/vite';
import { readFileSync, readdirSync, writeFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

/** Width and height of a JPEG or PNG file (read from the file header). Other types return undefined. */
function imageSize(file) {
  const b = readFileSync(file);
  if (b[0] === 0x89 && b[1] === 0x50) return { width: b.readUInt32BE(16), height: b.readUInt32BE(20) };
  if (b[0] === 0xff && b[1] === 0xd8) {
    let i = 2;
    while (i < b.length) {
      if (b[i] !== 0xff) { i += 1; continue; }
      const marker = b[i + 1];
      if (marker >= 0xc0 && marker <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marker)) return { height: b.readUInt16BE(i + 5), width: b.readUInt16BE(i + 7) };
      i += 2 + b.readUInt16BE(i + 2);
    }
  }
  return undefined;
}

/**
 * Adds width and height to every <img> that points to a local /images/ file and has neither, so the browser
 * saves the space before the picture loads (less layout shift). Runs on the finished HTML files.
 */
const addImageSizes = () => ({
  name: 'add-image-sizes',
  hooks: {
    'astro:build:done': ({ dir }) => {
      const publicDir = fileURLToPath(new URL('./public/', import.meta.url));
      const cache = new Map();
      const walk = (d) => readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(path.join(d, e.name)) : e.name.endsWith('.html') ? [path.join(d, e.name)] : []));
      for (const file of walk(fileURLToPath(dir))) {
        const html = readFileSync(file, 'utf8');
        const out = html.replace(/<img\b[^>]*>/g, (tag) => {
          if (/\swidth=/.test(tag) || /\sheight=/.test(tag)) return tag;
          const src = tag.match(/\ssrc="(\/images\/[^"?#]+)"/)?.[1];
          if (!src) return tag;
          if (!cache.has(src)) {
            const f = path.join(publicDir, src);
            cache.set(src, existsSync(f) ? imageSize(f) : undefined);
          }
          const size = cache.get(src);
          return size ? tag.replace(/\s*\/?>$/, (end) => ` width="${size.width}" height="${size.height}"${end}`) : tag;
        });
        if (out !== html) writeFileSync(file, out);
      }
    },
  },
});

/**
 * Old website (PatientPop) addresses are redirected by nginx with one real 301 (deploy/nginx-redirects.conf).
 * They are not listed here, because Astro's `redirects` option builds small "Redirecting to..." pages with status 200.
 */

// https://astro.build/config
export default defineConfig({
  site: 'https://www.advspine.org',
  // The live server always uses a slash at the end (/about/), so every link and canonical does too.
  trailingSlash: 'always',
  integrations: [
    react(),
    addImageSizes(),
    sitemap({
      // Leave the 404 page out of the sitemap.
      filter: (page) => !page.includes('/404'),
    }),
  ],
  vite: {
    plugins: [tailwindcss()],
  },
});
