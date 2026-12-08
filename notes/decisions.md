# 결정 기록

- 2026-12-08 매장 영업 상태 버그(`locations/models.py` `is_open`)는 원본 동작을 지키지 않고 **고친다**. 까닭: 요일을 `strftime('%a')`로 만들어 `TUE` · `THU`가 DB 값 `TUES` · `THUR`와 안 맞아 화요일 · 목요일이 영업시간 안에도 늘 closed였다. `DAY_CHOICES[now.weekday()][0]`로 바꿨다(로케일에도 영향받지 않음).
  - 기대값(`tests/expected/features.json`)은 내가 정해 고쳤다: `location_open_status`의 화요일 12:00 행이 closed → 영업시간대로(Selfoss는 화요일 휴무라 closed) 바뀌고, 목요일 12:00 행을 새로 더했다. 다른 키 · 다른 행은 그대로다.
