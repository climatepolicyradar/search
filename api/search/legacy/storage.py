from http import HTTPStatus
from typing import Any, Protocol
from urllib.parse import quote

import httpx2
from pydantic import ValidationError

from api.search.legacy.models import (
    LegacyDocumentFields,
    LegacyDocumentResponse,
    LegacyPage,
    LegacySearchResponse,
)
from api.vespa.query import QueryPart, UnsupportedFilter
from search.engines import OrderBy, Pagination, VespaError
from search.engines.vespa_query.client import (
    API_TIMEOUT,
    HTTP_ERROR_PREVIEW_LIMIT_CHARACTERS,
    Settings,
    aexecute_vespa_query,
    send_with_retry,
)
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


def _where(node: Filter | AttributesCondition | FieldFilter) -> QueryPart | None:
    comparisons = {"eq": "=", "lt": "<", "lte": "<=", "gt": ">", "gte": ">="}

    match node:
        case Filter():
            parts = [part for child in node.filters if (part := _where(child)) is not None]
            return QueryPart.join(node.op, parts) if parts else None
        case FieldFilter(field="id", op="contains", value=str(document_id)):
            return QueryPart.of("id contains {}", document_id)
        case FieldFilter(field="labels.value.id", op="contains", value=str(label_id)):
            return QueryPart.of("(labels.id contains {0} or concepts.id contains {0})", label_id)
        case FieldFilter(field="labels.value.type", op="contains", value=str(label_type)):
            return QueryPart.of("(labels.type contains {0} or concepts.type contains {0})", label_type)
        case FieldFilter(field="labels.value.id" | "labels.value.type", op="not_contains"):
            inner = _where(node.model_copy(update={"op": "contains"}))
            return inner.wrap("!{}") if inner else None
        case AttributesCondition(field="attributes.published_date", op="not_eq", value=str() | int() | float()):
            return QueryPart.of("!(attributes_published_date = {})", _published_date_operand(node.value, node.op))
        case AttributesCondition(field="attributes.published_date", value=str() | int() | float()):
            return QueryPart.of(
                f"attributes_published_date {comparisons[node.op]} {{}}",
                _published_date_operand(node.value, node.op),
            )
        case _:
            raise UnsupportedFilter(node.field)


def _sort(order_by: list[OrderBy]) -> dict[str, Any]:
    attributes = {
        "attributes.published_date": "attributes_published_date",
        "attributes.created_at": "attributes_created_at",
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
            '(({totalTargetHits:2000, grammar.profile: "passage_analysis_kstem"}userInput(@query))'
            ' or ({defaultIndex: "geographies"}userInput(@geo_query))'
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
        for field in ["title_not_stemmed", "description_not_stemmed", "passages_text_not_stemmed"]
    )
    return QueryPart(
        clause=f"({matches})",
        parameters={f"exact_phrase_{index}": _normalize_currency_symbols(phrase)},
    )


class LegacyDocumentStorage(Protocol):
    async def search(
        self,
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        pagination: Pagination,
        msm: float,
        bolding: bool,
    ) -> LegacyPage:
        """Fetch one page of the documents schema matching the query and filters."""
        ...

    async def get(self, document_id: str) -> LegacyDocumentFields | None:
        """Fetch one document from the documents schema by id, or None when there is no such document."""
        ...


class VespaLegacyDocumentStorage:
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
    ) -> LegacyPage:
        """Fetch one page of the documents schema matching the query and filters."""
        parsed = _parse_query(query)
        parts = [_free_text(parsed.free_text)] if parsed.free_text else []
        parts.extend(_phrase(index=index, phrase=phrase) for index, phrase in enumerate(parsed.phrases))
        sort = _sort(order_by)

        if filters is not None and (where := _where(filters)) is not None:
            parts.append(where)

        condition = QueryPart.join("and", parts) if parts else QueryPart(clause="true", parameters={})

        request_body: dict[str, Any] = {
            "yql": f"select * from sources documents where {condition.clause}",
            "presentation.summary": "search-exact" if bolding and parsed.phrases else "search",
            "offset": (pagination.page_token - 1) * pagination.page_size,
            "ranking.profile": "bm25-title-geo",
            "presentation.bolding": bolding,
            "hits": pagination.page_size,
            "model.language": "en",
            "timeout": "5s",
        }

        if parsed.free_text and msm > 0.0:
            request_body["input.query(msm)"] = msm

        if (topic_ids := _topic_ids_from_filters(filters)) and not sort:
            request_body["input.query(topic_q)"] = dict.fromkeys(topic_ids, 1.0)
            request_body["input.query(topic_weight)"] = 1.0

        request_body.update(condition.parameters)
        request_body.update(sort)

        response = LegacySearchResponse.model_validate(
            await aexecute_vespa_query(
                endpoint=f"{self.settings.vespa_endpoint}/search",
                token=self.settings.vespa_read_token,
                request_context="documents.search",
                request_body=request_body,
                client=self._httpx,
            )
        )

        response.root.raise_if_errors(
            request_context="documents.search",
        )

        return LegacyPage(
            total_size=response.root.fields.total_count,
            hits=[hit.fields for hit in response.root.children or []],
        )

    async def get(self, document_id: str) -> LegacyDocumentFields | None:
        """Fetch one document from the documents schema by id, or None when there is no such document."""
        request = self._httpx.build_request(
            url=f"{self.settings.vespa_endpoint}/document/v1/documents/documents/docid/{quote(document_id, safe='')}",
            headers={"Authorization": f"Bearer {self.settings.vespa_read_token}"} if self.settings.vespa_read_token else {},
            params={"fieldSet": "documents:document_source,concepts"},
            timeout=API_TIMEOUT,
            method="GET",
        )

        try:
            response = await send_with_retry(client=self._httpx, request=request)
        except httpx2.HTTPError as exc:
            raise VespaError("Vespa request failed [documents.get]", status_code=None) from exc

        if response.status_code == HTTPStatus.NOT_FOUND:
            return None

        if response.status_code != HTTPStatus.OK:
            raise VespaError(
                f"Vespa returned status {response.status_code} [documents.get]: {response.text[:HTTP_ERROR_PREVIEW_LIMIT_CHARACTERS]}",
                status_code=response.status_code,
            )

        try:
            return LegacyDocumentResponse.model_validate_json(response.content).fields
        except ValidationError as exc:
            raise VespaError(f"Vespa returned an unreadable document {document_id!r}", status_code=None) from exc
