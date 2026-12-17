from collections.abc import Sequence

from fastapi.testclient import TestClient

from api.documents.models import DocumentMetadata, MentionedLabelLink
from api.documents.schemas import (
    CDNSource,
    Document,
    DocumentFields,
    ExternalSource,
    GraphQuery,
)
from api.labels.models import VespaLabel, VespaLabelRelationship
from api.models import ItemResponse
from api.state import State
from api.taxonomy.models import TaxonomyNode
from tests.api.documents.storage import (
    StubDocumentMetadataStorage,
)
from tests.api.fetch import get
from tests.api.labels.storage import StubLabelStorage

PARENT_CONCEPT = VespaLabel(
    id="concept::Q1",
    type="concept",
    value="Climate",
)

CHILD_CONCEPT = VespaLabel(
    id="concept::Q2",
    type="concept",
    value="Flooding",
    labels=[VespaLabelRelationship(relationship="subconcept_of", id="concept::Q1", type="concept", value="Climate")],
)

CHILD_CONCEPT_LINK = MentionedLabelLink(
    id="concept::Q2",
    relationship="concept",
    mention_count=3,
)

CONCEPTS = ["concept::*/**"]


async def _load(state: State, label_storage: StubLabelStorage) -> None:
    label_storage.add(PARENT_CONCEPT, CHILD_CONCEPT)
    await state.taxonomy._refresh()


def _family(storage: StubDocumentMetadataStorage, document_labels: list[MentionedLabelLink]) -> None:
    storage.add(
        DocumentMetadata(
            id="collection",
            type="collection",
            title="collection",
            slug="collection",
            root_ids=["collection"],
            child_ids=["principal"],
        ),
        DocumentMetadata(
            id="principal",
            type="principal",
            title="principal",
            slug="principal",
            root_ids=["collection"],
            parent_ids=["collection"],
            child_ids=["document_1", "document_2"],
        ),
        DocumentMetadata(
            id="document_1",
            type="document",
            title="document_1",
            slug="document_1",
            root_ids=["collection"],
            parent_ids=["principal"],
            labels=document_labels,
        ),
        DocumentMetadata(
            id="document_2",
            type="document",
            title="document_2",
            slug="document_2",
            root_ids=["collection"],
            parent_ids=["principal"],
            labels=document_labels,
        ),
    )


def _graph(client: TestClient, slug: str, query: GraphQuery) -> Document:
    return get(client, f"/search/documents/{slug}:graph", query, ItemResponse[Document]).data


def _ids(documents: Sequence[DocumentFields]) -> list[str]:
    return [document.id for document in documents]


def _counts(nodes: list[TaxonomyNode] | None) -> dict[str, int]:
    pending = list(nodes or [])
    counts: dict[str, int] = {}
    while pending:
        node = pending.pop()
        counts[node.id] = node.count
        pending.extend(node.children)
    return counts


def test_an_unknown_slug_is_a_404(test_client: TestClient) -> None:
    assert test_client.get("/search/documents/nope:graph").status_code == 404


def test_an_include_path_longer_than_three_is_a_422(test_client: TestClient) -> None:
    assert test_client.get("/search/documents/nope:graph?include=children.children.children.children").status_code == 422


def test_an_include_path_with_parents_after_children_is_a_422(test_client: TestClient) -> None:
    assert test_client.get("/search/documents/nope:graph?include=children.parents").status_code == 422


