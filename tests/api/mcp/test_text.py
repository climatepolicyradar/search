from pydantic import BaseModel

from api.mcp.text import SHORT_TEXT_MAX_CHARS, ShortText, cut, plain_text


class Short(BaseModel):
    text: ShortText


def test_long_short_text_is_cut_with_an_ellipsis() -> None:
    text = Short(text="word " * 200).text
    assert len(text) <= SHORT_TEXT_MAX_CHARS + 2 and text.endswith("word …")


def test_short_text_at_the_limit_is_kept_whole() -> None:
    text = "x" * SHORT_TEXT_MAX_CHARS
    assert Short(text=text).text == text


def test_plain_text_strips_html() -> None:
    text = "<p>An act about<br>climate &amp; energy.</p>\n"
    assert plain_text(text) == "An act about climate & energy."


def test_double_escaped_entities_are_unescaped() -> None:
    text = "air quality.&amp;nbsp;It &amp;amp; more"
    assert plain_text(text) == "air quality. It & more"


def test_double_escaped_tags_are_still_stripped() -> None:
    text = "&amp;lt;p&amp;gt;An act&amp;lt;/p&amp;gt;"
    assert plain_text(text) == "An act"


def test_comparison_signs_in_prose_are_not_mistaken_for_tags() -> None:
    text = "Keep warming < 1.5C and emissions > 0 by 2050"
    assert plain_text(text) == text


def test_escaped_angle_brackets_are_not_mistaken_for_tags() -> None:
    text = "Targets &lt;2C&gt; apply"
    assert plain_text(text) == "Targets <2C> apply"


def test_cut_ends_at_a_sentence_end() -> None:
    text = cut(text="The Committee must publish its advice. " * 100, max_chars=1500)
    assert len(text) <= 1502 and text.endswith("advice. …")


def test_cut_ends_at_a_clause_break() -> None:
    # Legislation often has no full stops, just numbered clauses on new lines.
    text = "(1) the Secretary of State must lay a report before Parliament\n" * 50
    assert cut(text=text, max_chars=1500).endswith("before Parliament …")


def test_cut_without_sentence_ends_ends_at_a_space() -> None:
    text = cut(text="word " * 400, max_chars=1500)
    assert text.endswith("word …") and "wor …" not in text
