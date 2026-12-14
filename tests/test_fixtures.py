from pathlib import Path

import pytest

from serp_loop.drift import problems
from serp_loop.fixtures import FIXTURES, load
from serp_loop.parser import parse


@pytest.mark.parametrize("folder", sorted(FIXTURES.iterdir()), ids=lambda f: f.name)
def test_parser_matches_reference(folder: Path) -> None:
    html, expected = load(folder)
    actual = parse(html)
    assert problems(expected, actual) == [], f"page: {folder}/page.html"
