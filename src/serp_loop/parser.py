"""Parse organic results from a Bing results page.

This is the only file the repair agent may edit.
"""

from bs4 import BeautifulSoup


def parse(html: str) -> list[dict[str, str]]:
    """Return organic results in page order, each with title, link and snippet."""
    soup = BeautifulSoup(html, "html.parser")
    results = []
    for item in soup.select("li.b_algo"):
        anchor = item.select_one("h2 a[href]")
        if anchor is None:
            continue
        snippet = (
            item.select_one(".b_caption p")
            or item.select_one("p.b_lineclamp2")
            or item.select_one("p[class*=b_lineclamp]")
        )
        # Some results show a list instead of a paragraph.
        parts = [snippet] if snippet else item.select(".b_caption .lisn_content li")
        results.append(
            {
                "title": anchor.get_text(" ", strip=True),
                "link": str(anchor["href"]),
                "snippet": " ".join(p.get_text(" ", strip=True) for p in parts),
            }
        )
    return results
