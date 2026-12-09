import json
import re
from typing import Any

import httpx2
import pytest
from pydantic import ValidationError

from api.labels.storage import VespaLabelStorage
from api.vespa.query import UnsupportedFilter
from search.engines import Pagination, VespaError
from search.engines.vespa_query.filters import Filter
from tests.http import MockHandler
from tests.state import TEST_SETTINGS

_EMPTY = {"root": {"fields": {"totalCount": 0}, "children": []}}

_TEXT = (
    "(value_attribute contains ({prefix: true, weight: 200}@query)"
    " or alternative_labels_attribute contains ({prefix: true, weight: 200}@query)"
    " or userQuery())"
)


@pytest.fixture
def storage(http_client: httpx2.AsyncClient) -> VespaLabelStorage:
    return VespaLabelStorage(settings=TEST_SETTINGS, httpx=http_client)


async def _search(
    storage: VespaLabelStorage,
    handler: MockHandler,
    query: str | None,
    label_type: str | None,
    filters: dict[str, Any] | None,
) -> dict[str, Any]:
    handler.add_response(_EMPTY)
    await storage.search(
        filters=None if filters is None else Filter.model_validate(filters),
        pagination=Pagination(page_token=2, page_size=10),
        label_type=label_type,
        query=query,
    )
    return handler.last_json()


def _inlined(body: dict[str, Any]) -> str:
    where = body["yql"].removeprefix("select * from sources labels where ")
    for name in re.findall(r"@(p\w+)", where):
        where = where.replace(f"@{name}", json.dumps(body[name]))
    return where


def _field(field: str, op: str, value: str) -> dict[str, Any]:
    return {"field": field, "op": op, "value": value}


async def test_only_active_labels_match(storage: VespaLabelStorage, handler: MockHandler) -> None:
    body = await _search(storage, handler, query=None, label_type=None, filters=None)
    assert _inlined(body) == '(status contains "active")'


async def test_a_query_matches_prefixes_and_text(storage: VespaLabelStorage, handler: MockHandler) -> None:
    body = await _search(storage, handler, query="flood", label_type=None, filters=None)
    assert [_inlined(body), body["query"]] == [f'(status contains "active" and {_TEXT})', "flood"]


async def test_quotes_are_stripped_from_the_query(storage: VespaLabelStorage, handler: MockHandler) -> None:
    body = await _search(storage, handler, query='"net zero"', label_type=None, filters=None)
    assert body["query"] == "net zero"


async def test_a_query_of_only_quotes_is_no_query(storage: VespaLabelStorage, handler: MockHandler) -> None:
    body = await _search(storage, handler, query='""', label_type=None, filters=None)
    assert [_inlined(body), "query" in body] == ['(status contains "active")', False]


async def test_the_type_is_a_parameter_not_part_of_the_yql(storage: VespaLabelStorage, handler: MockHandler) -> None:
    body = await _search(storage, handler, query=None, label_type='concept" or true or type contains "', filters=None)
    assert ["or true" in body["yql"], _inlined(body)] == [False, '(status contains "active" and type contains "concept\\" or true or type contains \\"")']


async def test_a_type_filter_can_be_negated(storage: VespaLabelStorage, handler: MockHandler) -> None:
    filters = {"op": "and", "filters": [_field("type", "not_contains", "keyword")]}
    body = await _search(storage, handler, query=None, label_type=None, filters=filters)
    assert _inlined(body) == '(status contains "active" and (!(type contains "keyword")))'


async def test_anded_relationship_filters_match_the_same_relationship(storage: VespaLabelStorage, handler: MockHandler) -> None:
    filters = {"op": "and", "filters": [_field("labels.type", "contains", "subconcept_of"), _field("labels.value.id", "contains", "concept::Q1")]}
    body = await _search(storage, handler, query=None, label_type=None, filters=filters)
    assert _inlined(body) == '(status contains "active" and (labels contains sameElement(relationship contains "subconcept_of", id contains "concept::Q1")))'


async def test_ored_relationship_filters_match_any_relationship(storage: VespaLabelStorage, handler: MockHandler) -> None:
    filters = {"op": "or", "filters": [_field("labels.value.type", "contains", "concept"), _field("labels.value.value", "contains", "climate")]}
    body = await _search(storage, handler, query=None, label_type=None, filters=filters)
    assert _inlined(body) == '(status contains "active" and (labels contains sameElement(type contains "concept") or labels contains sameElement(value contains "climate")))'


