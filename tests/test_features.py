"""기능 중심 테스트 — notes/keep.md의 줄마다 테스트 하나.

기대값(tests/expected/features.json)은 2022년 원본이 실제로 낸 결과다. 고치지 않는다.
"""
import json
import shutil
import tempfile

from django.test import Client, TestCase, override_settings

from . import features

with open(features.EXPECTED, encoding='utf-8') as f:
    EXPECTED = json.load(f)


class FeatureTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.mkdtemp()
        cls._override = override_settings(MEDIA_ROOT=cls._media)
        cls._override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        features.load_site()

    def check(self, name):
        actual = features.norm(features.COLLECTORS[name](Client()))
        self.assertEqual(actual, EXPECTED[name])

    # 메뉴: 홈과 위 메뉴로 모든 화면에 간다
    def test_menu_links(self):
        self.check('menu_links')

    # 메뉴: 좁은 화면의 ☰ 단추(동작은 브라우저에서 직접 확인 — keep.md)
    def test_menu_toggle_markup(self):
        self.check('menu_toggle_markup')

    # 블로그: 글 목록의 순서
    def test_blog_order(self):
        self.check('blog_order')

    # 블로그: 태그 단추와 태그별 글만 남는다
    def test_blog_tag_links(self):
        self.check('blog_tag_links')

    def test_blog_tags(self):
        self.check('blog_tags')

    # 블로그: 없는 태그는 목록으로 돌아간다
    def test_blog_unknown_tag(self):
        self.check('blog_unknown_tag')

    # 빵: 원산지와 종류
    def test_bread_origin_type(self):
        self.check('bread_origin_type')

    def test_bread_list_order(self):
        self.check('bread_list_order')

    # 매장: 영업시간과 영업 상태 문구(시각 고정)
    def test_location_hours(self):
        self.check('location_hours')

    def test_location_open_status(self):
        self.check('location_open_status')

    # 검색
    def test_search(self):
        self.check('search')

    # 문의
    def test_contact(self):
        self.check('contact')

    # 외부 연동 API
    def test_api_pages(self):
        self.check('api_pages')

    def test_api_images(self):
        self.check('api_images')

    def test_api_documents(self):
        self.check('api_documents')

    # 데이터: 페이지와 이미지
    def test_data_counts(self):
        self.check('data_counts')

    # 후보
    def test_home_title(self):
        self.check('home_title')

    def test_gallery(self):
        self.check('gallery')

    def test_sitemap(self):
        self.check('sitemap')

    def test_not_found(self):
        self.check('not_found')
