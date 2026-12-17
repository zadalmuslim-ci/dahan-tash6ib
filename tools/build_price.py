# -*- coding: utf-8 -*-
"""The second page type: the price page for the biggest cities.

Same city data, different question. The city page answers "how do I paint here";
this one answers "what does a metre of painting cost here", which is the query
people actually type. Every figure below is one of the published figures from
/as-ar (with its source and date), or the house rules. No totals are computed on
the page: totals depend on the flat, so they belong in the calculator.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_page as bp
import build_city as bc
import cities_data as cd
import seo

QUEUE = os.path.join(bp.SITE, 'price-queue.json')

BIG20 = ['dahan-el-qahira', 'dahan-el-giza', 'dahan-el-iskandariya', 'dahan-el-mansoura',
         'dahan-el-mahalla', 'dahan-tanta', 'dahan-asyut', 'dahan-el-zagazig',
         'dahan-el-ismailia', 'dahan-borsaid', 'dahan-el-suwais', 'dahan-el-minya',
         'dahan-sohag', 'dahan-luxor', 'dahan-aswan', 'dahan-el-fayoum', 'dahan-bani-sueif',
         'dahan-shibin-el-kom', 'dahan-damanhour', 'dahan-el-ghardaqa']

LABOUR = [
    ('تجهيز الحوائط بالمعجون', '٤٠ إلى ٩٠ ج / م²', 'بيتحدد حسب حالة الحوائط وعدد الأوجه'),
    ('دهان حوائط فقط (تجديد سليم)', '٣٠ إلى ٥٥ ج / م²', 'تقدير من مقارنة عروض السوق'),
    ('معجون + دهان كامل', '٦٥ إلى ١١٠ ج / م²', 'تقدير من مقارنة عروض السوق'),
    ('دهان غرفة بالبلاستيك', '٦٠٠ إلى ١٥٠٠ ج', 'غرفة متوسطة، خامات على العميل'),
]

MATERIALS = [
    ('فينوماستيك Stunning (جوتن) ٩ لتر', '٢٤٠٠ إلى ٢٦٠٠', 'الطريق — نوفمبر ٢٠٢٦'),
    ('فينوماستيك حرير / نصف لامع (جوتن) ٩ لتر', '١٩٠٠ إلى ٢١٥٠', 'شبابيك — أبريل ٢٠٢٦'),
    ('سايبس ٧٠٠ (بلاستيك ممتاز) ٩ لتر', '١٤٥٠', 'شبابيك — أبريل ٢٠٢٦'),
    ('سايبس ٢٠٠٠ (اقتصادي) ٩ لتر', '٨٥٠', 'شبابيك — أبريل ٢٠٢٦'),
    ('GLC داي تون ٧٠٧٠ ٩ لتر', '١٣٥٠', 'شبابيك — أبريل ٢٠٢٦'),
    ('جوتن سيلر برايمر (PVA) ٩ لتر', '٥٢٥', 'شعبان ستورز — إعلان سعر'),
    ('معجون أكريليك شيكارة ٢٥ كجم', '٢٨٠ إلى ٤٥٠', 'شبابيك أبريل ٢٠٢٦ + السوق'),
]


def slug_for(city):
    return 'as-ar-' + city['slug'][len('dahan-'):]


def rows(items, headers):
    out = ['      <table>', '        <thead><tr>' + ''.join('<th>%s</th>' % h for h in headers) + '</tr></thead>', '        <tbody>']
    for it in items:
        out.append('          <tr>' + ''.join('<td>%s</td>' % x for x in it) + '</tr>')
    out.append('        </tbody>')
    out.append('      </table>')
    return '\n'.join(out)


def page(c):
    g = cd.GOVS[c['gov']]
    name, band = c['name'], bc.BANDS[g['band']]
    qa = [
        ('سعر متر النقاشة في %s كام؟' % name,
         'مصنعية المتر في %s %s مقارنةً بمتوسط السوق. الدهان لوحده من ٣٠ لـ ٥٥ جنيه للمتر، '
         'تجهيز بالمعجون من ٤٠ لـ ٩٠، ومعجون مع دهان كامل من ٦٥ لـ ١١٠ جنيه للمتر — للمتر من مساحة الشقة ومن غير خامات. '
         '<a href="hasba-taklifa.html">احسبها على مساحتك</a>.' % (name, band)),
        ('الدهان في %s أغلى من القاهرة ليه؟' % name,
         '%s وكمان القرب من البحر أو المصانع بيغيّر نوع الدهان المطلوب، والدهان المقاوم أغلى من العادي. '
         'السعر مش في المصنعية بس، الخامات بتفرق أكتر.' % g['climate']),
        ('أوفر دهان إيه في %s؟' % name,
         'الأوفر مش أرخص بستلة، الأوفر هو اللي بيفرد أكتر: منتج بيفرد ١٢ متر للتر أوفر من اللي بيفرد ٨ '
         'حتى لو سعره أعلى ٢٠٪. قارن سعر اللتر مش سعر البستلة. '
         '<a href="hasba-dahan.html">الحاسبة بتقولك كام لتر تحتاج</a>.'),
        ('أجيب سيلر ولا أدهن على طول؟',
         'السيلر أرخص بند في الشغل وأكتر بند بيتشال «توفير». من غيره الدهان بيتشرب في المحارة وبتشتري لترات أكتر، '
         'فالتوفير بيقلب خسارة. في %s الحاجة للسيلر أعلى: %s' % (name, g['paint'])),
    ]
    qa_html = []
    for q, a in qa:
        qa_html.append('    <p class="q"><strong>%s</strong></p>' % q)
        qa_html.append('    <p class="a">%s</p>' % a)

    body = """
  <section class="card">
    <h2 class="sec" style="margin-top:0">مصنعية النقاشة في %(name)s</h2>
    <p>دي أسعار المصنعية من غير خامات، لأن الخامات بتختلف حسب الماركة اللي تختارها. الأرقام من دليل أسعار الخدمات المنزلية المصري (تحديث يوليو ٢٠٢٦) ومقارنة عروض السوق، ومش تسعيرة رسمية.</p>
    <div class="scroll">
