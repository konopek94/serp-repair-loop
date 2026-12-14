import argparse
import json
import os
import re
import sys
from dataclasses import asdict
from datetime import UTC, datetime

from serp_loop import fixtures
from serp_loop.capture import capture
from serp_loop.drift import problems
from serp_loop.parser import parse
from serp_loop.repair import repair
from serp_loop.scrub import scrub


def check() -> int:
    """Compare live pages with the reference and save each broken page as a fixture."""
    key = os.environ["SEARCHAPI_KEY"]
    queries = (fixtures.ROOT / "queries.txt").read_text().split("\n")
    broken = 0
    for query in filter(None, queries):
        html, expected = scrub(*capture(query, key))
        found = problems(expected, parse(html))
        print(f"{'BROKEN' if found else 'ok':7} {query} {'; '.join(found)}")
        if found:
            broken += 1
            slug = re.sub(r"\W+", "-", query)
            fixtures.save(f"{datetime.now(UTC):%Y%m%d-%H%M%S}-{slug}", html, expected)
    if path := os.environ.get("GITHUB_OUTPUT"):
        with open(path, "a") as out:
            out.write(f"broken={broken}\n")
    return 0


def run_repair() -> int:
    outcome = repair()
    (fixtures.ROOT / "run.json").write_text(json.dumps(asdict(outcome), indent=2) + "\n")
    print(json.dumps(asdict(outcome), indent=2))
    return 0 if outcome.fixed else 1


def simulate() -> int:
    """Save a copy of the synthetic page with a changed layout, to exercise the loop."""
    html, expected = fixtures.load(fixtures.FIXTURES / "synthetic-basic")
    html = html.replace('<li class="b_algo">', '<li class="res_card">')
    html = re.sub(r"<h2>(.*?)</h2>", r'<div class="res_head">\1</div>', html)
    html = html.replace('class="b_caption"', 'class="res_body"')
    print(fixtures.save("simulated-redesign", html, expected))
    return 0


def main() -> None:
    cli = argparse.ArgumentParser(prog="serp-loop")
    commands = {"check": check, "repair": run_repair, "simulate": simulate}
    cli.add_argument("command", choices=commands)
    sys.exit(commands[cli.parse_args().command]())
