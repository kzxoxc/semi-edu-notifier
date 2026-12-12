"""사이트 J: POSTECH 환동해 글로컬 연합 아카데미(POPENS) 교육신청.

목록: 정적 HTML 카드(div.item). 접수기간/교육기간이 구조화돼 있어 채운다.
이차전지·바이오·AI 과정도 같이 올라오므로 제목에 '반도체'/'나노'가 든 것만 가져온다.
"""
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from . import retry_session

LIST_URL = "https://popens.postech.ac.kr/contents/03_apply/sub01.html"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}
NO_RE = re.compile(r"[?&]no=(\d+)")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
KEYWORDS = ("반도체", "나노")


def _range(item, label):
    """<li><em>라벨</em><p>시작 ~ 끝</p></li> 에서 [시작, 끝] 반환 (없으면 빈 리스트)."""
    for li in item.select("ul.date li"):
        em = li.find("em")
        if em and em.get_text(strip=True) == label:
            return DATE_RE.findall(li.get_text(" "))
    return []


def fetch():
    resp = retry_session().get(LIST_URL, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    resp.encoding = "utf-8"
    soup = BeautifulSoup(resp.text, "html.parser")

    result, seen = [], set()
    for item in soup.select("div.item"):
        a = item.select_one("a.button[href]")
        h2 = item.find("h2")
        m = a and NO_RE.search(a["href"])
        if not m or not h2 or m.group(1) in seen:
            continue
        title = h2.get_text(" ", strip=True)
        if not any(k in title for k in KEYWORDS):
            continue
        seen.add(m.group(1))
        apply_r, period_r = _range(item, "접수기간"), _range(item, "교육기간")
        result.append({
            "id": m.group(1),
            "title": title,
            "url": urljoin(LIST_URL, a["href"]),
            "posted_at": apply_r[0] if apply_r else None,
            "apply_start": apply_r[0] if apply_r else None,
            "deadline": apply_r[1] if len(apply_r) > 1 else None,
            "period_start": period_r[0] if period_r else None,
            "period_end": period_r[1] if len(period_r) > 1 else None,
        })
    return result
