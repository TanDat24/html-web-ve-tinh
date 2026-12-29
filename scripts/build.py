"""Build the satellite-site HTML set from <site>/data/*.json (stdlib only).

usage: python build.py <site-dir>

Reads  data/site.json, data/categories.json, data/posts.json (format: references/data-format.md)
Writes index.html, tin-tuc/, tin-tuc/<slug>/, chuyen-muc/<slug>/, gioi-thieu/, lien-he/, 404.html,
       sitemap.xml, robots.txt, assets/css/style.css, assets/js/main.js
Images must already be in <site-dir>/assets/img/ and are referenced root-relative (/assets/img/x.jpg) in the data.
write() turns every root-relative link into a relative one, so the pages open straight from disk (file:///), no server.
"""
import html
import json
import os
import re
import struct
import sys
import unicodedata
from datetime import date
from urllib.parse import quote

from relative import relativize

ROOT = os.path.abspath(sys.argv[1])
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    with open(os.path.join(ROOT, 'data', name), encoding='utf-8') as f:
        return json.load(f)


S, CATS, POSTS = load('site.json'), load('categories.json'), load('posts.json')
POSTS.sort(key=lambda p: p['date'], reverse=True)
CAT = {c['slug']: c for c in CATS}
BASE = S['domain'].rstrip('/')
NAME = S['site_name']
PER_PAGE = 12
LAYOUT = S.get('layout', 'a')  # 'f' = side rail: fixed left column (logo, search, vertical menu, hotline), index + ledger front page, category mosaic, single reading column for articles, red footer band.
# 'e' = blog: centred logo masthead + centred menu, post feed with sidebar, category tiles, single reading column for articles.
# 'd' = one-row header (logo | inline menu | search icon | hotline); news front page (featured + list), topic columns, dated timeline; split-head articles.
# 'c' = editorial/newspaper: centred masthead, front page with column rules, stats band, departments, quotes, left TOC on articles, red footer.
# 'a' = news portal (default), 'b' = route handbook: hero + steps, colour nav bar, square corners, no article sidebar
e = lambda s: html.escape(str(s), quote=True)
strip = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()
post_url = lambda p: f"/tin-tuc/{p['slug']}/"
cat_url = lambda c: f"/chuyen-muc/{c['slug']}/"
iso = lambda d: f'{d}T08:00:00+07:00'
vn_date = lambda d: '/'.join(reversed(d.split('-')))
for p in POSTS:
    assert p['category'] in CAT, f"post {p['slug']}: unknown category {p['category']}"


