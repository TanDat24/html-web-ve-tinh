"""Check a built satellite-site HTML set: design rules + on-page SEO + broken internal links.

usage: python check.py <site-dir>      exit code 1 when there is at least one ERROR
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(sys.argv[1])
errors, warns = [], []
err = lambda f, m: errors.append(f'{f}: {m}')
warn = lambda f, m: warns.append(f'{f}: {m}')
BANNED = [(r'box-shadow', 'box-shadow'), (r'text-shadow', 'text-shadow'), (r'gradient\s*\(', 'gradient'),
          (r'(?<![-\w])transform\b|translate[XYZ3d]*\s*\(|\bscale\s*\(|\brotate\s*\(', 'transform/translate')]

# ---- design rules in the stylesheet
css_path = os.path.join(ROOT, 'assets', 'css', 'style.css')
css = re.sub(r'/\*.*?\*/', '', open(css_path, encoding='utf-8').read(), flags=re.S)  # comments may name the banned properties
for pat, name in BANNED:
    if re.search(pat, css):
        err('style.css', f'{name} is not allowed')


def rule(sel):
    m = re.search(re.escape(sel) + r'\s*\{([^}]*)\}', css)
    return m.group(1) if m else ''


if '-webkit-line-clamp: 2' not in rule('.card-title'):
    err('style.css', '.card-title must clamp to 2 lines')
if '-webkit-line-clamp: 3' not in rule('.card-desc'):
    err('style.css', '.card-desc must clamp to 3 lines')
if 'disc' not in rule('.prose ul') or 'decimal' not in rule('.prose ol'):
    err('style.css', '.prose ul/ol must keep list markers')
if re.search(r'object-fit|aspect-ratio', rule('.article-figure img')):
    err('style.css', 'the article featured image must not be cropped (no object-fit / aspect-ratio)')

# ---- every page
pages = []
for r, ds, fs in os.walk(ROOT):
    for f in fs:
        if f.endswith('.html'):
            pages.append(os.path.join(r, f))


def exists(page, href):
    p = href.split('#')[0].split('?')[0]
    return not p or os.path.isfile(os.path.join(os.path.dirname(page), p))  # '' = same page (#id, ?s=)


titles = {}
for path in sorted(pages):
    rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
    s = open(path, encoding='utf-8').read()
    is404 = rel == '404.html' or 'content="noindex' in s  # noindex pages (404, search) skip SEO checks
    for m in re.finditer(r'style="([^"]*)"', s):
        for pat, name in BANNED:
            if re.search(pat, m.group(1)):
                err(rel, f'inline {name}')
    if not re.search(r'<html lang="vi"', s):
        err(rel, 'missing <html lang="vi">')
    h1 = len(re.findall(r'<h1[\s>]', s))
    if h1 != 1:
        err(rel, f'{h1} <h1> (must be exactly 1)')
    t = re.search(r'<title>(.*?)</title>', s, re.S)
    title = t.group(1).strip() if t else ''
    if not title:
        err(rel, 'missing <title>')
    elif not is404:
        if not 25 <= len(title) <= 70 and '/page/' not in rel:  # paged archives add ' – Trang N', like WordPress
            warn(rel, f'title length {len(title)} (aim 50-65)')
        if title in titles:
            err(rel, f'duplicate title with {titles[title]}')
        titles[title] = rel
    d = re.search(r'<meta name="description" content="([^"]*)"', s)
    if not d:
        err(rel, 'missing meta description')
    elif not is404 and not 110 <= len(d.group(1)) <= 170:
        warn(rel, f'meta description length {len(d.group(1))} (aim 140-160)')
    if not is404:
        for need in ('<link rel="canonical"', 'property="og:title"', 'property="og:description"', 'property="og:image"', 'property="og:url"', 'name="twitter:card"'):
            if need not in s:
                err(rel, f'missing {need}')
    for im in re.findall(r'<img\b[^>]*>', s):
        if not re.search(r'\salt="', im):
            err(rel, f'img without alt: {im[:90]}')
        if 'width=' not in im or 'height=' not in im:
            warn(rel, f'img without width/height: {im[:90]}')
    graph = []
    for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            data = json.loads(blk)
            graph += data.get('@graph', [data])
        except ValueError as x:
            err(rel, f'invalid JSON-LD: {x}')
    types = {g.get('@type') for g in graph}
    for _, href in re.findall(r'''\b(?:href|src|action)=(["'])(.*?)\1''', s):
        if re.match(r'[a-zA-Z][\w+.-]*:|//', href):  # https:, tel:, mailto:, data:
            continue
        if href.startswith('/'):
            err(rel, f'root-relative link {href} does not open from file:/// (run build.py again)')
        elif not exists(path, href):
            err(rel, f'broken internal link {href}')
    if 'og:type" content="article"' in s:
        post = next((g for g in graph if g.get('@type') == 'BlogPosting'), None)
        if not post:
            err(rel, 'article without BlogPosting schema')
        else:
            for k in ('headline', 'description', 'image', 'datePublished', 'dateModified', 'author', 'publisher', 'mainEntityOfPage'):
                if not post.get(k):
                    err(rel, f'BlogPosting missing {k}')
        if 'BreadcrumbList' not in types:
            err(rel, 'article without BreadcrumbList schema')
        for need in ('article:published_time', 'article:modified_time', 'class="breadcrumb"', 'class="article-figure"', 'class="author-box"', 'rel="author"'):
            if need not in s:
                err(rel, f'article missing {need}')
        prose = re.search(r'<div class="prose">(.*?)</div><(?:aside|section|div) class="(?:takeaways|faq|post-foot)', s, re.S)
        body = prose.group(1) if prose else ''
        words = len(re.sub(r'<[^>]+>', ' ', body).split())
        if words < 600:
            warn(rel, f'article body only {words} words (aim 900+)')
        if len(re.findall(r'<h2[\s>]', body)) < 2:
            warn(rel, 'article body has fewer than 2 <h2>')
        if not re.search(r'href="(\.\./)*(tin-tuc|chuyen-muc)/', body):
            warn(rel, 'article body has no internal link')
        if 'FAQPage' not in types:
            warn(rel, 'article has no FAQ section')

for f in ('sitemap.xml', 'robots.txt'):
    if not os.path.isfile(os.path.join(ROOT, f)):
        err(f, 'missing')

for m in errors:
    print('ERROR', m)
for m in warns:
    print('WARN ', m)
print(f'{len(pages)} pages checked: {len(errors)} errors, {len(warns)} warnings')
sys.exit(1 if errors else 0)
