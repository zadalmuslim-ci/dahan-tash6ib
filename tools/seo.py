# -*- coding: utf-8 -*-
"""One address for the site, and everything that has to agree with it.

The site lives on Cloudflare Pages. Every page carries a canonical pointing
there, the sitemap lists every real page, and robots.txt points at the sitemap.
Run this after any page is rendered; it is idempotent.
"""
import os
import re

BASE = 'https://dahan-tash6ib.pages.dev/'

# Search Console and Bing Webmaster verification. Empty means not verified yet;
# fill the content string in and every page carries the tag on the next run.
VERIFY = {'google': '', 'bing': ''}
VERIFY_TAG = {'google': 'google-site-verification', 'bing': 'msvalidate.01'}
SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Priority by role, so a calculator outranks a city page in the sitemap.
HIGH = {'index': '1.0', 'hasba-dahan': '0.9', 'hasba-taklifa': '0.9',
        'as-ar': '0.8', 'moqarana': '0.8', 'khidma': '0.8', 'les-el-mahal': '0.7'}


def url_of(name):
    """The address Cloudflare Pages actually serves: no .html, and / for index.
    A .html address answers with a 308 redirect, so it is not the canonical."""
    if name == 'index.html':
        return ''
    return name[:-5] if name.endswith('.html') else name


def _pages():
    out = []
    for name in sorted(os.listdir(SITE)):
        if name.endswith('.html') and name != '404.html':
            out.append(name)
    return out


def _city_slugs():
    import json
    try:
        return {c['slug'] for c in json.load(open(os.path.join(SITE, 'cities.json'), encoding='utf-8'))}
    except Exception:
        return set()


def priority(name):
    stem = name[:-5]
    if stem in HIGH:
        return HIGH[stem]
    if stem in _city_slugs():
        return '0.6'
    return '0.7'


def add_verification():
    added = 0
    for key, content in VERIFY.items():
        if not content:
            continue
        tag = '<meta name="%s" content="%s">' % (VERIFY_TAG[key], content)
        for name in _pages():
            p = os.path.join(SITE, name)
            s = open(p, encoding='utf-8').read()
            if tag in s:
                continue
            s = re.sub(r'<meta name="%s"[^>]*>\n?' % VERIFY_TAG[key], '', s)
            s = s.replace('</head>', tag + '\n</head>', 1)
            open(p, 'w', encoding='utf-8').write(s)
            added += 1
    return added


def add_canonicals():
    """Give every page a canonical for the live address, exactly once."""
    changed = 0
    for name in _pages():
        p = os.path.join(SITE, name)
        s = open(p, encoding='utf-8').read()
        want = '<link rel="canonical" href="%s%s">' % (BASE, url_of(name))
        if want in s:
            continue
        s = re.sub(r'<link rel="canonical"[^>]*>\n?', '', s)
        s = re.sub(r'<meta name="theme-color"[^>]*>\n', lambda m: m.group(0) + want + '\n', s, count=1)
        if want not in s:
            s = s.replace('</head>', want + '\n</head>', 1)
        open(p, 'w', encoding='utf-8').write(s)
        changed += 1
    return changed


def write_sitemap():
    rows = []
    for name in _pages():
        loc = BASE + url_of(name)
        rows.append('  <url><loc>%s</loc><priority>%s</priority></url>' % (loc, priority(name)))
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + '\n'.join(rows) + '\n</urlset>\n')
    open(os.path.join(SITE, 'sitemap.xml'), 'w', encoding='utf-8').write(xml)
    return len(rows)


def write_robots():
    txt = 'User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n' % BASE
    open(os.path.join(SITE, 'robots.txt'), 'w', encoding='utf-8').write(txt)


def apply():
    add_verification()
    c = add_canonicals()
    n = write_sitemap()
    write_robots()
    return c, n


if __name__ == '__main__':
    print('canonicals added: %d, urls in sitemap: %d' % apply())
