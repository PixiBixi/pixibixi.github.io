#!/usr/bin/env python3
"""Refuse a commit that changes an article without its fact-check ledger.

Runs at the commit-msg stage: it reads the staged files and the message.
Every staged article under docs/ (added, modified or renamed) needs its
ledger factcheck/<path under docs>.md staged in the same commit, so the
ledger always describes the text it checked.

A commit that adds or changes no claim (typo, SEO title, link) is exempted
by this trailer in the commit message:

    Factcheck: skip

Index pages and the few non-article pages listed in EXEMPT have no ledger.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

EXEMPT = re.compile(
    r"(^|/)index\.md$"
    r"|^docs/(about|tags)\.md$"
    r"|^docs/misc/(sources|useful_links)\.md$"
)
SKIP_TRAILER = re.compile(r"^Factcheck:\s*skip\s*$", re.IGNORECASE | re.MULTILINE)


def staged_files() -> set[str]:
    out = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return {line for line in out.splitlines() if line}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: check_factcheck_ledger.py <commit-msg-file>", file=sys.stderr)
        return 2

    message = Path(argv[1]).read_text(encoding="utf-8")
    # Comment lines are stripped by git before the commit is written.
    message = "\n".join(l for l in message.splitlines() if not l.startswith("#"))
    if SKIP_TRAILER.search(message):
        return 0

    staged = staged_files()
    missing = sorted(
        f"{article} -> factcheck/{article.removeprefix('docs/')}"
        for article in staged
        if article.startswith("docs/")
        and article.endswith(".md")
        and not EXEMPT.search(article)
        and f"factcheck/{article.removeprefix('docs/')}" not in staged
    )
    if not missing:
        return 0

    print("Articles changed without their fact-check ledger:", file=sys.stderr)
    for line in missing:
        print(f"  {line}", file=sys.stderr)
    print(
        "\nRun the wiki-fact-check skill on the changed lines and stage the ledger,"
        "\nor add the trailer 'Factcheck: skip' if the commit changes no claim.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
