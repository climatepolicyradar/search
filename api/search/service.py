import re
from collections.abc import Iterator
from datetime import UTC, datetime

from api.models import SearchResponse
from api.search import schemas
from api.search.models import SearchHit
from api.search.storage import DocumentSearchStorage
from api.taxonomy.service import TaxonomyService
from search.bolding import add_boldings, bolding_to_labels, merge_bolded, render_bolded
from search.engines import OrderBy, Pagination
from search.engines.vespa_query.filters import Filter
from search.engines.vespa_query.query_text_modifiers import _parse_query
from search.query_rewrites import expansion_patterns


def _datetime(epoch_seconds: int | None) -> datetime | None:
    return None if epoch_seconds is None else datetime.fromtimestamp(epoch_seconds, UTC)


def _bolded(
    value: str | None,
    exact: str | None,
    expansions: list[re.Pattern[str]],
) -> str | None:
    if value is None:
        return None
    if exact is None and not expansions:
        return value
    bolded = merge_bolded(value, exact) if exact is not None else bolding_to_labels(value)
    return render_bolded(add_boldings(bolded, expansions))


class SearchService:
    def __init__(
        self,
        storage: DocumentSearchStorage,
        taxonomy: TaxonomyService,
    ) -> None:
        self._storage = storage
        self._taxonomy = taxonomy

    async def search(
        self,
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        pagination: Pagination,
        msm: float,
        bolding: bool,
    ) -> SearchResponse[schemas.SearchResult]:
        """Search the candidate_search_result schema, returning one page of results."""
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

        return SearchResponse[schemas.SearchResult](
            page=pagination.page_token,
            page_size=pagination.page_size,
            total_pages=-(-page.total_size // pagination.page_size),
            results=[self._result(hit=hit, expansions=expansions) for hit in page.hits],
            total_size=page.total_size,
        )

    def _result(
        self,
        hit: SearchHit,
        expansions: list[re.Pattern[str]],
    ) -> schemas.SearchResult:
        return schemas.SearchResult(
            id=hit.id,
            type=hit.type,
            slug=hit.slug,
            title=_bolded(
                exact=hit.title_not_stemmed,
                expansions=expansions,
                value=hit.title,
            ),
            description=_bolded(
                exact=hit.description_not_stemmed,
                expansions=expansions,
                value=hit.description,
            ),
            published_date=_datetime(hit.published_date),
            created_at=_datetime(hit.created_at),
            labels=list(self._labels(hit)),
        )

    def _labels(self, hit: SearchHit) -> Iterator[schemas.Label]:
        for label in hit.labels:
            if node := self._taxonomy.node(label.id):
                yield schemas.Label(
                    id=label.id,
                    type=node.type,
                    value=node.value,
                    relationship=label.relationship,
                )