%(labour)s
    </div>
    <p class="note">مصنعية %(name)s %(band)s مقارنةً بمتوسط السوق المصري.</p>
  </section>

  <section class="card">
    <h2 class="sec" style="margin-top:0">أسعار الخامات — نفس الأسعار في كل محافظة</h2>
    <p>الخامات سعرها واحد تقريبًا في كل مصر، اللي بيتغير هو المصنعية والنقل. الجدول ده أسعار منشورة، وكل صف جنبه مصدره وتاريخه.</p>
    <div class="scroll">
%(materials)s
    </div>
    <p class="note">أسعار أبريل ٢٠٢٦ غالبًا أقل من سعر النهاردة، لأن المصانع طبّقت زيادات بعدها. خدها كأرضية مقارنة واسأل على السعر الحالي في المحل.</p>
    <p><a href="as-ar.html">دليل الأسعار الكامل بالمصادر</a></p>
  </section>

  <section class="card">
    <h2 class="sec" style="margin-top:0">إيه اللي بيغيّر السعر في %(name)s</h2>
    <p>%(note)s</p>
    <p>%(climate)s</p>
    <p>%(paint)s</p>
  </section>

  <section class="card">
    <h2 class="sec" style="margin-top:0">إزاي تعرف إن العرض عادل؟</h2>
    <ul>
      <li>حوّل السعر للتر: بستلة ٩ لتر بـ ١٨٠٠ جنيه = ٢٠٠ جنيه للتر. قارن باللتر مش بالبستلة.</li>
      <li>اسأل عن الفرد: المنتج اللي بيفرد ١٢ متر للتر أوفر من اللي بيفرد ٨.</li>
      <li>افصل الخامات عن المصنعية، واطلب سعر كل بند لوحده.</li>
      <li>اتفق على المساحة كتابةً: مساحة الحوائط والسقف وعدد الوجوه والبنود الداخلة.</li>
    </ul>
  </section>

  <section class="card">
    <h2 class="sec" style="margin-top:0">أسئلة عن السعر في %(name)s</h2>
