import re
from pathlib import Path

from search.engines.dev_vespa import Settings

VESPA_APP_DIR = Path(__file__).resolve().parents[2] / "vespa" / "app"
# we try not to use 8080 as this _might_ be the currently running local server
_PORT = 8089
_TEST_SETTINGS = Settings(
    vespa_endpoint=f"http://localhost:{_PORT}",  # type: ignore[arg-type]
    vespa_read_token="",  # nosec B106
)


def first_production_text(rhs: str) -> str:
    """
    Literal text for an RHS production list's first alternative.

    Enough to feed as content that a rewritten query should match on at
    least one alternative - doesn't need to reproduce the full production
    list, quoted phrase or bare word alike.
    """
    quoted = re.match(r'\s*[?=+$-]?"([^"]*)"', rhs)
    if quoted:
        return quoted.group(1)
    bare = re.match(r"\s*[?=+$-]?(\S+)", rhs)
    return bare.group(1) if bare else rhs.strip()


def rule_cases(*filenames: str) -> list[tuple[str, str, str]]:
    """
    Derive (case_id, query, rewrite_text) from every rule across the given .sr files.

    Reads the actual files under `vespa/app/rules/` so a new rule is covered
    automatically.
    """
    cases: dict[str, str] = {}
    for filename in filenames:
        path = VESPA_APP_DIR / "rules" / filename
        for line in path.read_text().splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or stripped.startswith("@"):
                continue
            match = re.match(r"(?P<lhs>.*?)(?:->|\+>)(?P<rhs>.*);\s*$", stripped)
            if match is None:
                continue
            lhs = match["lhs"].strip()
            cases.setdefault(lhs, first_production_text(match["rhs"]))

    return [
        (re.sub(r"[^a-z0-9]+", "-", lhs.lower()).strip("-"), lhs, rewrite_text)
        for lhs, rewrite_text in sorted(cases.items())
    ]
