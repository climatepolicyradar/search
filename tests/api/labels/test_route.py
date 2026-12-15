from datetime import UTC, datetime
from typing import Any

from fastapi.testclient import TestClient

from api.labels.models import VespaLabel, VespaLabelRelationship
from api.models import SearchResponse
from api.vespa.query import UnsupportedFilter
from search.engines import Pagination, VespaError
from search.engines.vespa_query.filters import FieldFilter, Filter
from search.label import LabelSearchResult
from tests.api.labels.storage import StubLabelStorage

_TYPE_FILTER = Filter(op="and", filters=[FieldFilter(field="type", op="not_contains", value="keyword")])

_INDIGENOUS = VespaLabel(
    id="concept::Q684",
    type="concept",
    value="indigenous people",
    alternative_labels=["first nations", "aboriginal peoples"],
)


def _search(client: TestClient, params: dict[str, Any]) -> SearchResponse[LabelSearchResult]:
    response = client.get("/search/labels", params=params)
    response.raise_for_status()
    return SearchResponse[LabelSearchResult].model_validate_json(response.content)


def test_a_label_comes_back_with_its_other_names(label_storage: StubLabelStorage, test_client: TestClient) -> None:
    label_storage.add(_INDIGENOUS)
    expected = {"id": "concept::Q684", "type": "concept", "value": "indigenous people", "alternative_labels": ["first nations", "aboriginal peoples"], "description": None, "labels": []}
    assert test_client.get("/search/labels").json()["results"] == [expected]


def test_the_total_counts_every_match_not_just_the_page(label_storage: StubLabelStorage, test_client: TestClient) -> None:
    label_storage.add(_INDIGENOUS, VespaLabel(id="concept::Q1", type="concept", value="flooding"))
    response = _search(test_client, {"page_size": 1})
    assert [response.total_size, len(response.results)] == [2, 1]


def test_a_relationship_comes_back_nested(label_storage: StubLabelStorage, test_client: TestClient) -> None:
    parent = VespaLabelRelationship(relationship="subconcept_of", id="concept::Q1", type="concept", value="climate", timestamp=datetime(2020, 1, 1, tzinfo=UTC))
    label_storage.add(VespaLabel(id="concept::Q2", type="concept", value="flooding", labels=[parent]))
    relationship = _search(test_client, {}).results[0].labels[0]
    assert [relationship.type, relationship.value.id, relationship.timestamp] == ["subconcept_of", "concept::Q1", datetime(2020, 1, 1, tzinfo=UTC)]


def test_an_empty_description_comes_back_as_none(label_storage: StubLabelStorage, test_client: TestClient) -> None:
    label_storage.add(VespaLabel(id="concept::Q1", type="concept", value="flooding", description=""))
    assert _search(test_client, {}).results[0].description is None


def test_the_query_and_type_reach_storage(label_storage: StubLabelStorage, test_client: TestClient) -> None:
    _search(test_client, {"query": "flood", "type": "concept"})
    assert [label_storage.requests[-1].query, label_storage.requests[-1].label_type] == ["flood", "concept"]


def test_a_plain_request_sends_no_query_type_or_filters(label_storage: StubLabelStorage, test_client: TestClient) -> None:
    _search(test_client, {})
    request = label_storage.requests[-1]
    assert [request.query, request.label_type, request.filters] == [None, None, None]


def test_pagination_reaches_storage(label_storage: StubLabelStorage, test_client: TestClient) -> None:
    _search(test_client, {"page_token": 3, "page_size": 20})  # nosec B105
    assert label_storage.requests[-1].pagination == Pagination(page_token=3, page_size=20)


def test_filters_reach_storage_parsed(label_storage: StubLabelStorage, test_client: TestClient) -> None:
    _search(test_client, {"filters": _TYPE_FILTER.model_dump_json()})
    assert label_storage.requests[-1].filters == _TYPE_FILTER


def test_malformed_filters_are_a_400(label_storage: StubLabelStorage, test_client: TestClient) -> None:
    response = test_client.get("/search/labels", params={"filters": "not-json"})
    assert [response.status_code, label_storage.requests] == [400, []]


def test_an_unsupported_filter_is_a_400(label_storage: StubLabelStorage, test_client: TestClient) -> None:
    label_storage.fail_with(UnsupportedFilter("attributes.published_date"))
    response = test_client.get("/search/labels")
    assert [response.status_code, response.json()["detail"]] == [400, "Filtering on 'attributes.published_date' is not supported."]


def test_a_vespa_failure_is_a_503(label_storage: StubLabelStorage, test_client: TestClient) -> None:
    label_storage.fail_with(VespaError("Vespa is down", status_code=None))
    response = test_client.get("/search/labels")
    assert [response.status_code, response.json()["detail"]] == [503, "Vespa is down"]