%(qa)s
  </section>

  <section class="card">
    <h2 class="sec" style="margin-top:0">احسب على مساحتك</h2>
    <p>السعر النهائي بيعتمد على مساحة شقتك وحالة الحوائط وعدد الوجوه. الحاسبة بتطلع الكمية والتكلفة على مساحتك إنت، مش على متوسط.</p>
    <a class="btn btn-teal" href="hasba-taklifa.html">احسب تكلفة شقتك</a>
    <p>%(citylink)s · <a href="mudon.html">كل المدن</a></p>
  </section>
""" % dict(name=name, band=band, labour=rows(LABOUR, ['البند', 'السعر التقريبي', 'ملاحظة']),
           materials=rows(MATERIALS, ['المنتج', 'السعر (جنيه)', 'المصدر']),
           note=c['note'], climate=g['climate'], paint=g['paint'],
           qa='\n'.join(qa_html),
           citylink=('<a href="%s.html">دهان وتشطيب في %s — الصفحة الكاملة</a>' % (c['slug'], name)
                     if os.path.exists(os.path.join(bp.SITE, c['slug'] + '.html'))
                     else '<a href="mudon.html">دهان وتشطيب في باقي المدن</a>'))

    html = bp.HEAD.format(
        title='سعر متر الدهان والتشطيب في %s — ٢٠٢٦' % name,
        desc='أسعار مصنعية النقاشة والخامات في %s، بمصادر وتواريخ، وإيه اللي بيغيّر السعر فيها.' % name,
        kicker='محافظة %s' % g['name'], h1='سعر متر الدهان والتشطيب في %s' % name,
        lede='الأرقام هنا هي نفس الأرقام المنشورة في دليل الأسعار، بس متحطّة في سياق %s: مصنعية المدينة، والخامات، وإيه اللي بيخلي العرض غالي أو رخيص.' % name,
        body=body, cta_h='عايز جدول كميات وتكلفة لشقتك في %s؟' % name,
        cta_p='ابعت المساحة وارتفاع الحوائط وقول إنك في %s، وتستلم جدول مكتوب بالسعر والكمية على الإيميل.' % name,
        mail=bp.MAIL)
    open(os.path.join(bp.SITE, slug_for(c) + '.html'), 'w', encoding='utf-8').write(html)
    return slug_for(c)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--batch', type=int, default=0)
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    # The city set comes first: while cities are still waiting, price pages wait.
    cq = os.path.join(bp.SITE, 'city-queue.json')
    if os.path.exists(cq) and not a.force:
        cqj = json.load(open(cq, encoding='utf-8'))
        if any(e['status'] != 'done' for e in cqj['cities']):
            print('city pages still pending: price pages wait their turn')
            return 0
    by_slug = {c['slug']: c for c in cd.CITIES}
    if os.path.exists(QUEUE):
        q = json.load(open(QUEUE, encoding='utf-8'))
    else:
        q = {'cities': [{'slug': s, 'status': 'pending'} for s in BIG20]}
    for e in q['cities']:
        if os.path.exists(os.path.join(bp.SITE, 'as-ar-' + e['slug'][len('dahan-'):] + '.html')):
            e['status'] = 'done'
    pending = [e for e in q['cities'] if e['status'] != 'done']
    limit = len(pending) if a.all else (a.batch or 1)
    made = []
    for e in pending[:limit]:
        c = by_slug.get(e['slug'])
        if not c:
            continue
        made.append(page(c))
        e['status'] = 'done'
    if made:
        bp.update_sitemap()
        json.dump(q, open(QUEUE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('price pages this run: %d %s' % (len(made), made))
    print('price pages done: %d of %d' % (sum(1 for e in q['cities'] if e['status'] == 'done'), len(q['cities'])))
    return 0


if __name__ == '__main__':
    sys.exit(main())
