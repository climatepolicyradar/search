"""
What the search tools return to the model.

A full `Document` carries every label relationship and related document, so
ten of them fill much of a model's context window. These keep what a model
needs to choose a result, quote it, and look it up again by id.
"""

from collections.abc import Mapping
from typing import Self

from pydantic import BaseModel

from api.mcp.text import Unescaped, cut, unescape
from search.label import LabelSearchResult
from search.passage import Passage

PASSAGE_TEXT_MAX_CHARS = 1500
# Enough for the model to recognise a topic; some have hundreds.
ALTERNATIVE_NAMES_MAX = 5


class PassageHit(BaseModel):
    text_block_id: str
    document_id: str
    principal_id: str | None
    # The law's title, so the model can cite a passage without another call.
    # None when no document with that id was found.
    document_title: str | None
    heading: Unescaped | None
    text: str
    text_truncated: bool
    pages: list[int]

    @classmethod
    def from_passage(
        cls,
        passage: Passage,
        titles: Mapping[str, str],
        max_chars: int | None = PASSAGE_TEXT_MAX_CHARS,
    ) -> Self:
        """
        Trim a passage, cutting long text and flagging that it was cut.

        :param titles: Document titles by id, from `document_titles`.
        :param max_chars: `None` keeps the full text, for get_passage.
        """
        # Keep "<" in prose, since passages get quoted.
        text = unescape(passage.text)
        truncated = max_chars is not None and len(text) > max_chars
        return cls(
            text_block_id=passage.text_block_id,
            document_id=passage.document_id,
            principal_id=passage.principal_id,
            document_title=titles.get(title_id(passage)),
            heading=passage.heading_text,
            text=cut(text, max_chars) if truncated else text,
            text_truncated=truncated,
            pages=passage.pages,
        )


def title_id(passage: Passage) -> str:
    """The id to take a passage's title from: its law's Principal, if it has one."""
    return passage.principal_id or passage.document_id


class PassageResults(BaseModel):
    results: list[PassageHit]
    has_more: bool


class PassageInContext(BaseModel):
    passage: PassageHit
    # In reading order, nearest last for `before` and nearest first for `after`.
    before: list[PassageHit]
    after: list[PassageHit]


def worth_quoting(passage: Passage) -> bool:
    """
    False for blocks that use up a result without saying anything quotable.

    Uses the layout flags set when passages are indexed: headings, page
    headers and footers, tables of contents and reference lists.
    """
    return not (
        passage.looks_like_short_heading
        or passage.is_page_header_or_footer
        or passage.looks_like_table_of_contents
        or passage.looks_like_reference_list
    )


def dedupe_passages(passages: list[Passage]) -> list[Passage]:
    """
    Drop repeated text, keeping the best ranked copy.

    The same text comes back from each version of a law, and from near
    identical documents like successive UN submissions.
    """
    seen: set[str] = set()
    unique: list[Passage] = []
    for passage in passages:
        key = " ".join(passage.text.split()).casefold()
        if key not in seen:
            seen.add(key)
            unique.append(passage)
    return unique


class TopicHit(BaseModel):
    id: str
    name: str
    alternative_names: list[str]

    @classmethod
    def from_label(cls, label: LabelSearchResult) -> Self:
        """Keep a topic's id and names, dropping its relationships."""
        return cls(
            id=label.id,
            name=label.value,
            alternative_names=label.alternative_labels[:ALTERNATIVE_NAMES_MAX],
        )


class TopicResults(BaseModel):
    results: list[TopicHit]


class FeedbackSent(BaseModel):
    """What the model tells the user after sending feedback."""

    message: str
