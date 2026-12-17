# -*- coding: utf-8 -*-
"""City pages: same house rules, but the local substance must be real.

Every page is built from two layers (see cities_data.py): the governorate's own
climate, housing stock, price band and right paint, plus a line that is true of
that city and no other. A city with no line of its own is refused here, so a
page can never differ from its neighbour by the name alone.

Usage:
  python3 tools/build_city.py --batch 10     render the next 10 pending cities
  python3 tools/build_city.py --all          render every pending city
  python3 tools/build_city.py --check        validate the data, render nothing
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_page as bp
import cities_data as cd
import seo

QUEUE = os.path.join(bp.SITE, 'city-queue.json')

BANDS = {
    8: 'أعلى من المتوسط بحوالي ٥ إلى ١٠٪',
    6: 'أعلى من المتوسط بحوالي ٥٪',
    5: 'قريب من المتوسط وأعلى بحوالي ٥٪',
    0: 'حول المتوسط',
    -3: 'أقل من المتوسط بحوالي ٣ إلى ٥٪',
    -4: 'قريب من متوسط السوق، وأقل بحوالي ٣ إلى ٥٪',
    -5: 'أقل من المتوسط بحوالي ٣ إلى ٥٪',
    -6: 'أقل من المتوسط بحوالي ٥ إلى ١٠٪',
    -7: 'أقل من المتوسط بحوالي ٥ إلى ١٠٪',
    -8: 'أقل من المتوسط بحوالي ٥ إلى ١٠٪',
    -10: 'أقل من المتوسط بحوالي ١٠٪',
    -12: 'أقل من المتوسط بحوالي ١٠ إلى ١٥٪',
    -13: 'أقل من المتوسط بحوالي ١٠ إلى ١٥٪',
    -14: 'أقل من المتوسط بحوالي ١٠ إلى ١٥٪',
    -15: 'أقل من المتوسط بحوالي ١٥٪',
}

# The sourced bands from /as-ar (Egyptian home-services price guide, July 2026).
# They are per square metre of FLAT area, which is how a painter quotes a flat,
# and they are labour only: materials are on the customer.
LEVELS = [('دهان حوائط فقط (تجديد سليم)', '٣٠ إلى ٥٥'),
          ('تجهيز الحوائط بالمعجون', '٤٠ إلى ٩٠'),
          ('معجون + دهان كامل', '٦٥ إلى ١١٠')]


def order():
    """Capitals first, then the rest, each in data order."""
    return sorted(cd.CITIES, key=lambda c: (c['tier'], cd.CITIES.index(c)))


def load_queue():
    if os.path.exists(QUEUE):
        q = json.load(open(QUEUE, encoding='utf-8'))
    else:
        q = {'cities': [{'slug': c['slug'], 'name': c['name'], 'gov': c['gov'],
                         'tier': c['tier'], 'status': 'pending'} for c in order()]}
    # A page already on disk counts as published, whatever the queue says.
    for e in q['cities']:
        if os.path.exists(os.path.join(bp.SITE, e['slug'] + '.html')):
            e['status'] = 'done'
    return q


def save_queue(q):
    json.dump(q, open(QUEUE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def validate():
    problems = []
    seen = set()
    for c in cd.CITIES:
        if c['slug'] in seen:
            problems.append('duplicate slug: ' + c['slug'])
        seen.add(c['slug'])
        if c['gov'] not in cd.GOVS:
            problems.append('unknown governorate: %s (%s)' % (c['gov'], c['slug']))
        if len(c.get('note', '')) < 20:
            problems.append('no local line: ' + c['slug'])
        g = cd.GOVS.get(c['gov'], {})
        if g.get('band') not in BANDS:
            problems.append('no band text: %s (%s)' % (c['gov'], c['slug']))
        for k in ('climate', 'housing', 'paint'):
            if len(g.get(k, '')) < 40:
                problems.append('thin %s: %s' % (k, c['gov']))
    return problems


def qa_block(c, g):
    """The questions this city's customers actually ask, answered where we can."""
    name = c['name']
    band = BANDS[g['band']]
    rows = [
        ('الشقة ١٠٠ متر في %s محتاجة كام لتر دهان؟' % name,
         'على قواعد الحساب اللي ماشية على الموقع: ١٠٠ متر مساحة أرضية = حوالي ٣٠٠ متر دهان '
         '(الحوائط + السقف)، وده حوالي ٣٠ لتر للوجه الواحد. الوجهين يعني حوالي ٦٠ لتر. '
         'لو مساحتك مختلفة، <a href="hasba-dahan.html">الحاسبة تحسبها بالظبط</a>.'),
        ('مصنعية المتر في %s كام؟' % name,
         'مصنعية التشطيب في %s %s مقارنةً بمتوسط السوق المصري. النطاق: دهان حوائط فقط من ٣٠ لـ ٥٥ جنيه للمتر، '
         'تجهيز بالمعجون من ٤٠ لـ ٩٠، ومعجون مع دهان كامل من ٦٥ لـ ١١٠ جنيه للمتر. الأرقام دي للمتر من مساحة الشقة ومن غير خامات. '
         '<a href="hasba-taklifa.html">احسب التكلفة على مساحتك</a>.' % (name, band)),
        ('جو %s بيأثر على نوع الدهان إزاي؟' % name,
         '%s وده اللي بيحدد اختيار الدهان: %s <a href="moqarana.html">مقارنة أنواع الدهان</a>.' % (
             g['climate'], g['paint'])),
        ('أدهن على الدهان القديم ولا أشيله؟',
         'امسح الحيطة بإيدك: لو طلع مسحوق أبيض على إيدك، الدهان القديم مفكوك ولازم يتشال وسيلر قبل الجديد. '
         'لو نضيف وماسك، ينفع وجه سيلر ووجهين فوقه. التفاصيل في '
         '<a href="tajdid-wala-jadid.html">تجديد ولا من الصفر</a>.'),
        ('السيلر والمعجون بيتحسبوا إزاي؟',
         'السيلر بيغطي حوالي ١٠ متر للتر في الوجه، والمعجون شيكارة ٢٥ كجم بتعمل من ٢٥ لـ ٣٠ متر. '
         'للشقة ١٠٠ متر: سيلر حوالي ٣٠ لتر، ومعجون حوالي ١١ شيكارة. '
         '<a href="hasba-dahan.html">الحاسبة بتطلع الرقمين مع بعض</a>.'),
        ('بتشتغلوا في %s؟' % name,
         'أيوه، طلبات %s بتتبعت على الإيميل وبتترد عليها بنفس الطريقة. ابعتها من '
         '<a href="khidma.html">صفحة الطلب</a>، والدفع فودافون كاش بعد تأكيد السعر.' % name),
    ]
    out = ['  <section class="card">',
           '    <h2 class="sec" style="margin-top:0">أسئلة بتتكرر من عملاء %s</h2>' % name]
    for q, a in rows:
        out.append('    <p class="q"><strong>%s</strong></p>' % q)
        out.append('    <p class="a">%s</p>' % a)
    out.append('  </section>\n')
    return '\n'.join(out)


