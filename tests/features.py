"""기능 중심 테스트의 수집 함수.

유저가 보는 글 · 순서 · 링크 · 응답만 모은다. 테스트(test_features.py)와
기대값 만들기(capture_expected.py)가 같은 함수를 쓴다.
기대값(tests/expected/features.json)은 2022년 원본(.venv)이 실제로 낸 결과다.
"""
import json
import os
import shutil
import tempfile
from contextlib import redirect_stdout
from datetime import datetime
from io import StringIO
from unittest.mock import patch

from bs4 import BeautifulSoup
from django.conf import settings
from django.core import mail
from django.core.management import call_command

HOST = {'HTTP_HOST': '127.0.0.1:8000'}  # 예제 데이터의 Site(127.0.0.1:8000)
EXPECTED = os.path.join(os.path.dirname(__file__), 'expected', 'features.json')


def load_site():
    """원본 서버와 같은 예제 데이터를 넣는다(media는 임시 폴더로)."""
    with redirect_stdout(StringIO()):
        call_command('load_initial_data')


def norm(value):
    return json.loads(json.dumps(value, sort_keys=True))


def soup_of(response):
    return BeautifulSoup(response.content.decode('utf-8'), 'html.parser')


def visible_lines(soup):
    for tag in soup(['script', 'style']):
        tag.decompose()
    return [' '.join(x.split()) for x in soup.get_text('\n').split('\n') if x.strip()]


def get(client, url, **extra):
    return client.get(url, **HOST, **extra)


def titles_in_order(soup, pages):
    """화면에서 글 링크가 나온 순서대로 제목을 돌려준다."""
    hrefs = [a.get('href') for a in soup.find_all('a')]
    found = []
    for title, url in pages:
        if url in hrefs:
            found.append((hrefs.index(url), title))
    return [t for _, t in sorted(found)]


def _pages(model_path):
    from django.apps import apps
    model = apps.get_model(model_path)
    return [(p.title, p.url) for p in model.objects.live()]


def menu_links(client):
    soup = soup_of(get(client, '/'))
    nav = soup.find('nav', attrs={'aria-label': 'Primary site navigation'})
    links = [(a.get_text(strip=True), a.get('href')) for a in nav.find_all('a')]
    return [[t, h, get(client, h).status_code] for t, h in links]


def menu_toggle_markup(client):
    soup = soup_of(get(client, '/'))
    return {
        'toggle_button': soup.find('button', attrs={'aria-label': 'Mobile menu'}) is not None,
        'nav': soup.find('nav', attrs={'aria-label': 'Primary site navigation'}) is not None,
    }


def blog_order(client):
    soup = soup_of(get(client, '/blog/'))
    return titles_in_order(soup, _pages('blog.BlogPage'))


def blog_tag_links(client):
    soup = soup_of(get(client, '/blog/'))
    return sorted({a.get('href') for a in soup.find_all('a') if (a.get('href') or '').startswith('/blog/tags/')})


def blog_tags(client):
    from taggit.models import Tag
    posts = _pages('blog.BlogPage')
    result = {}
    for tag in Tag.objects.order_by('slug'):
        soup = soup_of(get(client, '/blog/tags/%s/' % tag.slug))
        result[tag.slug] = titles_in_order(soup, posts)
    return result


def blog_unknown_tag(client):
    r = get(client, '/blog/tags/no-such-tag/')
    return {'status': r.status_code, 'location': r.get('Location')}


def bread_origin_type(client):
    from bakerydemo.breads.models import BreadPage
    result = {}
    for page in BreadPage.objects.live().order_by('title'):
        lines = visible_lines(soup_of(get(client, page.url)))
        item = {}
        for label in ('Origin', 'Type'):
            item[label] = lines[lines.index(label) + 1] if label in lines else None
        result[page.title] = item
    return result


def bread_list_order(client):
    soup = soup_of(get(client, '/breads/'))
    return titles_in_order(soup, _pages('breads.BreadPage'))


class _Frozen(datetime):
    fixed = None

    @classmethod
    def now(cls, tz=None):
        return cls.fixed


def location_hours(client):
    from bakerydemo.locations.models import LocationPage
    result = {}
    for page in LocationPage.objects.live().order_by('title'):
        soup = soup_of(get(client, page.url))
        result[page.title] = [' '.join(t.get_text().split()) for t in soup.select('time.location-time')]
    return result


# 월 12:00 · 화 12:00 · 목 12:00 · 월 06:00 · 일 10:00 · 월 18:00(닫는 시각 경계)
# 화 · 목은 원본 버그(요일 TUE · THU가 TUES · THUR와 안 맞음)를 고친 뒤의 값이다 — notes/decisions.md
FROZEN_TIMES = [
    (2022, 4, 11, 12, 0), (2022, 4, 12, 12, 0), (2022, 4, 14, 12, 0), (2022, 4, 11, 6, 0),
    (2022, 4, 17, 10, 0), (2022, 4, 11, 18, 0),
]


