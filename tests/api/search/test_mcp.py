import logging
from typing import Any

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from api.documents.models import LabelLink
from api.labels.models import VespaLabel
from api.mcp.tools import MAX_FILTER_VALUES, MAX_PAGE, MAX_QUERY_CHARS
from api.search.models import SearchHit
from api.search.schemas import MCPSearchResults
from api.state import State
from search.engines import OrderBy, Pagination, VespaError
from tests.api.labels.storage import StubLabelStorage
from tests.api.search.storage import StubDocumentSearchStorage


async def _load_taxonomy(state: State) -> None:
    await state.taxonomy._refresh()


async def _load_topic(label_storage: StubLabelStorage, state: State) -> None:
    label_storage.add(VespaLabel(id="concept::Q1343", type="concept", value="adaptation finance"))
    await _load_taxonomy(state)


async def _search(mcp: Client, arguments: dict[str, Any]) -> MCPSearchResults:
    result = await mcp.call_tool("search_documents", {"query": "adaptation"} | arguments)
    return MCPSearchResults.model_validate(result.structured_content)


async def test_labels_are_split_into_geographies_regions_and_categories(
    document_search: StubDocumentSearchStorage,
    state: State,
    mcp: Client,
) -> None:
    await _load_taxonomy(state)
    links = [
        LabelLink(id="subdivision::KE-01", relationship="geography"),
        LabelLink(id="country::KEN", relationship="geography"),
        LabelLink(id="region::SSF", relationship="geography"),
        LabelLink(id="category::Law", relationship="category"),
    ]
    document_search.add(SearchHit(id="a", type="principal", published_date=1577836800, labels=links))
    result = (await _search(mcp, {})).results[0]
    assert result.geographies == ["Baringo", "Kenya"]
    assert result.regions == ["Sub-Saharan Africa"]
    assert result.published_date == "2020-01-01"
    assert result.categories == ["Law"]


async def test_a_country_linked_by_another_relationship_is_not_a_geography(
    document_search: StubDocumentSearchStorage,
    state: State,
    mcp: Client,
) -> None:
    await _load_taxonomy(state)
    link = LabelLink(id="country::KEN", relationship="concept")
    document_search.add(SearchHit(id="a", type="principal", labels=[link]))
    assert (await _search(mcp, {})).results[0].geographies == []


async def test_descriptions_are_plain_text_and_cut_short(
    document_search: StubDocumentSearchStorage,
    mcp: Client,
) -> None:
    html = "<p>Adaptation &amp; " + "finance " * 100 + "</p>"
    document_search.add(SearchHit(id="a", type="principal", description=html))
    description = (await _search(mcp, {})).results[0].description
    assert description is not None
    assert description.startswith("Adaptation & finance")
    assert description.endswith("finance …")


async def test_searches_by_relevance_without_bolding(
    document_search: StubDocumentSearchStorage,
    mcp: Client,
) -> None:
    await _search(mcp, {"limit": 5, "page": 3})
    request = document_search.requests[-1]
    assert request.order_by == [OrderBy(field="relevance", direction="desc")]
    assert request.pagination == Pagination(page_token=3, page_size=5)
    assert request.msm == 0.0
    assert request.bolding is False


async def test_filters_reach_storage_without_a_principal_filter(
    document_search: StubDocumentSearchStorage,
    label_storage: StubLabelStorage,
    state: State,
    mcp: Client,
) -> None:
    await _load_topic(label_storage, state)
    await _search(mcp, {"geographies": ["KEN"], "regions": ["Sub-Saharan Africa"], "topics": ["Q1343"]})
    filters = document_search.requests[-1].filters
    assert filters is not None
    sent = filters.model_dump_json()
    assert "country::KEN" in sent
    assert "region::SSF" in sent
    assert "concept::Q1343" in sent
    assert "status::Principal" not in sent