def page(c):
    g = cd.GOVS[c['gov']]
    rows = ''.join('<tr><td>%s</td><td class="num">%s ج / م²</td></tr>' % (n, v) for n, v in LEVELS)
    body = """
  <section class="card">
    <h2 class="sec" style="margin-top:0">أسعار التشطيب في %(name)s</h2>
    <p>مصنعية التشطيب في %(name)s %(band)s مقارنةً بمتوسط السوق المصري، وده مبني على أسعار الخدمات المنزلية المنشورة وفرق المناطق، مش على تسعيرة رسمية. النطاقات دي لكل متر مربع من مساحة الشقة (المساحة الأرضية) ومن غير خامات.</p>
    <div class="scroll">
      <table>
        <thead><tr><th>مستوى الشغل</th><th>النطاق التقديري</th></tr></thead>
        <tbody>%(rows)s</tbody>
      </table>
    </div>
    <p class="note">الأرقام تقديرية وبتختلف حسب المنطقة والموسم وحالة الحوائط. خدها كمرجع للمقارنة مع العروض اللي توصلك في %(name)s.</p>
  </section>

  <section class="card">
    <h2 class="sec" style="margin-top:0">طبيعة الشقق والجو في %(name)s</h2>
    <p>%(note)s</p>
    <p>%(climate)s</p>
    <p>%(housing)s</p>
  </section>

  <section class="card">
    <h2 class="sec" style="margin-top:0">نوع الدهان المناسب هنا</h2>
    <p>%(paint)s</p>
    <p>الشقة النموذجية في %(name)s بتبقى في حدود %(size)s، ومساحة الدهان بتبقى حوالي ٣ أضعاف المساحة الأرضية.</p>
    <a class="btn btn-teal" href="hasba-dahan.html">احسب كمية الدهان لشقتك</a>
  </section>
%(qa)s
  <section class="card">
    <h2 class="sec" style="margin-top:0">إزاي تطلب حساب لشقتك في %(name)s</h2>
    <ol>
      <li>ابعت مساحة الشقة أو مقاسات الأوض، وارتفاع الحوائط.</li>
      <li>قول إنك في %(name)s، عشان نراعي فرق الأسعار والجو.</li>
      <li>استلم جدول كميات وتكلفة مكتوب على الإيميل خلال ٢٤ ساعة.</li>
    </ol>
    <p>الدفع فودافون كاش ٣٠٠ جنيه بعد تأكيد السعر.</p>
    <p><a href="mudon.html">كل المدن اللي بنشتغل فيها</a> · <a href="index.html">الرئيسية</a></p>
  </section>
""" % dict(name=c['name'], band=BANDS[g['band']], rows=rows, note=c['note'],
           climate=g['climate'], housing=g['housing'], paint=g['paint'],
           size='٩٠ إلى ١٣٠ متر', qa=qa_block(c, g))

    html = bp.HEAD.format(
        title='دهان وتشطيب في %s — حساب الكمية والتكلفة' % c['name'],
        desc='حساب كمية الدهان وتكلفة التشطيب في %s: أسعار المصنعية المحلية، طبيعة الشقق والجو، ونوع الدهان المناسب.' % c['name'],
        kicker='محافظة %s' % g['name'], h1='دهان وتشطيب في %s' % c['name'],
        lede='لو بتشطب أو بتجدد في %s، الأرقام هنا محسوبة على طبيعة المدينة نفسها: فرق المصنعية، والجو، ونوع الشقق، ونوع الدهان اللي بيتحمل الظروف دي.' % c['name'],
        body=body, cta_h='عايز جدول كميات لشقتك في %s؟' % c['name'],
        cta_p='ابعت المساحة وارتفاع الحوائط وقول إنك في %s، وتستلم جدول مكتوب بالسعر والكمية على الإيميل.' % c['name'],
        mail=bp.MAIL)
    open(os.path.join(bp.SITE, c['slug'] + '.html'), 'w', encoding='utf-8').write(html)
    return c['slug']