def location_open_status(client):
    from bakerydemo.locations.models import LocationPage
    result = {}
    for when in FROZEN_TIMES:
        _Frozen.fixed = datetime(*when)
        key = datetime(*when).strftime('%Y-%m-%d %a %H:%M')
        with patch('bakerydemo.locations.models.datetime', _Frozen):
            row = {}
            for page in LocationPage.objects.live().order_by('title'):
                lines = visible_lines(soup_of(get(client, page.url)))
                row[page.title] = [x for x in lines if 'currently' in x]
            result[key] = row
    return result


def search(client):
    result = {}
    for q in ('bread', 'yeast', 'zzzzqx'):
        soup = soup_of(get(client, '/search/', data={'q': q}))
        lines = visible_lines(soup)
        titles = sorted(a.get_text(strip=True) for a in soup.select('main a, .container a')
                        if (a.get('href') or '').startswith(('/blog/', '/breads/', '/locations/'))
                        and a.get_text(strip=True) and not a.get('href').endswith(('/blog/', '/breads/', '/locations/')))
        result[q] = {'titles': titles, 'no_results': 'No results found' in lines}
    lines = visible_lines(soup_of(get(client, '/search/')))
    result['(empty)'] = {'nothing_searched': any('didn’t search for anything' in x for x in lines)}
    return result


def _form_fields(soup):
    form = soup.find('form', attrs={'method': lambda m: m and m.lower() == 'post'})
    fields = {}
    for el in form.find_all(['input', 'textarea', 'select']):
        name = el.get('name')
        if not name or name == 'csrfmiddlewaretoken' or el.get('type') in ('submit', 'hidden'):
            continue
        if el.name == 'select':
            options = [o.get('value') for o in el.find_all('option') if o.get('value')]
            fields[name] = options[0] if options else ''
        elif el.get('type') == 'email':
            fields[name] = 'baker@example.com'
        else:
            fields[name] = 'sample ' + name
    return fields


def contact(client):
    from wagtail.contrib.forms.models import FormSubmission
    form_soup = soup_of(get(client, '/contact-us/'))
    fields = _form_fields(form_soup)
    labels = [x for x in visible_lines(form_soup) if x in ('Subject', 'Your Name', 'Your Email', 'Purpose', 'Body')]
    mail.outbox.clear()
    before = FormSubmission.objects.count()

    bad = dict(fields)
    bad[sorted(fields)[0]] = ''
    r_bad = client.post('/contact-us/', bad, **HOST)
    after_bad = FormSubmission.objects.count()

    r_ok = client.post('/contact-us/', fields, **HOST)
    lines = visible_lines(soup_of(r_ok))
    return {
        'field_names': sorted(fields),
        'labels': labels,
        'invalid_status': r_bad.status_code,
        'invalid_added': after_bad - before,
        'invalid_shows_form': soup_of(r_bad).find('form') is not None,
        'ok_status': r_ok.status_code,
        'ok_thanks': [x for x in lines if x in ('Thanks!',) or 'received your message' in x],
        'ok_added': FormSubmission.objects.count() - after_bad,
        'ok_mail_count': len(mail.outbox),
    }


def _api_all(client, url):
    """API는 한 번에 20개까지 준다(MAX_LIMIT). 20개씩 끝까지 모은다."""
    pages, offset = [], 0
    while True:
        r = get(client, url, data={'limit': 20, 'offset': offset}).json()
        pages.append(r)
        offset += 20
        if offset >= r['meta']['total_count']:
            return norm(pages)


def api_pages(client):
    return _api_all(client, '/api/v2/pages/')


def api_images(client):
    return _api_all(client, '/api/v2/images/')


def api_documents(client):
    return norm(get(client, '/api/v2/documents/').json())


def data_counts(client):
    try:
        from wagtail.models import Page
    except ImportError:  # Wagtail < 3
        from wagtail.core.models import Page
    from wagtail.images.models import Image
    return {
        'pages': Page.objects.count(),
        'images': Image.objects.count(),
        'page_list': [[p.id, p.title, p.slug, p.content_type.model] for p in Page.objects.order_by('id')],
    }


def home_title(client):
    return 'Welcome to the Wagtail Bakery!' in visible_lines(soup_of(get(client, '/')))


def gallery(client):
    from bakerydemo.base.models import GalleryPage
    result = {}
    for page in GalleryPage.objects.live():
        soup = soup_of(get(client, page.url))
        result[page.title] = len(soup.find_all('img'))
    return result


def sitemap(client):
    r = get(client, '/sitemap.xml')
    soup = BeautifulSoup(r.content.decode('utf-8'), 'html.parser')
    locs = sorted(x.get_text(strip=True) for x in soup.find_all('loc'))
    return {'status': r.status_code, 'locs': locs}


def not_found(client):
    return get(client, '/no/such/page/').status_code


COLLECTORS = {f.__name__: f for f in (
    menu_links, menu_toggle_markup, blog_order, blog_tag_links, blog_tags, blog_unknown_tag,
    bread_origin_type, bread_list_order, location_hours, location_open_status, search, contact,
    api_pages, api_images, api_documents, data_counts, home_title, gallery, sitemap, not_found,
)}
