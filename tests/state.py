from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import httpx2
from pydantic import AnyHttpUrl

from api.documents.service import DocumentService
from api.passages.service import PassageService
from api.search.service import SearchService
from api.sitemap.storage import SitemapStorage
from api.state import State
from api.taxonomy.service import TaxonomyService
from search.engines.vespa_query.client import Settings
from tests.api.documents.storage import (
    StubDocumentMetadataStorage,
)
from tests.api.passages.storage import StubPassageStorage
from tests.api.search.storage import StubDocumentSearchStorage
from tests.engines.dev_vespa.stub_documents_search_engine import (
    StubDocumentSearchEngine,
)
from tests.engines.dev_vespa.stub_labels_search_engine import StubLabelSearchEngine

TEST_SETTINGS = Settings(
    vespa_endpoint=AnyHttpUrl("http://localhost:8080"),
    vespa_read_token="test-read-token",  # nosec B106
)


@asynccontextmanager
async def stub_state(httpx: httpx2.AsyncClient) -> AsyncGenerator[State, None]:
    """
    Create a test mirror of all application dependencies.

    By default everything is stubbed, so e.g. service level tests should
    have their own fixture that creates a real instance backed by its deps.
    """
    labels = StubLabelSearchEngine()
    documents = StubDocumentSearchEngine()
    taxonomy = TaxonomyService(
        labels=labels,
        documents=documents,
    )
    sitemap = SitemapStorage(
        settings=TEST_SETTINGS,
        httpx=httpx,
    )
    document_metadata = StubDocumentMetadataStorage()
    document_service = DocumentService(
        storage=document_metadata,
        taxonomy=taxonomy,
    )

    document_search = StubDocumentSearchStorage()
    search_service = SearchService(
        storage=document_search,
        taxonomy=taxonomy,
    )

    passage_storage = StubPassageStorage()
    passage_service = PassageService(
        storage=passage_storage,
    )

    yield State(
        httpx=httpx,
        labels=labels,
        documents=documents,
        taxonomy=taxonomy,
        sitemap=sitemap,
        document_metadata=document_metadata,
        document_service=document_service,
        document_search=document_search,
        search_service=search_service,
        passage_storage=passage_storage,
        passage_service=passage_service,
    )
