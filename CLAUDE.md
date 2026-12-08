# CLAUDE.md — bakerydemo 현대화

Wagtail 공식 예제 빵집 사이트(The Wagtail Bakery)다. 저장소는 2022-04-11 원본(64a1021) 그대로이고, 태그 `legacy-start`가 출발점이다.
유저는 빵 · 매장 · 블로그를 보고, 검색하고, 문의를 보낸다. 외부 시스템은 `/api/v2/pages/`로 JSON을 읽는다.

## 목표

- **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다.
- 유저가 쓰는 기능과 외부 연동 API는 올린 뒤에도 그대로여야 한다. 관리 화면(`/admin/`)은 범위 밖이다.
- 지킬 기능의 기준은 `notes/request.md`(유지할 기능)와 `notes/keep.md`(체크리스트)다.

## 현재 상태 (2022년에 멈춘 버전)

| 구성 | 지금 | 막는 이유 |
|---|---|---|
| Python | 3.10.22 | 목표 Wagtail 8.1은 Python 3.11부터 지원 |
| Django | 4.0.10 | Wagtail 5.0부터 Django 4.0 미지원 |
| Wagtail | 2.16.3 | Python 3.12 지원은 Wagtail 5.2부터 |
| 화면 JS | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond | 지원 끝. 모바일 메뉴(☰) 접기가 여기에 기댄다 |
| 아이콘 | FontAwesome 글꼴 | 글꼴 글자로 그림 |

풀어야 할 문제는 서로 이어져 있다.
- **보안**: 알려진 취약점이 100건 넘게 걸려 있다(절반은 Pillow, 2026-12-05 기준).
- **묶인 의존성**: Wagtail 2.16이 Pillow를 10 아래로 묶고, Pillow 9.5에는 Python 3.12용 설치 파일이 없다. 하나만 따로 올릴 수 없다.
- **지원 끝난 프런트**: ☰ 메뉴가 jQuery 1.12.4 · bootstrap.js 3.3.7에 기댄다.
- **테스트 0개**: 올리다 깨져도 알 방법이 없다. 그래서 올리기 전에 기능 중심 테스트부터 만든다.

## 진행 방침

1. **기능을 먼저 고정한다.** 판을 올리기 전에 기능 중심 테스트를 만든다. 기대값은 "옳은 동작"이 아니라 **2022년 원본이 실제로 내는 결과**다. 원본의 버그도 지키고 표시만 한다.
2. **목표 판으로 한 번에 올린다.** 새 가상환경(`.venv312`)에 목표 판을 설치하고, 테스트가 모두 통과할 때까지 고친다.
3. **돌아갈 기준점을 남긴다.** 올리기 전에 테스트를 커밋하고 DB를 복사해 둔다. 실패가 많아 원인을 가릴 수 없으면 기준점으로 돌아가 판을 나눠 올린다(순서는 Wagtail 문서의 지원 표로 정한다).

## 완료 조건 (넷이 모두 참이어야 끝)

1. Wagtail 8.1 · Django 6 · Python 3.12로 돈다 — 설치된 판 목록으로 확인.
2. 유저 기능이 그대로다 — 기능 중심 테스트가 모두 통과하고(테스트 수가 줄지 않음), 화면이 원본과 같다.
3. 외부 연동 API 응답과 DB 데이터가 그대로다 — 같은 테스트, 페이지와 이미지의 수.
4. 기준점과 올린 결과가 커밋되어 있다 — `git log` · `git status`.

## 실행 명령 (PowerShell, `modernize\bakerydemo`에서)

가상환경은 활성화하지 않고 앱 Python을 경로로 부른다. 새 가상환경을 쓸 때는 `.venv`를 그 폴더(예: `.venv312`)로 바꾼다.

```powershell
.\.venv\Scripts\python.exe manage.py runserver 8040      # 서버 → http://127.0.0.1:8040/
.\.venv\Scripts\python.exe manage.py test                # 테스트 (-Wa 를 붙이면 지원 중단 경고까지)
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv312\Scripts\python.exe -m pip show wagtail django # 판 확인
Copy-Item bakerydemodb ..\bakerydemodb.before            # DB 백업 (되돌리기는 인자 순서 반대 + -Force)
```

- 새 가상환경은 키트 Python 3.12로 만든다: `& (Get-ChildItem ..\.tools\python\cpython-3.12.16-*\python.exe).FullName -m venv .venv312`
- 서버는 가상환경에 설치하기 전에 끈다(Windows는 쓰는 파일이 잠긴다).

## 폴더 규칙

- `notes/` — 요청 · 체크리스트 · 차이 분석 · 문제 · 결정 기록. 그냥 쓴다.
- `tests/expected/` — 원본 기대값. 만들 때 한 번만 쓰고 **이후 고치지 않는다**.
- `requirements/` · `.claude/` · `CLAUDE.md` — 고치기 전에 묻는다.
- `.venv`(원본 가상환경) · `bakerydemodb`(실제 DB) · 태그 `legacy-start` — 건드리지 않는다. DB는 올리기 전에 저장소 밖에 복사해 둔다.

## 공통 규칙

- 테스트와 기대값은 고치지 않는다. 테스트가 실패하면 원인부터 찾고, 멈춰서 보고한다.
- 새 판이 원본의 버그를 고쳐 결과가 달라졌으면, 원본 동작을 재현할지 기대값을 바꿀지는 내가 정한다.
- 계획을 먼저 보여 주고, 내가 받아들이면 진행한다. 분석 단계에서는 파일을 고치지도 패키지를 설치하지도 않는다.
- **커밋과 태그는 내가 한다.** 셋업이 만든 파일(`.venv`, DB 등)이 커밋에 끼지 않게 한다.
- git은 가상환경과 DB를 되돌리지 않는다.
- 내가 정한 판단은 까닭과 함께 `notes/decisions.md`에 한 줄씩 적는다.

## 보고 틀

결론 한 줄 → 근거가 있는 표(파일:줄 또는 명령 출력) → 내가 판단할 것. 직접 확인하지 못한 것은 "추측"이라고 적는다.
