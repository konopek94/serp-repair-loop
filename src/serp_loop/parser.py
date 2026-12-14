"""Parse organic results from a Bing results page.

This is the only file the repair agent may edit.
"""

from bs4 import BeautifulSoup


def parse(html: str) -> list[dict[str, str]]:
    """Return organic results in page order, each with title, link and snippet."""
    soup = BeautifulSoup(html, "html.parser")
    results = []
    for item in soup.select("li.b_algo, li.res_card"):
        anchor = item.select_one("h2 a[href]") or item.select_one(
            ".res_head a[href]"
        )
        if anchor is None:
            continue
        snippet = (
            item.select_one(".b_caption p")
            or item.select_one(".res_body p")
            or item.select_one("p.b_lineclamp2")
            or item.select_one("p[class*=b_lineclamp]")
        )
        results.append(
            {
                "title": anchor.get_text(" ", strip=True),
                "link": str(anchor["href"]),
                "snippet": snippet.get_text(" ", strip=True) if snippet else "",
            }
        )
    return results
