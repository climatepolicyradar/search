from typing import Any, Protocol

import httpx2

from api.documents.models import DocumentMetadata
from search.engines.vespa_query.client import Settings, aexecute_vespa_query
from search.engines.vespa_query.response import VespaHit, VespaResponse


class DocumentMetadataStorage(Protocol):
    async def document(self, slug: str) -> DocumentMetadata | None:
        """Fetch one displayable document by slug, or None when there is no such document."""
        ...

    async def get(self, document_id: str) -> DocumentMetadata | None:
        """Fetch one displayable document by id, or None when there is no such document."""
        ...

    async def graph(self, root_ids: list[str]) -> list[DocumentMetadata]:
        """Fetch every displayable document in the trees under the given roots."""
        ...

    async def documents(self, ids: list[str]) -> list[DocumentMetadata]:
        """Fetch the displayable documents with the given ids."""
        ...

    async def parents(self, child_ids: list[str]) -> list[DocumentMetadata]:
        """Fetch every displayable document that has one of the given ids as a child."""
        ...


class VespaDocumentMetadataStorage:
    def __init__(self, settings: Settings, httpx: httpx2.AsyncClient) -> None:
        self.settings = settings
        self._httpx = httpx

    async def _query(
        self,
        request_context: str,
        request_body: dict[str, Any],
    ) -> list[DocumentMetadata]:
        response = VespaResponse[VespaHit[DocumentMetadata]].model_validate(
            await aexecute_vespa_query(
                endpoint=f"{self.settings.vespa_endpoint}/search",
                token=self.settings.vespa_read_token,
                request_context=request_context,
                request_body=request_body,
                client=self._httpx,
            )
        )

        response.root.raise_if_errors(request_context)
        return [hit.fields for hit in response.root.children or []]

    async def document(self, slug: str) -> DocumentMetadata | None:
        """Fetch one displayable document by slug, or None when there is no such document."""
        documents = await self._query(
            request_context="document_metadata.document",
            request_body={
                "yql": 'select * from document_metadata where slug in (@slugs) and !(type contains "document" and status contains "created")',
                "presentation.summary": "search",
                "ranking.profile": "unranked",
                "timeout": "5s",
                "hits": 1,
                "slugs": [slug],
            },
        )
        return documents[0] if documents else None

    async def get(self, document_id: str) -> DocumentMetadata | None:
        """Fetch one displayable document by id, or None when there is no such document."""
        documents = await self._query(
            request_context="document_metadata.get",
            request_body={
                "yql": 'select * from document_metadata where id in (@ids) and !(type contains "document" and status contains "created")',
                "presentation.summary": "search",
                "ranking.profile": "unranked",
                "ids": [document_id],
                "timeout": "5s",
                "hits": 1,
            },
        )
        return documents[0] if documents else None

    async def graph(self, root_ids: list[str]) -> list[DocumentMetadata]:
        """Fetch every displayable document in the trees under the given roots."""
        return await self._query(
            request_context="document_metadata.graph",
            request_body={
                "yql": (
                    "select * from document_metadata "
                    'where root_ids in (@root_ids) and !(type contains "document" and status contains "created")'
                ),
                "presentation.summary": "search",
                "ranking.profile": "unranked",
                "root_ids": root_ids,
                "timeout": "5s",
                "hits": 500,
            },
        )

    async def documents(self, ids: list[str]) -> list[DocumentMetadata]:
        """Fetch the displayable documents with the given ids."""
        return await self._query(
            request_context="document_metadata.documents",
            request_body={
                "yql": (
                    "select * from document_metadata "
                    'where id in (@ids) and !(type contains "document" and status contains "created")'
                ),
                "presentation.summary": "search",
                "ranking.profile": "unranked",
                "hits": len(ids),
                "timeout": "5s",
                "ids": ids,
            },
        )

    async def parents(self, child_ids: list[str]) -> list[DocumentMetadata]:
        """Fetch every displayable document that has one of the given ids as a child."""
        return await self._query(
            request_context="document_metadata.parents",
            request_body={
                "yql": (
                    "select * from document_metadata "
                    'where child_ids in (@child_ids) and !(type contains "document" and status contains "created")'
                ),
                "presentation.summary": "search",
                "ranking.profile": "unranked",
                "child_ids": child_ids,
                "timeout": "5s",
                "hits": 5000,
            },
        )
