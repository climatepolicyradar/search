from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_serializer


class FieldFilter(BaseModel):
    op: Literal["contains", "not_contains"]
    field: str
    value: str

    @staticmethod
    def contains(field: str, value: str) -> FieldFilter:
        """Match `field` containing `value`."""
        return FieldFilter(op="contains", field=field, value=value)

    @staticmethod
    def not_contains(field: str, value: str) -> FieldFilter:
        """Match `field` not containing `value`."""
        return FieldFilter(op="not_contains", field=field, value=value)


class PublishedDateFilter(BaseModel):
    op: Literal["gte", "lte"]
    field: Literal["attributes.published_date"] = "attributes.published_date"
    key: Literal["published_date"] = "published_date"
    value: str


type Condition = FieldFilter | PublishedDateFilter | Filter


class Filter(BaseModel):
    op: Literal["and", "or"]
    filters: list[Condition]

    @staticmethod
    def or_(*filters: Condition) -> Filter:
        """Match any of `filters`."""
        return Filter(op="or", filters=list(filters))

    @staticmethod
    def and_(*filters: Condition) -> Filter:
        """Match all of `filters`."""
        return Filter(op="and", filters=list(filters))


class SearchRequest(BaseModel):
    page_size: int
    query: str


class FilteredSearchRequest(SearchRequest):
    rank_profile: str | None = None
    filters: Filter | None

    @field_serializer("filters", when_used="unless-none")
    def _serialize_filters(self, filters: Filter) -> str:
        return filters.model_dump_json()


class DocumentsRequest(FilteredSearchRequest):
    msm: float


class PassagesWithinRequest(FilteredSearchRequest):
    document_ids: list[str] = Field(serialization_alias="document_id")
    msm: float


class SearchResponse[T](BaseModel):
    total_size: int | None
    results: list[T]
