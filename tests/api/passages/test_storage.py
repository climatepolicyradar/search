import json
import re
from typing import Any

import httpx2
import pytest

from api.passages.storage import VespaPassageStorage
from api.vespa.query import UnsupportedFilter
from search.engines import OrderBy, Pagination, VespaError
from search.engines.vespa_query.filters import Filter
from search.vespa.passage import VespaPassage
from tests.http import MockHandler
from tests.state import TEST_SETTINGS

_EMPTY = {"root": {"fields": {"totalCount": 0}, "children": []}}


@pytest.fixture
def storage(http_client: httpx2.AsyncClient) -> VespaPassageStorage:
    return VespaPassageStorage(settings=TEST_SETTINGS, httpx=http_client)


async def _search(
    storage: VespaPassageStorage,
    handler: MockHandler,
    query: str | None,
    filters: dict[str, Any] | None,
    order_by: list[OrderBy],
) -> dict[str, Any]:
    handler.add_response(_EMPTY)
    await storage.search(
        query=query,
        filters=None if filters is None else Filter.model_validate(filters),
        order_by=order_by,
        pagination=Pagination(page_token=2, page_size=10),
        bolding=False,
        ranking_profile="bm25_topic_boost",
    )
    return handler.last_json()


async def _within(
    storage: VespaPassageStorage,
    handler: MockHandler,
    query: str | None,
    filters: dict[str, Any] | None,
) -> dict[str, Any]:
    handler.add_response(_EMPTY)
    await storage.search_within(
        document_ids=["doc.1", "principal.2"],
        query=query,
        filters=None if filters is None else Filter.model_validate(filters),
        order_by=[OrderBy(field="relevance", direction="desc")],
        pagination=Pagination(page_token=1, page_size=10),
        msm=0.7,
        bolding=False,
        ranking_profile="bm25_topic_boost",
    )
    return handler.last_json()


def _inlined(body: dict[str, Any]) -> str:
    where = body["yql"].removeprefix("select * from sources passages where ")
    for name in re.findall(r"@(\w+)", where):
        where = where.replace(f"@{name}", json.dumps(body[name]))
    return where


async def _where(storage: VespaPassageStorage, handler: MockHandler, filters: dict[str, Any]) -> str:
    return _inlined(await _search(storage, handler, None, filters, []))


def _group(op: str, *filters: dict[str, Any]) -> dict[str, Any]:
    return {"op": op, "filters": list(filters)}


def _contains(field: str, value: str) -> dict[str, Any]:
    return {"field": field, "op": "contains", "value": value}


async def test_a_document_id_matches_the_document_id_attribute(storage: VespaPassageStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("or", _contains("document_id", "a"), _contains("document_id", "b")))
    assert where == '((document_id contains "a" or document_id contains "b"))'


async def test_a_principal_id_matches_the_imported_principal_id(storage: VespaPassageStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("and", _contains("principal_id", "p")))
    assert where == '((principal_id contains "p"))'


async def test_a_label_id_matches_within_one_label(storage: VespaPassageStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("and", _contains("labels.value.id", "concept::Q1")))
    assert where == '((labels contains sameElement(id contains "concept::Q1")))'


async def test_a_label_type_matches_within_one_label(storage: VespaPassageStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("and", _contains("labels.value.type", "concept")))
    assert where == '((labels contains sameElement(type contains "concept")))'


async def test_a_label_value_matches_within_one_label(storage: VespaPassageStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("and", _contains("labels.value.value", "Romania")))
    assert where == '((labels contains sameElement(value contains "Romania")))'


async def test_a_document_label_matches_the_flattened_attribute(storage: VespaPassageStorage, handler: MockHandler) -> None:
    label = _contains("labels_type_id_value_attribute", "country::KEN::Kenya")
    where = await _where(storage, handler, _group("and", label))
    assert where == '((labels_type_id_value_attribute contains "country::KEN::Kenya"))'


