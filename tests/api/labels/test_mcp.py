from fastmcp import Client

from api.labels.models import VespaLabel
from api.mcp.models import TopicHit, TopicResults
from tests.api.labels.storage import StubLabelStorage


async def _topics(mcp: Client) -> TopicResults:
    result = await mcp.call_tool("search_topics", {"query": "adaptation finance", "limit": 5})
    return TopicResults.model_validate(result.structured_content)


async def test_topics_keep_their_id_and_names(label_storage: StubLabelStorage, mcp: Client) -> None:
    label_storage.add(VespaLabel(id="concept::Q1343", type="concept", value="adaptation finance", alternative_labels=["climate adaptation funding"]))
    expected = TopicHit(id="concept::Q1343", name="adaptation finance", alternative_names=["climate adaptation funding"])
    assert (await _topics(mcp)).results == [expected]


async def test_topics_are_concept_labels(label_storage: StubLabelStorage, mcp: Client) -> None:
    await _topics(mcp)
    request = label_storage.requests[-1]
    assert [request.query, request.label_type, request.pagination.page_size] == ["adaptation finance", "concept", 5]
