"""오케스트레이션만. 사이트별 수집 → 신규 판정 → 알림 → seen.json 갱신.
Git 커밋/푸시는 여기서 안 함 — GitHub Actions 워크플로 쪽 책임.
"""
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import notify
from scrapers import site_a, site_b, site_c, site_d, site_e, site_f, site_g, site_h, site_i, site_j, site_k

SEEN_PATH = Path(__file__).parent / "seen.json"
MAX_SEEN = 500
KST = timezone(timedelta(hours=9))

# (표시용 이름, 스크래퍼 모듈, seen.json 안에서 id 충돌 안 나게 붙이는 접두어)
SITES = [
    ("반도체 아카데미", site_a, "A"),
    ("반도체인프라활용현장인력양성", site_b, "B"),
    ("차세대반도체컨소시엄", site_c, "C"),
    ("인하대 취업프로그램", site_d, "D"),
    ("한국반도체교육원(KSTI)", site_e, "E"),
    ("나노종합기술원", site_f, "F"),
    ("서울대 반도체공동연구소(ISRC)", site_g, "G"),
    ("한국나노기술원(KANC)", site_h, "H"),
    ("SETEC 반도체장비기술교육센터(한국기술교육대)", site_i, "I"),
    ("POSTECH 환동해 글로컬 연합 아카데미", site_j, "J"),
    ("충북대 반도체 공지(정보통신공학부)", site_k, "K"),
]


def load_seen():
    if not SEEN_PATH.exists():
        return []
    return json.loads(SEEN_PATH.read_text(encoding="utf-8"))


def save_seen(seen_list):
    trimmed = seen_list[-MAX_SEEN:]
    SEEN_PATH.write_text(json.dumps(trimmed, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    seen = load_seen()
    seen_set = set(seen)
    newly_seen = []

    for i, (name, module, prefix) in enumerate(SITES):
        if i > 0:
            time.sleep(1.5)  # 사이트 간 간격 (요구사항 8)

        try:
            items = module.fetch()
        except Exception as e:
            print(f"[{name}] {type(e).__name__}: {e}")  # Actions 로그에도 남김
            notify.send_error(name, type(e).__name__, str(e))
            continue

        if len(items) == 0:
            notify.send_zero_warning(name)
            continue

        # D-1 미리알림: 신청시작이 내일인 공고. "R:" 키로 한 번만 보낸다 (seen.json 공용).
        tomorrow = (datetime.now(KST).date() + timedelta(days=1)).isoformat()
        due = [it for it in items
               if (it.get("apply_start") or "")[:10] == tomorrow
               and f"R:{prefix}:{it['id']}" not in seen_set]
        if due:
            notify.send_reminders(name, due)
            for it in due:
                key = f"R:{prefix}:{it['id']}"
                seen_set.add(key)
                newly_seen.append(key)

        new_items = [it for it in items if f"{prefix}:{it['id']}" not in seen_set]
        if new_items:
            notify.send_new_items(name, new_items)
            for it in new_items:
                key = f"{prefix}:{it['id']}"
                seen_set.add(key)
                newly_seen.append(key)

    if newly_seen:
        save_seen(seen + newly_seen)


if __name__ == "__main__":
    main()