async def test_not_contains_negates_the_match(storage: VespaPassageStorage, handler: MockHandler) -> None:
    excluded = {"field": "labels.value.id", "op": "not_contains", "value": "concept::Q1"}
    where = await _where(storage, handler, _group("and", excluded))
    assert where == '((!(labels contains sameElement(id contains "concept::Q1"))))'


async def test_label_conditions_anded_together_must_hold_on_one_label(storage: VespaPassageStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("and", _contains("labels.value.type", "concept"), _contains("labels.value.value", "Romania")))
    assert where == '((labels contains sameElement(type contains "concept", value contains "Romania")))'


async def test_label_conditions_ored_together_can_hold_on_different_labels(storage: VespaPassageStorage, handler: MockHandler) -> None:
    where = await _where(storage, handler, _group("or", _contains("labels.value.type", "concept"), _contains("labels.value.value", "Romania")))
    assert where == '((labels contains sameElement(type contains "concept") or labels contains sameElement(value contains "Romania")))'


async def test_a_group_of_only_empty_groups_adds_no_filter(storage: VespaPassageStorage, handler: MockHandler) -> None:
    assert _inlined(await _search(storage, handler, None, _group("or", _group("or")), [])) == "true"


async def test_an_unsupported_filter_raises_before_querying(storage: VespaPassageStorage, handler: MockHandler) -> None:
    published = {"field": "attributes.published_date", "key": "published_date", "op": "gte", "value": 1577836800}
    with pytest.raises(UnsupportedFilter):
        await _search(storage, handler, None, _group("and", published), [])
    assert handler.request_count == 0


async def test_free_text_ranks_exact_matches_without_changing_what_matches(
    storage: VespaPassageStorage,
    handler: MockHandler,
) -> None:
    body = await _search(storage, handler, "floods", None, [])
    assert _inlined(body) == '((rank(({grammar.profile: "passage_analysis_kstem"}userInput("floods")), ({defaultIndex: "exact", grammar: "any"}userInput("floods")))))'
    assert [body["query"], body["input.query(exact_weight)"]] == ["floods", 0.1]


async def test_a_quoted_phrase_matches_the_unstemmed_content(storage: VespaPassageStorage, handler: MockHandler) -> None:
    body = await _search(storage, handler, '"net zero"', None, [])
    assert _inlined(body) == """((content_not_stemmed contains ({grammar.composite:'phrase'}text("net zero"))))"""


async def test_text_and_filters_must_both_match(storage: VespaPassageStorage, handler: MockHandler) -> None:
    body = await _search(storage, handler, "floods", _group("and", _contains("document_id", "a")), [])
    assert _inlined(body).endswith(' and (document_id contains "a"))')


async def test_paging_and_ranking_are_sent(storage: VespaPassageStorage, handler: MockHandler) -> None:
    body = await _search(storage, handler, "floods", None, [])
    assert [body["offset"], body["hits"], body["ranking.profile"], body["rules.rulebase"]] == [10, 10, "bm25_topic_boost", "passages"]


async def test_bolding_off_is_sent_explicitly(storage: VespaPassageStorage, handler: MockHandler) -> None:
    assert (await _search(storage, handler, "floods", None, []))["presentation.bolding"] == "false"


async def test_a_topic_filter_boosts_its_topic(storage: VespaPassageStorage, handler: MockHandler) -> None:
    body = await _search(storage, handler, None, _group("and", _contains("labels.value.id", "concept::Q1")), [])
    assert [body["input.query(topic_q)"], body["input.query(topic_weight)"]] == [{"concept::Q1": 1.0}, 1.0]


async def test_reading_order_sorts_instead_of_ranking(storage: VespaPassageStorage, handler: MockHandler) -> None:
    body = await _search(storage, handler, "floods", _group("and", _contains("labels.value.id", "concept::Q1")), [OrderBy(field="idx", direction="asc")])
    assert [body["ranking.profile"], "input.query(exact_weight)" in body, "input.query(topic_q)" in body] == ["unranked", False, False]