async def test_has_more_when_later_pages_have_results(document_search: StubDocumentSearchStorage, mcp: Client) -> None:
    document_search.add(*[SearchHit(id=str(number), type="principal") for number in range(5)])
    assert (await _search(mcp, {"limit": 2, "page": 2})).has_more is True


async def test_no_more_on_the_last_page(document_search: StubDocumentSearchStorage, mcp: Client) -> None:
    document_search.add(*[SearchHit(id=str(number), type="principal") for number in range(4)])
    assert (await _search(mcp, {"limit": 2, "page": 2})).has_more is False


async def test_a_page_below_one_is_rejected(mcp: Client) -> None:
    with pytest.raises(ToolError):
        await _search(mcp, {"page": 0})


async def test_a_topic_name_points_the_model_to_search_topics(state: State, mcp: Client) -> None:
    await _load_taxonomy(state)
    with pytest.raises(ToolError, match="search_topics"):
        await _search(mcp, {"topics": ["adaptation"]})


async def test_a_country_name_asks_for_its_iso_code(mcp: Client) -> None:
    with pytest.raises(ToolError, match="ISO 3166-1 alpha-3"):
        await _search(mcp, {"geographies": ["Kenya"]})


async def test_an_impossible_date_range_asks_the_model_to_swap_the_dates(mcp: Client) -> None:
    with pytest.raises(ToolError, match="Swap them"):
        await _search(mcp, {"published_after": "2024-01-01", "published_before": "2020-01-01"})


async def test_a_vespa_failure_gets_a_fixed_message(
    document_search: StubDocumentSearchStorage,
    mcp: Client,
) -> None:
    document_search.fail_with(VespaError("secret upstream detail", status_code=503))
    with pytest.raises(ToolError) as error:
        await _search(mcp, {})
    assert "unavailable right now" in str(error.value)
    assert "secret" not in str(error.value)


async def test_an_unknown_topic_id_is_rejected_not_silently_empty(document_search: StubDocumentSearchStorage, state: State, mcp: Client) -> None:
    await _load_taxonomy(state)
    with pytest.raises(ToolError, match="isn't a topic we have"):
        await _search(mcp, {"topics": ["Q999999"]})
    assert document_search.requests == []


async def test_topics_before_the_taxonomy_loads_say_try_again(
    document_search: StubDocumentSearchStorage,
    mcp: Client,
    caplog: pytest.LogCaptureFixture,
) -> None:
    with pytest.raises(ToolError, match="Try again shortly"):
        await _search(mcp, {"topics": ["concept::Q1343"]})
    assert document_search.requests == []
    assert any(record.levelno == logging.ERROR and record.message.startswith("Error:") for record in caplog.records)


@pytest.mark.parametrize("query", ["   ", "a" * (MAX_QUERY_CHARS + 1)])
async def test_a_blank_or_overlong_query_is_rejected(document_search: StubDocumentSearchStorage, mcp: Client, query: str) -> None:
    with pytest.raises(ToolError):
        await _search(mcp, {"query": query})
    assert document_search.requests == []


# Valid values, so only the count can be what's rejected.
@pytest.mark.parametrize(
    ("arg", "value"),
    [
        ("geographies", "KEN"),
        ("regions", "Europe & Central Asia"),
        ("categories", "Law"),
        ("response_areas", "Adaptation"),
        ("topics", "concept::Q1343"),
    ],
)
async def test_too_many_filter_values_is_rejected(document_search: StubDocumentSearchStorage, mcp: Client, arg: str, value: str) -> None:
    with pytest.raises(ToolError, match="at most"):
        await _search(mcp, {arg: [value] * (MAX_FILTER_VALUES + 1)})
    assert document_search.requests == []


async def test_a_page_past_the_max_is_rejected(document_search: StubDocumentSearchStorage, mcp: Client) -> None:
    with pytest.raises(ToolError):
        await _search(mcp, {"page": MAX_PAGE + 1})
    assert document_search.requests == []
