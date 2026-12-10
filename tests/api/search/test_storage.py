import json
import re
from typing import Any

import httpx2
import pytest

from api.search.storage import VespaDocumentSearchStorage
from api.vespa.query import UnsupportedFilter
from search.engines import OrderBy, Pagination
from search.engines.vespa_query.filters import Filter
from tests.http import MockHandler
from tests.state import TEST_SETTINGS


@pytest.fixture
def storage(http_client: httpx2.AsyncClient) -> VespaDocumentSearchStorage:
    return VespaDocumentSearchStorage(settings=TEST_SETTINGS, httpx=http_client)


async def _request(
    storage: VespaDocumentSearchStorage,
    handler: MockHandler,
    filters: dict[str, Any] | None,
    order_by: list[OrderBy],
) -> dict[str, Any]:
    handler.add_response({"root": {"fields": {"totalCount": 0}, "children": []}})
    await storage.search(
        query=None,
        filters=None if filters is None else Filter.model_validate(filters),
        order_by=order_by,
        pagination=Pagination(page_token=1, page_size=10),
        msm=0.0,
        bolding=False,
    )
    return handler.last_json()


async def _where(
    storage: VespaDocumentSearchStorage,
    handler: MockHandler,
    filters: dict[str, Any],
) -> str:
    body = await _request(storage, handler, filters, [])
    where = body["yql"].removeprefix("select * from candidate_search_result where ")
    where = where.removeprefix("(").removesuffix(")")
    for name in re.findall(r"@(\w+)", where):
        where = where.replace(f"@{name}", json.dumps(body[name]))
    return where


def _group(op: str, *filters: dict[str, Any]) -> dict[str, Any]:
    return {"op": op, "filters": list(filters)}


def _contains(field: str, value: str | int) -> dict[str, Any]:
    return {"field": field, "op": "contains", "value": value}


async def test_a_label_id_matches_the_label_struct_id(storage: VespaDocumentSearchStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("and", _contains("labels.value.id", "concept::Q1")))
    assert where == '(labels.id contains "concept::Q1")'


async def test_a_label_type_matches_label_ids_by_prefix(storage: VespaDocumentSearchStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("and", _contains("labels.value.type", "country")))
    assert where == '(labels.id contains ({prefix:true}"country::"))'


async def test_not_contains_negates_the_match(storage: VespaDocumentSearchStorage, handler: MockHandler) -> None:
    excluded = {"field": "labels.value.type", "op": "not_contains", "value": "subdivision"}
    where = await _where(storage, handler, _group("and", excluded))
    assert where == '(!(labels.id contains ({prefix:true}"subdivision::")))'


async def test_a_document_id_matches_the_id_attribute(storage: VespaDocumentSearchStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("or", _contains("id", "a"), _contains("id", "b")))
    assert where == '(id contains "a" or id contains "b")'


async def test_published_date_compares_epoch_seconds(storage: VespaDocumentSearchStorage, handler: MockHandler) -> None:
    after = {"field": "attributes.published_date", "key": "published_date", "op": "gte", "value": 1577836800}
    where = await _where(storage, handler, _group("and", after))
    assert where == "(published_date >= 1577836800)"


async def test_an_empty_group_inside_an_or_constrains_nothing(
    storage: VespaDocumentSearchStorage,
    handler: MockHandler,
) -> None:
    where = await _where(storage, handler, _group("or", _group("or"), _contains("labels.value.id", "x::1")))
    assert where == '(labels.id contains "x::1")'


async def test_a_group_of_only_empty_groups_adds_no_filter(
    storage: VespaDocumentSearchStorage,
    handler: MockHandler,
) -> None:
    assert await _where(storage, handler, _group("or", _group("or"))) == "true"


async def test_an_unsupported_filter_raises_before_querying(
    storage: VespaDocumentSearchStorage,
    handler: MockHandler,
) -> None:
    with pytest.raises(UnsupportedFilter):
        await _request(storage, handler, _group("and", _contains("labels.value.value", "Climate")), [])
    assert handler.request_count == 0


async def test_a_sort_switches_to_the_unranked_profile(
    storage: VespaDocumentSearchStorage,
    handler: MockHandler,
) -> None:
    body = await _request(storage, handler, None, [OrderBy(field="attributes.published_date", direction="desc")])
    assert [body["ranking.profile"], body["ranking.sorting"]] == ["unranked", "-missing(published_date,last)"]


async def test_ids_asks_for_the_ids_summary_with_the_search_query(
    storage: VespaDocumentSearchStorage,
    handler: MockHandler,
) -> None:
    handler.add_response({"root": {"children": [{"fields": {"id": "a"}}, {"fields": {"id": "b"}}]}})
    ids = await storage.ids(query="flood", filters=None, order_by=[], limit=500, msm=0.7)
    request = handler.last_json()
    assert [ids, request["presentation.summary"], request["hits"], request["input.query(msm)"], request["ranking.profile"]] == [["a", "b"], "ids", 500, 0.7, "bm25-title-geo"]


async def test_label_counts_groups_label_ids_of_the_given_types(
    storage: VespaDocumentSearchStorage,
    handler: MockHandler,
) -> None:
    groups = [{"value": "country::KEN", "fields": {"count()": 3}}, {"value": "region::SSF", "fields": {"count()": 5}}]
    handler.add_response({"root": {"children": [{"children": [{"children": groups}]}]}})
    counts = await storage.label_counts(query="flood", filters=None, label_types=["country", "region"], msm=0.7)
    request = handler.last_json()
    assert counts == {"country::KEN": 3, "region::SSF": 5}
    assert request["yql"].endswith("| all(group(labels.id) filter(regex(@label_types, labels.id)) each(output(count())))")
    assert [request["label_types"], request["ranking.profile"], request["hits"], request["input.query(msm)"]] == ["^(country|region)::.*", "unranked", 0, 0.7]


async def test_label_counts_asks_vespa_nothing_without_types(
    storage: VespaDocumentSearchStorage,
    handler: MockHandler,
) -> None:
    counts = await storage.label_counts(query=None, filters=None, label_types=[], msm=0.0)
    assert [counts, handler.request_count] == [{}, 0]