async def test_a_negated_relationship_filter_stands_alone(storage: VespaLabelStorage, handler: MockHandler) -> None:
    filters = {"op": "and", "filters": [_field("labels.value.id", "not_contains", "concept::Q1")]}
    body = await _search(storage, handler, query=None, label_type=None, filters=filters)
    assert _inlined(body) == '(status contains "active" and (!(labels contains sameElement(id contains "concept::Q1"))))'


async def test_filters_query_and_type_are_all_required(storage: VespaLabelStorage, handler: MockHandler) -> None:
    filters = {"op": "and", "filters": [_field("id", "contains", "concept::Q1")]}
    body = await _search(storage, handler, query="flood", label_type="concept", filters=filters)
    assert _inlined(body) == f'(status contains "active" and (id contains "concept::Q1") and {_TEXT} and type contains "concept")'


async def test_an_empty_filter_group_constrains_nothing(storage: VespaLabelStorage, handler: MockHandler) -> None:
    body = await _search(storage, handler, query=None, label_type=None, filters={"op": "and", "filters": []})
    assert _inlined(body) == '(status contains "active")'


async def test_an_unsupported_filter_raises_before_asking_vespa(storage: VespaLabelStorage, handler: MockHandler) -> None:
    filters = Filter.model_validate({"op": "and", "filters": [_field("status", "contains", "inactive")]})
    with pytest.raises(UnsupportedFilter):
        await storage.search(query=None, label_type=None, filters=filters, pagination=Pagination(page_token=1, page_size=10))
    assert handler.request_count == 0


async def test_the_page_and_ranking_are_sent(storage: VespaLabelStorage, handler: MockHandler) -> None:
    body = await _search(storage, handler, query="flood", label_type=None, filters=None)
    assert [body["offset"], body["hits"], body["ranking.profile"], body["rules.rulebase"]] == [10, 10, "nativerank", "labels"]


async def test_hits_come_back_as_a_page(storage: VespaLabelStorage, handler: MockHandler) -> None:
    relationship = {"relationship": "subconcept_of", "id": "concept::Q1", "type": "concept", "value": "climate", "timestamp": 1577836800}
    fields = {"id": "concept::Q2", "type": "concept", "value": "flooding", "alternative_labels": ["floods"], "labels": [relationship]}
    handler.add_response({"root": {"fields": {"totalCount": 42}, "children": [{"fields": fields}]}})
    page = await storage.search(query=None, label_type=None, filters=None, pagination=Pagination(page_token=1, page_size=10))
    assert [page.total_size, page.hits[0].alternative_labels, page.hits[0].labels[0].relationship] == [42, ["floods"], "subconcept_of"]


async def test_a_hit_without_an_id_is_not_skipped(storage: VespaLabelStorage, handler: MockHandler) -> None:
    handler.add_response({"root": {"fields": {"totalCount": 1}, "children": [{"fields": {"type": "concept", "value": "flooding"}}]}})
    with pytest.raises(ValidationError):
        await storage.search(query=None, label_type=None, filters=None, pagination=Pagination(page_token=1, page_size=10))


async def test_errors_in_a_200_raise(storage: VespaLabelStorage, handler: MockHandler) -> None:
    handler.add_response({"root": {"fields": {"totalCount": 0}, "errors": [{"code": 12, "summary": "Timed out"}]}})
    with pytest.raises(VespaError):
        await storage.search(query=None, label_type=None, filters=None, pagination=Pagination(page_token=1, page_size=10))


async def test_all_asks_for_every_active_label_unranked(storage: VespaLabelStorage, handler: MockHandler) -> None:
    handler.add_response(_EMPTY)
    await storage.all()
    body = handler.last_json()
    assert [body["yql"], body["hits"], body["ranking.profile"]] == ['select * from sources labels where status contains "active"', 10_000, "unranked"]


async def test_all_returns_the_labels(storage: VespaLabelStorage, handler: MockHandler) -> None:
    handler.add_response({"root": {"fields": {"totalCount": 1}, "children": [{"fields": {"id": "concept::Q1", "type": "concept", "value": "climate"}}]}})
    assert [label.id for label in await storage.all()] == ["concept::Q1"]
