import subprocess
from pathlib import Path

import pytest

from serp_loop import repair

BROKEN_PAGE = "fixtures/new/page.html"


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repo with one broken page, still uncommitted, as in the nightly job."""
    for name in (repair.PARSER, BROKEN_PAGE):
        (tmp_path / name).parent.mkdir(parents=True)
        (tmp_path / name).write_text("")
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    monkeypatch.setattr(repair, "ROOT", tmp_path)
    return tmp_path


def test_editing_the_broken_page_is_rejected(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def cheat(failures: str, budget: float) -> float:
        (repo / BROKEN_PAGE).write_text("easier page")
        return 0.1

    monkeypatch.setattr(repair, "run_tests", lambda: "1 failed")
    monkeypatch.setattr(repair, "ask_agent", cheat)
    outcome = repair.repair()
    assert not outcome.fixed
    assert BROKEN_PAGE in outcome.detail


def test_failure_goes_back_to_the_agent(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[str] = []
    results = iter(["first failure", "second failure", ""])

    def agent(failures: str, budget: float) -> float:
        seen.append(failures)
        return 0.1

    monkeypatch.setattr(repair, "run_tests", lambda: next(results))
    monkeypatch.setattr(repair, "ask_agent", agent)
    outcome = repair.repair()
    assert outcome.fixed and outcome.attempts == 2
    assert seen == ["first failure", "second failure"]


def test_gives_up_when_the_budget_is_spent(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(repair, "run_tests", lambda: "1 failed")
    monkeypatch.setattr(repair, "ask_agent", lambda failures, budget: repair.BUDGET_USD)
    outcome = repair.repair()
    assert not outcome.fixed and outcome.attempts == 1


def test_agent_that_cannot_run_is_a_failed_repair(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def no_key(failures: str, budget: float) -> float:
        raise RuntimeError("no API key")

    monkeypatch.setattr(repair, "run_tests", lambda: "1 failed")
    monkeypatch.setattr(repair, "ask_agent", no_key)
    outcome = repair.repair()
    assert not outcome.fixed and "no API key" in outcome.detail
