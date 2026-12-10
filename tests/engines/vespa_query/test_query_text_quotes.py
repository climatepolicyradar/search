"""Unit tests for splitting a query into free text + exact phrases."""

import pytest

from search.engines.vespa_query.query_text_modifiers import (
    ParsedQuery,
    _parse_query,
    _strip_quotes,
)


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ('UK "climate act"', ParsedQuery(free_text="UK", phrases=["climate act"])),
        ('"net zero" "by 2050"', ParsedQuery(free_text="", phrases=["net zero", "by 2050"])),
        ('"climate act', ParsedQuery(free_text="", phrases=["climate act"])),  # unclosed trailing quote
        ('"net zero"', ParsedQuery(free_text="", phrases=["net zero"])),
        ('"$100"', ParsedQuery(free_text="", phrases=["$100"])),
        ('brazil "net zero" policy', ParsedQuery(free_text="brazil policy", phrases=["net zero"])),
        ("climate change", ParsedQuery(free_text="climate change", phrases=[])),
        ('"nature-based solutions"', ParsedQuery(free_text="", phrases=["nature-based solutions"])),
        ('"---"', ParsedQuery(free_text="", phrases=[])),
        ("", ParsedQuery(free_text="", phrases=[])),
        (None, ParsedQuery(free_text="", phrases=[])),
    ],
)
def test_parse_query(query: str | None, expected: ParsedQuery) -> None:
    assert _parse_query(query) == expected


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ('"powering past coal"', "powering past coal"),
        ('brazil "net zero"', "brazil net zero"),
        ('"unterminated', "unterminated"),
        ("climate change", "climate change"),
        ("", ""),
    ],
)
def test_strip_quotes(query: str, expected: str) -> None:
    assert _strip_quotes(query) == expected
