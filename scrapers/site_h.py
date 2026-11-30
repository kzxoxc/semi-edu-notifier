"""사이트 H: 한국나노기술원(KANC) 팹서비스 > 교육 > 공지사항.

목록: GET 정적 HTML (게시판 1페이지 = 상단 고정 공지 1건 + 일반 글 10건).
공지에 신청기간이 구조화돼 있지 않아 apply_start/deadline은 비운다 (제목의 [마감] 표기로 판단).
"""
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from . import retry_session

LIST_URL = "https://css.kanc.re.kr/cgnb02/snb05.do"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}
CID_RE = re.compile(r"cid=(\d+)")


def fetch():
    resp = retry_session().get(LIST_URL, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    resp.encoding = "utf-8"
    soup = BeautifulSoup(resp.text, "html.parser")

    result = []
    for tr in soup.select("div.board_list tbody tr"):
        a = tr.select_one("td.list_title a[href]")
        m = a and CID_RE.search(a["href"])
        if not m:
            continue
        date_td = tr.select_one("td.list_date")
        posted = date_td.get_text(strip=True).replace(".", "-") if date_td else None
        result.append({
            "id": m.group(1),
            "title": a.get_text(" ", strip=True),
            "url": urljoin(LIST_URL, a["href"]),
            "posted_at": posted,
            "apply_start": None,
            "deadline": None,
        })
    return result
