// The public notebook uses static .astro routes. Omit downloads and the 404 page.
const pages = Object.keys(import.meta.glob('./**/*.astro')).sort();

export function GET({site}) {
  const urls = pages.map(file => {
    const route = file.slice(2).replace(/(^|\/)index\.astro$/, '$1').replace(/\.astro$/, '/');
    return `<url><loc>${new URL(route, site).href}</loc></url>`;
  });
  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.join('\n')}
</urlset>`;
  return new Response(xml, {headers:{'Content-Type':'application/xml; charset=utf-8'}});
}
