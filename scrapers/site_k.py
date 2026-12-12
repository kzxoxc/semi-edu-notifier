"""사이트 K: 충북대 정보통신공학부 일반 공지 중 반도체 관련 글.

반도체특성화대학지원사업단·RISE·앵커사업단 공지가 학부 공지에 섞여 올라온다
(사업단 전용 카테고리는 2024년 이후 글이 없음). 제목에 '반도체'가 든 것만 가져온다.
충북대 재학생 대상 모집이 많다. 접수기간이 구조화돼 있지 않아 apply_start/deadline은 비운다.
"""
import re

from bs4 import BeautifulSoup

from . import retry_session

LIST_URL = "https://inform.chungbuk.ac.kr/cisub5_2"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}
ID_RE = re.compile(r"/cisub5_2/(\d+)|document_srl=(\d+)")


def fetch():
    resp = retry_session().get(LIST_URL, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    resp.encoding = "utf-8"
    soup = BeautifulSoup(resp.text, "html.parser")

    result, seen = [], set()
    for tr in soup.select("table tbody tr"):
        a = tr.select_one("td.title a[href]")
        m = a and ID_RE.search(a["href"])
        if not m:
            continue
        title = a.get_text(" ", strip=True)
        key = m.group(1) or m.group(2)
        if "반도체" not in title or key in seen:
            continue
        seen.add(key)
        time_td = tr.select_one("td.time")
        posted = time_td.get_text(strip=True).replace(".", "-") if time_td else None
        result.append({
            "id": key,
            "title": title,
            "url": a["href"],
            "posted_at": posted,
            "apply_start": None,
            "deadline": None,
        })
    return result
