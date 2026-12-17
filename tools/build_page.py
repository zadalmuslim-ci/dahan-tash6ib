# -*- coding: utf-8 -*-
"""Render one article page into the site, plus index and sitemap updates.

House rules live here so the generator cannot drift from the site:
  paint 10 m2 per litre per coat (8 rough, 12 smooth), sealer 10, putty 27.5 m2 per 25 kg bag,
  paint area = flat floor area x 3.
"""
import os
import re

SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAIL = ('mailto:dahantash6ib@atomicmail.ai?subject='
        '%D8%B7%D9%84%D8%A8%20%D8%AD%D8%B3%D8%A7%D8%A8%20%D8%B4%D9%82%D8%A9')
import seo
BASE = seo.BASE

HEAD = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0b4c43">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230f6b5f'/%3E%3Ccircle cx='22' cy='22' r='8' fill='%23f2e8d7'/%3E%3Ccircle cx='42' cy='24' r='8' fill='%23cf5228'/%3E%3Ccircle cx='24' cy='43' r='8' fill='%23e8c05a'/%3E%3Ccircle cx='43' cy='44' r='8' fill='%23fbf7f0'/%3E%3C/svg%3E">
<link rel="stylesheet" href="assets/style.css">
</head>
<body>

<header class="site-head">
  <div class="wrap">
    <a class="brand" href="index.html"><svg class="brand-mark" viewBox="0 0 32 32" width="24" height="24" aria-hidden="true" focusable="false"><rect width="32" height="32" rx="8" fill="#0f6b5f"/><circle cx="11" cy="11" r="4" fill="#f2e8d7"/><circle cx="21" cy="12" r="4" fill="#cf5228"/><circle cx="12" cy="21" r="4" fill="#e8c05a"/><circle cx="21" cy="22" r="4" fill="#fbf7f0"/></svg><span>حاسبة الدهان والتشطيب</span></a>
    <nav class="nav-chips" aria-label="أقسام الموقع">
      <a href="hasba-dahan.html">كمية الدهان</a>
      <a href="hasba-taklifa.html">تكلفة التشطيب</a>
      <a href="moqarana.html">أنواع الدهان</a>
      <a href="as-ar.html">دليل الأسعار</a>
      <a href="khidma.html">اطلب خدمة</a>
      <a href="services.html">الخدمات</a>
    </nav>
  </div>
</header>
<div class="wa-bar"><a href="https://wa.me/201006950062?text=%D8%B9%D8%A7%D9%8A%D8%B2%20%D8%AD%D8%B3%D8%A7%D8%A8%20%D8%AF%D9%87%D8%A7%D9%86%20%D8%B4%D9%82%D8%AA%D9%8A" rel="noopener"><svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18a8 8 0 0 1-4.1-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8 8 0 1 1 12 20zm4.5-5.8c-.2-.1-1.4-.7-1.6-.8-.2-.1-.4-.1-.5.1l-.7.9c-.1.2-.3.2-.5.1a6.5 6.5 0 0 1-3.2-2.8c-.1-.2 0-.4.1-.5l.6-.7c.1-.2.1-.3 0-.5l-.7-1.6c-.1-.3-.3-.3-.5-.3h-.5c-.2 0-.5.1-.7.4-.3.3-.9 1-.9 2.3 0 1.3 1 2.6 1.1 2.8.1.2 1.9 3 4.6 4.1 2.2.9 2.7.7 3.2.7.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2 0-.1-.2-.2-.4-.3z"/></svg>اطلب على واتساب: 01006950062</a></div>


