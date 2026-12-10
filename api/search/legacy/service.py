import re

from api.search.legacy import schemas
from api.search.legacy.models import Concept, LegacyHit
from api.search.legacy.storage import LegacyDocumentStorage
from search.bolding import add_boldings, bolding_to_labels, merge_bolded, render_bolded
from search.data_in_models import Document, Label, LabelRelationship
from search.engines import OrderBy, Pagination
from search.engines.vespa_query.filters import Filter
from search.engines.vespa_query.query_text_modifiers import _parse_query
from search.query_rewrites import expansion_patterns


def _bolded(
    value: str,
    exact: str | None,
    expansions: list[re.Pattern[str]],
) -> str:
    if exact is None and not expansions:
        return value
    bolded = merge_bolded(value, exact) if exact is not None else bolding_to_labels(value)
    return render_bolded(add_boldings(bolded, expansions))


def _labels(
    document: Document,
    concepts: list[Concept],
) -> list[LabelRelationship]:
    labels = [
        LabelRelationship(
            type=label.type,
            value=Label(
                id=label.value.id,
                type=label.value.type,
                value=label.value.value,
            ),
            timestamp=label.timestamp,
        )
        for label in document.labels
    ]
    labels.extend(
        LabelRelationship(
            type="concept",
            value=Label(
                id=concept.id,
                type="concept",
                value=concept.value,
            ),
            document_id=concept.document_id,
            count=concept.count,
        )
        for concept in concepts
    )
    return labels


class LegacySearchService:
    def __init__(self, storage: LegacyDocumentStorage) -> None:
        self._storage = storage

    async def search(
        self,
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        pagination: Pagination,
        msm: float,
        bolding: bool,
    ) -> schemas.LegacySearchResults:
        """Search the documents schema, returning one page of results."""
        page = await self._storage.search(
            pagination=pagination,
            order_by=order_by,
            filters=filters,
            bolding=bolding,
            query=query,
            msm=msm,
        )

        free_text = _parse_query(query).free_text
        expansions = expansion_patterns(free_text) if bolding and free_text else []

        return schemas.LegacySearchResults(
            results=[self._result(hit=hit, expansions=expansions) for hit in page.hits],
            total_size=page.total_size,
        )

    async def get(self, document_id: str) -> Document | None:
        """Fetch one document from the documents schema by id, or None when there is no such document."""
        fields = await self._storage.get(document_id)
        if fields is None:
            return None
        return fields.document_source.model_copy(
            update={"labels": _labels(document=fields.document_source, concepts=fields.concepts)},
        )

    def _result(
        self,
        hit: LegacyHit,
        expansions: list[re.Pattern[str]],
    ) -> Document:
        return Document(
            id=hit.document_source.id,
            title=_bolded(
                exact=hit.title_not_stemmed,
                expansions=expansions,
                value=hit.title,
            ),
            description=None
            if hit.description is None
            else _bolded(
                exact=hit.description_not_stemmed,
                expansions=expansions,
                value=hit.description,
            ),
            labels=_labels(document=hit.document_source, concepts=hit.concepts),
            attributes=hit.document_source.attributes,
            documents=hit.document_source.documents,
        )
