from typing import Any, Protocol

import httpx2
from opentelemetry import trace

from api.labels.models import LabelPage, LabelResponse, VespaLabel
from api.vespa.query import QueryPart, UnsupportedFilter
from search.engines import Pagination
from search.engines.vespa_query.client import Settings, aexecute_vespa_query
from search.engines.vespa_query.filters import (
    AttributesCondition,
    FieldFilter,
    Filter,
)
from search.engines.vespa_query.query_text_modifiers import _strip_quotes

tracer = trace.get_tracer(__name__)

def _relationship_operand(node: Filter | AttributesCondition | FieldFilter) -> QueryPart | None:
    match node:
        case FieldFilter(field="labels.type", op="contains", value=str(value)):
            return QueryPart.of("relationship contains {}", value)
        case FieldFilter(field="labels.value.id" | "labels.value.type" | "labels.value.value" as field, op="contains", value=str(value)):
            return QueryPart.of(f"{field.removeprefix('labels.value.')} contains {{}}", value)
        case _:
            return None


def _same_relationship(operands: list[QueryPart]) -> QueryPart:
    return QueryPart(
        clause=f"labels contains sameElement({', '.join(operand.clause for operand in operands)})",
        parameters={name: value for operand in operands for name, value in operand.parameters.items()},
    )


def _where(node: Filter | AttributesCondition | FieldFilter) -> QueryPart | None:
    match node:
        case Filter(op="and"):
            operands = [operand for child in node.filters if (operand := _relationship_operand(child))]
            others = [part for child in node.filters if not _relationship_operand(child) and (part := _where(child))]
            parts = [*others, _same_relationship(operands)] if operands else others
            return QueryPart.join("and", parts) if parts else None
        case Filter():
            parts = [part for child in node.filters if (part := _where(child))]
            return QueryPart.join(node.op, parts) if parts else None
        case FieldFilter(field="id" | "type" | "value", op="contains", value=str(value)):
            return QueryPart.of(f"{node.field} contains {{}}", value)
        case FieldFilter() if (operand := _relationship_operand(node)):
            return _same_relationship([operand])
        case FieldFilter(op="not_contains"):
            inner = _where(node.model_copy(update={"op": "contains"}))
            return inner.wrap("!({})") if inner else None
        case _:
            raise UnsupportedFilter(node.field)


def _text(query: str | None) -> QueryPart | None:
    text = _strip_quotes(query) if query else None
    if not text:
        return None
    return QueryPart(
        clause=(
            "(value_attribute contains ({prefix: true, weight: 200}@query)"
            " or alternative_labels_attribute contains ({prefix: true, weight: 200}@query)"
            " or userQuery())"
        ),
        parameters={"query": text},
    )


class LabelStorage(Protocol):
    async def search(
        self,
        query: str | None,
        label_type: str | None,
        filters: Filter | None,
        pagination: Pagination,
    ) -> LabelPage:
        """Fetch one page of active labels matching the query, the type and the filters."""
        ...

    async def all(self) -> list[VespaLabel]:
        """Fetch every active label."""
        ...


class VespaLabelStorage:
    def __init__(self, settings: Settings, httpx: httpx2.AsyncClient) -> None:
        self.settings = settings
        self._httpx = httpx

    async def _query(self, request_context: str, request_body: dict[str, Any]) -> LabelPage:
        response = LabelResponse.model_validate(
            await aexecute_vespa_query(
                endpoint=f"{self.settings.vespa_endpoint}/search",
                token=self.settings.vespa_read_token,
                request_context=request_context,
                request_body=request_body,
                client=self._httpx,
            )
        )

        response.root.raise_if_errors(request_context)
        return LabelPage(
            total_size=response.root.fields.total_count,
            hits=[hit.fields for hit in response.root.children or []],
        )

    async def search(
        self,
        query: str | None,
        label_type: str | None,
        filters: Filter | None,
        pagination: Pagination,
    ) -> LabelPage:
        """Fetch one page of active labels matching the query, the type and the filters."""
        optional = [
            _where(filters) if filters else None,
            _text(query),
            QueryPart.of("type contains {}", label_type) if label_type else None,
        ]
        active = QueryPart(clause='status contains "active"', parameters={})
        condition = QueryPart.join("and", [active, *(part for part in optional if part)])
        return await self._query(
            request_context="labels.search",
            request_body={
                "yql": f"select * from sources labels where {condition.clause}",
                "offset": (pagination.page_token - 1) * pagination.page_size,
                "hits": pagination.page_size,
                "ranking.profile": "nativerank",
                "rules.rulebase": "labels",
                "query_profile": "default",
                "model.language": "en",
                "timeout": "5s",
                **condition.parameters,
            },
        )

    async def all(self) -> list[VespaLabel]:
        """Fetch every active label."""
        with tracer.start_as_current_span("labels.all") as span:
            page = await self._query(
                request_context="labels.all",
                request_body={
                    "yql": 'select * from sources labels where status contains "active"',
                    "ranking.profile": "unranked",
                    "query_profile": "default",
                    "hits": 10_000,
                },
            )
            span.set_attribute("labels.count", len(page.hits))
            span.set_attribute("labels.total", page.total_size)
            return page.hits
