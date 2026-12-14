import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "fixtures"


def save(name: str, html: str, expected: list[dict[str, str]]) -> Path:
    folder = FIXTURES / name
    folder.mkdir(parents=True)
    (folder / "page.html").write_text(html)
    (folder / "expected.json").write_text(json.dumps(expected, indent=2) + "\n")
    return folder


def load(folder: Path) -> tuple[str, list[dict[str, str]]]:
    html = (folder / "page.html").read_text()
    return html, json.loads((folder / "expected.json").read_text())
