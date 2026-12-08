# 지킬 기능 체크리스트

한 줄은 「유저가 하는 일 → 보이는 결과」다. 4부에서 줄마다 기능 중심 테스트가 된다.
기대값은 올바른 동작이 아니라 **2022년 원본(`legacy-start`)이 실제로 내는 결과**다.

> 상태: 코드를 읽고 쓴 **초안**이다. 줄마다 원본 서버(`runserver 8040`)에서 직접 해 보고, 실제로 그렇게 되는 줄만 `[x]`로 바꾼다. 줄 끝 `※`는 기대값을 정할 때 데이터에 넣어야 할 값이다.

## 요청의 여덟 줄 (`notes/request.md`)

- [ ] **메뉴** 홈(`/`)에서 위 메뉴를 누르면 빵 · 매장 · 블로그 등 각 화면으로 간다 — 근거: `templates/includes/header.html`
- [ ] **메뉴(좁은 화면)** 창 폭을 좁히면 ☰ 단추가 보이고, 누르면 메뉴가 열렸다 닫힌다 — jQuery 1.12.4 · bootstrap.js 3.3.7에 기댐
- [ ] **블로그 순서** `/blog/`의 글이 `date_published` 최신순으로 나온다 — 근거: `blog/models.py` `BlogIndexPage.get_context` ※ 글 제목 순서
- [ ] **블로그 태그** 글의 태그 단추(예: `yeast`)를 누르면 `/blog/tags/yeast/`로 가고 그 태그의 글만 남는다 — 근거: `blog/models.py` `tag_archive`
- [ ] **빵** 빵 상세마다 원산지(origin)와 종류(bread_type)가 보인다 — 근거: `breads/models.py` `BreadPage`, `templates/breads/bread_page.html` ※ 빵별 원산지 · 종류
- [ ] **매장** 매장 상세에 요일별 영업시간이 보이고, 영업 중이면 "This location is currently open" 문구가 보인다 — 근거: `locations/models.py` `is_open`, `templates/locations/location_page.html` ※ 시각 고정 필요(`datetime.now()`를 쓴다). **고친 원본 버그**: 요일을 `%a`(TUE · THU)로 만들어 DB의 `TUES` · `THUR`와 안 맞아 화요일 · 목요일이 늘 "closed"였다. 고쳐서 영업시간 안이면 "open"으로 나온다(`notes/decisions.md`) — 테스트: `test_location_open_status`
- [ ] **검색** `/search/?q=bread`로 검색하면 맞는 글 · 빵 · 매장이 나온다 — 근거: `search/views.py`
- [ ] **문의** `/contact-us/`에서 문의를 보내면 감사 화면이 뜬다 — 근거: `base/models.py` `FormPage` (`thank_you_text`, `form_page_landing.html`)
- [ ] **외부 연동 API** `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 — 근거: `api.py` ※ 응답 JSON
- [ ] **데이터** DB의 페이지와 이미지 수가 그대로다 ※ 올리기 전 페이지 수 · 이미지 수

## 코드에서 찾은, 요청에 없던 후보 (넣을지는 화면에서 확인하고 정한다)

- [ ] **블로그 없는 태그** `/blog/tags/없는태그/`로 가면 블로그 목록으로 돌아가고 "There are no blog posts tagged with …" 안내가 뜬다 — 근거: `blog/models.py` `tag_archive`
- [ ] **빵 목록 쪽매김** `/breads/`는 한 쪽에 12개, 최신 게시순(`first_published_at`)이다. `?page=`가 잘못되면 첫 쪽이나 마지막 쪽이 나온다 — 근거: `breads/models.py` `paginate`
- [ ] **검색 결과 쪽매김** 검색 결과는 한 쪽에 10개다. 검색어가 없으면 결과가 비어 있다 — 근거: `search/views.py`
- [ ] **갤러리** 갤러리 화면에 그림이 나온다 — 근거: `base/models.py` `GalleryPage`
- [ ] **홈** 홈에 `Welcome to the Wagtail Bakery!` 제목이 보인다
- [ ] **API 이미지 · 문서** `/api/v2/images/` · `/api/v2/documents/`도 열린다 — 근거: `api.py`
- [ ] **사이트맵** `/sitemap.xml`이 열린다 — 근거: `urls.py`
- [ ] **오류 화면** 없는 주소는 404 화면이 나온다 (`DEBUG` 꺼짐에서)

## 범위 밖

- 관리 화면(`/admin/`, `/django-admin/`)과 디버그 툴바(`/__debug__/`)
