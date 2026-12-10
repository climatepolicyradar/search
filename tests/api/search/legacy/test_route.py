import json
from http import HTTPStatus
from typing import Any

from fastapi.testclient import TestClient

from api.models import ItemResponse, SearchResponse
from api.search.legacy.models import LegacyDocumentFields, LegacyHit
from api.vespa.query import UnsupportedFilter
from search.data_in_models import Document, Label, LabelRelationship
from search.engines import VespaError
from tests.api.search.legacy.storage import StubLegacyDocumentStorage

_SOURCE = {
    "id": "doc-1",
    "title": "A Climate Document",
    "attributes": {"published_date": "2020-01-01"},
    "labels": [{"type": "status", "value": {"id": "status::Principal", "type": "status", "value": "Principal"}}],
}

_CONCEPT = {"id": "concept::Q1", "value": "Climate", "count": 3, "document_id": "doc-2"}

_LABELS = [
    LabelRelationship(type="status", value=Label(id="status::Principal", type="status", value="Principal")),
    LabelRelationship(type="concept", value=Label(id="concept::Q1", type="concept", value="Climate"), count=3, document_id="doc-2"),
]


def _hit(**fields: Any) -> LegacyHit:
    return LegacyHit.model_validate({"document_source": json.dumps(_SOURCE), "title": "A Climate Document", **fields})


def _search(client: TestClient, params: dict[str, str]) -> SearchResponse[Document]:
    response = client.get("/search/documents", params=params)
    response.raise_for_status()
    return SearchResponse[Document].model_validate_json(response.content)


def test_get_returns_the_document_with_its_concepts_as_labels(test_client: TestClient, legacy_document_storage: StubLegacyDocumentStorage) -> None:
    legacy_document_storage.store("doc-1", LegacyDocumentFields.model_validate({"document_source": json.dumps(_SOURCE), "concepts": [_CONCEPT]}))
    response = ItemResponse[Document].model_validate_json(test_client.get("/search/documents/doc-1").content)
    assert [response.data.id, response.data.labels] == ["doc-1", _LABELS]


def test_get_returns_404_when_vespa_has_no_such_document(test_client: TestClient) -> None:
    assert test_client.get("/search/documents/missing").status_code == HTTPStatus.NOT_FOUND


def test_get_returns_503_when_vespa_fails(test_client: TestClient, legacy_document_storage: StubLegacyDocumentStorage) -> None:
    legacy_document_storage.fail_with(VespaError("down", status_code=None))
    assert test_client.get("/search/documents/doc-1").status_code == HTTPStatus.SERVICE_UNAVAILABLE


def test_search_returns_documents_with_concepts_as_labels(test_client: TestClient, legacy_document_storage: StubLegacyDocumentStorage) -> None:
    legacy_document_storage.add(_hit(description="About climate.", concepts=[_CONCEPT]))
    result = _search(test_client, {}).results[0]
    assert [result.id, result.description, result.labels, result.attributes] == ["doc-1", "About climate.", _LABELS, {"published_date": "2020-01-01"}]


def test_search_keeps_the_unpaginated_response_shape(test_client: TestClient, legacy_document_storage: StubLegacyDocumentStorage) -> None:
    legacy_document_storage.add(_hit(), _hit())
    response = _search(test_client, {})
    assert [response.total_size, response.page, response.page_size, response.total_pages] == [2, 0, 0, 0]


def test_search_bolds_a_quoted_phrase_from_the_unstemmed_title(test_client: TestClient, legacy_document_storage: StubLegacyDocumentStorage) -> None:
    legacy_document_storage.add(_hit(title_not_stemmed="A <hi>Climate</hi> Document"))
    result = _search(test_client, {"query": '"climate"', "bolding": "true"}).results[0]
    assert result.title == "A <hi>Climate</hi> Document"


def test_search_passes_msm_and_bolding_through(test_client: TestClient, legacy_document_storage: StubLegacyDocumentStorage) -> None:
    _search(test_client, {"query": "flood", "msm": "0.5", "bolding": "true"})
    request = legacy_document_storage.requests[0]
    assert [request.query, request.msm, request.bolding] == ["flood", 0.5, True]


def test_search_returns_400_for_an_unsupported_filter(test_client: TestClient, legacy_document_storage: StubLegacyDocumentStorage) -> None:
    legacy_document_storage.fail_with(UnsupportedFilter("deprecated_slug"))
    assert test_client.get("/search/documents").status_code == HTTPStatus.BAD_REQUEST


def test_search_returns_503_when_vespa_fails(test_client: TestClient, legacy_document_storage: StubLegacyDocumentStorage) -> None:
    legacy_document_storage.fail_with(VespaError("down", status_code=None))
    assert test_client.get("/search/documents").status_code == HTTPStatus.SERVICE_UNAVAILABLE
