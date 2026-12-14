"""Turn a live page into a fixture that is safe to commit and to show an agent.

Every word and link becomes a placeholder, the same one in the page and in the expected
results. The markup the parser depends on stays, while third-party text, and any prompt
injection hidden in it, does not.
"""

import base64
import hashlib
import re
import secrets
from urllib.parse import parse_qs, urlsplit

from bs4 import BeautifulSoup
from bs4.element import NavigableString

DROP_TAGS = ["script", "style", "svg", "noscript", "iframe", "meta", "link", "img", "template"]
KEEP_ATTRS = {"class", "id", "role"}
SAFE_TOKEN = re.compile(r"[A-Za-z_][\w-]{0,40}")


def unwrap(link: str) -> str:
    """Return the target of a Bing click-tracking link, or the link itself."""
    parts = urlsplit(link)
    if not (parts.netloc.endswith("bing.com") and parts.path.startswith("/ck/")):
        return link
    target = parse_qs(parts.query).get("u", [""])[0]
    if not target.startswith("a1"):
        return link
    raw = target[2:]
    return base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)).decode()


def scrub(html: str, expected: list[dict[str, str]]) -> tuple[str, list[dict[str, str]]]:
    salt = secrets.token_hex(8)  # unsalted hashes of common words would be easy to reverse

    def token(value: str) -> str:
        return hashlib.sha256((salt + value).encode()).hexdigest()[:8]

    def text(value: str) -> str:
        return re.sub(r"\w+", lambda m: "w" + token(m.group().lower()), value)

    def link(value: str) -> str:
        return f"https://example.com/{token(unwrap(value).rstrip('/'))}"

    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(DROP_TAGS):
        tag.decompose()
    for node in soup.find_all(string=True):
        if type(node) is not NavigableString:  # comments, doctype, CDATA
            node.extract()
        else:
            node.replace_with(text(node))
    for tag in soup.find_all(True):
        attrs: dict[str, str] = {}
        for name, value in tag.attrs.items():
            if name == "href":
                attrs["href"] = link(str(value))
            elif name in KEEP_ATTRS:
                words = value if isinstance(value, list) else str(value).split()
                kept = " ".join(w for w in words if SAFE_TOKEN.fullmatch(w))
                if kept:
                    attrs[name] = kept
        tag.attrs = attrs  # type: ignore[assignment]
    clean = [
        {"title": text(r["title"]), "link": link(r["link"]), "snippet": text(r["snippet"])}
        for r in expected
    ]
    return str(soup), clean
