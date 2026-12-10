import httpx2
import pytest

from api.documents.storage import VespaDocumentMetadataStorage
from tests.http import MockHandler
from tests.state import TEST_SETTINGS

HIDES_CREATED_DOCUMENTS = '!(type contains "document" and status contains "created")'


def _hits() -> dict[str, object]:
    return {"root": {"children": []}}


@pytest.fixture
def storage(http_client: httpx2.AsyncClient) -> VespaDocumentMetadataStorage:
    return VespaDocumentMetadataStorage(settings=TEST_SETTINGS, httpx=http_client)

# We're doing this to match the behaviour of the deprecated data-in API
# If we hide non-published docs globally the latest feed on CCC has 404s

async def test_document_hides_created_documents_but_not_created_principals(
    storage: VespaDocumentMetadataStorage,
    handler: MockHandler,
) -> None:
    handler.add_response(_hits())
    await storage.document(slug="a-slug")
    assert HIDES_CREATED_DOCUMENTS in handler.last_json()["yql"]


async def test_graph_hides_created_documents_but_not_created_principals(
    storage: VespaDocumentMetadataStorage,
    handler: MockHandler,
) -> None:
    handler.add_response(_hits())
    await storage.graph(root_ids=["a-root"])
    assert HIDES_CREATED_DOCUMENTS in handler.last_json()["yql"]


async def test_get_hides_created_documents_but_not_created_principals(
    storage: VespaDocumentMetadataStorage,
    handler: MockHandler,
) -> None:
    handler.add_response(_hits())
    await storage.get(document_id="an-id")
    assert HIDES_CREATED_DOCUMENTS in handler.last_json()["yql"]


async def test_get_looks_the_document_up_by_id(
    storage: VespaDocumentMetadataStorage,
    handler: MockHandler,
) -> None:
    handler.add_response(_hits())
    await storage.get(document_id="an-id")
    assert handler.last_json()["ids"] == ["an-id"]


async def test_documents_fetches_every_id_asked_for(
    storage: VespaDocumentMetadataStorage,
    handler: MockHandler,
) -> None:
    handler.add_response(_hits())
    await storage.documents(ids=["a", "b"])
    request = handler.last_json()
    assert ["id in (@ids)" in request["yql"], request["ids"], request["hits"]] == [True, ["a", "b"], 2]


async def test_parents_matches_on_child_ids_with_an_explicit_hit_count(
    storage: VespaDocumentMetadataStorage,
    handler: MockHandler,
) -> None:
    handler.add_response(_hits())
    await storage.parents(child_ids=["a", "b"])
    request = handler.last_json()
    assert ["child_ids in (@child_ids)" in request["yql"], request["child_ids"], request["hits"]] == [True, ["a", "b"], 5000]
