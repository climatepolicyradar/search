import re
from typing import Any, Protocol

import httpx2

from api.search.models import GroupingRoot, SearchId, SearchPage, SearchResponse
from api.vespa.query import QueryPart, UnsupportedFilter
from search.engines import OrderBy, Pagination
from search.engines.vespa_query.client import Settings, aexecute_vespa_query
from search.engines.vespa_query.filters import (
    AttributesCondition,
    FieldFilter,
    Filter,
    _published_date_operand,
    _topic_ids_from_filters,
)
from search.engines.vespa_query.query_text_modifiers import (
    _normalize_currency_symbols,
    _parse_query,
    _resolve_geography_aliases,
)
from search.engines.vespa_query.response import VespaHit, VespaResponse


def _where(node: Filter | AttributesCondition | FieldFilter) -> QueryPart | None:
    comparisons = {"eq": "=", "lt": "<", "lte": "<=", "gt": ">", "gte": ">="}

    match node:
        case Filter():
            parts = [part for child in node.filters if (part := _where(child)) is not None]
            return QueryPart.join(node.op, parts) if parts else None
        case FieldFilter(field="id", op="contains", value=str(document_id)):
            return QueryPart.of("id contains {}", document_id)
        case FieldFilter(field="labels.value.id", op="contains", value=str(label_id)):
            return QueryPart.of("labels.id contains {}", label_id)
        case FieldFilter(field="labels.value.type", op="contains", value=str(label_type)):
            return QueryPart.of("labels.id contains ({{prefix:true}}{})", f"{label_type}::")
        case FieldFilter(field="labels.value.id" | "labels.value.type", op="not_contains"):
            inner = _where(node.model_copy(update={"op": "contains"}))
            return inner.wrap("!({})") if inner else None
        case AttributesCondition(field="attributes.published_date", op="not_eq", value=str() | int() | float()):
            return QueryPart.of("!(published_date = {})", _published_date_operand(node.value, node.op))
        case AttributesCondition(field="attributes.published_date", value=str() | int() | float()):
            return QueryPart.of(f"published_date {comparisons[node.op]} {{}}", _published_date_operand(node.value, node.op))
        case _:
            raise UnsupportedFilter(node.field)


def _sort(order_by: list[OrderBy]) -> dict[str, Any]:
    attributes = {
        "attributes.published_date": "published_date",
        "attributes.created_at": "created_at",
        "title": "title_sort",
    }

    match order_by:
        case [primary, *_] if primary.field != "relevance":
            sign = "+" if primary.direction == "asc" else "-"
            return {
                "ranking.profile": "unranked",
                "ranking.sorting": f"{sign}missing({attributes[primary.field]},last)",
                "sorting.degrading": False,
            }
        case _:
            return {}


def _free_text(free_text: str) -> QueryPart:
    normalised = _normalize_currency_symbols(free_text)
    return QueryPart(
        clause=(
            '(({totalTargetHits:2000, grammar.profile: "passage_analysis_kstem"}userInput(@geo_query))'
            ' or ({defaultIndex: "identifiers"}userInput(@query)))'
        ),
        parameters={
            "geo_query": _resolve_geography_aliases(normalised),
            "query": normalised,
        },
    )


def _phrase(index: int, phrase: str) -> QueryPart:
    matches = " or ".join(
        f"{field} contains ({{grammar.composite:'phrase'}}text(@exact_phrase_{index}))"
        for field in ["title_not_stemmed", "description_not_stemmed", "passage_texts_not_stemmed"]
    )
    return QueryPart(
        clause=f"({matches})",
        parameters={f"exact_phrase_{index}": _normalize_currency_symbols(phrase)},
    )


def _request_body(
    query: str | None,
    filters: Filter | None,
    order_by: list[OrderBy],
    msm: float,
) -> dict[str, Any]:
    parsed = _parse_query(query)
    parts = [_free_text(parsed.free_text)] if parsed.free_text else []
    parts.extend(_phrase(index=index, phrase=phrase) for index, phrase in enumerate(parsed.phrases))
    sort = _sort(order_by)

    request_body: dict[str, Any] = {
        "ranking.profile": "bm25-title-geo",
        "input.query(title_weight)": 2.0,
        "model.language": "en",
        "timeout": "5s",
    }

    if parsed.free_text and msm > 0.0:
        request_body["input.query(msm)"] = msm

    if filters is not None and (where := _where(filters)) is not None:
        parts.append(where)

    if (topic_ids := _topic_ids_from_filters(filters)) and not sort:
        request_body["input.query(topic_q)"] = dict.fromkeys(topic_ids, 1.0)

    condition = QueryPart.join("and", parts) if parts else QueryPart(clause="true", parameters={})
    request_body.update(condition.parameters)
    request_body.update(sort)

    request_body["yql"] = f"select * from candidate_search_result where {condition.clause}"
    return request_body


