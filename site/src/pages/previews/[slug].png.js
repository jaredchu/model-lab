import {readFile} from 'node:fs/promises';
import sharp from 'sharp';
import {pages,author} from '../../notebook.mjs';

export const getStaticPaths = () => pages.map(page => ({params:{slug:page.slug},props:{page}}));

// Rasterize only at build time. Fit the actual rendered text, not a character count.
async function label(text, left, top, font, width) {
  const safe = text.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
  const input = await sharp({text:{text:safe,font,rgba:true}})
    .resize({width,withoutEnlargement:true}).png().toBuffer();
  return {input,left,top};
}
export async function GET({props:{page}}) {
  const mark = await sharp(await readFile('public/mark.svg')).resize(80).png().toBuffer();
  const ruling = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630">
    <path stroke="#111" stroke-width="2" d="M70 157H1130M70 503H1130"/></svg>`);
  const image = await sharp({create:{width:1200,height:630,channels:3,background:'white'}})
    .composite([ {input:ruling}, {input:mark,left:1050,top:45},
      await label('Model Lab',70,64,'sans bold 48',700),
      await label(page.line1,66,211,'sans bold 96',1060),
      await label(page.line2,66,335,'sans bold 96',1060),
      await label(`${page.series || page.label}  /  ${author}`,70,544,'monospace 28',640),
      await label('lab.jaredchu.com',827,544,'monospace 28',303),
    ]).png().toBuffer();
  return new Response(image,{headers:{'Content-Type':'image/png'}});
}