def build_mudon(published):
    """One page listing every published city, grouped by governorate."""
    groups = {}
    for c in order():
        if c['slug'] in published:
            groups.setdefault(cd.GOVS[c['gov']]['name'], []).append(c)
    parts = ['  <section class="card">',
             '    <h2 class="sec" style="margin-top:0">المدن اللي بنشتغل فيها</h2>',
             '    <p>اختار مدينتك، وهتلاقي فيها أسعار المصنعية المحلية وطبيعة الجو ونوع الدهان المناسب، ومعاها حاسبة الكمية.</p>',
             '  </section>']
    for gov, cities in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        parts.append('  <section class="card">')
        parts.append('    <h2 class="sec" style="margin-top:0">محافظة %s</h2>' % gov)
        parts.append('    <ul class="city-list">')
        for c in cities:
            parts.append('      <li><a href="%s.html">دهان وتشطيب في %s</a></li>' % (c['slug'], c['name']))
        parts.append('    </ul>')
        parts.append('  </section>\n')
    html = bp.HEAD.format(
        title='دهان وتشطيب في محافظات ومدن مصر — كل الصفحات',
        desc='كل مدن مصر اللي بنحسب فيها كميات الدهان وتكلفة التشطيب، محافظة بمحافظة.',
        kicker='كل المدن', h1='دهان وتشطيب في مدن مصر',
        lede='كل مدينة ليها جوها وشققها وسعر مصنعيتها. اختار مدينتك من القايمة.',
        body='\n'.join(parts), cta_h='عايز جدول كميات لشقتك؟',
        cta_p='ابعت المساحة وارتفاع الحوائط وقول إنك في أي مدينة، وتستلم جدول مكتوب على الإيميل.',
        mail=bp.MAIL)
    open(os.path.join(bp.SITE, 'mudon.html'), 'w', encoding='utf-8').write(html)
    return len(published)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--batch', type=int, default=0)
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--refresh', action='store_true')
    a = ap.parse_args()

    problems = validate()
    if problems:
        print('REFUSED: city data problems')
        for p in problems:
            print(' -', p)
        return 1
    if a.check:
        print('city data ok: %d cities, %d governorates' % (len(cd.CITIES), len(cd.GOVS)))
        return 0

    q = load_queue()
    by_slug = {c['slug']: c for c in cd.CITIES}
    if a.refresh:
        made = [page(by_slug[e['slug']]) for e in q['cities']
                if e['status'] == 'done' and e['slug'] in by_slug]
        published = {e['slug'] for e in q['cities'] if e['status'] == 'done'}
        build_mudon(published)
        bp.update_index('mudon', 'دهان وتشطيب في مدن مصر')
        bp.update_sitemap()
        save_queue(q)
        print('refreshed %d published city pages' % len(made))
        return 0
    pending = [e for e in q['cities'] if e['status'] != 'done']
    limit = len(pending) if a.all else (a.batch or 5)
    made = []
    for e in pending[:limit]:
        c = by_slug.get(e['slug'])
        if not c:
            continue
        made.append(page(c))
        e['status'] = 'done'
    published = {e['slug'] for e in q['cities'] if e['status'] == 'done'}
    if made:
        n = build_mudon(published)
        bp.update_index('mudon', 'دهان وتشطيب في مدن مصر')
        bp.update_sitemap()
        save_queue(q)
    print('city pages this run: %d %s' % (len(made), made))
    print('published total: %d of %d' % (len(published), len(q['cities'])))
    return 0


if __name__ == '__main__':
    sys.exit(main())
