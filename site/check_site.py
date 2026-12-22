"""Offline publication checks for the HTML, structured data and previews in dist/."""
from datetime import date
from html.parser import HTMLParser
import json
from pathlib import Path
import struct
import subprocess
import sys
from urllib.parse import urlsplit
from xml.etree import ElementTree

ROOT = Path('dist')
SITE = 'https://lab.jaredchu.com/'


class Document(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.meta, self.links, self.times, self.scripts = {}, [], [], []
        self.outline = []
        self.pagination = {}
        self.completion = False
        self.in_schema = False
        self.in_trail = self.in_current = False
        self.current = ''
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'nav':
            self.in_trail = a.get('aria-label') == 'Breadcrumb'
        elif self.in_trail and tag == 'span' and a.get('aria-current') == 'page':
            self.in_current = True
        elif tag == 'meta':
            self.meta[a.get('property', a.get('name'))] = a.get('content')
        elif tag == 'link' and a.get('rel') == 'canonical':
            self.meta['canonical'] = a['href']
        elif tag == 'time':
            self.times.append(date.fromisoformat(a['datetime']))
        elif tag == 'a':
            self.links.append(a['href'])
            if 'data-step' in a:
                self.outline.append(a['href'])
            if a.get('rel') in ('prev', 'next'):
                self.pagination[a['rel']] = a['href']
        elif tag == 'button' and 'data-complete' in a:
            self.completion = True
        elif tag == 'script':
            self.in_schema = a.get('type') == 'application/ld+json'

    def handle_endtag(self, tag):
        if tag == 'span':
            self.in_current = False
        elif tag == 'nav':
            self.in_trail = False
        elif tag == 'script':
            self.in_schema = False

    def handle_data(self, text):
        if self.in_current:
            self.current += text
        if self.in_schema:
            self.scripts.append(json.loads(text))


def verify_source(revision, path):
    root = Path.cwd().parent
    file = (root / path).resolve()
    if not file.is_relative_to(root) or not file.is_file():
        raise ValueError(f'Expected a checked-in source file: {path}')
    pinned = subprocess.check_output(['git', 'show', f'{revision}:{path}'], cwd=root)
    if pinned != file.read_bytes():
        raise ValueError(f'Source differs from {revision}: {path}')


def check(file, url):
    html = file.read_text(encoding='utf-8')
    doc = Document(html)
    meta = doc.meta
    assert meta['canonical'] == meta['og:url'] == url, url
    schema, = doc.scripts
    assert schema['@context'] == 'https://schema.org'
    nodes = {node['@id']: node for node in schema['@graph']}
    page = nodes[url + '#page']
    assert page['url'] == url and page['description'] == meta['description'] == meta['og:description']
    assert page['name'] == meta['og:title'] and page['name'] and page['description']
    assert nodes[page['author']['@id']]['name'] == meta['author'] == 'Jared Chu'
    assert nodes[page['isPartOf']['@id']]['url'] == SITE
    if url != SITE:
        trail = nodes[page['breadcrumb']['@id']]['itemListElement']
        assert trail[0]['item'] == SITE and trail[-1]['item'] == url
        assert doc.current.strip() == trail[-1]['name'], url
        assert all('/' + p['item'].removeprefix(SITE) in doc.links for p in trail[:-1])
    if page['@type'] == 'CollectionPage':
        items = page['mainEntity']['itemListElement']
        assert items and all('/' + item['url'].removeprefix(SITE) in doc.links for item in items)
    parts = urlsplit(url).path.strip('/').split('/')
    article = len(parts) == 2 and parts[0] in ('learn', 'experiments')
    assert meta['og:type'] == ('article' if article else 'website')
    if meta.get('robots') == 'noindex':
        if '--check-sources' in sys.argv:
            raise ValueError(f'Unpublished draft: {url}')
        assert article and 'Local draft' in html and not doc.times
        entry = nodes[page['mainEntity']['@id']]
        assert not {'datePublished', 'dateModified', 'isBasedOn'}.intersection(entry)
        print(f'Local preview only: {url}')
    elif article:
        entry = nodes[page['mainEntity']['@id']]
        assert entry['author'] == page['author']
        assert 'rel="author" href="/about/">Jared Chu</a>' in html
        assert date.fromisoformat(entry['datePublished']) == doc.times[0]
        assert date.fromisoformat(entry['dateModified']) == doc.times[-1] >= doc.times[0]
        revision = entry['isBasedOn'].split('/')[-1]
        assert any('/blob/' + revision + '/' in link for link in doc.links)
        if '/experiments/' in url:
            assert entry['@type'] == 'TechArticle' and entry['isBasedOn'] in doc.links
            assert 'title = {' + entry['headline'] + '}' in html
            assert '@misc{' in html and f'url = {{{url}}}' in html and f'Source revision {revision}' in html
        else:
            assert entry['@type'] == 'LearningResource' and entry['headline'] == page['name']
        if '--check-sources' in sys.argv:
            for link in doc.links:
                prefix = f'https://github.com/jaredchu/model-lab/blob/{revision}/'
                if link.startswith(prefix):
                    verify_source(revision, link[len(prefix):])
    image = meta['og:image']
    assert image == meta['twitter:image'] == page['image'] and image.startswith(SITE + 'previews/')
    assert meta['og:image:alt'] == meta['twitter:image:alt'] and meta['og:image:alt']
    png = (ROOT / image.removeprefix(SITE)).read_bytes()
    assert png.startswith(b'\x89PNG\r\n\x1a\n') and struct.unpack('>II', png[16:24]) == (1200, 630)
    return page['name'], page['description'], png


files = {SITE + f.relative_to(ROOT).as_posix().removesuffix('index.html'): f
         for f in ROOT.rglob('index.html')}
locs = ElementTree.parse(ROOT / 'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
assert files and sorted(files) == sorted(loc.text for loc in locs)
results = [check(file, url) for url, file in files.items()]
for values in zip(*results):
    assert len(set(values)) == len(files), 'Repeated title, description or image'
print(f'Checked metadata, schema relationships and social previews for {len(files)} pages')


# Follow the same visible sequence a reader sees, without relying on scripts.
def read_route(route):
    return Document(files[SITE + route.lstrip('/')].read_text(encoding='utf-8'))


course = '/learn/'
outline = read_route(course).outline
assert outline and len(outline) == len(set(outline))
assert set(outline) == {urlsplit(url).path for url in files if url.startswith(SITE + 'learn/') and url != SITE + 'learn/'}
assert outline[0] in read_route('/').links
for i, route in enumerate(outline):
    lesson = read_route(route)
    previous = outline[i-1] if i else course
    following = outline[i+1] if i+1 < len(outline) else course
    assert lesson.completion and lesson.outline == outline, route
    assert lesson.pagination == {'prev': previous, 'next': following}, route
for url in files:
    if url.startswith(SITE + 'experiments/') and url != SITE + 'experiments/':
        route = urlsplit(url).path
        experiment = read_route(route)
        assert experiment.outline == outline and not experiment.completion, route
        origin = experiment.pagination['prev']
        assert origin in outline and route in read_route(origin).links, route
        assert experiment.pagination['next'] == read_route(origin).pagination['next'], route
print(f'Checked course navigation across {len(outline)} steps and experiment return links')
