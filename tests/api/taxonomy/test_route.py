from http import HTTPStatus

from fastapi.testclient import TestClient

from api.labels.models import VespaLabel, VespaLabelRelationship
from api.state import State
from search.engines import VespaError
from tests.api.labels.storage import StubLabelStorage
from tests.engines.dev_vespa.stub_documents_search_engine import (
    StubDocumentSearchEngine,
)

CONCEPT = VespaLabel(
    id="concept::Q1",
    type="concept",
    value="Flooding",
)

KEYWORD = VespaLabel(
    id="keyword::Flood",
    type="keyword",
    value="Flood",
    labels=[VespaLabelRelationship(relationship="subconcept_of", id="concept::Q1", type="concept", value="Flooding")],
)
VESPA_DOWN = VespaError("Vespa is down", status_code=None)


async def _load(state: State, label_storage: StubLabelStorage) -> None:
    label_storage.add(CONCEPT, KEYWORD)
    await state.taxonomy._refresh()


def _nodes(response: dict) -> dict[str, dict]:
    return {node["id"]: node for node in response["data"]}


async def test_a_count_lands_on_its_node(
    test_client: TestClient,
    state: State,
    label_storage: StubLabelStorage,
    documents: StubDocumentSearchEngine,
) -> None:
    await _load(state, label_storage)
    documents.add_label_counts_response({"concept::Q1": 7})
    response = test_client.get("/search/labels:taxonomy")
    assert _nodes(response.json())["concept::Q1"]["count"] == 7


async def test_a_label_vespa_counted_nothing_for_is_zero(
    test_client: TestClient,
    state: State,
    label_storage: StubLabelStorage,
    documents: StubDocumentSearchEngine,
) -> None:
    await _load(state, label_storage)
    documents.add_label_counts_response({})
    response = test_client.get("/search/labels:taxonomy")
    assert _nodes(response.json())["concept::Q1"]["count"] == 0


async def test_a_pattern_returns_the_minimal_connecting_tree(
    test_client: TestClient,
    state: State,
    label_storage: StubLabelStorage,
    documents: StubDocumentSearchEngine,
) -> None:
    await _load(state, label_storage)
    documents.add_label_counts_response({"keyword::Flood": 3})
    response = test_client.get("/search/labels:taxonomy", params={"include": "**/keyword::*"})
    nodes = response.json()["data"]
    assert [node["id"] for node in nodes] == ["concept::Q1"]
    assert [child["id"] for child in nodes[0]["children"]] == ["keyword::Flood"]


async def test_the_ancestors_kept_are_counted_too(
    test_client: TestClient,
    state: State,
    label_storage: StubLabelStorage,
    documents: StubDocumentSearchEngine,
) -> None:
    await _load(state, label_storage)
    documents.add_label_counts_response({})
    test_client.get("/search/labels:taxonomy", params={"include": "**/keyword::*"})
    assert documents.label_counts_requests[0].label_types == ["concept", "keyword"]


async def test_a_pattern_returns_the_tree_leading_to_the_match(
    test_client: TestClient,
    state: State,
    label_storage: StubLabelStorage,
    documents: StubDocumentSearchEngine,
) -> None:
    await _load(state, label_storage)
    documents.add_label_counts_response({})
    response = test_client.get("/search/labels:taxonomy", params={"include": "**/keyword::Flood"})
    nodes = response.json()["data"]
    assert [node["id"] for node in nodes] == ["concept::Q1"]
    assert [child["id"] for child in nodes[0]["children"]] == ["keyword::Flood"]


async def test_a_match_under_another_match_stays_nested(
    test_client: TestClient,
    state: State,
    label_storage: StubLabelStorage,
    documents: StubDocumentSearchEngine,
) -> None:
    await _load(state, label_storage)
    documents.add_label_counts_response({})
    response = test_client.get(
        "/search/labels:taxonomy",
        params={"include": ["**/concept::*", "**/keyword::Flood"]},
    )
    nodes = response.json()["data"]
    assert [node["id"] for node in nodes] == ["concept::Q1"]
    assert [child["id"] for child in nodes[0]["children"]] == ["keyword::Flood"]


async def test_a_query_narrows_the_documents_counted(
    test_client: TestClient,
    state: State,
    label_storage: StubLabelStorage,
    documents: StubDocumentSearchEngine,
) -> None:
    await _load(state, label_storage)
    documents.add_label_counts_response({})
    test_client.get("/search/labels:taxonomy", params={"query": "flood"})
    assert documents.label_counts_requests[0].query == "flood"


async def test_without_a_query_every_document_is_counted(
    test_client: TestClient,
    state: State,
    label_storage: StubLabelStorage,
    documents: StubDocumentSearchEngine,
) -> None:
    await _load(state, label_storage)
    documents.add_label_counts_response({})
    test_client.get("/search/labels:taxonomy")
    assert documents.label_counts_requests[0].query is None


async def test_children_are_nested_under_their_parent(
    test_client: TestClient,
    state: State,
    label_storage: StubLabelStorage,
    documents: StubDocumentSearchEngine,
) -> None:
    await _load(state, label_storage)
    documents.add_label_counts_response({})
    response = test_client.get("/search/labels:taxonomy")
    children = _nodes(response.json())["concept::Q1"]["children"]
    assert [child["id"] for child in children] == ["keyword::Flood"]


async def test_prune_drops_a_subtree_with_no_documents(
    test_client: TestClient,
    state: State,
    label_storage: StubLabelStorage,
    documents: StubDocumentSearchEngine,
) -> None:
    await _load(state, label_storage)
    documents.add_label_counts_response({})
    response = test_client.get("/search/labels:taxonomy", params={"prune": "true"})
    assert response.json()["data"] == []


async def test_prune_keeps_an_uncounted_parent_of_a_counted_child(
    test_client: TestClient,
    state: State,
    label_storage: StubLabelStorage,
    documents: StubDocumentSearchEngine,
) -> None:
    await _load(state, label_storage)
    documents.add_label_counts_response({"keyword::Flood": 2})
    response = test_client.get("/search/labels:taxonomy", params={"prune": "true"})
    children = _nodes(response.json())["concept::Q1"]["children"]
    assert [child["id"] for child in children] == ["keyword::Flood"]


def test_an_unloaded_taxonomy_is_unavailable(test_client: TestClient) -> None:
    response = test_client.get("/search/labels:taxonomy")
    assert response.status_code == HTTPStatus.SERVICE_UNAVAILABLE


async def test_a_failed_count_is_unavailable(
    test_client: TestClient,
    state: State,
    label_storage: StubLabelStorage,
    documents: StubDocumentSearchEngine,
) -> None:
    await _load(state, label_storage)
    documents.add_label_counts_response(VESPA_DOWN)
    response = test_client.get("/search/labels:taxonomy")
    assert response.status_code == HTTPStatus.SERVICE_UNAVAILABLE


async def test_malformed_filters_are_rejected(
    test_client: TestClient,
    state: State,
    label_storage: StubLabelStorage,
) -> None:
    await _load(state, label_storage)
    response = test_client.get("/search/labels:taxonomy", params={"filters": "{not json"})
    assert response.status_code == HTTPStatus.BAD_REQUEST