def slugify(s):
    s = unicodedata.normalize('NFD', s.replace('đ', 'd').replace('Đ', 'D'))
    s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn').lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def mix(hexc, other, t):
    a = [int(hexc.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(round(x + (o - x) * t) for x, o in zip(a, other))


def img_size(src):
    """(width, height) of a local png/jpeg/webp, None if unknown."""
    try:
        with open(os.path.join(ROOT, src.lstrip('/')), 'rb') as f:
            b = f.read()
    except OSError:
        return None
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', b[16:24])
    if b[:4] == b'RIFF' and b[8:12] == b'WEBP':
        k = b[12:16]
        if k == b'VP8 ':
            w, h = struct.unpack('<HH', b[26:30])
            return w & 0x3fff, h & 0x3fff
        if k == b'VP8L':
            v = int.from_bytes(b[21:25], 'little')
            return (v & 0x3fff) + 1, ((v >> 14) & 0x3fff) + 1
        if k == b'VP8X':
            return int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1
    if b[:2] == b'\xff\xd8':
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF:
                i += 1
                continue
            m = b[i + 1]
            if m in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack('>HH', b[i + 5:i + 9])
                return w, h
            if m == 0x01 or 0xD0 <= m <= 0xD8:
                i += 2
                continue
            i += 2 + struct.unpack('>H', b[i + 2:i + 4])[0]
    return None


def img(src, alt, eager=False):
    wh = img_size(src)
    dims = f' width="{wh[0]}" height="{wh[1]}"' if wh else ''
    load_attr = ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'
    return f'<img src="{e(src)}" alt="{e(alt)}"{dims}{load_attr}>'


ICON = {
    'phone': 'M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z',
    'pin': 'M12 2a7 7 0 0 0-7 7c0 5.25 7 13 7 13s7-7.75 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z',
    'bars': 'M3 5h18v2H3zm0 6h18v2H3zm0 6h18v2H3z',
    'mail': 'M20 4H4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2zm0 4-8 5-8-5V6l8 5 8-5z',
}
icon = lambda n: f'<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="{ICON[n]}"/></svg>'
tel = lambda n: 'tel:' + re.sub(r'[^\d+]', '', n)

ADDR = S['addresses']
ORG = {
    '@type': 'Organization', '@id': BASE + '/#org', 'name': S['brand'], 'url': BASE + '/',
    'logo': BASE + S['logo'], 'telephone': S['hotline'], 'email': S['email'],
    'address': [{'@type': 'PostalAddress', 'name': a['label'], 'streetAddress': a['text'], 'addressCountry': 'VN'} for a in ADDR],
}
if S.get('main_site'):
    ORG['sameAs'] = [S['main_site']]


def addr_html():
    return ''.join(
        f'<div class="addr">{icon("pin")}<div><strong>{e(a["label"])}</strong>{e(a["text"])}'
        + (f'<br><a href="{e(a["map"])}" target="_blank" rel="noopener">Chỉ đường</a>' if a.get('map') else '')
        + '</div></div>' for a in ADDR)


def nav_items():
    items = [('/', 'Trang chủ')] + [(cat_url(c), c['name']) for c in CATS[:5]] + [('/gioi-thieu/', 'Giới thiệu'), ('/lien-he/', 'Liên hệ')]
    return items


def header(active):
    lis = ''.join(f'<li><a href="{u}"{" aria-current=" + chr(34) + "page" + chr(34) if u == active else ""}>{e(t)}</a></li>' for u, t in nav_items())
    mag = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M10.5 3a7.5 7.5 0 0 1 5.9 12.1l4.3 4.3-1.4 1.4-4.3-4.3A7.5 7.5 0 1 1 10.5 3zm0 2a5.5 5.5 0 1 0 0 11 5.5 5.5 0 0 0 0-11z"/></svg>'
    if LAYOUT == 'f':  # fixed left rail on desktop; compact top bar (logo | search | call | Menu) below 1025px
        hq = ADDR[0]
        zalo = f'<a class="rail-zalo" href="{e(S["zalo"])}" target="_blank" rel="noopener">Nhắn Zalo {e(S["hotline"])}</a>' if S.get('zalo') else ''
        return ('<header class="header rail"><div class="rail-top">'
                f'<a class="logo" href="/" aria-label="{e(NAME)} – trang chủ">{img(S["logo"], S["brand"], True)}</a>'
                f'<a class="search-link rail-ic" href="/tim-kiem/" aria-label="Tìm kiếm bài viết">{mag}</a>'
                f'<a class="search-link rail-ic rail-call" href="{tel(S["hotline"])}" aria-label="Gọi hotline {e(S["hotline"])}">{icon("phone")}</a>'
                f'<button class="menu-btn rail-bars" type="button" aria-expanded="false" aria-controls="nav" aria-label="Mở menu">{icon("bars")}</button></div>'
                f'<p class="rail-slogan">{e(S["slogan"])}</p>'
                '<form class="search rail-search" action="/tim-kiem/" role="search"><input type="search" name="s" placeholder="Tìm bài viết..." aria-label="Tìm bài viết"><button class="btn" type="submit">Tìm</button></form>'
                f'<nav id="nav" class="nav" aria-label="Menu chính"><ul>{lis}</ul></nav>'
                f'<div class="rail-contact"><span>Tư vấn tuyển sinh</span><a class="rail-hot" href="{tel(S["hotline"])}">{icon("phone")}{e(S["hotline"])}</a>{zalo}'
                f'<p><strong>{e(hq["label"])}:</strong> {e(hq["text"])}</p></div></header>')
    if LAYOUT == 'e':  # logo | hotline + email blocks | search icon, tab-style menu bar underneath
        return ('<header class="header mast-e"><div class="wrap header-in">'
                f'<a class="logo" href="/" aria-label="{e(NAME)} – trang chủ">{img(S["logo"], S["brand"], True)}</a>'
                f'<div class="head-contact"><a class="hc-item" href="{tel(S["hotline"])}"><span class="hc-ic">{icon("phone")}</span><span><small>Hotline tư vấn</small><strong>{e(S["hotline"])}</strong></span></a>'
                f'<a class="hc-item" href="mailto:{e(S["email"])}"><span class="hc-ic">{icon("mail")}</span><span><small>Email</small><strong>{e(S["email"])}</strong></span></a></div>'
                f'<a class="search-link" href="/tim-kiem/" aria-label="Tìm kiếm bài viết">{mag}</a>'
                '<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button></div>'
                f'<nav id="nav" class="nav" aria-label="Menu chính"><div class="wrap"><ul>{lis}</ul></div></nav></header>')
    if LAYOUT == 'd':  # thin notice bar + one-row header: logo | inline menu | search icon | hotline
        return (f'<div class="topbar"><div class="wrap"><span>{e(S.get("notice", S["slogan"]))}</span>'
                f'<a href="/lien-he/">{len(ADDR)} văn phòng tuyển sinh tại TP.HCM</a></div></div>'
                '<header class="header bar-d"><div class="wrap header-in">'
                f'<a class="logo" href="/" aria-label="{e(NAME)} – trang chủ">{img(S["logo"], S["brand"], True)}</a>'
                f'<nav id="nav" class="nav" aria-label="Menu chính"><ul>{lis}</ul></nav>'
                f'<a class="search-link" href="/tim-kiem/" aria-label="Tìm kiếm bài viết">{mag}</a>'
                f'<a class="btn" href="{tel(S["hotline"])}">{icon("phone")}{e(S["hotline"])}</a>'
                '<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button></div></header>')
    if LAYOUT == 'c':
        return (f'<div class="topbar"><div class="wrap"><span>{e(S.get("notice", S["slogan"]))}</span><a href="{tel(S["hotline"])}">Hotline: {e(S["hotline"])}</a></div></div>'
                '<header class="header"><div class="wrap header-in mast-in">'
                f'<a class="logo" href="/" aria-label="{e(NAME)} – trang chủ">{img(S["logo"], S["brand"], True)}</a>'
                f'<p class="mast-slogan">{e(S["slogan"])}</p>'
                '<form class="search" action="/tim-kiem/" role="search"><input type="search" name="s" placeholder="Tìm bài viết..." aria-label="Tìm bài viết"><button class="btn" type="submit">Tìm</button></form>'
                f'<a class="btn" href="{tel(S["hotline"])}">{icon("phone")}{e(S["hotline"])}</a>'
                '<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button></div>'
                f'<nav id="nav" class="nav" aria-label="Menu chính"><div class="wrap"><ul>{lis}</ul></div></nav></header>')
    return (
        (f'<div class="topbar"><div class="wrap"><span>{e(S.get("notice", S["slogan"]))}</span>'
         f'<a href="{tel(S["hotline"])}">Hotline: {e(S["hotline"])}</a></div></div>' if LAYOUT == 'a' else '') +
        f'<header class="header"><div class="wrap header-in"><a class="logo" href="/" aria-label="{e(NAME)} – trang chủ">{img(S["logo"], S["brand"], True)}</a>'
        '<form class="search" action="/tim-kiem/" role="search"><input type="search" name="s" placeholder="Tìm bài viết..." aria-label="Tìm bài viết"><button class="btn" type="submit">Tìm</button></form>'
        f'<a class="btn" href="{tel(S["hotline"])}">{icon("phone")}{e(S["hotline"])}</a>'
        '<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button></div>'
        f'<nav id="nav" class="nav" aria-label="Menu chính"><div class="wrap"><ul>{lis}</ul></div></nav></header>'
    )


def footer():
    if LAYOUT == 'f':
        return footer_f()
    # 4 short columns of similar height; the full address list lives on /lien-he/ so no column runs long
    cats = ''.join(f'<li><a href="{cat_url(c)}">{e(c["name"])}</a></li>' for c in CATS)
    main = f'<li><a href="{e(S["main_site"])}" target="_blank" rel="noopener">{e(S.get("main_site_label", "Website chính"))}</a></li>' if S.get('main_site') else ''
    links = f'<li><a href="/tin-tuc/">Tin tức</a></li><li><a href="/gioi-thieu/">Giới thiệu</a></li><li><a href="/lien-he/">Liên hệ</a></li><li><a href="/tim-kiem/">Tìm kiếm</a></li>{main}'
    hq = ADDR[0]
    phones = f'<li><a href="{tel(S["hotline"])}">Hotline: <strong>{e(S["hotline"])}</strong></a></li>' + ''.join(
        f'<li><a href="{tel(x["number"])}">{e(x["label"])}: {e(x["number"])}</a></li>' for x in S.get('extra_phones', []))
    more = f'<li><a href="/lien-he/">Xem {len(ADDR)} văn phòng tuyển sinh</a></li>' if len(ADDR) > 1 else ''
    return (
        '<footer class="footer"><div class="wrap">'
        f'<div><a class="footer-logo" href="/">{img(S["logo"], S["brand"])}</a><p>{e(S["description"])}</p><p class="footer-slogan">{e(S["slogan"])}</p></div>'
        f'<div><h2>Chuyên mục</h2><ul>{cats}</ul></div>'
        f'<div><h2>Liên kết</h2><ul>{links}</ul></div>'
        f'<div><h2>Liên hệ</h2><ul><li><strong>{e(hq["label"])}</strong><br>{e(hq["text"])}</li>{phones}'
        f'<li><a href="mailto:{e(S["email"])}">{e(S["email"])}</a></li>{more}</ul></div>'
        f'</div><div class="footer-bottom"><div class="wrap"><span>© {date.today().year} {e(S["brand"])}</span><span>{e(S["domain"].split("//")[-1].strip("/"))}</span></div></div></footer>'
        f'<div class="float"><a href="{tel(S["hotline"])}" aria-label="Gọi hotline">{icon("phone")}</a>'
        + (f'<a href="{e(S["zalo"])}" target="_blank" rel="noopener" aria-label="Chat Zalo">Zalo</a>' if S.get('zalo') else '') + '</div>'
    )


def footer_f():
    """Red band: big hotline + Zalo/email | every office with directions | categories + links; dark bottom line."""
    phones = ''.join(f'<li><a href="{tel(x["number"])}">{e(x["label"])}: {e(x["number"])}</a></li>' for x in S.get('extra_phones', []))
    zalo = f'<li><a href="{e(S["zalo"])}" target="_blank" rel="noopener">Nhắn Zalo {e(S["hotline"])}</a></li>' if S.get('zalo') else ''
    offices = ''.join(f'<li><strong>{e(a["label"])}</strong>{e(a["text"])}'
                      + (f'<a href="{e(a["map"])}" target="_blank" rel="noopener">Chỉ đường</a>' if a.get('map') else '') + '</li>' for a in ADDR)
    cats = ''.join(f'<li><a href="{cat_url(c)}">{e(c["name"])}</a></li>' for c in CATS)
    main = f'<li><a href="{e(S["main_site"])}" target="_blank" rel="noopener">{e(S.get("main_site_label", "Website chính"))}</a></li>' if S.get('main_site') else ''
    return (
        '<footer class="footer foot-f"><div class="wrap">'
        f'<div class="ff-call"><h2>Gọi tư vấn tuyển sinh</h2><a class="ff-hot" href="{tel(S["hotline"])}">{icon("phone")}{e(S["hotline"])}</a>'
        f'<ul>{zalo}{phones}<li><a href="mailto:{e(S["email"])}">{e(S["email"])}</a></li></ul><p class="footer-slogan">{e(S["slogan"])}</p></div>'
        f'<div><h2>Văn phòng tuyển sinh</h2><ul class="ff-offices">{offices}</ul></div>'
        f'<div><h2>Chuyên mục</h2><ul>{cats}</ul></div>'
        f'<div><h2>Về trang</h2><p class="ff-desc">{e(S["description"])}</p><ul><li><a href="/tin-tuc/">Tin tức</a></li><li><a href="/gioi-thieu/">Giới thiệu</a></li><li><a href="/lien-he/">Liên hệ</a></li>{main}</ul></div>'
        f'</div><div class="footer-bottom"><div class="wrap"><span>© {date.today().year} {e(S["brand"])}</span><span>{e(S["domain"].split("//")[-1].strip("/"))}</span></div></div></footer>'
        f'<div class="float"><a href="{tel(S["hotline"])}" aria-label="Gọi hotline">{icon("phone")}<span>Gọi {e(S["hotline"])}</span></a>'
        + (f'<a href="{e(S["zalo"])}" target="_blank" rel="noopener" aria-label="Chat Zalo">Zalo<span> – nhắn tin</span></a>' if S.get('zalo') else '') + '</div>'
    )


def write(path, text):
    out = os.path.join(ROOT, path.strip('/'), 'index.html') if path.endswith('/') else os.path.join(ROOT, path.lstrip('/'))
    if out.endswith('.html'):
        text = relativize(text, os.path.relpath(out, ROOT).count(os.sep))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


SITEMAP = []


def page(path, title, desc, body, *, active='', og_type='website', image=None, schema=(), extra_meta='', index=True):
    url = BASE + path
    image = BASE + (image or S.get('og_image') or S['logo'])
    font = S['font'].replace(' ', '+')
    graph = json.dumps({'@context': 'https://schema.org', '@graph': [ORG, *schema]}, ensure_ascii=False)
    canonical = f'<link rel="canonical" href="{e(url)}">' if index else ''
    robots = 'index, follow, max-image-preview:large' if index else 'noindex, follow'
    if index:
        SITEMAP.append((url, extra_meta and re.search(r'modified_time" content="([\d-]+)', extra_meta)))
    write(path, f'''<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
{canonical}
<meta property="og:locale" content="vi_VN">
<meta property="og:site_name" content="{e(NAME)}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{e(image)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{e(image)}">
{extra_meta}<link rel="icon" href="{e(S.get('favicon', S['logo']))}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={font}:wght@400;500;600;700&amp;display=swap">
<link rel="stylesheet" href="/assets/css/style.css">
<script type="application/ld+json">{graph}</script>
</head>
<body class="layout-{LAYOUT}">
{header(active)}
<main id="main">
{body}
</main>
{footer()}
<script src="/assets/js/main.js" defer></script>
</body>
</html>
''')


def breadcrumb(items):
    """items: [(label, path or None)] after 'Trang chủ'. Returns (html, schema)."""
    full = [('Trang chủ', '/')] + items
    lis = ''.join(f'<li><a href="{u}">{e(t)}</a></li>' if u else f'<li aria-current="page">{e(t)}</li>' for t, u in full)
    schema = {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': t, **({'item': BASE + u} if u else {})} for i, (t, u) in enumerate(full)]}
    return f'<nav class="breadcrumb" aria-label="Breadcrumb"><ol>{lis}</ol></nav>', schema


TAGS = {}
for _p in POSTS:
    for _t in _p.get('tags', []):
        TAGS.setdefault(_t, []).append(_p)
tag_url = lambda t: f'/the/{slugify(t)}/'


def card(p, kind='', heading='h3', eager=False):
    c = CAT[p['category']]
    cls = f'card {kind}'.strip()
    return (f'<article class="{cls}"><a class="card-img" href="{post_url(p)}" tabindex="-1" aria-hidden="true">{img(p["image"], p["image_alt"], eager)}</a>'
            f'<div class="card-body"><a class="card-cat" href="{cat_url(c)}">{e(c["name"])}</a>'
            f'<{heading} class="card-title"><a href="{post_url(p)}">{e(p["title"])}</a></{heading}>'
            f'<p class="card-desc">{e(p["description"])}</p><time class="card-date" datetime="{p["date"]}">{vn_date(p["date"])}</time></div></article>')


def faq_html(items, title='Câu hỏi thường gặp'):
    if not items:
        return '', None
    d = ''.join(f'<details><summary>{e(f["q"])}</summary><p>{e(f["a"])}</p></details>' for f in items)
    schema = {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': f['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': f['a']}} for f in items]}
    return f'<section class="faq"><h2>{e(title)}</h2>{d}</section>', schema


def lead_form(title='Nhận tư vấn miễn phí'):
    opts = ''.join(f'<option>{e(o)}</option>' for o in S.get('form_topics', []))
    sel = f'<label>Bạn quan tâm<select name="topic">{opts}</select></label>' if opts else ''
    return (f'<div class="box"><h2 class="box-title">{e(title)}</h2><form class="form" data-lead>'
            '<label>Họ và tên *<input type="text" name="name" required autocomplete="name"></label>'
            '<label>Số điện thoại / Zalo *<input type="tel" name="phone" required autocomplete="tel" pattern="[0-9 .+]{9,15}"></label>'
            f'{sel}<button class="btn" type="submit">Gửi yêu cầu</button><p class="form-msg" role="status"></p></form></div>')


def side_boxes(exclude=()):
    latest = [p for p in POSTS if p['slug'] not in exclude][:5]
    lis = ''.join(f'<li><a href="{post_url(p)}">{e(p["title"])}</a></li>' for p in latest)
    cats = ''.join(f'<li><a href="{cat_url(c)}">{e(c["name"])}</a><span>{sum(p["category"] == c["slug"] for p in POSTS)}</span></li>' for c in CATS)
    return (f'<div class="box"><h2 class="box-title">Bài viết mới</h2><ul class="title-list">{lis}</ul></div>'
            f'<div class="box"><h2 class="box-title">Chuyên mục</h2><ul class="cat-list">{cats}</ul></div>')


def side_fees():
    """Article sidebar (layout f): compact fee list from price_table with a call button and a link to the home table."""
    t = S.get('price_table')
    if not t:
        return ''
    rows = ''.join(f'<li{" class=\"is-top\"" if r.get("featured") else ""}><span>{e(r["name"])}</span><strong>{e(r["price"])}</strong></li>' for r in t['rows'])
    return (f'<div class="box side-fees"><h2 class="box-title">{e(t.get("title", "Bảng học phí"))}</h2><p class="side-upd">{e(t.get("updated", ""))}</p>'
            f'<ul>{rows}</ul><a class="btn" href="{tel(S["hotline"])}">{icon("phone")}Gọi {e(S["hotline"])}</a>'
            f'<a class="more" href="/#hoc-phi">Xem bảng học phí đầy đủ</a></div>')


def cta():
    zalo = f'<a class="btn btn-light" href="{e(S["zalo"])}" target="_blank" rel="noopener">Nhắn Zalo</a>' if S.get('zalo') else ''
    return (f'<section class="cta"><div class="wrap"><div><h2>{e(S.get("cta_title", "Cần tư vấn thêm?"))}</h2><p>{e(S.get("cta_text", S["slogan"]))}</p></div>'
            f'<div class="actions"><a class="btn btn-light" href="{tel(S["hotline"])}">{icon("phone")}Gọi {e(S["hotline"])}</a>{zalo}</div></div></section>')


# ---------------------------------------------------------------- home
def build_home_b():
    chips = ''.join(f'<a class="chip" href="{cat_url(c)}">{e(c["name"])}</a>' for c in CATS)
    steps = S.get('steps', [])
    steps_html = (f'<section class="section alt"><div class="wrap"><div class="section-head"><h2>{e(S.get("steps_title", "Lộ trình học"))}</h2></div><ol class="steps-row">' + ''.join(
        f'<li><span class="step-no">{i:02d}</span><strong>{e(x["title"])}</strong><span class="step-time">{e(x["time"])}</span><p>{e(x["text"])}</p></li>'
        for i, x in enumerate(steps, 1)) + '</ol></div></section>') if steps else ''
    side = ''.join(card(p, 'row') for p in POSTS[1:5])
    body = (f'<section class="top-b"><div class="wrap"><div class="top-b-head"><h1>{e(S["home_h1"])}</h1>'
            f'<nav class="chips" aria-label="Chuyên mục">{chips}</nav></div>'
            f'<div class="top-b-grid">{card(POSTS[0], "lg", "h2", True)}'
            + (f'<div class="stack top-b-side">{side}</div>' if side else '') + '</div></div></section>')
    if len(POSTS) > 5:
        body += (f'<section class="section"><div class="wrap"><div class="section-head"><h2>Bài viết mới nhất</h2><a href="/tin-tuc/">Xem tất cả</a></div>'
                 f'<div class="grid-4">{"".join(card(p) for p in POSTS[5:9])}</div></div></section>')
    body += steps_html
    picks = POSTS[:6]
    nums = ''.join(f'<li><span class="num">{i:02d}</span><div><a href="{post_url(p)}">{e(p["title"])}</a>'
                   f'<span class="card-date">{e(CAT[p["category"]]["name"])} · {vn_date(p["date"])}</span></div></li>' for i, p in enumerate(picks, 1))
    body += (f'<section class="section alt"><div class="wrap read-grid"><div><div class="section-head"><h2>{e(S.get("read_title", "Nên đọc trước khi đăng ký"))}</h2></div>'
             f'<ol class="num-list">{nums}</ol></div>{lead_form()}</div></section>')
    cols = ''
    for c in CATS:
        ps = [p for p in POSTS if p['category'] == c['slug']]
        if ps:
            cols += (f'<div class="cat-col"><h3 class="cat-col-title"><a href="{cat_url(c)}">{e(c["name"])}</a></h3>{card(ps[0])}'
                     f'<a class="more" href="{cat_url(c)}">Xem {len(ps)} bài trong chuyên mục</a></div>')
    if cols:
        body += f'<section class="section"><div class="wrap"><div class="section-head"><h2>Theo chuyên mục</h2></div><div class="cat-cols">{cols}</div></div></section>'
    fees = S.get('fees')
    if fees:
        head = ''.join(f'<th>{e(h)}</th>' for h in fees['head'])
        rows = ''.join('<tr>' + ''.join(f'<td>{e(x)}</td>' for x in r) + '</tr>' for r in fees['rows'])
        body += (f'<section class="section alt"><div class="wrap"><div class="section-head"><h2>{e(fees["title"])}</h2></div>'
                 f'<div class="prose fee-table"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table><p>{fees.get("note_html", "")}</p></div></div></section>')
    gallery = S.get('gallery', [])
    if gallery:
        figs = ''.join(f'<figure>{img(g["src"], g["alt"])}<figcaption>{e(g["alt"])}</figcaption></figure>' for g in gallery)
        body += (f'<section class="section"><div class="wrap"><div class="section-head"><h2>{e(S.get("gallery_title", "Hình ảnh thực tế"))}</h2></div>'
                 f'<div class="gallery">{figs}</div></div></section>')
    faq, faq_schema = faq_html(S.get('faq', []))
    if faq:
        body += f'<section class="section alt home-faq"><div class="wrap">{faq}</div></section>'
    body += cta()
    schema = [{'@type': 'WebSite', '@id': BASE + '/#website', 'url': BASE + '/', 'name': NAME, 'publisher': {'@id': BASE + '/#org'}, 'inLanguage': 'vi'}]
    page('/', S['home_title'], S['home_description'], body, active='/', schema=schema + ([faq_schema] if faq_schema else []))


def build_home_c():
    lead, side = POSTS[0], POSTS[1:3]
    cats_li = ''.join(f'<li><a href="{cat_url(c)}">{e(c["name"])}</a><span>{sum(p["category"] == c["slug"] for p in POSTS)}</span></li>' for c in CATS)
    nums = ''.join(f'<li><span class="num">{i}</span><a href="{post_url(p)}">{e(p["title"])}</a></li>' for i, p in enumerate(POSTS[:5], 1))
    body = (f'<section class="front"><div class="wrap"><div class="front-head"><h1>{e(S["home_h1"])}</h1><p>{e(S["home_intro"])}</p></div>'
            f'<div class="front-grid"><div class="front-col">{"".join(card(p) for p in side)}</div>'
            f'<div class="front-col front-lead">{card(lead, "lg", "h2", True)}<div class="front-more">{"".join(card(p, "row") for p in POSTS[3:4])}</div></div>'
            f'<div class="front-col"><h2 class="col-title">Đọc nhiều</h2><ol class="read-list">{nums}</ol>'
            f'<h2 class="col-title">Chuyên mục</h2><ul class="front-cats">{cats_li}</ul>'
            f'<a class="btn" href="{tel(S["hotline"])}">{icon("phone")}Tư vấn {e(S["hotline"])}</a></div></div></div></section>')
    stats = S.get('stats', [])
    if stats:
        body += ('<section class="stats"><div class="wrap">' + ''.join(
            f'<div><strong>{e(x["num"])}</strong><span>{e(x["label"])}</span></div>' for x in stats) + '</div></section>')
    for c in CATS:
        ps = [p for p in POSTS if p['category'] == c['slug']][:3]
        if not ps:
            continue
        right = card(ps[0], 'row lg') if len(ps) == 1 else f'<div class="grid-{len(ps)}">{"".join(card(p) for p in ps)}</div>'
        body += (f'<section class="dept"><div class="wrap"><div class="dept-in"><div class="dept-head"><h2><a href="{cat_url(c)}">{e(c["name"])}</a></h2>'
                 f'<p>{e(c["description"])}</p><a class="more" href="{cat_url(c)}">Xem chuyên mục</a></div>{right}</div></div></section>')
    quotes = S.get('quotes', [])
    if quotes:
        qs = ''.join(f'<blockquote class="quote"><p>“{e(q["text"])}”</p><footer><strong>{e(q["name"])}</strong> · {e(q["role"])}</footer></blockquote>' for q in quotes)
        body += (f'<section class="section alt"><div class="wrap"><div class="section-head"><h2>{e(S.get("quotes_title", "Học viên nói gì"))}</h2></div>'
                 f'<div class="quotes">{qs}</div></div></section>')
    faq, faq_schema = faq_html(S.get('faq', []))
    if faq:
        body += (f'<section class="section"><div class="wrap faq-split"><div><h2 class="col-title">Hỏi nhanh, đáp gọn</h2><p>{e(S.get("cta_text", ""))}</p>'
                 f'<a class="btn" href="{tel(S["hotline"])}">{icon("phone")}Gọi {e(S["hotline"])}</a></div>{faq}</div></section>')
    body += cta()
    schema = [{'@type': 'WebSite', '@id': BASE + '/#website', 'url': BASE + '/', 'name': NAME, 'publisher': {'@id': BASE + '/#org'}, 'inLanguage': 'vi'}]
    page('/', S['home_title'], S['home_description'], body, active='/', schema=schema + ([faq_schema] if faq_schema else []))


def build_home_d():
    # news front page: featured post + 4 latest, topic columns (title lists), dated latest grid, FAQ
    lead = POSTS[0]
    body = (f'<section class="section front-d"><div class="wrap"><div class="front-d-head"><h1>{e(S["home_h1"])}</h1><p>{e(S["home_intro"])}</p></div>'
            f'<div class="feat-d">{card(lead, "lg", "h2", True)}<div class="feat-list">{"".join(card(p, "row") for p in POSTS[1:5])}</div></div></div></section>')
    cols = ''
    for i, c in enumerate(CATS, 1):
        ps = [p for p in POSTS if p['category'] == c['slug']]
        if not ps:
            continue
        lis = ''.join(f'<li><a href="{post_url(p)}">{e(p["title"])}</a><time datetime="{p["date"]}">{vn_date(p["date"])}</time></li>' for p in ps[:4])
        cols += (f'<div class="topic"><a class="topic-head" href="{cat_url(c)}"><span class="topic-no">{i:02d}</span><strong>{e(c["name"])}</strong></a>'
                 f'<ul class="topic-posts">{lis}</ul><a class="topic-count" href="{cat_url(c)}">Xem {len(ps)} bài viết</a></div>')
    if cols:
        body += f'<section class="section alt"><div class="wrap"><div class="section-head"><h2>Theo chủ đề</h2></div><div class="topics">{cols}</div></div></section>'
    items = ''.join(
        f'<li><time class="tl-date" datetime="{p["date"]}"><strong>{p["date"][8:10]}</strong>Th{int(p["date"][5:7])}/{p["date"][:4]}</time>{card(p, "row")}</li>'
        for p in POSTS[:max(2, min(6, len(POSTS)) // 2 * 2)])  # even count so the 2-column grid has no lone item
    body += (f'<section class="section"><div class="wrap"><div class="section-head"><h2>Dòng thời gian bài viết</h2><a href="/tin-tuc/">Xem tất cả</a></div>'
             f'<ol class="timeline">{items}</ol></div></section>')
    faq, faq_schema = faq_html(S.get('faq', []))
    if faq:
        body += f'<section class="section alt"><div class="wrap">{faq}</div></section>'
    body += cta()
    schema = [{'@type': 'WebSite', '@id': BASE + '/#website', 'url': BASE + '/', 'name': NAME, 'publisher': {'@id': BASE + '/#org'}, 'inLanguage': 'vi'}]
    page('/', S['home_title'], S['home_description'], body, active='/', schema=schema + ([faq_schema] if faq_schema else []))


def build_home_e():
    # blog front page: post feed + sidebar, category tiles, FAQ
    rest = POSTS[1:9][:len(POSTS[1:9]) // 2 * 2]  # even count: the 2-column grid never ends on a lone card
    feed = card(POSTS[0], 'lg', 'h3', True) + (f'<div class="grid-2 feed-grid">{"".join(card(p) for p in rest)}</div>' if rest else '')
    about = (f'<div class="box"><h2 class="box-title">Về {e(NAME)}</h2><p class="side-about">{e(S["description"])}</p>'
             f'<a class="btn" href="{tel(S["hotline"])}">{icon("phone")}Tư vấn {e(S["hotline"])}</a></div>')
    cats = ''.join(f'<li><a href="{cat_url(c)}">{e(c["name"])}</a><span>{sum(p["category"] == c["slug"] for p in POSTS)}</span></li>' for c in CATS)
    # no intro band: the H1 is the heading of the post feed, so posts start right under the menu
    body = (f'<section class="section home-e"><div class="wrap with-side"><div class="feed"><div class="section-head"><h1>{e(S["home_h1"])}</h1><a href="/tin-tuc/">Xem tất cả</a></div>{feed}</div>'
            f'<aside class="sidebar">{about}<div class="box"><h2 class="box-title">Chuyên mục</h2><ul class="cat-list">{cats}</ul></div>{lead_form()}'
            f'<div class="box"><h2 class="box-title">Đọc nhiều</h2><ul class="title-list">{"".join(f'<li><a href="{post_url(p)}">{e(p["title"])}</a></li>' for p in POSTS[::-1][:5])}</ul></div></aside></div></section>')
    tiles = ''
    for c in CATS:
        ps = [p for p in POSTS if p['category'] == c['slug']]
        newest = f'<a class="tile-post" href="{post_url(ps[0])}">{e(ps[0]["title"])}</a>' if ps else '<span class="tile-post">Sắp có bài viết</span>'
        tiles += (f'<div class="box cat-tile"><h3><a href="{cat_url(c)}">{e(c["name"])}</a></h3><p>{e(c["description"])}</p>'
                  f'{newest}<a class="more" href="{cat_url(c)}">{len(ps)} bài viết</a></div>')
    body += f'<section class="section alt"><div class="wrap"><div class="section-head"><h2>Chuyên mục</h2></div><div class="cat-tiles">{tiles}</div></div></section>'
    faq, faq_schema = faq_html(S.get('faq', []))
    if faq:
        body += f'<section class="section faq-e"><div class="wrap">{faq}</div></section>'
    body += cta()
    schema = [{'@type': 'WebSite', '@id': BASE + '/#website', 'url': BASE + '/', 'name': NAME, 'publisher': {'@id': BASE + '/#org'}, 'inLanguage': 'vi'}]
    page('/', S['home_title'], S['home_description'], body, active='/', schema=schema + ([faq_schema] if faq_schema else []))


def build_home_f():
    # index head (H1 + numbered category index), lead row + 3 cards, dated ledger, category mosaic with a call tile, open Q&A grid
    count = lambda c: sum(p['category'] == c['slug'] for p in POSTS)
    index = ''.join(f'<li><a href="{cat_url(c)}"><span class="num">{i:02d}</span><strong>{e(c["name"])}</strong><span class="cnt">{count(c)} bài</span></a></li>'
                    for i, c in enumerate(CATS, 1))
    body = (f'<section class="section home-f"><div class="wrap"><div class="hf-head"><div class="hf-title"><p class="hf-kicker">{e(S.get("notice", S["slogan"]))}</p>'
            f'<h1>{e(S["home_h1"])}</h1><p>{e(S["home_intro"])}</p></div><nav class="hf-index" aria-label="Chuyên mục"><ol>{index}</ol></nav></div>'
            f'<h2 class="sr-only">Bài viết mới nhất</h2><div class="hf-lead">{card(POSTS[0], "row lg", "h3", True)}</div>'
            f'<div class="grid-3 hf-three">{"".join(card(p) for p in POSTS[1:4])}</div></div></section>')
    body += price_f()
    ledger, ledger_html = POSTS[4:10], ''
    if ledger:
        rows = ''.join(f'<li><time datetime="{p["date"]}">{vn_date(p["date"])}</time><a class="card-cat" href="{cat_url(CAT[p["category"]])}">{e(CAT[p["category"]]["name"])}</a>'
                       f'<a class="ledger-title" href="{post_url(p)}">{e(p["title"])}</a></li>' for p in ledger)
        ledger_html = (f'<section class="section alt"><div class="wrap"><div class="section-head"><h2>Bảng tin cập nhật</h2><a href="/tin-tuc/">Xem tất cả</a></div>'
                 f'<ol class="ledger">{rows}</ol></div></section>')
    tiles = ''
    for c in CATS:
        ps = [p for p in POSTS if p['category'] == c['slug']]
        if not ps:
            continue
        lis = ''.join(f'<li><a href="{post_url(p)}">{e(p["title"])}</a></li>' for p in ps[:3])
        tiles += (f'<div class="mosaic"><a class="card-img" href="{cat_url(c)}" tabindex="-1" aria-hidden="true">{img(ps[0]["image"], ps[0]["image_alt"])}</a>'
                  f'<div class="mosaic-body"><h3><a href="{cat_url(c)}">{e(c["name"])}</a></h3><ul class="title-list">{lis}</ul>'
                  f'<a class="more" href="{cat_url(c)}">Xem {len(ps)} bài viết</a></div></div>')
    zalo = f'<a class="btn btn-line" href="{e(S["zalo"])}" target="_blank" rel="noopener">Nhắn Zalo</a>' if S.get('zalo') else ''
    tiles += (f'<div class="mosaic mosaic-call"><h3>{e(S.get("cta_title", "Cần tư vấn thêm?"))}</h3><p>{e(S.get("cta_text", S["slogan"]))}</p>'
              f'<a class="btn btn-light" href="{tel(S["hotline"])}">{icon("phone")}Gọi {e(S["hotline"])}</a>{zalo}</div>')
    body += f'<section class="section"><div class="wrap"><div class="section-head"><h2>Đọc theo chuyên mục</h2></div><div class="cat-mosaic">{tiles}</div></div></section>' + ledger_html
    faq_items = S.get('faq', [])
    schema = [{'@type': 'WebSite', '@id': BASE + '/#website', 'url': BASE + '/', 'name': NAME, 'publisher': {'@id': BASE + '/#org'}, 'inLanguage': 'vi'}]
    if faq_items:
        qa = ''.join(f'<div class="qa"><h3>{e(f["q"])}</h3><p>{e(f["a"])}</p></div>' for f in faq_items)
        body += f'<section class="section"><div class="wrap"><section class="faq faq-f"><h2>Hỏi đáp nhanh</h2><div class="qa-grid">{qa}</div></section></div></section>'
        schema.append(faq_html(faq_items)[1])
    body += cta()
    page('/', S['home_title'], S['home_description'], body, active='/', schema=schema)


def price_f():
    """Fee table from site.json price_table: intro column (title, updated, note, buttons) beside one row per course."""
    t = S.get('price_table')
    if not t:
        return ''
    rows = ''.join(
        f'<li class="fee{" is-top" if r.get("featured") else ""}"><div><h3>{e(r["name"])}</h3><p>{e(r["text"])}</p></div>'
        f'<div class="fee-price"><strong>{e(r["price"])}</strong>' + (f'<span class="fee-tag">{e(r["tag"])}</span>' if r.get('tag') else '') + '</div></li>'
        for r in t['rows'])
    detail = t.get('detail_url', S.get('main_site', '/lien-he/'))
    ext = ' target="_blank" rel="noopener"' if detail.startswith('http') else ''
    zalo = f'<a class="btn btn-outline" href="{e(S["zalo"])}" target="_blank" rel="noopener">{e(t.get("zalo_label", "Hỏi Zalo ngay"))}</a>' if S.get('zalo') else ''
    return (f'<section class="section alt" id="hoc-phi"><div class="wrap"><div class="fees-f"><div class="fees-intro">'
            f'<p class="hf-kicker">{e(t.get("updated", ""))}</p><h2>{e(t.get("title", "Bảng học phí khóa học"))}</h2>'
            f'<p class="fees-note">{e(t.get("note", ""))}</p><div class="actions">'
            f'<a class="btn" href="{e(detail)}"{ext}>{e(t.get("detail_label", "Chi tiết học phí"))}</a>{zalo}</div></div>'
            f'<ol class="fees-list">{rows}</ol></div></div></section>')


def build_home():
    if LAYOUT == 'f':
        return build_home_f()
    if LAYOUT == 'e':
        return build_home_e()
    if LAYOUT == 'd':
        return build_home_d()
    if LAYOUT == 'b':
        return build_home_b()
    if LAYOUT == 'c':
        return build_home_c()
    chips = ''.join(f'<a class="chip" href="{cat_url(c)}">{e(c["name"])}</a>' for c in CATS)
    top, side = POSTS[0], POSTS[1:4]
    more = POSTS[4:9]
    latest = POSTS[4:10]
    body = (f'<section class="intro"><div class="wrap"><h1>{e(S["home_h1"])}</h1><p>{e(S["home_intro"])}</p>'
            f'<nav class="chips" aria-label="Chuyên mục">{chips}</nav></div></section>'
            f'<section class="section"><div class="wrap"><h2 class="sr-only">Bài viết nổi bật</h2><div class="featured">{card(top, "lg", "h3", True)}'
            f'<div class="stack">{"".join(card(p, "row") for p in side)}</div></div></div></section>'
            f'<section class="section alt"><div class="wrap"><div class="section-head"><h2>Tin mới cập nhật</h2><a href="/tin-tuc/">Xem tất cả</a></div>'
            f'<div class="grid-4">{"".join(card(p) for p in POSTS[:4])}</div></div></section>')
    if len(latest) >= 3:  # fewer would leave the sidebar form towering over an almost empty column
        body += (f'<section class="section alt"><div class="wrap with-side"><div><div class="section-head"><h2>Bài viết mới</h2><a href="/tin-tuc/">Xem tất cả</a></div>'
                 f'<div class="stack">{"".join(card(p, "row") for p in latest)}</div></div>'
                 f'<aside class="sidebar">{side_boxes(exclude=[p["slug"] for p in POSTS[:10]]) if len(POSTS) > 10 else ""}{lead_form()}</aside></div></section>')
    for c in CATS:
        ps = [p for p in POSTS if p['category'] == c['slug']][:4]
        if not ps:
            continue
        rest = ''.join(card(p, 'row') for p in ps[1:])
        if len(ps) == 1:
            block = card(ps[0], 'row lg')
        elif len(ps) == 2:  # big card + a single row card would leave a hole under the row card
            block = f'<div class="cat-block">{card(ps[0])}{card(ps[1])}</div>'
        else:
            block = f'<div class="cat-block">{card(ps[0])}<div class="stack">{rest}</div></div>'
        body += (f'<section class="section"><div class="wrap"><div class="section-head"><h2>{e(c["name"])}</h2><a href="{cat_url(c)}">Xem tất cả</a></div>'
                 f'{block}</div></section>')
    pick = POSTS[::-1][:4]  # oldest first: surfaces posts the top of the page did not show
    body += (f'<section class="section"><div class="wrap"><div class="section-head"><h2>Có thể bạn quan tâm</h2><a href="/tin-tuc/">Xem tất cả</a></div>'
             f'<div class="grid-2">{"".join(card(p, "row") for p in pick)}</div></div></section>')
    faq, faq_schema = faq_html(S.get('faq', []))
    if faq:
        body += f'<section class="section alt"><div class="wrap">{faq}</div></section>'
    body += cta()
    schema = [{'@type': 'WebSite', '@id': BASE + '/#website', 'url': BASE + '/', 'name': NAME, 'publisher': {'@id': BASE + '/#org'}, 'inLanguage': 'vi'}]
    page('/', S['home_title'], S['home_description'], body, active='/', schema=schema + ([faq_schema] if faq_schema else []))


# ---------------------------------------------------------------- listings
def page_numbers(n, total):
    """Page numbers to show, WordPress-style: 1 … n-1 n n+1 … total (None = gap)."""
    keep = sorted({1, total, n - 1, n, n + 1} & set(range(1, total + 1)))
    out = []
    for i in keep:
        if out and i - out[-1] > 1:
            out.append(None)
        out.append(i)
    return out


def pager(base, n, total):
    """Numbered pagination with prev/next, same markup as WordPress paginate_links() so html2wp can map it 1:1."""
    if total < 2:
        return ''
    link = lambda i: base if i == 1 else f'{base}page/{i}/'
    items = [f'<a class="prev page-numbers" href="{link(n - 1)}" rel="prev">«<span> Trang trước</span></a>'] if n > 1 else []
    for i in page_numbers(n, total):
        if i is None:
            items.append('<span class="page-numbers dots">…</span>')
        elif i == n:
            items.append(f'<span aria-current="page" class="page-numbers current">{i}</span>')
        else:
            items.append(f'<a class="page-numbers" href="{link(i)}">{i}</a>')
    if n < total:
        items.append(f'<a class="next page-numbers" href="{link(n + 1)}" rel="next"><span>Trang sau </span>»</a>')
    return '<nav class="pagination" aria-label="Phân trang">' + ''.join(items) + '</nav>'


def search_text(p):
    t = ' '.join([p['title'], p['description'], CAT[p['category']]['name'], *p.get('tags', [])]).replace('đ', 'd').replace('Đ', 'D')
    return ''.join(ch for ch in unicodedata.normalize('NFD', t) if unicodedata.category(ch) != 'Mn').lower()


def build_listing(base, h1, intro, posts, crumbs, title, desc, active, search=False):
    """News, category, tag and search pages share this one layout: full-width list of large row cards."""
    chunks = [posts] if search else ([posts[i:i + PER_PAGE] for i in range(0, len(posts), PER_PAGE)] or [[]])
    for n, chunk in enumerate(chunks, 1):
        path = base if n == 1 else f'{base}page/{n}/'
        bc, bc_schema = breadcrumb(crumbs)
        suffix = f' – Trang {n}' if n > 1 else ''
        cards = [card(p, 'row lg', 'h2', i == 0 and n == 1) for i, p in enumerate(chunk)]
        if search:
            cards = [c.replace('<article ', f'<article data-q="{e(search_text(p))}" ', 1) for c, p in zip(cards, chunk)]
        grid = ''.join(cards) or '<p>Chưa có bài viết.</p>'
        head_extra = ('<form class="search" action="/tim-kiem/" role="search" style="margin-top:16px;max-width:560px"><input type="search" name="s" placeholder="Nhập từ khóa..." aria-label="Từ khóa">'
                      '<button class="btn" type="submit">Tìm</button></form><p class="list-status" data-search-status></p>') if search else ''
        body = (f'<div class="wrap">{bc}</div><section class="page-head"><div class="wrap"><h1>{e(h1)}{e(suffix)}</h1><p>{e(intro)}</p>{head_extra}</div></section>'
                f'<section class="section"><div class="wrap"><div class="list"{" data-search-list" if search else ""}>{grid}</div>{'<nav class="pagination" aria-label="Phân trang" data-search-pager></nav>' if search else pager(base, n, len(chunks))}</div></section>{cta()}')
        schema = [bc_schema, {'@type': 'SearchResultsPage' if search else 'CollectionPage', 'name': h1, 'url': BASE + path, 'isPartOf': {'@id': BASE + '/#website'}}]
        page(path, title + suffix, desc, body, active=active, schema=schema, index=not search)


# ---------------------------------------------------------------- article
def article_body(p):
    toc = []
    h = re.sub(r'<h1(\b[^>]*)>(.*?)</h1>', r'<h2\1>\2</h2>', p['content'], flags=re.S | re.I)

    def hid(m):
        tag, attrs, inner = m.group(1).lower(), m.group(2), m.group(3)
        found = re.search(r'\sid="([^"]+)"', attrs)
        i = found.group(1) if found else slugify(strip(inner))[:60]
        toc.append((tag, i, strip(inner)))
        return f'<{tag}{attrs if found else attrs + f" id={chr(34)}{i}{chr(34)}"}>{inner}</{tag}>'

    h = re.sub(r'<(h[23])(\b[^>]*)>(.*?)</\1>', hid, h, flags=re.S | re.I)

    def fix_img(m):
        t = m.group(0)
        add = ''
        if 'loading=' not in t:
            add += ' loading="lazy" decoding="async"'
        src = re.search(r'src="([^"]+)"', t)
        if 'width=' not in t and src and src.group(1).startswith('/'):
            wh = img_size(src.group(1))
            if wh:
                add += f' width="{wh[0]}" height="{wh[1]}"'
        return t.rstrip('/>').rstrip() + add + '>'

    h = re.sub(r'<img\b[^>]*>', fix_img, h)
    return h, toc


def build_post(p):
    c = CAT[p['category']]
    content, toc = article_body(p)
    words = len(strip(p['content']).split())
    minutes = max(1, round(words / 220))
    modified = p.get('modified', p['date'])
    author = S['author']
    bc, bc_schema = breadcrumb([(c['name'], cat_url(c)), (p['title'], None)])
    toc_html = ''
    if sum(t == 'h2' for t, _, _ in toc) >= 2:
        toc_html = '<nav class="toc" aria-label="Mục lục"><strong>Nội dung bài viết</strong><ol>' + ''.join(
            f'<li{" class=" + chr(34) + "sub" + chr(34) if t == "h3" else ""}><a href="#{i}">{e(x)}</a></li>' for t, i, x in toc) + '</ol></nav>'
    takeaways = ''
    if p.get('takeaways'):
        takeaways = '<aside class="takeaways"><h2>Tóm tắt nhanh</h2><ul>' + ''.join(f'<li>{e(x)}</li>' for x in p['takeaways']) + '</ul></aside>'
    faq, faq_schema = faq_html(p.get('faq', []))
    tags = ''.join(f'<a class="chip" href="{tag_url(t)}">#{e(t)}</a>' for t in p.get('tags', []))
    share_url = quote(BASE + post_url(p), safe='')
    related = [x for x in POSTS if x['category'] == p['category'] and x is not p]
    related += [x for x in POSTS if x is not p and x not in related]
    caption = f'<figcaption>{e(p["image_caption"])}</figcaption>' if p.get('image_caption') else ''
    initials = ''.join(w[0] for w in author['name'].split()[:2]).upper()
    body = (
        f'<div class="wrap">{bc}</div><div class="section" style="padding-top:20px"><div class="wrap with-side">'
        f'<article class="article"><a class="chip article-cat" href="{cat_url(c)}">{e(c["name"])}</a><h1>{e(p["title"])}</h1>'
        f'<div class="meta"><span>Tác giả: <a href="/gioi-thieu/#tac-gia" rel="author">{e(author["name"])}</a></span>'
        f'<span>Đăng: <time datetime="{iso(p["date"])}">{vn_date(p["date"])}</time></span>'
        + (f'<span>Cập nhật: <time datetime="{iso(modified)}">{vn_date(modified)}</time></span>' if modified != p['date'] else '')
        + f'<span>{minutes} phút đọc</span></div>'
        f'<p class="lead">{e(p["sapo"])}</p>{toc_html}'
        f'<figure class="article-figure">{img(p["image"], p["image_alt"], True)}{caption}</figure>'
        f'<div class="prose">{content}</div>{takeaways}{faq}'
        f'<div class="post-foot"><div class="chips">{tags}</div><div class="share"><span>Chia sẻ:</span>'
        f'<a class="btn btn-outline" href="https://www.facebook.com/sharer/sharer.php?u={share_url}" target="_blank" rel="noopener nofollow">Facebook</a>'
        f'<button class="btn btn-outline" type="button" data-copy>Sao chép link</button></div></div>'
        f'<section class="author-box"><div class="avatar" aria-hidden="true">{e(initials)}</div><div><strong>{e(author["name"])}</strong><p>{e(author["bio"])}</p></div></section>'
        f'</article><aside class="sidebar">{lead_form()}{side_boxes(exclude=[p["slug"]])}</aside></div></div>'
        f'<section class="section alt"><div class="wrap"><div class="section-head"><h2>Bài viết liên quan</h2><a href="{cat_url(c)}">Xem chuyên mục {e(c["name"])}</a></div>'
        f'<div class="grid-3">{"".join(card(x) for x in related[:3])}</div></div></section>{cta()}'
    )
    if LAYOUT in ('b', 'c', 'd', 'e'):  # head band, wide image, content + sticky table of contents (c: centred head, sidebar on the left)
        meta = (f'<div class="meta"><span>Tác giả: <a href="/gioi-thieu/#tac-gia" rel="author">{e(author["name"])}</a></span>'
                f'<span>Đăng: <time datetime="{iso(p["date"])}">{vn_date(p["date"])}</time></span>'
                + (f'<span>Cập nhật: <time datetime="{iso(modified)}">{vn_date(modified)}</time></span>' if modified != p['date'] else '')
                + f'<span>{minutes} phút đọc</span></div>')
        side_call = (f'<div class="box side-call"><h2 class="box-title">Tư vấn miễn phí</h2><p>{e(S.get("cta_text", S["slogan"]))}</p>'
                     f'<a class="btn" href="{tel(S["hotline"])}">{icon("phone")}{e(S["hotline"])}</a>'
                     + (f'<a class="btn btn-outline" href="{e(S["zalo"])}" target="_blank" rel="noopener">Nhắn Zalo</a>' if S.get('zalo') else '') + '</div>')
        side_toc = ('<div class="box toc-box"><h2 class="box-title">Nội dung bài viết</h2><ol>' + ''.join(
            f'<li{" class=" + chr(34) + "sub" + chr(34) if t == "h3" else ""}><a href="#{i}">{e(x)}</a></li>' for t, i, x in toc) + '</ol></div>') if toc else ''
        figure = f'<figure class="article-figure">{img(p["image"], p["image_alt"], True)}{caption}</figure>'
        lead_e = f'<p class="lead">{e(p["sapo"])}</p>' if LAYOUT == 'e' else ''
        head_text = f'{bc}<a class="card-cat" href="{cat_url(c)}">{e(c["name"])}</a><h1>{e(p["title"])}</h1><p class="lead">{e(p["sapo"])}</p>{meta}'
        head = (f'<section class="post-head post-split"><div class="wrap"><div>{head_text}</div>{figure}</div></section>' if LAYOUT == 'd'
                else f'<section class="post-head"><div class="wrap">{head_text}</div></section>')
        if LAYOUT == 'e':  # centred head with author line, wide image, sapo opens the article
            sub = (f'Đăng <time datetime="{iso(p["date"])}">{vn_date(p["date"])}</time>'
                   + (f' · Cập nhật <time datetime="{iso(modified)}">{vn_date(modified)}</time>' if modified != p['date'] else '') + f' · {minutes} phút đọc')
            head = (f'<div class="wrap">{bc}</div><section class="post-head-e"><div class="wrap"><a class="card-cat" href="{cat_url(c)}">{e(c["name"])}</a>'
                    f'<h1>{e(p["title"])}</h1><div class="byline"><span class="avatar" aria-hidden="true">{e(initials)}</span><div>'
                    f'<a href="/gioi-thieu/#tac-gia" rel="author">{e(author["name"])}</a><span>{sub}</span></div></div>{figure}</div></section>')
        body = (
            f'{head}'
            f'<div class="section post-body"><div class="wrap with-side"><article class="article">'
            f'{"" if LAYOUT in ("d", "e") else figure}{lead_e}'
            f'<div class="prose">{content}</div>{takeaways}{faq}'
            f'<div class="post-foot"><div class="chips">{tags}</div><div class="share"><span>Chia sẻ:</span>'
            f'<a class="btn btn-outline" href="https://www.facebook.com/sharer/sharer.php?u={share_url}" target="_blank" rel="noopener nofollow">Facebook</a>'
            f'<button class="btn btn-outline" type="button" data-copy>Sao chép link</button></div></div>'
            f'<section class="author-box"><div class="avatar" aria-hidden="true">{e(initials)}</div><div><strong>{e(author["name"])}</strong><p>{e(author["bio"])}</p></div></section>'
            f'</article><aside class="sidebar">{side_toc}{lead_form() if LAYOUT not in ("d", "e") else side_call}</aside></div></div>'
            f'<section class="section alt"><div class="wrap"><div class="section-head"><h2>Bài viết liên quan</h2><a href="{cat_url(c)}">Xem chuyên mục {e(c["name"])}</a></div>'
            f'<div class="grid-3">{"".join(card(x) for x in related[:3])}</div></div></section>{cta()}')
    if LAYOUT == 'f':  # one centred reading column, no sidebar; the call box closes the article
        zalo = f'<a class="btn btn-outline" href="{e(S["zalo"])}" target="_blank" rel="noopener">Nhắn Zalo</a>' if S.get('zalo') else ''
        body = (
            f'<section class="post-head-f"><div class="wrap"><div class="read-head">{bc}<a class="card-cat" href="{cat_url(c)}">{e(c["name"])}</a><h1>{e(p["title"])}</h1>'
            f'<div class="meta"><span>Tác giả: <a href="/gioi-thieu/#tac-gia" rel="author">{e(author["name"])}</a></span>'
            f'<span>Đăng: <time datetime="{iso(p["date"])}">{vn_date(p["date"])}</time></span>'
            + (f'<span>Cập nhật: <time datetime="{iso(modified)}">{vn_date(modified)}</time></span>' if modified != p['date'] else '')
            + f'<span>{minutes} phút đọc</span></div><p class="lead">{e(p["sapo"])}</p></div></div></section>'
            f'<div class="section post-body"><div class="wrap with-side"><article class="article">'
            f'<figure class="article-figure">{img(p["image"], p["image_alt"], True)}{caption}</figure>{toc_html}'
            f'<div class="prose">{content}</div>{takeaways}{faq}'
            f'<div class="post-foot"><div class="chips">{tags}</div><div class="share"><span>Chia sẻ:</span>'
            f'<a class="btn btn-outline" href="https://www.facebook.com/sharer/sharer.php?u={share_url}" target="_blank" rel="noopener nofollow">Facebook</a>'
            f'<button class="btn btn-outline" type="button" data-copy>Sao chép link</button></div></div>'
            f'<section class="author-box"><div class="avatar" aria-hidden="true">{e(initials)}</div><div><strong>{e(author["name"])}</strong><p>{e(author["bio"])}</p></div></section>'
            f'<aside class="call-f"><div><h2>{e(S.get("cta_title", "Cần tư vấn thêm?"))}</h2><p>{e(S.get("cta_text", S["slogan"]))}</p></div>'
            f'<div class="actions"><a class="btn" href="{tel(S["hotline"])}">{icon("phone")}Gọi {e(S["hotline"])}</a>{zalo}</div></aside>'
            f'</article><aside class="sidebar side-f">{side_fees()}{side_boxes(exclude=[p["slug"]])}{lead_form()}</aside></div></div>'
            f'<section class="section alt"><div class="wrap"><div class="section-head"><h2>Bài viết liên quan</h2><a href="{cat_url(c)}">Xem chuyên mục {e(c["name"])}</a></div>'
            f'<div class="grid-3">{"".join(card(x) for x in related[:3])}</div></div></section>{cta()}')
    url = BASE + post_url(p)
    schema = [bc_schema, {
        '@type': 'BlogPosting', '@id': url + '#article', 'headline': p['title'], 'description': p['description'],
        'image': {'@type': 'ImageObject', 'url': BASE + p['image'], **dict(zip(('width', 'height'), img_size(p['image']) or ()))},
        'datePublished': iso(p['date']), 'dateModified': iso(modified), 'inLanguage': 'vi', 'wordCount': words,
        'articleSection': c['name'], 'keywords': ', '.join(p.get('tags', [])),
        'author': {'@type': 'Person', 'name': author['name'], 'url': BASE + '/gioi-thieu/#tac-gia'},
        'publisher': {'@id': BASE + '/#org'}, 'mainEntityOfPage': url,
    }] + ([faq_schema] if faq_schema else [])
    meta = (f'<meta property="article:published_time" content="{iso(p["date"])}">\n<meta property="article:modified_time" content="{iso(modified)}">\n'
            f'<meta property="article:section" content="{e(c["name"])}">\n' + ''.join(f'<meta property="article:tag" content="{e(t)}">\n' for t in p.get('tags', [])))
    title = p.get('seo_title') or p['title']
    page(post_url(p), title if len(title) > 50 else f'{title} | {NAME}', p['description'], body,
         active=cat_url(c), og_type='article', image=p['image'], schema=schema, extra_meta=meta)


# ---------------------------------------------------------------- static pages
def build_about():
    bc, bc_schema = breadcrumb([('Giới thiệu', None)])
    a = S['author']
    body = (f'<div class="wrap">{bc}</div><section class="page-head"><div class="wrap"><h1>{e(S["about_h1"])}</h1></div></section>'
            f'<section class="section" style="padding-top:20px"><div class="wrap with-side"><div class="prose" style="margin-top:0">{S["about_html"]}'
            f'<h2 id="tac-gia">Tác giả & ban biên tập</h2><p><strong>{e(a["name"])}</strong> – {e(a["bio"])}</p></div>'
            f'<aside class="sidebar">{lead_form()}{side_boxes()}</aside></div></section>{cta()}')
    page('/gioi-thieu/', S.get('about_title', f'Giới thiệu | {NAME}'), S['about_description'], body, active='/gioi-thieu/',
         schema=[bc_schema, {'@type': 'AboutPage', 'name': S['about_h1'], 'url': BASE + '/gioi-thieu/'}])


def build_contact():
    bc, bc_schema = breadcrumb([('Liên hệ', None)])
    hq = ADDR[0]
    q = quote(hq.get('map_query') or hq['text'])
    # one box per address + a phones/email box, laid out in a 3-column grid so no column runs longer than another
    boxes = ''.join(
        f'<div class="box"><div class="addr">{icon("pin")}<div><strong>{e(a["label"])}</strong>{e(a["text"])}'
        + (f'<br><a href="{e(a["map"])}" target="_blank" rel="noopener">Chỉ đường</a>' if a.get('map') else '') + '</div></div></div>' for a in ADDR)
    phones = ''.join(f'<p>{e(x["label"])}: <a href="{tel(x["number"])}"><strong>{e(x["number"])}</strong></a></p>' for x in S.get('extra_phones', []))
    boxes += (f'<div class="box"><h2 class="box-title">Hotline & email</h2><p><a class="btn" href="{tel(S["hotline"])}">{icon("phone")}Hotline {e(S["hotline"])}</a></p>'
              f'{phones}<p>{icon("mail")} <a href="mailto:{e(S["email"])}">{e(S["email"])}</a></p></div>')
    if LAYOUT == 'e':  # colour panel + form, then numbered office list beside the map
        extra = ''.join(f'<li><span>{e(x["label"])}</span><a href="{tel(x["number"])}">{e(x["number"])}</a></li>' for x in S.get('extra_phones', []))
        zalo = f'<li><span>Zalo</span><a href="{e(S["zalo"])}" target="_blank" rel="noopener">Nhắn Zalo {e(S["hotline"])}</a></li>' if S.get('zalo') else ''
        offices = ''.join(f'<li><span class="num">{i:02d}</span><div><strong>{e(a["label"])}</strong>{e(a["text"])}'
                          + (f'<a href="{e(a["map"])}" target="_blank" rel="noopener">Chỉ đường</a>' if a.get('map') else '') + '</div></li>' for i, a in enumerate(ADDR, 1))
        body = (f'<div class="wrap">{bc}</div><section class="page-head"><div class="wrap"><h1>{e(S.get("contact_h1", "Liên hệ"))}</h1><p>{e(S["contact_intro"])}</p></div></section>'
                f'<section class="section" style="padding-top:20px"><div class="wrap"><div class="contact-e">'
                f'<div class="contact-panel"><h2>Gọi hoặc nhắn cho chúng tôi</h2><a class="cp-hotline" href="{tel(S["hotline"])}">{icon("phone")}{e(S["hotline"])}</a>'
                f'<ul><li><span>Email</span><a href="mailto:{e(S["email"])}">{e(S["email"])}</a></li>{extra}{zalo}</ul></div>'
                f'{lead_form("Gửi yêu cầu tư vấn")}</div>'
                f'<div class="office-e"><div class="box"><h2 class="box-title">{len(ADDR)} văn phòng tuyển sinh</h2><ol class="office-list">{offices}</ol></div>'
                f'<iframe class="map" title="Bản đồ {e(hq["label"])}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q={q}&amp;output=embed"></iframe></div>'
                f'</div></section>{cta()}')
        return page('/lien-he/', S.get('contact_title', f'Liên hệ | {NAME}'), S['contact_description'], body, active='/lien-he/',
                    schema=[bc_schema, {'@type': 'ContactPage', 'name': 'Liên hệ', 'url': BASE + '/lien-he/'}])
    body = (f'<div class="wrap">{bc}</div><section class="page-head"><div class="wrap"><h1>{e(S.get("contact_h1", "Liên hệ"))}</h1><p>{e(S["contact_intro"])}</p></div></section>'
            f'<section class="section" style="padding-top:20px"><div class="wrap"><div class="addr-grid">{boxes}</div>'
            f'<div class="contact-grid"><iframe class="map" title="Bản đồ {e(hq["label"])}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q={q}&amp;output=embed"></iframe>'
            f'{lead_form("Gửi yêu cầu tư vấn")}</div></div></section>{cta()}')
    page('/lien-he/', S.get('contact_title', f'Liên hệ | {NAME}'), S['contact_description'], body, active='/lien-he/',
         schema=[bc_schema, {'@type': 'ContactPage', 'name': 'Liên hệ', 'url': BASE + '/lien-he/'}])


def build_404():
    body = ('<section class="notfound"><div class="wrap"><h1>Không tìm thấy trang</h1><p>Trang bạn tìm không tồn tại hoặc đã được chuyển. Hãy thử tìm bài viết hoặc xem các bài mới.</p>'
            '<form class="search" action="/tim-kiem/" role="search"><input type="search" name="s" placeholder="Tìm bài viết..." aria-label="Tìm bài viết"><button class="btn" type="submit">Tìm</button></form></div></section>'
            f'<section class="section"><div class="wrap"><div class="section-head"><h2>Bài viết mới</h2><a href="/tin-tuc/">Xem tất cả</a></div><div class="grid-3">{"".join(card(p) for p in POSTS[:3])}</div></div></section>')
    page('/404.html', f'Không tìm thấy trang | {NAME}', 'Trang bạn tìm không tồn tại.', body, index=False)


# ---------------------------------------------------------------- assets, sitemap
def build_assets():
    css = open(os.path.join(SKILL, 'assets', 'style.css'), encoding='utf-8').read()
    pr = S['primary']
    for k, v in {'--primary': pr, '--primary-dark': mix(pr, (0, 0, 0), .18), '--tint': mix(pr, (255, 255, 255), .92),
                 '--font': f'"{S["font"]}", system-ui, -apple-system, "Segoe UI", sans-serif'}.items():
        css = re.sub(rf'({re.escape(k)}:\s*)[^;]+;', lambda m: m.group(1) + v + ';', css, count=1)
    write('/assets/css/style.css', css)
    write('/assets/js/main.js', open(os.path.join(SKILL, 'assets', 'main.js'), encoding='utf-8').read())


def build_sitemap():
    today = date.today().isoformat()
    urls = ''.join(f'<url><loc>{e(u)}</loc><lastmod>{m.group(1) if m else today}</lastmod></url>\n' for u, m in SITEMAP)
    write('/sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    write('/robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n')


build_assets()
build_home()
build_listing('/tin-tuc/', S.get('news_h1', 'Tin tức'), S.get('news_intro', S['description']), POSTS, [('Tin tức', None)],
              S.get('news_title', f'Tin tức | {NAME}'), S.get('news_description', S['description']), '')
for c in CATS:
    build_listing(cat_url(c), c['name'], c['description'], [p for p in POSTS if p['category'] == c['slug']], [(c['name'], None)],
                  c.get('seo_title') or f'{c["name"]} | {NAME}', c.get('seo_description') or c['description'][:158], cat_url(c))
for p in POSTS:
    build_post(p)
for t, ps in TAGS.items():
    build_listing(tag_url(t), f'Thẻ: {t}', f'Các bài viết được gắn thẻ “{t}” trên {NAME}.', ps, [('Thẻ: ' + t, None)],
                  f'{t[:1].upper() + t[1:]} – bài viết liên quan | {NAME}'[:70],
                  f'Tổng hợp bài viết về {t}: kinh nghiệm, học phí, sân tập, lịch học và thi sát hạch, cập nhật thường xuyên trên {NAME}.', '')
build_listing('/tim-kiem/', 'Tìm kiếm bài viết', 'Nhập từ khóa để tìm trong toàn bộ bài viết của trang.', POSTS, [('Tìm kiếm', None)],
              f'Tìm kiếm | {NAME}', f'Tìm kiếm bài viết trên {NAME}.', '', search=True)
build_about()
build_contact()
build_404()
build_sitemap()
print(f'built {len(SITEMAP)} pages + 404 into {ROOT}')
