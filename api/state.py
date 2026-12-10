from collections.abc import AsyncGenerator
from contextlib import AbstractAsyncContextManager, asynccontextmanager, nullcontext
from dataclasses import dataclass
from typing import Annotated, cast

import httpx2
from fastapi import Depends as ApiDepends
from fastapi import Request
from fastmcp.dependencies import Depends as McpDepends
from fastmcp.server.dependencies import get_context
from opentelemetry.instrumentation.httpx import HTTPX2ClientInstrumentor

from api.documents.service import DocumentService
from api.documents.storage import DocumentMetadataStorage, VespaDocumentMetadataStorage
from api.download.service import DownloadService
from api.labels.service import LabelService
from api.labels.storage import LabelStorage, VespaLabelStorage
from api.passages.service import PassageService
from api.passages.storage import PassageStorage, VespaPassageStorage
from api.search.legacy.service import LegacySearchService
from api.search.legacy.storage import LegacyDocumentStorage, VespaLegacyDocumentStorage
from api.search.service import SearchService
from api.search.storage import DocumentSearchStorage, VespaDocumentSearchStorage
from api.sitemap.storage import SitemapStorage
from api.taxonomy.service import TaxonomyService
from search.engines.dev_vespa import DevVespaDocumentSearchEngine
from search.engines.dev_vespa.documents_search_engine import DocumentSearchEngine
from search.engines.vespa_query.client import Settings


@dataclass(frozen=True, kw_only=True)
class State:
    httpx: httpx2.AsyncClient
    label_storage: LabelStorage
    label_service: LabelService
    documents: DocumentSearchEngine
    taxonomy: TaxonomyService
    sitemap: SitemapStorage
    document_metadata: DocumentMetadataStorage
    document_service: DocumentService
    document_search: DocumentSearchStorage
    search_service: SearchService
    download_service: DownloadService
    passage_storage: PassageStorage
    passage_service: PassageService
    legacy_document_storage: LegacyDocumentStorage
    legacy_search_service: LegacySearchService

    @classmethod
    @asynccontextmanager
    async def create(cls, settings: Settings) -> AsyncGenerator["State", None]:
        """
        Build the dependency tree of long-lived (not per request) application dependencies.

        This is a context manager so anything that needs background tasks also is set up to run in here.
        """
        async with httpx2.AsyncClient(http2=True) as client:
            HTTPX2ClientInstrumentor.instrument_client(client)  # pyright: ignore[reportArgumentType]

            label_storage = VespaLabelStorage(
                settings=settings,
                httpx=client,
            )

            label_service = LabelService(
                storage=label_storage,
            )

            documents = DevVespaDocumentSearchEngine(
                settings=settings,
                httpx=client,
            )

            document_search = VespaDocumentSearchStorage(
                settings=settings,
                httpx=client,
            )

            taxonomy = TaxonomyService(
                documents=document_search,
                labels=label_service,
            )

            sitemap = SitemapStorage(
                settings=settings,
                httpx=client,
            )

            document_metadata = VespaDocumentMetadataStorage(
                settings=settings,
                httpx=client,
            )

            document_service = DocumentService(
                storage=document_metadata,
                taxonomy=taxonomy,
            )

            search_service = SearchService(
                storage=document_search,
                taxonomy=taxonomy,
            )

            download_service = DownloadService(
                search=document_search,
                documents=document_metadata,
                taxonomy=taxonomy,
            )

            passage_storage = VespaPassageStorage(
                settings=settings,
                httpx=client,
            )

            passage_service = PassageService(
                storage=passage_storage,
            )

            legacy_document_storage = VespaLegacyDocumentStorage(
                settings=settings,
                httpx=client,
            )

            legacy_search_service = LegacySearchService(
                storage=legacy_document_storage,
            )

            state = cls(
                httpx=client,
                label_storage=label_storage,
                label_service=label_service,
                documents=documents,
                taxonomy=taxonomy,
                sitemap=sitemap,
                document_metadata=document_metadata,
                document_service=document_service,
                document_search=document_search,
                search_service=search_service,
                download_service=download_service,
                passage_storage=passage_storage,
                passage_service=passage_service,
                legacy_document_storage=legacy_document_storage,
                legacy_search_service=legacy_search_service,
            )

            async with state.taxonomy.run():
                yield state


def _api_state(request: Request) -> State:
    return cast(State, request.app.state.deps)


def _mcp_state() -> State:
    return cast(State, get_context().lifespan_context)


# Each framework reads only its own `Depends`, so one type serves routes and tools.
StateDep = Annotated[
    State,
    ApiDepends(_api_state),
    McpDepends(_mcp_state),
]


def httpx(state: StateDep) -> httpx2.AsyncClient:
    """Retrieve the shared http client from app state"""
    return state.httpx


def _httpx_for_mcp(
    state: StateDep,
) -> AbstractAsyncContextManager[httpx2.AsyncClient]:
    # FastMCP would open and close the client itself, so wrap it to keep it shared.
    return nullcontext(state.httpx)


HttpxDep = Annotated[
    httpx2.AsyncClient,
    ApiDepends(httpx),
    McpDepends(_httpx_for_mcp),
]
