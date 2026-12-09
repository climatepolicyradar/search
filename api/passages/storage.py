import json
from http import HTTPStatus
from typing import Any, Protocol
from urllib.parse import quote

import httpx2
from pydantic import ValidationError

from api.passages.models import PassageDocument, PassagePage, PassageResponse
from api.vespa.query import QueryPart, UnsupportedFilter
from search.engines import OrderBy, Pagination
from search.engines.vespa_query.client import (
    API_TIMEOUT,
    HTTP_ERROR_PREVIEW_LIMIT_CHARACTERS,
    Settings,
    VespaError,
    aexecute_vespa_query,
    send_with_retry,
)
from search.engines.vespa_query.filters import (
    AttributesCondition,
    FieldFilter,
    Filter,
    _topic_ids_from_filters,
)
from search.engines.vespa_query.query_text_modifiers import (
    _normalize_currency_symbols,
    _parse_query,
)
from search.engines.vespa_query.sorting import _ranking_overrides_for_passage_order_by
from search.vespa.passage import VespaPassage

DEFAULT_RANKING_PROFILE = "bm25_topic_boost"


def _label_operand(node: Filter | AttributesCondition | FieldFilter) -> QueryPart | None:
    match node:
        case FieldFilter(field="labels.value.id" | "labels.value.type" | "labels.value.value" as field, op="contains", value=str(value)):
            return QueryPart.of(f"{field.removeprefix('labels.value.')} contains {{}}", value)
        case _:
            return None


def _same_label(operands: list[QueryPart]) -> QueryPart:
    return QueryPart(
        clause=f"labels contains sameElement({', '.join(operand.clause for operand in operands)})",
        parameters={name: value for operand in operands for name, value in operand.parameters.items()},
    )


def _where(node: Filter | AttributesCondition | FieldFilter) -> QueryPart | None:
    match node:
        case Filter(op="and"):
            operands = [operand for child in node.filters if (operand := _label_operand(child))]
            others = [part for child in node.filters if not _label_operand(child) and (part := _where(child))]
            parts = [*others, _same_label(operands)] if operands else others
            return QueryPart.join("and", parts) if parts else None
        case Filter():
            parts = [part for child in node.filters if (part := _where(child))]
            return QueryPart.join(node.op, parts) if parts else None
        case FieldFilter(field="document_id" | "principal_id" | "labels_type_id_value_attribute", op="contains", value=str(value)):
            return QueryPart.of(f"{node.field} contains {{}}", value)
        case FieldFilter() if (operand := _label_operand(node)):
            return _same_label([operand])
        case FieldFilter(op="not_contains"):
            inner = _where(node.model_copy(update={"op": "contains"}))
            return inner.wrap("!({})") if inner else None
        case _:
            raise UnsupportedFilter(node.field)


def _free_text(free_text: str) -> QueryPart:
    return QueryPart(
        clause=(
            'rank(({grammar.profile: "passage_analysis_kstem"}userInput(@query)), '
            '({defaultIndex: "exact", grammar: "any"}userInput(@query)))'
        ),
        parameters={"query": _normalize_currency_symbols(free_text)},
    )


def _phrase(index: int, phrase: str) -> QueryPart:
    return QueryPart(
        clause=f"content_not_stemmed contains ({{grammar.composite:'phrase'}}text(@exact_phrase_{index}))",
        parameters={f"exact_phrase_{index}": _normalize_currency_symbols(phrase)},
    )


def _text(query: str | None) -> QueryPart | None:
    parsed = _parse_query(query)
    parts = [_free_text(parsed.free_text)] if parsed.free_text else []
    parts.extend(_phrase(index=index, phrase=phrase) for index, phrase in enumerate(parsed.phrases))
    return QueryPart.join("and", parts) if parts else None


def _request_body(
    condition: QueryPart,
    query: str | None,
    filters: Filter | None,
    order_by: list[OrderBy],
    pagination: Pagination,
    bolding: bool,
    ranking_profile: str,
) -> dict[str, Any]:
    parsed = _parse_query(query)
    sort = _ranking_overrides_for_passage_order_by(order_by)

    request_body: dict[str, Any] = {
        "yql": f"select * from sources passages where {condition.clause}",
        "presentation.summary": "search-exact" if bolding and parsed.phrases else "search",
        "offset": (pagination.page_token - 1) * pagination.page_size,
        "ranking.profile": ranking_profile,
        "hits": pagination.page_size,
        "rules.rulebase": "passages",
        "model.language": "en",
        "timeout": "5s",
    }
    request_body.update(condition.parameters)
    request_body.update(sort)

    if parsed.free_text and not sort:
        request_body["input.query(exact_weight)"] = 0.1

    if (topic_ids := _topic_ids_from_filters(filters)) and not sort:
        request_body["input.query(topic_q)"] = dict.fromkeys(topic_ids, 1.0)
        request_body["input.query(topic_weight)"] = 1.0

    if not bolding:
        request_body["presentation.bolding"] = "false"

    return request_body


