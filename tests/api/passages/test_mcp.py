from typing import Any

import httpx2
import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from api.documents.models import DocumentMetadata
from api.labels.models import VespaLabel
from api.mcp.models import PassageInContext, PassageResults
from api.mcp.tools import MAX_FILTER_VALUES, MAX_QUERY_CHARS
from api.passages.mcp import document_titles
from api.state import State
from search.engines import OrderBy, VespaError
from search.passage import Passage
from search.vespa.passage import VespaPageBoxes, VespaPassage
from tests.api.documents.storage import StubDocumentMetadataStorage
from tests.api.labels.storage import StubLabelStorage
from tests.api.passages.storage import (
    SearchRequest,
    SearchWithinRequest,
    StubPassageStorage,
)


def _vespa_passage(text_block_id: str, content: str, document_id: str, principal_id: str | None, idx: int) -> VespaPassage:
    return VespaPassage(
        pages=[VespaPageBoxes(number=1)],
        principal_id=principal_id,
        document_id=document_id,
        id=text_block_id,
        content=content,
        idx=idx,
    )


def _passage(text_block_id: str, content: str) -> VespaPassage:
    return _vespa_passage(text_block_id=text_block_id, content=content, document_id="CCLW.document.1.0", principal_id="CCLW.family.1.0", idx=0)


def _titled(document_metadata: StubDocumentMetadataStorage) -> None:
    document_metadata.add(DocumentMetadata(id="CCLW.family.1.0", type="principal", title="Climate Change Act", root_ids=["CCLW.family.1.0"]))


async def _search(mcp: Client, arguments: dict[str, Any]) -> PassageResults:
    result = await mcp.call_tool("search_passages", {"query": "adaptation"} | arguments)
    return PassageResults.model_validate(result.structured_content)


async def _get(mcp: Client, arguments: dict[str, Any]) -> PassageInContext:
    result = await mcp.call_tool("get_passage", arguments)
    return PassageInContext.model_validate(result.structured_content)


def _last_search(storage: StubPassageStorage) -> SearchRequest:
    request = storage.requests[-1]
    assert isinstance(request, SearchRequest)
    return request


def _last_within(storage: StubPassageStorage) -> SearchWithinRequest:
    request = storage.requests[-1]
    assert isinstance(request, SearchWithinRequest)
    return request


async def _has_more(passage_storage: StubPassageStorage, mcp: Client, document_metadata: StubDocumentMetadataStorage, returned: int) -> bool:
    passage_storage.add(*[_passage(f"d::{number}", f"Passage {number}.") for number in range(returned)])
    _titled(document_metadata)
    return (await _search(mcp, {"limit": 2})).has_more


async def _refused_within(mcp: Client, arguments: dict[str, Any]) -> None:
    with pytest.raises(ToolError, match="can't be combined"):
        await _search(mcp, {"document_ids": ["d"]} | arguments)


async def test_without_documents_it_searches_every_passage_by_relevance(passage_storage: StubPassageStorage, mcp: Client) -> None:
    await _search(mcp, {"categories": ["Law"]})
    request = _last_search(passage_storage)
    assert [request.order_by, request.ranking_profile, request.bolding] == [[OrderBy(field="relevance", direction="desc")], "bm25_topic_boost", False]
    assert request.filters is not None and "category::category::Law::Law" in request.filters.model_dump_json()


async def test_with_documents_it_searches_within_them_without_filters(
    passage_storage: StubPassageStorage,
    document_metadata: StubDocumentMetadataStorage,
    mcp: Client,
) -> None:
    document_metadata.add(DocumentMetadata(id="CCLW.document.1.0", type="document", root_ids=["CCLW.document.1.0"]))
    await _search(mcp, {"document_ids": ["CCLW.document.1.0"]})
    request = _last_within(passage_storage)
    assert [request.document_ids, request.filters, request.msm] == [["CCLW.document.1.0"], None, 0.0]


async def test_documents_with_geographies_are_refused(passage_storage: StubPassageStorage, mcp: Client) -> None:
    await _refused_within(mcp, {"geographies": ["KEN"]})
    assert passage_storage.requests == []


