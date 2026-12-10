from fastapi.testclient import TestClient

from api.documents.models import DocumentMetadata, MentionedLabelLink
from api.labels.models import VespaLabel
from api.search.models import SearchHit
from api.state import State
from search.engines import VespaError
from tests.api.documents.storage import StubDocumentMetadataStorage
from tests.api.labels.storage import StubLabelStorage
from tests.api.search.storage import StubDocumentSearchStorage

URL = "/search/documents:download"


def _principal(
    id: str,
    slug: str | None = None,
    parent_ids: list[str] | None = None,
) -> DocumentMetadata:
    return DocumentMetadata(
        id=id,
        type="principal",
        title=f"{id} title",
        slug=slug,
        root_ids=parent_ids or [id],
        parent_ids=parent_ids or [],
    )


def _collection(id: str, child_ids: list[str]) -> DocumentMetadata:
    return DocumentMetadata(
        id=id,
        type="collection",
        title=f"{id} title",
        description=f"{id} description",
        slug=f"{id}-slug",
        root_ids=[id],
        child_ids=child_ids,
    )


def _seed(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    *rows: DocumentMetadata,
) -> None:
    document_search.add(*(SearchHit(id=row.id, type="principal") for row in rows if row.type == "principal"))
    document_metadata.add(*rows)