class PassageStorage(Protocol):
    async def search(
        self,
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        pagination: Pagination,
        bolding: bool,
        ranking_profile: str,
    ) -> PassagePage:
        """Fetch one page of passages matching both the query and the filters."""
        ...

    async def search_within(
        self,
        document_ids: list[str],
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        pagination: Pagination,
        msm: float,
        bolding: bool,
        ranking_profile: str,
    ) -> PassagePage:
        """Fetch one page of the documents' passages matching either the query or the filters."""
        ...

    async def get(self, text_block_id: str) -> VespaPassage | None:
        """Fetch one passage by id, or None when there is no such passage."""
        ...

    async def neighbours(self, document_id: str, idx: int, context: int) -> list[VespaPassage]:
        """Fetch a document's passages within `context` of `idx`, in reading order."""
        ...


class VespaPassageStorage:
    def __init__(self, settings: Settings, httpx: httpx2.AsyncClient) -> None:
        self.settings = settings
        self._httpx = httpx

    async def _query(self, request_context: str, request_body: dict[str, Any]) -> PassagePage:
        response = PassageResponse.model_validate(
            await aexecute_vespa_query(
                endpoint=f"{self.settings.vespa_endpoint}/search",
                token=self.settings.vespa_read_token,
                request_context=request_context,
                request_body=request_body,
                client=self._httpx,
            )
        )

        response.root.raise_if_errors(request_context)
        return PassagePage(
            total_size=response.root.fields.total_count,
            hits=[hit.fields for hit in response.root.children or []],
        )

    async def search(
        self,
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        pagination: Pagination,
        bolding: bool,
        ranking_profile: str,
    ) -> PassagePage:
        """Fetch one page of passages matching both the query and the filters."""
        parts = [part for part in [_text(query), _where(filters) if filters else None] if part]
        condition = QueryPart.join("and", parts) if parts else QueryPart(clause="true", parameters={})
        return await self._query(
            request_context="passages.search",
            request_body=_request_body(
                ranking_profile=ranking_profile,
                pagination=pagination,
                condition=condition,
                order_by=order_by,
                filters=filters,
                bolding=bolding,
                query=query,
            ),
        )

    async def search_within(
        self,
        document_ids: list[str],
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        pagination: Pagination,
        msm: float,
        bolding: bool,
        ranking_profile: str,
    ) -> PassagePage:
        """Fetch one page of the documents' passages matching either the query or the filters."""
        scope = QueryPart(
            clause="(document_id in (@document_ids) or principal_id in (@document_ids))",
            parameters={"document_ids": ",".join(json.dumps(document_id) for document_id in document_ids)},
        )

        match _text(query), _where(filters) if filters else None:
            case QueryPart() as text, QueryPart() as where:
                matched = [QueryPart.join("or", [text, where.wrap('labeled({}, "filters", 1.0)')])]
            case text, where:
                matched = [part for part in [text, where] if part]

        request_body = _request_body(
            condition=QueryPart.join("and", [scope, *matched]),
            ranking_profile=ranking_profile,
            pagination=pagination,
            order_by=order_by,
            filters=filters,
            bolding=bolding,
            query=query,
        )

        if msm > 0.0 and _parse_query(query).free_text:
            request_body["input.query(msm)"] = msm

        return await self._query(
            request_context="passages.search_within",
            request_body=request_body,
        )

    async def get(self, text_block_id: str) -> VespaPassage | None:
        """Fetch one passage by id, or None when there is no such passage."""
        request = self._httpx.build_request(
            url=f"{self.settings.vespa_endpoint}/document/v1/passages/passages/docid/{quote(text_block_id, safe='')}",
            headers={"Authorization": f"Bearer {self.settings.vespa_read_token}"} if self.settings.vespa_read_token else {},
            params={"format.tensors": "short-value"},
            timeout=API_TIMEOUT,
            method="GET",
        )

        try:
            response = await send_with_retry(client=self._httpx, request=request)
        except httpx2.HTTPError as exc:
            raise VespaError("Vespa request failed [passages.get]", status_code=None) from exc

        if response.status_code == HTTPStatus.NOT_FOUND:
            return None

        if response.status_code != HTTPStatus.OK:
            raise VespaError(
                f"Vespa returned status {response.status_code} [passages.get]: {response.text[:HTTP_ERROR_PREVIEW_LIMIT_CHARACTERS]}",
                status_code=response.status_code,
            )

        try:
            return PassageDocument.model_validate_json(response.content).fields
        except ValidationError as exc:
            raise VespaError(f"Vespa returned an unreadable passage {text_block_id!r}", status_code=None) from exc

    async def neighbours(self, document_id: str, idx: int, context: int) -> list[VespaPassage]:
        """Fetch a document's passages within `context` of `idx`, in reading order."""
        page = await self._query(
            request_context="passages.neighbours",
            request_body={
                "yql": (
                    "select * from sources passages where document_id contains @document_id "
                    f"and range(idx, {idx - context}, {idx + context}) order by idx asc"
                ),
                "presentation.summary": "search",
                "presentation.bolding": "false",
                "hits": 2 * context + 1,
                "document_id": document_id,
                "timeout": "5s",
            },
        )
        return page.hits