async def test_documents_with_regions_are_refused(mcp: Client) -> None:
    await _refused_within(mcp, {"regions": ["Sub-Saharan Africa"]})


async def test_documents_with_categories_are_refused(mcp: Client) -> None:
    await _refused_within(mcp, {"categories": ["Law"]})


async def test_documents_with_topics_are_refused(mcp: Client) -> None:
    await _refused_within(mcp, {"topics": ["Q1343"]})


async def test_topics_reach_storage(passage_storage: StubPassageStorage, label_storage: StubLabelStorage, state: State, mcp: Client) -> None:
    label_storage.add(VespaLabel(id="concept::Q1343", type="concept", value="adaptation finance"))
    await state.taxonomy._refresh()
    await _search(mcp, {"topics": ["Q1343"]})
    assert "concept::Q1343" in str(_last_search(passage_storage).filters)


async def test_regions_reach_storage(passage_storage: StubPassageStorage, mcp: Client) -> None:
    await _search(mcp, {"regions": ["Sub-Saharan Africa"]})
    assert "region::SSF" in str(_last_search(passage_storage).filters)


async def test_it_overfetches_and_drops_repeats_across_versions(
    passage_storage: StubPassageStorage,
    document_metadata: StubDocumentMetadataStorage,
    mcp: Client,
) -> None:
    same = "The Act sets a target for adaptation finance."
    passage_storage.add(_passage("v1::1", same), _passage("v2::1", same), _passage("v1::2", "Other text."))
    _titled(document_metadata)
    result = await _search(mcp, {"limit": 2})
    assert [_last_search(passage_storage).pagination.page_size, [hit.text_block_id for hit in result.results]] == [4, ["v1::1", "v1::2"]]


async def test_it_drops_repeats_across_documents(passage_storage: StubPassageStorage, mcp: Client) -> None:
    same = "Kenya will mobilise adaptation finance."
    passage_storage.add(_vespa_passage("a::1", same, "a", "ndc.1", 1), _vespa_passage("b::1", same, "b", "ndc.2", 1))
    assert len((await _search(mcp, {})).results) == 1


async def test_it_drops_headings_and_page_furniture(passage_storage: StubPassageStorage, document_metadata: StubDocumentMetadataStorage, mcp: Client) -> None:
    passage_storage.add(
        _passage("h", "Heading.").model_copy(update={"looks_like_short_heading": True}),
        _passage("f", "Footer.").model_copy(update={"is_page_header_or_footer": True}),
        _passage("toc", "Contents.").model_copy(update={"looks_like_table_of_contents": True}),
        _passage("ref", "References.").model_copy(update={"looks_like_reference_list": True}),
        _passage("body", "Body."),
    )
    _titled(document_metadata)
    assert [hit.text_block_id for hit in (await _search(mcp, {})).results] == ["body"]


async def test_passages_carry_their_document_title(passage_storage: StubPassageStorage, document_metadata: StubDocumentMetadataStorage, mcp: Client) -> None:
    passage_storage.add(_passage("p_1_b_1", "The Act sets a target."))
    _titled(document_metadata)
    assert (await _search(mcp, {})).results[0].document_title == "Climate Change Act"


async def test_no_more_when_fewer_than_an_overfetched_page_come_back(
    passage_storage: StubPassageStorage,
    document_metadata: StubDocumentMetadataStorage,
    mcp: Client,
) -> None:
    assert await _has_more(passage_storage, mcp, document_metadata, 2) is False


async def test_more_when_there_are_more_unique_passages_than_the_limit(
    passage_storage: StubPassageStorage,
    document_metadata: StubDocumentMetadataStorage,
    mcp: Client,
) -> None:
    assert await _has_more(passage_storage, mcp, document_metadata, 3) is True


async def test_more_when_a_full_overfetched_page_comes_back(
    passage_storage: StubPassageStorage,
    document_metadata: StubDocumentMetadataStorage,
    mcp: Client,
) -> None:
    assert await _has_more(passage_storage, mcp, document_metadata, 4) is True