<main class="wrap">
  <section class="hero">
    <span class="kicker">{kicker}</span>
    <h1>{h1}</h1>
    <p>{lede}</p>
  </section>
{body}
  <section class="cta">
    <h2>{cta_h}</h2>
    <p>{cta_p}</p>
    <p class="price">٣٠٠ جنيه — جدول كميات وتكلفة مكتوب لشقتك، بيوصلك على الإيميل خلال ٢٤ ساعة</p>
    <a class="btn btn-accent" href="{mail}">ابعت طلبك على الإيميل: dahantash6ib@atomicmail.ai</a>
    <a class="btn btn-ghost" href="tel:01006950062">أو اتصل / واتساب: 01006950062</a>
    <button class="btn btn-ghost" type="button" data-copy="01006950062">انسخ رقم فودافون كاش</button>
    <a class="btn btn-wa" href="https://wa.me/201006950062?text=%D8%B9%D8%A7%D9%8A%D8%B2%20%D8%AD%D8%B3%D8%A7%D8%A8%20%D8%AF%D9%87%D8%A7%D9%86%20%D8%B4%D9%82%D8%AA%D9%8A" rel="noopener">اطلب على واتساب: 01006950062</a>
    <p class="fine">الدفع فودافون كاش على <strong>01006950062</strong> بعد تأكيد السعر على الإيميل.</p>
  </section>
</main>

<div class="sticky-cta">
  <div class="who">اطلب حساب شقتك<b>dahantash6ib@atomicmail.ai</b></div>
  <a class="btn btn-accent" href="khidma.html">اطلب</a>
</div>

<footer>
  <div class="wrap">
    <p><a href="index.html">الرئيسية</a> · <a href="hasba-dahan.html">حاسبة الكمية</a> · <a href="hasba-taklifa.html">تكلفة التشطيب</a> · <a href="moqarana.html">أنواع الدهان</a> · <a href="as-ar.html">الأسعار</a> · <a href="khidma.html">اطلب خدمة</a> · <a href="les-el-mahal.html">للمحلات والمقاولين</a></p>
    <p>أرقام تقديرية للسوق المصري، بتختلف حسب المحافظة والموسم — ديسمبر ٢٠٢٦.</p>
  </div>
</footer>

<script src="assets/app.js" defer></script>
</body>
</html>
"""


def _sec(s):
    out = ['  <section class="card">']
    if s.get('h'):
        out.append('    <h2 class="sec" style="margin-top:0">%s</h2>' % s['h'])
    for p in s.get('p', []):
        out.append('    <p>%s</p>' % p)
    if s.get('ul'):
        out.append('    <ul>')
        out.extend('      <li>%s</li>' % li for li in s['ul'])
        out.append('    </ul>')
    if s.get('ol'):
        out.append('    <ol>')
        out.extend('      <li>%s</li>' % li for li in s['ol'])
        out.append('    </ol>')
    if s.get('table'):
        t = s['table']
        out.append('    <div class="scroll">\n      <table>\n        <thead><tr>' +
                   ''.join('<th>%s</th>' % h for h in t['head']) + '</tr></thead>\n        <tbody>')
        for row in t['rows']:
            out.append('          <tr>' + ''.join('<td>%s</td>' % c for c in row) + '</tr>')
        out.append('        </tbody>\n      </table>\n    </div>')
    if s.get('note'):
        out.append('    <p class="note">%s</p>' % s['note'])
    out.append('  </section>\n')
    return '\n'.join(out)


def render_page(t):
    body = '\n'.join(_sec(s) for s in t['sections'])
    html = HEAD.format(title=t['title'], desc=t['desc'], kicker=t['kicker'], h1=t['h1'],
                       lede=t['lede'], body=body, cta_h=t['cta_h'], cta_p=t['cta_p'], mail=MAIL)
    path = os.path.join(SITE, t['slug'] + '.html')
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(html)
    return path


def update_index(slug, title):
    p = os.path.join(SITE, 'index.html')
    s = open(p, encoding='utf-8').read()
    if 'href="%s.html"' % slug in s:
        return False
    card = '      <a class="tool-card" href="%s.html"><strong>%s</strong></a>\n' % (slug, title)
    marker = '    </div>\n  </section>\n\n  <section class="cta">'
    s = s.replace(marker, card + marker, 1)
    open(p, 'w', encoding='utf-8').write(s)
    return True


def update_sitemap(slug=None):
    """The sitemap is regenerated from the pages on disk, so it can never
    drift from what is actually published."""
    seo.write_sitemap()
    seo.write_robots()
    seo.add_canonicals()
    return True


def slug_exists(slug):
    return os.path.exists(os.path.join(SITE, slug + '.html'))


def index_has(title):
    p = os.path.join(SITE, 'index.html')
    s = open(p, encoding='utf-8').read()
    return title.strip() in s
