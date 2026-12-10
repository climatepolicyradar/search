import html
import re
from typing import Annotated

from pydantic import AfterValidator

SHORT_TEXT_MAX_CHARS = 300

# Only real tags, which start with a letter or "/". Prose like "< 1.5C and
# emissions > 0" must survive.
HTML_TAG = re.compile(r"</?[a-zA-Z][^<>]*>")

# A cut ends at the last of these within the limit, if one is near enough to
# it, so a quote doesn't stop mid-word or mid-clause.
SENTENCE_END = re.compile(r"[.;:!?](?=\s)|\n")
# How far back from the limit a cut may move, so it doesn't drop too much.
MIN_KEPT = 0.6


def unescape(text: str) -> str:
    """Turn HTML entities like `&amp;` back into the characters they stand for."""
    # Some are escaped twice ("&amp;nbsp;"), so unescape up to 3 times.
    for _ in range(3):
        unescaped = html.unescape(text)
        if unescaped == text:
            break
        text = unescaped
    return text


def plain_text(text: str) -> str:
    """Drop the HTML some descriptions are stored with, e.g. `<p>`, `<br>`."""
    # `split()` also treats the non-breaking spaces from `&nbsp;` as spaces.
    return " ".join(HTML_TAG.sub(" ", unescape(text)).split())


def cut(text: str, max_chars: int | None) -> str:
    """Cut at a sentence end, or else a space, and mark the cut with "…"."""
    if max_chars is None or len(text) <= max_chars:
        return text
    window = text[:max_chars]
    earliest = int(max_chars * MIN_KEPT)
    sentence_ends = [match.end() for match in SENTENCE_END.finditer(window, earliest)]
    if sentence_ends:
        end = sentence_ends[-1]
    else:
        space = window.rfind(" ", earliest)
        end = space if space != -1 else max_chars
    return window[:end].rstrip() + " …"


def _short_text(text: str) -> str:
    return cut(
        max_chars=SHORT_TEXT_MAX_CHARS,
        text=plain_text(text),
    )


Unescaped = Annotated[str, AfterValidator(unescape)]
ShortText = Annotated[str, AfterValidator(_short_text)]
