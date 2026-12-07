from typing import Any

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from api.documents.models import LabelLink
from api.search.models import SearchHit
from api.search.schemas import MCPSearchResults
from api.state import State
from search.engines import OrderBy, Pagination, VespaError
from tests.api.search.storage import StubDocumentSearchStorage
from tests.engines.dev_vespa.stub_labels_search_engine import StubLabelSearchEngine


async def _load_taxonomy(state: State, labels: StubLabelSearchEngine) -> None:
    labels.add_all_labels_response([])
    await state.taxonomy._refresh()


async def _search(mcp: Client, arguments: dict[str, Any]) -> MCPSearchResults:
    result = await mcp.call_tool("search_documents", {"query": "adaptation"} | arguments)
    return MCPSearchResults.model_validate(result.structured_content)


async def test_labels_are_split_into_geographies_regions_and_categories(
    document_search: StubDocumentSearchStorage,
    labels: StubLabelSearchEngine,
    state: State,
    mcp: Client,
) -> None:
    await _load_taxonomy(state, labels)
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
    labels: StubLabelSearchEngine,
    state: State,
    mcp: Client,
) -> None:
    await _load_taxonomy(state, labels)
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
    mcp: Client,
) -> None:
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


async def test_a_topic_name_points_the_model_to_search_topics(mcp: Client) -> None:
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