def test_relations_are_null_unless_asked_for_and_empty_when_absent(
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _family(document_metadata, document_labels=[])
    not_asked = _graph(test_client, "collection", GraphQuery())
    asked = _graph(test_client, "collection", GraphQuery(include=[["parents"]]))
    assert not_asked.parents is None
    assert not_asked.taxonomy is None
    assert asked.parents == []


def test_siblings_include_the_document_itself(
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _family(document_metadata, document_labels=[])
    document = _graph(test_client, "document_1", GraphQuery(include=[["parents", "children"]]))
    assert document.parents is not None
    assert document.parents[0].children is not None
    assert _ids(document.parents[0].children) == ["document_1", "document_2"]


def test_grandchildren_are_reached_through_children(
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _family(document_metadata, document_labels=[])
    document = _graph(test_client, "collection", GraphQuery(include=[["children", "children"]]))
    assert document.children is not None
    assert document.children[0].children is not None
    assert _ids(document.children) == ["principal"]
    assert _ids(document.children[0].children) == ["document_1", "document_2"]


def test_source_is_the_cdn_copy_then_the_source_url_then_nothing(
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    document_metadata.add(
        DocumentMetadata(
            id="pdf",
            type="document",
            title="pdf",
            slug="pdf",
            root_ids=["pdf"],
            cdn_url="https://cdn/a.pdf",
            content_type="application/pdf",
            source_url="https://source/a",
        ),
        DocumentMetadata(
            id="converted",
            type="document",
            title="converted",
            slug="converted",
            root_ids=["converted"],
            cdn_url="https://cdn/c.pdf",
            content_type="text/html",
            source_url="https://source/c",
        ),
        DocumentMetadata(
            id="web",
            type="document",
            title="web",
            slug="web",
            root_ids=["web"],
            source_url="https://source/b",
        ),
        DocumentMetadata(
            id="none",
            type="document",
            title="none",
            slug="none",
            root_ids=["none"],
        ),
    )
    sources = [_graph(test_client, slug, GraphQuery()).source for slug in ["pdf", "converted", "web", "none"]]
    assert sources == [
        CDNSource(url="https://cdn/a.pdf", source=ExternalSource(url="https://source/a", content_type="application/pdf")),
        CDNSource(url="https://cdn/c.pdf", source=ExternalSource(url="https://source/c", content_type="text/html")),
        ExternalSource(url="https://source/b", content_type=None),
        None,
    ]


async def test_a_child_with_no_row_is_skipped(
    document_metadata: StubDocumentMetadataStorage,
    label_storage: StubLabelStorage,
    state: State,
    test_client: TestClient,
) -> None:
    await _load(state, label_storage)
    document_metadata.add(
        DocumentMetadata(
            id="principal",
            type="principal",
            title="principal",
            slug="principal",
            root_ids=["principal"],
            child_ids=["document_1", "created_document"],
        ),
        DocumentMetadata(
            id="document_1",
            type="document",
            title="document_1",
            slug="document_1",
            root_ids=["principal"],
            labels=[CHILD_CONCEPT_LINK],
        ),
    )
    document = _graph(test_client, "principal", GraphQuery(include=[["children"]], taxonomy=CONCEPTS))
    assert document.children is not None
    assert _ids(document.children) == ["document_1"]
    assert _counts(document.taxonomy)["concept::Q2"] == 1


async def test_counts_roll_up_from_descendants_include_does_not_reach(
    document_metadata: StubDocumentMetadataStorage,
    label_storage: StubLabelStorage,
    state: State,
    test_client: TestClient,
) -> None:
    await _load(state, label_storage)
    _family(document_metadata, document_labels=[CHILD_CONCEPT_LINK])
    document = _graph(test_client, "collection", GraphQuery(taxonomy=CONCEPTS))
    assert _counts(document.taxonomy) == {"concept::Q1": 0, "concept::Q2": 2}


async def test_each_returned_node_counts_its_own_subtree(
    document_metadata: StubDocumentMetadataStorage,
    label_storage: StubLabelStorage,
    state: State,
    test_client: TestClient,
) -> None:
    await _load(state, label_storage)
    _family(document_metadata, document_labels=[CHILD_CONCEPT_LINK])
    document = _graph(test_client, "principal", GraphQuery(include=[["children"]], taxonomy=CONCEPTS))
    assert document.children is not None
    assert _counts(document.taxonomy)["concept::Q2"] == 2
    assert [_counts(child.taxonomy)["concept::Q2"] for child in document.children] == [1, 1]


async def test_documents_reached_through_parents_have_no_taxonomy(
    document_metadata: StubDocumentMetadataStorage,
    label_storage: StubLabelStorage,
    state: State,
    test_client: TestClient,
) -> None:
    await _load(state, label_storage)
    _family(document_metadata, document_labels=[CHILD_CONCEPT_LINK])
    params = {"include": "parents.children", "taxonomy": CONCEPTS}
    data = test_client.get("/search/documents/document_1:graph", params=params).json()["data"]
    assert data["taxonomy"] is not None
    assert "taxonomy" not in data["parents"][0]
    assert "taxonomy" not in data["parents"][0]["children"][0]


async def test_a_label_repeated_on_one_document_counts_once(
    document_metadata: StubDocumentMetadataStorage,
    label_storage: StubLabelStorage,
    state: State,
    test_client: TestClient,
) -> None:
    await _load(state, label_storage)
    document_metadata.add(
        DocumentMetadata(
            id="document_1",
            type="document",
            title="document_1",
            slug="document_1",
            root_ids=["document_1"],
            labels=[CHILD_CONCEPT_LINK, CHILD_CONCEPT_LINK],
        ),
    )
    document = _graph(test_client, "document_1", GraphQuery(taxonomy=CONCEPTS))
    assert _counts(document.taxonomy)["concept::Q2"] == 1


async def test_a_cycle_is_rolled_up_once(
    document_metadata: StubDocumentMetadataStorage,
    label_storage: StubLabelStorage,
    state: State,
    test_client: TestClient,
) -> None:
    await _load(state, label_storage)
    document_metadata.add(
        DocumentMetadata(
            id="principal",
            type="principal",
            title="principal",
            slug="principal",
            root_ids=["principal"],
            child_ids=["document_1"],
        ),
        DocumentMetadata(
            id="document_1",
            type="document",
            title="document_1",
            slug="document_1",
            root_ids=["principal"],
            child_ids=["principal"],
            labels=[CHILD_CONCEPT_LINK],
        ),
    )
    document = _graph(test_client, "principal", GraphQuery(taxonomy=CONCEPTS))
    assert _counts(document.taxonomy)["concept::Q2"] == 1


async def test_labels_take_their_type_and_value_from_the_taxonomy_and_unknown_ones_are_dropped(
    document_metadata: StubDocumentMetadataStorage,
    label_storage: StubLabelStorage,
    state: State,
    test_client: TestClient,
) -> None:
    await _load(state, label_storage)
    unknown = MentionedLabelLink(id="concept::Q404", relationship="concept", mention_count=None)
    _family(document_metadata, document_labels=[CHILD_CONCEPT_LINK, unknown])
    document = _graph(test_client, "document_1", GraphQuery(include=[], taxonomy=[]))
    assert [(label.id, label.type, label.value) for label in document.labels] == [("concept::Q2", "concept", "Flooding")]
