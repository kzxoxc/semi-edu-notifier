"""사이트 I: SETEC 반도체장비기술교육센터(한국기술교육대) 공지사항.

월별 정규교육 일정·접수안내가 공지로 올라온다. 표(board-table) 정적 HTML, 1페이지만 본다.
접수기간이 구조화돼 있지 않아 apply_start/deadline은 비운다.
"""
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from . import retry_session

LIST_URL = "https://setec.koreatech.ac.kr/board?bo=gongji"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}
ID_RE = re.compile(r"[?&]id=(\d+)")


def fetch():
    resp = retry_session().get(LIST_URL, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    resp.encoding = "utf-8"
    soup = BeautifulSoup(resp.text, "html.parser")

    result = []
    for tr in soup.select("table.board-table tbody tr"):
        a = tr.select_one("td.subject a[href]")
        m = a and ID_RE.search(a["href"])
        if not m:
            continue
        tds = tr.find_all("td")
        result.append({
            "id": m.group(1),
            "title": a.get_text(" ", strip=True),
            "url": urljoin(LIST_URL, a["href"]),
            "posted_at": tds[3].get_text(strip=True) if len(tds) > 3 else None,
            "apply_start": None,
            "deadline": None,
        })
    return result
