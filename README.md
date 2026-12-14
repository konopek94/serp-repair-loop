# serp-repair-loop

A small loop that keeps a search-results parser working. A nightly GitHub Action notices when
the parser breaks, Claude Code repairs it, plain code checks the fix, and a human merges the PR.

Built as a small project to try the idea on [SearchApi](https://www.searchapi.io/).

## How it works

1. **Notice.** `serp-loop check` fetches a few Bing pages through SearchApi and compares this
   repo's parser with SearchApi's own JSON. No model is involved.
2. **Save.** A page that fails becomes a fixture. Words and links are replaced with placeholders
   first, so no third-party text is committed and no text from the page reaches the agent.
3. **Repair.** `serp-loop repair` gives Claude Code the failing tests. It can read the repo and
   edit `parser.py`, nothing else. It has no shell and can't run the tests itself.
4. **Check.** The new page and every older fixture must pass. A failure goes back to the agent, up
   to 3 attempts.
5. **Hand off.** A pass opens a PR, anything else opens an issue. Nothing merges by itself.

Every saved page stays as a fixture, so a layout that broke once is tested from then on.

## Limits

- USD 1 and 3 attempts per repair. The cost of each run is in the PR or issue.
- Off switch: the nightly job runs only while the repository variable `LOOP_ENABLED` is `true`.
- The parser may import only `bs4` and `re`, checked before its code runs.
- The job that runs the agent has no write access to the repo. The job that opens the PR never
  runs the agent's code.
- SearchApi's JSON is the reference, so a mistake there looks like a mistake here.

## Run it

```bash
uv sync
uv run pytest
uv run serp-loop simulate   # adds a page with a changed layout
uv run serp-loop repair     # needs Claude Code
uv run serp-loop check      # needs SEARCHAPI_KEY
```

The nightly job needs the secrets `SEARCHAPI_KEY` and `CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`), and permission for
GitHub Actions to create pull requests (Settings > Actions > General).