async def test_a_vespa_failure_gets_a_fixed_message(passage_storage: StubPassageStorage, mcp: Client) -> None:
    passage_storage.fail_with(VespaError("secret upstream detail", status_code=503))
    with pytest.raises(ToolError) as error:
        await _search(mcp, {})
    assert ["unavailable right now. Try again shortly" in str(error.value), "secret" in str(error.value)] == [True, False]


async def _vespa_failure_message(passage_storage: StubPassageStorage, mcp: Client, error: VespaError) -> str:
    passage_storage.fail_with(error)
    with pytest.raises(ToolError) as raised:
        await _search(mcp, {})
    return str(raised.value)


async def test_a_throttled_vespa_asks_the_model_to_wait(passage_storage: StubPassageStorage, mcp: Client) -> None:
    assert "busy right now. Wait a few seconds" in await _vespa_failure_message(passage_storage, mcp, VespaError("x", status_code=429))


async def test_an_unreachable_vespa_suggests_trying_again(passage_storage: StubPassageStorage, mcp: Client) -> None:
    error = VespaError("x", status_code=None)
    error.__cause__ = httpx2.ConnectError("refused")
    assert "unavailable right now. Try again shortly" in await _vespa_failure_message(passage_storage, mcp, error)


async def test_a_vespa_timeout_suggests_a_shorter_query(passage_storage: StubPassageStorage, mcp: Client) -> None:
    assert "timed out. Try again with a shorter query" in await _vespa_failure_message(passage_storage, mcp, VespaError("x", status_code=504))


async def test_a_rejected_query_says_not_to_retry_it(passage_storage: StubPassageStorage, mcp: Client) -> None:
    assert "Don't retry the same call" in await _vespa_failure_message(passage_storage, mcp, VespaError("x", status_code=400))


async def test_a_vespa_500_says_retrying_wont_help(passage_storage: StubPassageStorage, mcp: Client) -> None:
    assert "Retrying won't help" in await _vespa_failure_message(passage_storage, mcp, VespaError("x", status_code=500))


async def test_an_unreadable_vespa_answer_says_retrying_wont_help(passage_storage: StubPassageStorage, mcp: Client) -> None:
    error = VespaError("x", status_code=None)
    error.__cause__ = ValueError("bad json")
    assert "Retrying won't help" in await _vespa_failure_message(passage_storage, mcp, error)


async def test_get_passage_returns_full_text_with_neighbours(
    passage_storage: StubPassageStorage,
    document_metadata: StubDocumentMetadataStorage,
    mcp: Client,
) -> None:
    long_text = "s.25 Climate Change Fund. " * 100
    passage_storage.add(_vespa_passage("d::70", "Before.", "d", None, 70), _vespa_passage("d::71", long_text, "d", None, 71), _vespa_passage("d::72", "After.", "d", None, 72))
    _titled(document_metadata)
    result = await _get(mcp, {"text_block_id": "d::71"})
    assert [result.passage.text, result.passage.text_truncated] == [long_text, False]
    assert [[hit.text_block_id for hit in result.before], [hit.text_block_id for hit in result.after]] == [["d::70"], ["d::72"]]


async def test_get_passage_at_the_start_of_a_document(passage_storage: StubPassageStorage, document_metadata: StubDocumentMetadataStorage, mcp: Client) -> None:
    passage_storage.add(_vespa_passage("d::0", "First.", "d", None, 0), _vespa_passage("d::1", "Second.", "d", None, 1))
    _titled(document_metadata)
    result = await _get(mcp, {"text_block_id": "d::0"})
    assert [result.passage.text_block_id, result.before] == ["d::0", []]


async def test_get_passage_with_no_context_is_just_the_passage(
    passage_storage: StubPassageStorage,
    document_metadata: StubDocumentMetadataStorage,
    mcp: Client,
) -> None:
    passage_storage.add(_vespa_passage("d::0", "First.", "d", None, 0), _vespa_passage("d::1", "Second.", "d", None, 1))
    _titled(document_metadata)
    result = await _get(mcp, {"text_block_id": "d::1", "context": 0})
    assert [result.before, result.passage.text_block_id, result.after] == [[], "d::1", []]


