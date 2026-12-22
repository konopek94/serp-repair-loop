"""Compare parser output with the reference results. Plain code, no model."""

import re

MIN_MATCH = 0.9
MIN_CUT_WORDS = 20

Results = list[dict[str, str]]


def _norm(text: str) -> str:
    return " ".join(re.findall(r"\w+", text.lower()))


def _same_title(a: str, b: str) -> bool:
    # A page may cut a long title with an ellipsis, so a long shared prefix counts.
    x, y = _norm(a), _norm(b)
    return x == y or (min(len(x), len(y)) >= 20 and (x.startswith(y) or y.startswith(x)))


def _same_snippet(expected: str, actual: str) -> bool:
    # The page adds dates and cuts text, so most of the words matching is enough.
    words = _norm(expected).split()
    if len(set(words) & set(_norm(actual).split())) >= 0.7 * len(set(words)):
        return True
    # The reference can hold the full text of list items the page cuts with an ellipsis.
    # The missing words are not on the page, so each visible piece must match exactly instead.
    if "…" not in actual or len(_norm(actual).split()) < MIN_CUT_WORDS:
        return False
    return all(
        f" {_norm(piece)} " in f" {' '.join(words)} " for piece in actual.split("…") if _norm(piece)
    )


def problems(expected: Results, actual: Results) -> list[str]:
    """Return what is wrong with `actual`; an empty list means the parser is healthy."""
    if not expected:
        raise ValueError("reference has no results, so there is nothing to compare with")
    by_link = {r["link"]: r for r in actual}
    found = [(e, by_link[e["link"]]) for e in expected if e["link"] in by_link]
    with_snippet = [(e, a) for e, a in found if e["snippet"]]
    checks = [
        ("results found", len(found), len(expected)),
        ("titles correct", sum(_same_title(e["title"], a["title"]) for e, a in found), len(found)),
        (
            "snippets correct",
            sum(_same_snippet(e["snippet"], a["snippet"]) for e, a in with_snippet),
            len(with_snippet),
        ),
    ]
    out = [f"{name}: {ok}/{total}" for name, ok, total in checks if ok < total * MIN_MATCH]
    extra = len(actual) - len(found)
    if extra > max(3, len(expected) // 2):
        out.append(f"results not in the reference: {extra}")
    return out
