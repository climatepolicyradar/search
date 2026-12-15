from typing import Literal

from pydantic import BaseModel, Field

from api.documents.models import LabelLink
from search.engines.vespa_query.response import ByNameModel, VespaHit, VespaRoot


class SearchHit(ByNameModel):
    id: str
    type: Literal["principal"]
    slug: str | None = None
    title: str | None = None
    description: str | None = None
    published_date: int | None = None
    created_at: int | None = None
    labels: list[LabelLink] = Field(default_factory=list)
    title_not_stemmed: str | None = None
    description_not_stemmed: str | None = None


class SearchId(ByNameModel):
    id: str


class SearchTotals(BaseModel):
    total_count: int = Field(validation_alias="totalCount")


class SearchRoot(VespaRoot[VespaHit[SearchHit]]):
    fields: SearchTotals


class SearchResponse(BaseModel):
    root: SearchRoot


class SearchPage(BaseModel):
    hits: list[SearchHit]
    total_size: int


class GroupCount(BaseModel):
    count: int = Field(validation_alias="count()")


class Group(BaseModel):
    fields: GroupCount
    value: str


class GroupList(BaseModel):
    children: list[Group] = Field(default_factory=list)


class GroupingRoot(BaseModel):
    children: list[GroupList] = Field(default_factory=list)
