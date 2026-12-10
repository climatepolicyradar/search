import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from api.labels.models import VespaLabel
from api.mcp.models import TopicHit, TopicResults
from api.mcp.tools import MAX_QUERY_CHARS
from api.state import State
from search.engines.vespa_query.filters import FieldFilter, Filter
from tests.api.labels.storage import StubLabelStorage
from tests.api.search.storage import StubDocumentSearchStorage


async def _topics(mcp: Client) -> TopicResults:
    result = await mcp.call_tool("search_topics", {"query": "adaptation finance", "limit": 5})
    return TopicResults.model_validate(result.structured_content)


async def _count_documents(state: State, document_search: StubDocumentSearchStorage, counts: dict[str, int]) -> None:
    document_search.count_labels(counts)
    await state.taxonomy._refresh()


async def test_topics_keep_their_id_and_names(state: State, document_search: StubDocumentSearchStorage, label_storage: StubLabelStorage, mcp: Client) -> None:
    await _count_documents(state, document_search, {"concept::Q1343": 3})
    label_storage.add(VespaLabel(id="concept::Q1343", type="concept", value="adaptation finance", alternative_labels=["climate adaptation funding"]))
    expected = TopicHit(id="concept::Q1343", name="adaptation finance", alternative_names=["climate adaptation funding"])
    assert (await _topics(mcp)).results == [expected]


async def test_topics_are_concept_labels(state: State, document_search: StubDocumentSearchStorage, label_storage: StubLabelStorage, mcp: Client) -> None:
    await _count_documents(state, document_search, {"concept::Q1343": 3})
    await _topics(mcp)
    request = label_storage.requests[-1]
    assert [request.query, request.label_type, request.pagination.page_size] == ["adaptation finance", "concept", 5]


async def test_only_topics_with_tagged_documents_are_searched(state: State, document_search: StubDocumentSearchStorage, label_storage: StubLabelStorage, mcp: Client) -> None:
    await _count_documents(state, document_search, {"concept::Q1343": 3, "concept::Q631": 0, "concept::Q2": 1})
    await _topics(mcp)
    assert label_storage.requests[-1].filters == Filter(
        op="or",
        filters=[
            FieldFilter(field="id", op="contains", value="concept::Q1343"),
            FieldFilter(field="id", op="contains", value="concept::Q2"),
        ],
    )


async def test_no_tagged_topics_returns_none_without_searching(state: State, document_search: StubDocumentSearchStorage, label_storage: StubLabelStorage, mcp: Client) -> None:
    await _count_documents(state, document_search, {"concept::Q631": 0})
    assert (await _topics(mcp)).results == []
    assert label_storage.requests == []


async def test_errors_before_tagged_topics_are_counted(label_storage: StubLabelStorage, mcp: Client) -> None:
    with pytest.raises(ToolError):
        await _topics(mcp)
    assert label_storage.requests == []


@pytest.mark.parametrize("query", ["   ", "a" * (MAX_QUERY_CHARS + 1)])
async def test_a_blank_or_overlong_query_is_rejected(label_storage: StubLabelStorage, mcp: Client, query: str) -> None:
    with pytest.raises(ToolError):
        await mcp.call_tool("search_topics", {"query": query})
    assert label_storage.requests == []
