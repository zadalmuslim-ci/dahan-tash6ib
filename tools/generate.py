# -*- coding: utf-8 -*-
"""Generate one article from the topic queue, validate it, and publish it.

Refuses to publish when the text invents a price or a coverage figure, when the
topic is already published, or when the page is too thin. On any refusal it
exits non-zero before writing anything, so the workflow never commits and the
queue never advances.
"""
import json
import os
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_page as bp

SITE = bp.SITE
QUEUE = os.path.join(SITE, 'content-queue.json')

# The only money figures the site stands behind (from the sourced price guide).
ALLOWED_PRICES = {280, 300, 420, 450, 480, 525, 700, 850, 950, 1100, 1350,
                  1450, 1500, 1800, 2150, 2200, 2400, 2500, 2600}
# Coverage per litre per coat: smooth 12, normal 10, rough 8 (sealer 11/10/8, exterior 10/9/7).
ALLOWED_COVERAGE = {7, 8, 9, 10, 11, 12}
FORBIDDEN_CURRENCY = ('دولار', 'ريال', 'درهم', 'يورو', 'دينار')

HOUSE = """قواعد البيت اللي مينفعش تتكسر:
- اكتب بالمصري العامي، جمل قصيرة، من غير مبالغات ولا كلام تسويقي.
- ممنوع كتابة أي إجمالي بالجنيه (زي «الشقة هتكلف ١٣٥٠٠ جنيه»). اكتب أسعار الوحدات بس: سعر البستلة أو سعر المتر.
- ممنوع تأليف أي سعر. الأسعار المسموحة فقط: ٢٨٠، ٣٠٠، ٤٢٠، ٤٥٠، ٤٨٠، ٥٢٥، ٧٠٠، ٨٥٠، ٩٥٠، ١١٠٠، ١٣٥٠، ١٤٥٠، ١٥٠٠، ١٨٠٠، ٢١٥٠، ٢٢٠٠، ٢٤٠٠، ٢٥٠٠، ٢٦٠٠ جنيه.
- ممنوع تأليف معدل فرد. المسموح: من ٧ إلى ١٢ متر مربع للتر في الوجه الواحد.
- مساحة الدهان = مساحة الشقة × ٣. المعجون: شيكارة ٢٥ كجم تعمل ٢٥ إلى ٣٠ متر.
- ممنوع أي ادعاء مؤهل هندسي أو سنوات خبرة أو شهادات.
- لازم تذكر إن الأرقام تقديرية وبتختلف حسب المحافظة والموسم.
- لازم يكون في نص المقال لينك واحد على الأقل من دول: hasba-dahan.html أو hasba-taklifa.html أو khidma.html
- ممنوع أي عملة غير الجنيه المصري.
"""

SCHEMA = """رجّع JSON فقط بالشكل ده:
{"title": "...", "desc": "...", "kicker": "...", "h1": "...", "lede": "...",
 "sections": [{"h": "...", "p": ["..."], "ul": ["..."], "note": "..."}],
 "cta_h": "...", "cta_p": "..."}
ثلاثة أقسام على الأقل، وكل قسم فيه فقرة أو قايمة حقيقية. الطول الكلي ١٢٠٠ حرف على الأقل.
استخدم الأرقام العربية الهندية (٠١٢٣٤٥٦٧٨٩) في النص."""


def normalize(s):
    table = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
    return s.translate(table)


