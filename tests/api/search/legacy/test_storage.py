import json
import re
from typing import Any

import httpx2
import pytest

from api.search.legacy.storage import VespaLegacyDocumentStorage
from api.vespa.query import UnsupportedFilter
from search.engines import OrderBy, Pagination
from search.engines.vespa_query.filters import Filter
from tests.http import MockHandler
from tests.state import TEST_SETTINGS


@pytest.fixture
def storage(http_client: httpx2.AsyncClient) -> VespaLegacyDocumentStorage:
    return VespaLegacyDocumentStorage(settings=TEST_SETTINGS, httpx=http_client)


async def _request(
    storage: VespaLegacyDocumentStorage,
    handler: MockHandler,
    query: str | None,
    filters: dict[str, Any] | None,
    order_by: list[OrderBy],
) -> dict[str, Any]:
    handler.add_response({"root": {"fields": {"totalCount": 0}, "children": []}})
    await storage.search(
        filters=None if filters is None else Filter.model_validate(filters),
        pagination=Pagination(page_token=2, page_size=10),
        order_by=order_by,
        bolding=False,
        query=query,
        msm=0.0,
    )
    return handler.last_json()


async def _where(
    storage: VespaLegacyDocumentStorage,
    handler: MockHandler,
    filters: dict[str, Any],
) -> str:
    body = await _request(storage, handler, None, filters, [])
    where = body["yql"].removeprefix("select * from sources documents where ")
    where = where.removeprefix("(").removesuffix(")")
    for name in re.findall(r"@(\w+)", where):
        where = where.replace(f"@{name}", json.dumps(body[name]))
    return where


def _group(op: str, *filters: dict[str, Any]) -> dict[str, Any]:
    return {"op": op, "filters": list(filters)}


def _field(field: str, op: str, value: str | int) -> dict[str, Any]:
    return {"field": field, "op": op, "value": value}


def _published(op: str, value: int) -> dict[str, Any]:
    return {"field": "attributes.published_date", "key": "published_date", "op": op, "value": value}


async def test_a_label_id_matches_labels_or_concepts(storage: VespaLegacyDocumentStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("and", _field("labels.value.id", "contains", "category::Law")))
    assert where == '((labels.id contains "category::Law" or concepts.id contains "category::Law"))'


async def test_a_label_type_matches_label_or_concept_types(storage: VespaLegacyDocumentStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("and", _field("labels.value.type", "contains", "country")))
    assert where == '((labels.type contains "country" or concepts.type contains "country"))'


async def test_not_contains_negates_the_match(storage: VespaLegacyDocumentStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("and", _field("labels.value.type", "not_contains", "subdivision")))
    assert where == '(!(labels.type contains "subdivision" or concepts.type contains "subdivision"))'


async def test_an_id_matches_the_document_id(storage: VespaLegacyDocumentStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("and", _field("id", "contains", "CCLW.family.1.0")))
    assert where == '(id contains "CCLW.family.1.0")'


async def test_a_published_date_range_compares_the_epoch(storage: VespaLegacyDocumentStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("and", _published("gte", 100), _published("lte", 200)))
    assert where == "(attributes_published_date >= 100 and attributes_published_date <= 200)"


async def test_an_empty_group_constrains_nothing(storage: VespaLegacyDocumentStorage, handler: MockHandler) -> None:
    body = await _request(storage, handler, None, _group("and", _group("or")), [])
    assert body["yql"] == "select * from sources documents where true"


async def test_a_field_outside_the_reduced_set_is_rejected(storage: VespaLegacyDocumentStorage, handler: MockHandler) -> None:
    with pytest.raises(UnsupportedFilter):
        await _request(storage, handler, None, _group("and", _field("deprecated_slug", "contains", "a-slug")), [])


async def test_a_string_attribute_is_rejected(storage: VespaLegacyDocumentStorage, handler: MockHandler) -> None:
    attribute = {"field": "attributes_string", "key": "category", "op": "eq", "value": "Litigation"}
    with pytest.raises(UnsupportedFilter):
        await _request(storage, handler, None, _group("and", attribute), [])


async def test_a_topic_filter_boosts_the_topic(storage: VespaLegacyDocumentStorage, handler: MockHandler) -> None:
    body = await _request(storage, handler, None, _group("and", _field("labels.value.id", "contains", "concept::Q1")), [])
    assert [body["input.query(topic_q)"], body["input.query(topic_weight)"]] == [{"concept::Q1": 1.0}, 1.0]


async def test_a_sort_drops_the_topic_boost(storage: VespaLegacyDocumentStorage, handler: MockHandler) -> None:
    order_by = [OrderBy(field="attributes.published_date", direction="desc")]
    body = await _request(storage, handler, None, _group("and", _field("labels.value.id", "contains", "concept::Q1")), order_by)
    assert [body["ranking.sorting"], "input.query(topic_q)" in body] == ["-missing(attributes_published_date,last)", False]


async def test_free_text_searches_the_default_geographies_and_identifiers(storage: VespaLegacyDocumentStorage, handler: MockHandler) -> None:
    body = await _request(storage, handler, "flood", None, [])
    assert [body["query"], body["ranking.profile"], body["offset"], body["hits"]] == ["flood", "bm25-title-geo", 10, 10]


async def test_a_quoted_phrase_matches_unstemmed_passages(storage: VespaLegacyDocumentStorage, handler: MockHandler) -> None:
    body = await _request(storage, handler, '"sea level"', None, [])
    assert [body["exact_phrase_0"], "passages_text_not_stemmed contains" in body["yql"]] == ["sea level", True]


async def test_get_returns_none_when_vespa_has_no_such_document(storage: VespaLegacyDocumentStorage, handler: MockHandler) -> None:
    handler.add_text_response(404, "")
    assert await storage.get("missing") is None
