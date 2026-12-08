# 결정 기록

- 2026-12-08 매장 영업 상태 버그(`locations/models.py` `is_open`)는 원본 동작을 지키지 않고 **고친다**. 까닭: 요일을 `strftime('%a')`로 만들어 `TUE` · `THU`가 DB 값 `TUES` · `THUR`와 안 맞아 화요일 · 목요일이 영업시간 안에도 늘 closed였다. `DAY_CHOICES[now.weekday()][0]`로 바꿨다(로케일에도 영향받지 않음).
  - 기대값(`tests/expected/features.json`)은 내가 정해 고쳤다: `location_open_status`의 화요일 12:00 행이 closed → 영업시간대로(Selfoss는 화요일 휴무라 closed) 바뀌고, 목요일 12:00 행을 새로 더했다. 다른 키 · 다른 행은 그대로다.

- 2026-12-08 검색 `bread`의 기대값에서 `Bagel`을 뺀다(새 판 결과를 따른다). 까닭: 원본(Wagtail 2.16)은 제목이 `Bagel`이고 본문 · 소개에 `bread`가 없는데도 `bread` 검색에 `Bagel`을 돌려줬다(색인 본문이 비어 있는데도). 새 판(Wagtail 8.1 검색)은 글자가 들어 있는 `Black bread`만 준다. 새 결과가 검색어와 맞는 쪽이라 원본을 재현하지 않는다.
  - `tests/expected/features.json`의 `search.bread.titles`에서 `Bagel` 한 줄만 바꿨다. 다른 키 · 다른 검색어는 그대로다.

- 2026-12-08 `wagtail.contrib.modeladmin`이 Wagtail 8.1에서 없어져 후속 패키지 `wagtail-modeladmin`(2.5, import는 `wagtail_modeladmin`)을 `requirements/base.txt`에 더했다. 내가 질문에 답해 승인했다. 관리 화면(`/admin/`) 메뉴만 쓰는 패키지다.
- 2026-12-08 `wagtailfontawesome`을 제거하고 그 패키지의 FontAwesome 4.7 CSS · 글꼴을 `bakerydemo/static/`에 복사했다(`head.html`이 `css/fontawesome.css`를 가리킨다). 까닭: 새 판에서 `wagtail.core`를 import해 앱이 켜지지 않는다. **Claude가 정했고 내가 따로 승인하지 않았다 — 확인할 것**: 사이트 아이콘이 원본과 같은지 화면에서 본다. 관리 화면 메뉴 아이콘(`fa-…`)은 달라질 수 있다.
- 2026-12-08 jQuery 1.12.4 · bootstrap.js 3.3.7은 그대로 둔다. 까닭: Bootstrap 5로 바꾸면 모든 화면 CSS가 바뀌어 「화면이 원본과 같다」와 부딪힌다. 「지원 끝난 프런트」 문제는 남는다.
- 2026-12-08 `tests/features.py`의 `Page` import를 `wagtail.models` 우선, 없으면 `wagtail.core.models`로 바꿨다. 새 판에서 `wagtail.core`가 없어졌기 때문이다. 기대값은 건드리지 않았다.

- 2026-12-08 실제 DB(`bakerydemodb`)를 올리기 전에 `..\bakerydemodb.before`로 백업했다(해시 동일 확인). 올리는 중 두 가지를 손으로 처리했다.
  - 마이그레이션 끝의 권한 이름 바꾸기가 충돌했다(`*_pagerevision` 4개 = auth_permission id 145~148가 새 이름 `*_revision`과 겹침). 옛 4개는 그룹 · 사용자 어디에서도 쓰이지 않아(참조 0건) 삭제하고 `migrate`를 다시 돌렸다.
  - 새 판의 복사 마이그레이션이 검색어 기록을 옮기지 못해 `wagtailsearchpromotions_query` · `querydailyhits`가 0건이 됐다. 백업의 `wagtailsearch_query` 3건(`chocolate` · `london` · `circus`)과 일별 조회 3건을 같은 id로 다시 넣었다.
  - 올리기 전후: 페이지 31 · 이미지 37 · 글 6 · 빵 11 · 매장 6 · 영업시간 42 · 태그 13 · 사람 4 · 문의 제출 1 모두 같고, 페이지 id · 제목 · slug 목록도 같다.
