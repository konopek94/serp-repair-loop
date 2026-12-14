"""Fetch a results page and SearchApi's own parse of it."""

import httpx

API = "https://www.searchapi.io/api/v1/search"


def capture(query: str, api_key: str) -> tuple[str, list[dict[str, str]]]:
    headers = {"Authorization": f"Bearer {api_key}"}
    with httpx.Client(headers=headers, timeout=60) as client:
        response = client.get(API, params={"engine": "bing", "q": query})
        response.raise_for_status()
        data = response.json()
        html_url = data["search_metadata"]["html_url"]
        if httpx.URL(html_url).host != httpx.URL(API).host:
            raise ValueError("html_url points to another host; not sending the API key there")
        page = client.get(html_url)
        page.raise_for_status()
    expected = [
        {"title": r["title"], "link": r["link"], "snippet": r.get("snippet", "")}
        for r in data.get("organic_results", [])
    ]
    return page.text, expected
