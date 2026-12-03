import base64
import zlib
from datetime import UTC, datetime

from fastapi.testclient import TestClient

from api.documents.models import LabelLink
from api.documents.schemas import Label
from api.models import SearchResponse
from api.search.models import SearchHit
from api.search.schemas import SearchResult
from api.search.storage import UnsupportedFilter
from api.state import State
from search.engines import VespaError
from search.engines.vespa_query.filters import Filter
from search.label import LabelSearchResult
from tests.api.search.storage import StubDocumentSearchStorage
from tests.engines.dev_vespa.stub_labels_search_engine import StubLabelSearchEngine


async def _load_climate_concept(state: State, labels: StubLabelSearchEngine) -> None:
    labels.add_all_labels_response(
        [LabelSearchResult(id="concept::Q1", type="concept", value="Climate", labels=[], alternative_labels=[])]
    )
    await state.taxonomy._refresh()


def _search(client: TestClient, params: dict[str, str]) -> SearchResponse[SearchResult]:
    response = client.get("/search/documents:search", params=params)
    response.raise_for_status()
    return SearchResponse[SearchResult].model_validate_json(response.content)


def _deflate(text: str) -> str:
    compressor = zlib.compressobj(wbits=-15)
    compressed = compressor.compress(text.encode()) + compressor.flush()
    return base64.urlsafe_b64encode(compressed).decode().rstrip("=")


async def test_labels_come_back_with_their_taxonomy_type_and_value(
    state: State,
    labels: StubLabelSearchEngine,
    document_search: StubDocumentSearchStorage,
    test_client: TestClient,
) -> None:
    await _load_climate_concept(state, labels)
    link = LabelLink(id="concept::Q1", relationship="concept")
    document_search.add(SearchHit(id="a", type="principal", published_date=1577836800, created_at=1577923200, labels=[link]))
    result = _search(test_client, {}).results[0]
    assert result.labels == [Label(id="concept::Q1", type="concept", value="Climate", relationship="concept")]
    assert [result.published_date, result.created_at] == [datetime(2020, 1, 1, tzinfo=UTC), datetime(2020, 1, 2, tzinfo=UTC)]


async def test_labels_missing_from_the_taxonomy_are_dropped(
    state: State,
    labels: StubLabelSearchEngine,
    document_search: StubDocumentSearchStorage,
    test_client: TestClient,
) -> None:
    await _load_climate_concept(state, labels)
    unknown = LabelLink(id="concept::Q404", relationship="concept")
    document_search.add(SearchHit(id="a", type="principal", labels=[unknown]))
    assert _search(test_client, {}).results[0].labels == []


def test_total_pages_rounds_up(
    document_search: StubDocumentSearchStorage,
    test_client: TestClient,
) -> None:
    document_search.add(*[SearchHit(id=hit_id, type="principal") for hit_id in ["a", "b", "c"]])
    response = _search(test_client, {"page_size": "2"})
    assert [response.total_size, response.total_pages, len(response.results)] == [3, 2, 2]


def test_deflated_filters_reach_storage_parsed(
    document_search: StubDocumentSearchStorage,
    test_client: TestClient,
) -> None:
    filters = Filter.model_validate(
        {"op": "and", "filters": [{"field": "labels.value.id", "op": "contains", "value": "concept::Q1"}]}
    )
    _search(test_client, {"filters": _deflate(filters.model_dump_json()), "encoding": "deflate"})
    assert document_search.requests[-1].filters == filters


def test_bolding_merges_the_exact_phrase_into_the_title(
    document_search: StubDocumentSearchStorage,
    test_client: TestClient,
) -> None:
    hit = SearchHit(id="a", type="principal", title="<hi>Net</hi> zero plan", title_not_stemmed="Net <hi>zero</hi> plan")
    document_search.add(hit)
    result = _search(test_client, {"query": '"zero"', "bolding": "true"}).results[0]
    assert result.title == "<hi>Net</hi> <hi>zero</hi> plan"


def test_an_unsupported_filter_is_a_400(
    document_search: StubDocumentSearchStorage,
    test_client: TestClient,
) -> None:
    document_search.fail_with(UnsupportedFilter("labels.value.value"))
    response = test_client.get("/search/documents:search")
    assert [response.status_code, response.json()["detail"]] == [400, "Filtering on 'labels.value.value' is not supported."]


def test_a_vespa_failure_is_a_503(
    document_search: StubDocumentSearchStorage,
    test_client: TestClient,
) -> None:
    document_search.fail_with(VespaError("Vespa is down", status_code=None))
    response = test_client.get("/search/documents:search")
    assert [response.status_code, response.json()["detail"]] == [503, "Vespa is down"]
