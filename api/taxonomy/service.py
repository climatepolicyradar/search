from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager, suppress
from dataclasses import dataclass
from datetime import UTC, datetime

from opentelemetry import trace

from api.labels.service import LabelService
from api.search.storage import DocumentSearchStorage
from api.taxonomy.models import (
    LabelNode,
    TaxonomyNode,
    merge,
    select,
    taxonomy,
    tree,
)
from search.engines.vespa_query.filters import Filter

tracer = trace.get_tracer(__name__)


class TaxonomyNotLoadedError(Exception):
    def __init__(self) -> None:
        super().__init__("The taxonomy has not been fetched from Vespa yet")


@dataclass
class Loaded:
    roots: list[LabelNode]
    nodes: dict[str, LabelNode]
    fetched_at: datetime


def _nodes(roots: list[LabelNode]) -> dict[str, LabelNode]:
    nodes: dict[str, LabelNode] = {}
    pending = list(roots)
    while pending:
        node = pending.pop()
        nodes[node.id] = node
        pending.extend(node.children)
    return nodes


class TaxonomyService:
    def __init__(
        self,
        labels: LabelService,
        documents: DocumentSearchStorage,
    ) -> None:
        self._loaded: Loaded | None = None
        self._tagged_topics: frozenset[str] | None = None
        self._documents = documents
        self._labels = labels

    def _loaded_or_throw(self) -> Loaded:
        if self._loaded is None:
            raise TaxonomyNotLoadedError()
        return self._loaded

    def tagged_topics(self) -> frozenset[str]:
        """Return the ids of the topics at least one document is tagged with."""
        if self._tagged_topics is None:
            raise TaxonomyNotLoadedError()
        return self._tagged_topics

    def roots(self) -> list[LabelNode]:
        """Return the roots of the current taxonomy forest."""
        taxonomy = self._loaded_or_throw()
        age = datetime.now(UTC) - taxonomy.fetched_at
        trace.get_current_span().set_attribute("taxonomy.age_seconds", age.total_seconds())
        return taxonomy.roots

    def node(self, label_id: str) -> LabelNode | None:
        """Return a label's node, or None when the label is not in the current taxonomy."""
        return self._loaded_or_throw().nodes.get(label_id)

    async def nodes(
        self,
        query: str | None,
        filters: Filter | None,
        patterns: list[str] | None,
        msm: float,
        prune: bool = False,
    ) -> list[TaxonomyNode]:
        """Return the requested label subtrees, counted over the documents `query` and `filters` match."""
        selected = select(self.roots(), patterns)
        taxonomy_types = sorted({type for node in selected for type in node.types()})
        counts = await self._documents.label_counts(
            label_types=taxonomy_types,
            filters=filters,
            query=query,
            msm=msm,
        )
        return [response for node in selected if (response := node.response(counts, prune))]

    async def _refresh(self) -> None:
        with tracer.start_as_current_span("taxonomy.refresh") as span:
            fetched = await self._labels.all()
            roots = tree(merge(taxonomy, fetched))
            loaded = Loaded(
                roots=roots,
                nodes=_nodes(roots),
                fetched_at=datetime.now(UTC),
            )
            self._loaded = loaded
            span.set_attribute("taxonomy.labels", len(fetched))
            span.set_attribute("taxonomy.roots", len(loaded.roots))

            counts = await self._documents.label_counts(
                query=None,
                filters=None,
                label_types=["concept"],
                msm=0.0,
            )
            self._tagged_topics = frozenset(topic for topic, count in counts.items() if count > 0)
            span.set_attribute("taxonomy.tagged_topics", len(self._tagged_topics))

    async def _poll_once(self) -> None:
        with suppress(Exception):
            await self._refresh()

    async def _poll(self) -> None:
        while True:
            await self._poll_once()
            await asyncio.sleep(delay = 3600)

    @asynccontextmanager
    async def run(self) -> AsyncGenerator[None, None]:
        """Poll for the taxonomy for as long as the context is open."""
        task = asyncio.create_task(self._poll())
        try:
            yield
        finally:
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task
