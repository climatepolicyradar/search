import base64
import zlib
from typing import Any

from fastapi.testclient import TestClient
from httpx2 import Response

from api.filters import _NOT_DEFLATED
from api.models import SearchResponse
from api.vespa.query import UnsupportedFilter
from search.engines import OrderBy, VespaError
from search.engines.vespa_query.filters import FieldFilter, Filter
from search.passage import Passage
from search.vespa.passage import VespaPassage
from tests.api.passages.storage import (
    SearchRequest,
    SearchWithinRequest,
    StubPassageStorage,
)

_DOCUMENT_FILTER = Filter(op="and", filters=[FieldFilter(field="document_id", op="contains", value="doc.1.2.3")])


def _deflate(data: bytes, pad: bool) -> str:
    compressor = zlib.compressobj(wbits=-15)
    encoded = base64.urlsafe_b64encode(compressor.compress(data) + compressor.flush())
    return (encoded if pad else encoded.rstrip(b"=")).decode()


def _search(client: TestClient, params: dict[str, Any]) -> SearchResponse[Passage]:
    response = client.get("/search/passages", params=params)
    response.raise_for_status()
    return SearchResponse[Passage].model_validate_json(response.content)


def _within(client: TestClient, params: dict[str, Any]) -> SearchResponse[Passage]:
    response = client.get("/search/passages:within", params={"document_id": "doc.1"} | params)
    response.raise_for_status()
    return SearchResponse[Passage].model_validate_json(response.content)


def _last_search(storage: StubPassageStorage) -> SearchRequest:
    request = storage.requests[-1]
    assert isinstance(request, SearchRequest)
    return request


def _last_within(storage: StubPassageStorage) -> SearchWithinRequest:
    request = storage.requests[-1]
    assert isinstance(request, SearchWithinRequest)
    return request


def _rejected_deflate(client: TestClient, filters: str) -> Response:
    return client.get("/search/passages", params={"filters": filters, "encoding": "deflate"})