class DocumentSearchStorage(Protocol):
    async def search(
        self,
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        pagination: Pagination,
        msm: float,
        bolding: bool,
    ) -> SearchPage:
        """Fetch one page of search results matching the query and filters."""
        ...

    async def ids(
        self,
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        limit: int,
        msm: float,
    ) -> list[str]:
        """Fetch the ids of the first `limit` search results, in order."""
        ...

    async def label_counts(
        self,
        query: str | None,
        filters: Filter | None,
        label_types: list[str],
        msm: float,
    ) -> dict[str, int]:
        """Count matching search results per label id, for labels of the given types."""
        ...


class VespaDocumentSearchStorage:
    def __init__(self, settings: Settings, httpx: httpx2.AsyncClient) -> None:
        self.settings = settings
        self._httpx = httpx

    async def search(
        self,
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        pagination: Pagination,
        msm: float,
        bolding: bool,
    ) -> SearchPage:
        """Fetch one page of search results matching the query and filters."""
        request_body = _request_body(
            order_by=order_by,
            filters=filters,
            query=query,
            msm=msm,
        )

        request_body.update({
            "presentation.summary": "search-exact" if bolding and _parse_query(query).phrases else "search",
            "offset": (pagination.page_token - 1) * pagination.page_size,
            "presentation.bolding": bolding,
            "hits": pagination.page_size,
        })

        response = SearchResponse.model_validate(
            await aexecute_vespa_query(
                endpoint=f"{self.settings.vespa_endpoint}/search",
                token=self.settings.vespa_read_token,
                request_context="candidate_search_result.search",
                request_body=request_body,
                client=self._httpx,
            )
        )

        response.root.raise_if_errors(
            request_context="candidate_search_result.search",
        )

        return SearchPage(
            total_size=response.root.fields.total_count,
            hits=[hit.fields for hit in response.root.children or []],
        )

    async def ids(
        self,
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        limit: int,
        msm: float,
    ) -> list[str]:
        """Fetch the ids of the first `limit` search results, in order."""
        request_body = _request_body(
            order_by=order_by,
            filters=filters,
            query=query,
            msm=msm,
        )

        request_body.update({
            "presentation.summary": "ids",
            "presentation.bolding": False,
            "hits": limit,
        })

        response = VespaResponse[VespaHit[SearchId]].model_validate(
            await aexecute_vespa_query(
                endpoint=f"{self.settings.vespa_endpoint}/search",
                token=self.settings.vespa_read_token,
                request_context="candidate_search_result.ids",
                request_body=request_body,
                client=self._httpx,
            )
        )

        response.root.raise_if_errors(
            request_context="candidate_search_result.ids",
        )

        return [hit.fields.id for hit in response.root.children or []]

    async def label_counts(
        self,
        query: str | None,
        filters: Filter | None,
        label_types: list[str],
        msm: float,
    ) -> dict[str, int]:
        """Count matching search results per label id, for labels of the given types."""
        if not label_types:
            return {}

        request_body = _request_body(
            filters=filters,
            query=query,
            order_by=[],
            msm=msm,
        )

        request_body.pop("input.query(topic_q)", None)
        request_body.update({
            "yql": f"{request_body['yql']} | all(group(labels.id) filter(regex(@label_types, labels.id)) each(output(count())))",
            "label_types": f"^({'|'.join(re.escape(label_type) for label_type in label_types)})::.*",
            "ranking.profile": "unranked",
            "hits": 0,
        })

        response = VespaResponse[GroupingRoot].model_validate(
            await aexecute_vespa_query(
                endpoint=f"{self.settings.vespa_endpoint}/search",
                token=self.settings.vespa_read_token,
                request_context="candidate_search_result.label_counts",
                request_body=request_body,
                client=self._httpx,
            )
        )

        response.root.raise_if_errors(
            request_context="candidate_search_result.label_counts",
        )

        return {
            group.value: group.fields.count
            for grouping_root in response.root.children or []
            for group_list in grouping_root.children
            for group in group_list.children
        }