async def test_a_missing_passage_points_the_model_to_search_passages(mcp: Client) -> None:
    with pytest.raises(ToolError, match="No passage with id"):
        await _get(mcp, {"text_block_id": "nope::1"})


async def test_get_passage_context_is_capped(mcp: Client) -> None:
    with pytest.raises(ToolError):
        await _get(mcp, {"text_block_id": "d::71", "context": 4})


async def test_document_titles_are_looked_up_once_by_principal(document_metadata: StubDocumentMetadataStorage) -> None:
    _titled(document_metadata)
    passages = [Passage(document_id="v1", principal_id="CCLW.family.1.0"), Passage(document_id="v2", principal_id="CCLW.family.1.0"), Passage(document_id="CCLW.document.9.0")]
    titles = await document_titles(passages, document_metadata)
    assert [document_metadata.documents_requests, titles] == [[["CCLW.family.1.0", "CCLW.document.9.0"]], {"CCLW.family.1.0": "Climate Change Act"}]


async def test_no_passages_need_no_title_lookup(document_metadata: StubDocumentMetadataStorage) -> None:
    assert [await document_titles([], document_metadata), document_metadata.documents_requests] == [{}, []]


async def test_a_title_lookup_failure_surfaces(document_metadata: StubDocumentMetadataStorage) -> None:
    document_metadata.fail_with(VespaError("down", status_code=503))
    with pytest.raises(VespaError):
        await document_titles([Passage(document_id="d")], document_metadata)


async def test_an_unknown_document_id_is_rejected_not_silently_empty(
    passage_storage: StubPassageStorage,
    document_metadata: StubDocumentMetadataStorage,
    mcp: Client,
) -> None:
    document_metadata.add(DocumentMetadata(id="CCLW.document.1.0", type="document", root_ids=["CCLW.document.1.0"]))
    with pytest.raises(ToolError, match="No document with id 'missing', 'gone'"):
        await _search(mcp, {"document_ids": ["CCLW.document.1.0", "missing", "gone"]})
    assert passage_storage.requests == []


async def test_search_within_documents_looks_up_titles_once(
    passage_storage: StubPassageStorage,
    document_metadata: StubDocumentMetadataStorage,
    mcp: Client,
) -> None:
    document_metadata.add(DocumentMetadata(id="CCLW.document.1.0", type="document", title="Climate Change Act", root_ids=["CCLW.document.1.0"]))
    passage_storage.add(_vespa_passage("d::1", "The Act sets a target.", "CCLW.document.1.0", "CCLW.document.1.0", 1))
    result = await _search(mcp, {"document_ids": ["CCLW.document.1.0"]})
    # Once to check the id exists, which also gives the title.
    assert [document_metadata.documents_requests, result.results[0].document_title] == [[["CCLW.document.1.0"]], "Climate Change Act"]


async def test_known_titles_are_not_looked_up_again(document_metadata: StubDocumentMetadataStorage) -> None:
    known = {"CCLW.family.1.0": "Climate Change Act"}
    titles = await document_titles([Passage(document_id="v1", principal_id="CCLW.family.1.0")], document_metadata, known=known)
    assert [titles, document_metadata.documents_requests] == [known, []]


@pytest.mark.parametrize("query", ["   ", "a" * (MAX_QUERY_CHARS + 1)])
async def test_a_blank_or_overlong_query_is_rejected(passage_storage: StubPassageStorage, mcp: Client, query: str) -> None:
    with pytest.raises(ToolError):
        await _search(mcp, {"query": query})
    assert passage_storage.requests == []


# Valid values, so only the count can be what's rejected.
@pytest.mark.parametrize(
    ("arg", "value"),
    [
        ("document_ids", "CCLW.document.1.0"),
        ("geographies", "KEN"),
        ("regions", "Europe & Central Asia"),
        ("categories", "Law"),
        ("topics", "concept::Q1343"),
    ],
)
async def test_too_many_filter_values_is_rejected(passage_storage: StubPassageStorage, mcp: Client, arg: str, value: str) -> None:
    with pytest.raises(ToolError, match="at most"):
        await _search(mcp, {arg: [value] * (MAX_FILTER_VALUES + 1)})
    assert passage_storage.requests == []