def test_passages_come_back_as_results(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    passage_storage.add(VespaPassage(id="block-1", idx=0, document_id="doc-1", content="Toxic waste."))
    response = _search(test_client, {"query": "toxic"})
    assert [response.total_size, [passage.text_block_id for passage in response.results]] == [1, ["block-1"]]


def test_a_plain_query_sends_no_filters(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    _search(test_client, {"query": "toxic"})
    assert [_last_search(passage_storage).query, _last_search(passage_storage).filters] == ["toxic", None]


def test_filters_reach_storage_parsed(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    _search(test_client, {"filters": _DOCUMENT_FILTER.model_dump_json()})
    assert _last_search(passage_storage).filters == _DOCUMENT_FILTER


def test_deflated_filters_reach_storage_parsed(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    _search(test_client, {"filters": _deflate(_DOCUMENT_FILTER.model_dump_json().encode(), pad=False), "encoding": "deflate"})
    assert _last_search(passage_storage).filters == _DOCUMENT_FILTER


def test_padded_deflated_filters_reach_storage_parsed(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    _search(test_client, {"filters": _deflate(_DOCUMENT_FILTER.model_dump_json().encode(), pad=True), "encoding": "deflate"})
    assert _last_search(passage_storage).filters == _DOCUMENT_FILTER


def test_malformed_filters_are_a_400(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    response = test_client.get("/search/passages", params={"filters": "not-json"})
    assert [response.status_code, passage_storage.requests] == [400, []]


def test_empty_filters_are_a_400_not_no_filters(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    response = test_client.get("/search/passages", params={"filters": ""})
    assert [response.status_code, passage_storage.requests] == [400, []]


def test_plain_json_claiming_to_be_deflated_is_a_400(test_client: TestClient) -> None:
    response = _rejected_deflate(test_client, _DOCUMENT_FILTER.model_dump_json())
    assert [response.status_code, response.json()["detail"]] == [400, _NOT_DEFLATED]


def test_deflated_filters_that_are_not_base64_are_a_400(test_client: TestClient) -> None:
    response = _rejected_deflate(test_client, "!!!")
    assert [response.status_code, response.json()["detail"]] == [400, _NOT_DEFLATED]


def test_truncated_deflated_filters_are_a_400(test_client: TestClient) -> None:
    response = _rejected_deflate(test_client, _deflate(b'{"op": "and", "filters": []}', pad=False)[:-4])
    assert [response.status_code, response.json()["detail"]] == [400, _NOT_DEFLATED]


def test_deflated_filters_that_are_not_utf8_are_a_400(test_client: TestClient) -> None:
    response = _rejected_deflate(test_client, _deflate(b"\xff\xfe", pad=False))
    assert [response.status_code, response.json()["detail"]] == [400, _NOT_DEFLATED]


def test_deflated_filters_that_inflate_too_big_are_a_400(test_client: TestClient) -> None:
    response = _rejected_deflate(test_client, _deflate(b" " * 2 * 1024 * 1024, pad=False))
    assert [response.status_code, response.json()["detail"]] == [400, _NOT_DEFLATED]


def test_an_unsupported_filter_is_a_400(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    passage_storage.fail_with(UnsupportedFilter("attributes.published_date"))
    response = test_client.get("/search/passages")
    assert [response.status_code, response.json()["detail"]] == [400, "Filtering on 'attributes.published_date' is not supported."]


def test_the_default_order_is_reading_order(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    _search(test_client, {"query": "toxic"})
    assert _last_search(passage_storage).order_by == [OrderBy(field="idx", direction="asc")]


def test_relevance_order_reaches_storage(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    _search(test_client, {"query": "toxic", "order_by": "relevance desc"})
    assert _last_search(passage_storage).order_by == [OrderBy(field="relevance", direction="desc")]


def test_an_unsupported_order_is_a_400(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    response = test_client.get("/search/passages", params={"query": "toxic", "order_by": "title asc"})
    assert [response.status_code, passage_storage.requests] == [400, []]


def test_the_default_ranking_profile_is_topic_boosted(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    _search(test_client, {"query": "toxic"})
    assert _last_search(passage_storage).ranking_profile == "bm25_topic_boost"


def test_a_chosen_rank_profile_reaches_storage(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    _search(test_client, {"query": "toxic", "rank_profile": "unranked"})
    assert _last_search(passage_storage).ranking_profile == "unranked"


def test_an_unknown_rank_profile_is_a_422(test_client: TestClient) -> None:
    response = test_client.get("/search/passages", params={"query": "toxic", "rank_profile": "bogus"})
    assert response.status_code == 422


def test_bolding_marks_the_matched_terms(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    passage_storage.add(VespaPassage(id="block-1", idx=0, document_id="doc-1", content="<hi>Toxic</hi> waste."))
    passage = _search(test_client, {"query": "toxic", "bolding": "true"}).results[0]
    assert [passage.text, len(passage.boldings)] == ["Toxic waste.", 1]


def test_a_vespa_failure_is_a_503(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    passage_storage.fail_with(VespaError("Vespa is down", status_code=None))
    response = test_client.get("/search/passages")
    assert [response.status_code, response.json()["detail"]] == [503, "Vespa is down"]


def test_within_needs_a_document_id(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    response = test_client.get("/search/passages:within", params={"query": "toxic"})
    assert [response.status_code, passage_storage.requests] == [422, []]


def test_within_sends_the_documents_and_msm(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    _within(test_client, {"document_id": ["doc.1", "doc.2"], "query": "toxic", "msm": "0.7"})
    assert [_last_within(passage_storage).document_ids, _last_within(passage_storage).msm] == [["doc.1", "doc.2"], 0.7]


def test_within_msm_above_one_is_a_422(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    response = test_client.get("/search/passages:within", params={"document_id": "doc.1", "msm": "1.5"})
    assert [response.status_code, passage_storage.requests] == [422, []]


def test_within_filters_reach_storage_parsed(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    _within(test_client, {"filters": _DOCUMENT_FILTER.model_dump_json()})
    assert _last_within(passage_storage).filters == _DOCUMENT_FILTER


def test_within_a_vespa_failure_is_a_503(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    passage_storage.fail_with(VespaError("Vespa is down", status_code=None))
    response = test_client.get("/search/passages:within", params={"document_id": "doc.1"})
    assert [response.status_code, response.json()["detail"]] == [503, "Vespa is down"]


def test_within_passages_come_back_as_results(passage_storage: StubPassageStorage, test_client: TestClient) -> None:
    passage_storage.add(VespaPassage(id="block-1", idx=0, document_id="doc.1", content="Toxic waste."))
    assert [passage.text_block_id for passage in _within(test_client, {"query": "toxic"}).results] == ["block-1"]