def call_model(topic):
    key = os.environ.get('MODEL_API_KEY', '').strip()
    if not key:
        raise SystemExit('MODEL_API_KEY missing')
    provider = os.environ.get('MODEL_PROVIDER', 'gemini')
    prompt = (HOUSE + '\n\nالموضوع: ' + topic['title'] + '\nالسؤال اللي بيجاوب عليه: '
              + topic.get('question', topic['title']) + '\n\n' + SCHEMA)
    if provider == 'gemini':
        model = os.environ.get('MODEL_NAME', 'gemini-2.0-flash')
        url = ('https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s'
               % (model, key))
        body = {'contents': [{'parts': [{'text': prompt}]}],
                'generationConfig': {'responseMimeType': 'application/json', 'temperature': 0.7}}
    else:
        url = os.environ.get('MODEL_URL', 'https://api.groq.com/openai/v1/chat/completions')
        body = {'model': os.environ.get('MODEL_NAME', 'llama-3.3-70b-versatile'),
                'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0.7,
                'max_tokens': 1500,
                'response_format': {'type': 'json_object'}}
    headers = {'Content-Type': 'application/json',
               'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) dahan-site/1.0',
               'Accept': 'application/json'}
    if provider != 'gemini':
        headers['Authorization'] = 'Bearer ' + key
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    last = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.load(r)
            break
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503):
                last = exc
                wait = 30 * (attempt + 1)
                print('retry in %ss after %s' % (wait, exc.code))
                time.sleep(wait)
                continue
            raise
    else:
        raise last
    if provider == 'gemini':
        text = data['candidates'][0]['content']['parts'][0]['text']
    else:
        text = data['choices'][0]['message']['content']
    text = text.strip()
    if text.startswith('```'):
        text = re.sub(r'^```[a-z]*\n?', '', text)
        text = re.sub(r'\n?```$', '', text)
    return json.loads(text)


def validate(t, topic):
    errors = []
    if bp.slug_exists(topic['slug']):
        errors.append('slug already published: ' + topic['slug'])
    if bp.index_has(topic['title']) or bp.index_has(t.get('h1', '')):
        errors.append('topic already on the index')
    sections = t.get('sections') or []
    if len(sections) < 3:
        errors.append('fewer than 3 sections')
    text = ' '.join([t.get('lede', ''), t.get('cta_p', '')] +
                    [str(x) for s in sections for k in ('h', 'p', 'ul', 'ol', 'note')
                     for x in (s.get(k) if isinstance(s.get(k), list) else [s.get(k)] or [])])
    if len(text) < 1200:
        errors.append('too thin: %d chars' % len(text))
    for cur in FORBIDDEN_CURRENCY:
        if cur in text:
            errors.append('forbidden currency: ' + cur)
    norm = normalize(text)
    for m in re.finditer(r'(\d[\d,\.]*)\s*(?:جنيه|ج(?![\u0621-\u064A]))', norm):
        val = float(m.group(1).replace(',', ''))
        if val not in ALLOWED_PRICES:
            errors.append('invented price: %s' % m.group(0).strip())
    for m in re.finditer(r'(\d+(?:\.\d+)?)\s*متر[^.]{0,12}?(?:للتر|للفرد|/ ?لتر)', norm):
        val = float(m.group(1))
        if val not in ALLOWED_COVERAGE:
            errors.append('invented coverage: %s' % m.group(0).strip())
    if not any(x in text for x in ('hasba-dahan.html', 'hasba-taklifa.html', 'khidma.html')):
        errors.append('no link to the calculator or the order page')
    return errors


def main():
    queue = json.load(open(QUEUE, encoding='utf-8'))
    topic = next((t for t in queue['topics']
                  if t.get('status') != 'done' and not bp.slug_exists(t['slug'])), None)
    if not topic:
        print('queue empty: every topic is published')
        return 0
    print('topic:', topic['slug'])
    try:
        page = call_model(topic)
    except urllib.error.HTTPError as exc:  # noqa: BLE001
        print('MODEL FAILED:', exc, exc.read()[:500])
        return 1
    except Exception as exc:  # noqa: BLE001
        print('MODEL FAILED:', exc)
        return 1
    page['slug'] = topic['slug']
    for k in ('title', 'desc', 'kicker', 'h1', 'lede', 'sections', 'cta_h', 'cta_p'):
        if not page.get(k):
            print('REFUSED: missing field', k)
            return 1
    errors = validate(page, topic)
    if errors:
        print('REFUSED to publish:')
        for e in errors:
            print(' -', e)
        return 1
    bp.render_page(page)
    bp.update_index(topic['slug'], page['h1'])
    bp.update_sitemap(topic['slug'])
    topic['status'] = 'done'
    topic['published_title'] = page['h1']
    json.dump(queue, open(QUEUE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('PUBLISHED', topic['slug'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