def test_the_response_is_a_csv_attachment(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a"))
    response = test_client.get(URL)
    assert [response.status_code, response.headers["content-type"], response.headers["content-disposition"]] == [200, "text/csv; charset=utf-8", "attachment; filename=search-results.csv"]


def test_the_whole_file_comes_from_one_ids_search(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a"))
    test_client.get(URL, params={"query": "toxic", "msm": "0.7"})
    request = document_search.ids_requests[0]
    assert [len(document_search.ids_requests), document_search.requests, request.query, request.limit, request.msm] == [1, [], "toxic", 500, 0.7]


def test_max_results_limits_the_rows(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a"), _principal("b"), _principal("c"))
    response = test_client.get(URL, params={"max_results": "2", "columns": "ID"})
    assert response.text.splitlines() == ["ID", "a", "b"]


def test_a_non_positive_max_results_is_a_422(test_client: TestClient) -> None:
    response = test_client.get(URL, params={"max_results": "0"})
    assert response.status_code == 422


def test_an_out_of_range_msm_is_a_422(test_client: TestClient) -> None:
    response = test_client.get(URL, params={"msm": "1.1"})
    assert response.status_code == 422


def test_columns_come_back_in_the_order_asked_for(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a"))
    response = test_client.get(URL, params={"columns": ["TITLE", "ID"]})
    assert response.text.splitlines() == ["TITLE,ID", "a title,a"]


def test_no_columns_gives_the_default_set(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a"))
    response = test_client.get(URL)
    assert response.text.splitlines()[0] == "ID,TITLE,DESCRIPTION,GEOGRAPHIES,PUBLISHED_DATE,ENTITY_TYPE,CATEGORY,PROVIDER,COLLECTION_TITLE"


def test_an_unknown_column_is_a_422(test_client: TestClient) -> None:
    response = test_client.get(URL, params={"columns": "NOPE"})
    assert response.status_code == 422


def test_no_search_hits_is_a_header_with_no_metadata_lookups(
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    response = test_client.get(URL, params={"columns": ["ID", "COLLECTION_TITLE"]})
    assert [response.text.splitlines(), document_metadata.documents_requests, document_metadata.parents_requests] == [["ID,COLLECTION_TITLE"], [], []]


def test_a_hit_with_no_metadata_row_is_left_out(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a"))
    document_search.add(SearchHit(id="missing", type="principal"))
    response = test_client.get(URL, params={"columns": "ID"})
    assert response.text.splitlines() == ["ID", "a"]


def test_rows_keep_the_search_order(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    document_search.add(SearchHit(id="b", type="principal"), SearchHit(id="a", type="principal"))
    document_metadata.add(_principal("a"), _principal("b"))
    response = test_client.get(URL, params={"columns": "ID"})
    assert response.text.splitlines() == ["ID", "b", "a"]


def test_case_columns_and_published_date_are_read_off_the_metadata_row(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    update = {"published_date": 1577836800, "case_status": "open", "case_number": "1:23", "core_object": "a permit", "original_case_name": "A v B"}
    _seed(document_search, document_metadata, _principal("a").model_copy(update=update))
    response = test_client.get(URL, params={"columns": ["PUBLISHED_DATE", "CASE_STATUS", "CASE_NUMBER", "AT_ISSUE", "ORIGINAL_CASE_NAME"]})
    assert response.text.splitlines()[1] == "2020-01-01,open,1:23,a permit,A v B"


async def test_label_columns_read_values_from_the_taxonomy(
    state: State,
    label_storage: StubLabelStorage,
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    label_storage.add(VespaLabel(id="country::KEN", type="country", value="Kenya"), VespaLabel(id="jurisdiction::X", type="jurisdiction", value="High Court"))
    await state.taxonomy._refresh()
    labels = [MentionedLabelLink(id="country::KEN", relationship="geography"), MentionedLabelLink(id="jurisdiction::X", relationship="concept"), MentionedLabelLink(id="country::NOPE", relationship="geography")]
    _seed(document_search, document_metadata, _principal("a").model_copy(update={"labels": labels}))
    response = test_client.get(URL, params={"columns": ["GEOGRAPHIES", "JURISDICTIONS", "CATEGORY"]})
    assert response.text.splitlines()[1] == "Kenya,High Court,"


def test_collection_columns_read_the_parent_collection(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a", parent_ids=["c"]), _collection("c", child_ids=["a"]))
    response = test_client.get(URL, params={"columns": ["ID", "COLLECTION_TITLE", "COLLECTION_DESCRIPTION"]})
    assert response.text.splitlines()[1] == "a,c title,c description"


def test_bundle_columns_read_the_same_collection(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a", parent_ids=["c"]), _collection("c", child_ids=["a"]))
    response = test_client.get(URL, params={"columns": ["BUNDLE_ID", "BUNDLE_TITLE", "BUNDLE_DESCRIPTION"]})
    assert response.text.splitlines()[1] == "c,c title,c description"


def test_the_first_parent_is_the_collection_written(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _collection("c1", child_ids=["a"]), _principal("a", parent_ids=["c2", "c1"]), _collection("c2", child_ids=["a"]))
    response = test_client.get(URL, params={"columns": ["ID", "BUNDLE_ID"]})
    assert response.text.splitlines()[1] == "a,c2"


def test_collection_columns_are_blank_without_a_collection(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a"))
    response = test_client.get(URL, params={"columns": ["ID", "COLLECTION_TITLE", "BUNDLE_URL"], "base_url": "https://example.org"})
    assert response.text.splitlines()[1] == "a,,"


def test_collections_are_not_fetched_when_no_column_reads_them(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a"))
    test_client.get(URL, params={"columns": ["ID", "TITLE"]})
    assert [document_metadata.documents_requests, document_metadata.parents_requests] == [[["a"]], []]


def test_collections_are_fetched_for_a_collection_title(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a"))
    test_client.get(URL, params={"columns": "COLLECTION_TITLE"})
    assert document_metadata.parents_requests == [["a"]]


def test_collections_are_fetched_for_a_bundle_url(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a"))
    test_client.get(URL, params={"columns": "BUNDLE_URL", "base_url": "https://example.org"})
    assert document_metadata.parents_requests == [["a"]]


def test_collections_are_fetched_for_a_collection_url(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a"))
    test_client.get(URL, params={"columns": "COLLECTION_URL", "base_url": "https://example.org"})
    assert document_metadata.parents_requests == [["a"]]


def test_urls_are_built_from_the_callers_base_url(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a", slug="a-slug", parent_ids=["c"]), _collection("c", child_ids=["a"]))
    response = test_client.get(URL, params={"columns": ["URL", "BUNDLE_URL", "COLLECTION_URL"], "base_url": "https://example.org"})
    assert response.text.splitlines()[1] == "https://example.org/document/a-slug,https://example.org/collections/c-slug,https://example.org/collections/c-slug"


def test_a_trailing_slash_on_the_base_url_is_not_doubled(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a", slug="a-slug"))
    response = test_client.get(URL, params={"columns": "URL", "base_url": "https://example.org/"})
    assert response.text.splitlines()[1] == "https://example.org/document/a-slug"


def test_the_url_is_blank_for_a_document_without_a_slug(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    _seed(document_search, document_metadata, _principal("a"))
    response = test_client.get(URL, params={"columns": ["ID", "URL"], "base_url": "https://example.org"})
    assert [response.status_code, response.text.splitlines()[1]] == [200, "a,"]


def test_a_url_column_without_a_base_url_is_a_400(test_client: TestClient) -> None:
    response = test_client.get(URL, params={"columns": ["ID", "URL"]})
    assert response.status_code == 400


def test_a_collection_url_column_without_a_base_url_is_a_400(test_client: TestClient) -> None:
    response = test_client.get(URL, params={"columns": "COLLECTION_URL"})
    assert response.status_code == 400


def test_a_base_url_that_is_not_a_url_is_a_422(test_client: TestClient) -> None:
    response = test_client.get(URL, params={"columns": "URL", "base_url": "not-a-url"})
    assert response.status_code == 422


def test_an_empty_base_url_is_a_422(test_client: TestClient) -> None:
    response = test_client.get(URL, params={"columns": "URL", "base_url": ""})
    assert response.status_code == 422


def test_a_search_failure_is_a_503(
    document_search: StubDocumentSearchStorage,
    test_client: TestClient,
) -> None:
    document_search.fail_with(VespaError("Vespa is down", status_code=None))
    response = test_client.get(URL)
    assert [response.status_code, response.json()["detail"]] == [503, "Vespa is down"]


def test_a_metadata_failure_is_a_503(
    document_search: StubDocumentSearchStorage,
    document_metadata: StubDocumentMetadataStorage,
    test_client: TestClient,
) -> None:
    document_search.add(SearchHit(id="a", type="principal"))
    document_metadata.fail_with(VespaError("Vespa is down", status_code=None))
    response = test_client.get(URL)
    assert [response.status_code, response.json()["detail"]] == [503, "Vespa is down"]