async def test_hits_and_total_come_back(storage: VespaPassageStorage, handler: MockHandler) -> None:
    handler.add_response({"root": {"fields": {"totalCount": 7}, "children": [{"fields": {"id": "b1", "idx": 3, "document_id": "d"}}]}})
    page = await storage.search(None, None, [], Pagination(page_token=1, page_size=1), False, "bm25_topic_boost")
    assert [page.total_size, [hit.id for hit in page.hits]] == [7, ["b1"]]


async def test_errors_in_a_200_raise(storage: VespaPassageStorage, handler: MockHandler) -> None:
    handler.add_response({"root": {"fields": {"totalCount": 0}, "errors": [{"code": 12, "summary": "Timed out"}]}})
    with pytest.raises(VespaError):
        await storage.search(None, None, [], Pagination(page_token=1, page_size=1), False, "bm25_topic_boost")


async def test_within_scopes_to_documents_and_their_principals(storage: VespaPassageStorage, handler: MockHandler) -> None:
    body = await _within(storage, handler, None, None)
    assert _inlined(body) == '((document_id in ("\\"doc.1\\",\\"principal.2\\"") or principal_id in ("\\"doc.1\\",\\"principal.2\\"")))'


async def test_within_ors_the_text_with_labelled_filters(storage: VespaPassageStorage, handler: MockHandler) -> None:
    body = await _within(storage, handler, "floods", _group("and", _contains("labels.value.id", "concept::Q1")))
    assert _inlined(body).endswith(' or labeled((labels contains sameElement(id contains "concept::Q1")), "filters", 1.0)))')


async def test_within_sends_msm_only_with_free_text(storage: VespaPassageStorage, handler: MockHandler) -> None:
    assert [(await _within(storage, handler, "floods", None))["input.query(msm)"], "input.query(msm)" in await _within(storage, handler, None, None)] == [0.7, False]


async def test_get_fetches_the_passage_by_docid(storage: VespaPassageStorage, handler: MockHandler) -> None:
    handler.add_response({"fields": {"id": "a/b::1", "idx": 1, "document_id": "a/b", "concept_counts": {"concept::Q1": 2.0}}})
    passage = await storage.get("a/b::1")
    assert passage == VespaPassage(id="a/b::1", idx=1, document_id="a/b", concept_counts={"concept::Q1": 2.0})
    assert str(handler.last_request.url).endswith("/document/v1/passages/passages/docid/a%2Fb%3A%3A1?format.tensors=short-value")


async def test_get_of_a_missing_passage_is_none(storage: VespaPassageStorage, handler: MockHandler) -> None:
    handler.add_text_response(404, "{}")
    assert await storage.get("nope::1") is None


async def test_get_failing_raises(storage: VespaPassageStorage, handler: MockHandler) -> None:
    handler.add_text_response(500, "boom")
    with pytest.raises(VespaError):
        await storage.get("a::1")


async def test_get_of_an_unreadable_passage_raises(storage: VespaPassageStorage, handler: MockHandler) -> None:
    handler.add_text_response(200, "not json")
    with pytest.raises(VespaError):
        await storage.get("a::1")


async def test_get_of_a_passage_without_its_position_raises(storage: VespaPassageStorage, handler: MockHandler) -> None:
    handler.add_response({"fields": {"id": "a::1"}})
    with pytest.raises(VespaError):
        await storage.get("a::1")


async def test_neighbours_asks_for_the_range_in_reading_order(storage: VespaPassageStorage, handler: MockHandler) -> None:
    handler.add_response(_EMPTY)
    await storage.neighbours(document_id="d", idx=71, context=2)
    body = handler.last_json()
    assert [_inlined(body), body["hits"]] == ['document_id contains "d" and range(idx, 69, 73) order by idx asc', 5]
