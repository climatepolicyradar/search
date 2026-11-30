from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from api.taxonomy.models import TaxonomyNode


class CDNSource(BaseModel):
    type: Literal["cdn"]
    url: str


class ExternalSource(BaseModel):
    type: Literal["external"]
    url: str


DocumentSource = Annotated[
    CDNSource | ExternalSource,
    Field(discriminator="type"),
]


class LitigationCase(BaseModel):
    type: Literal["litigation_case"]
    case_number: str | None
    provider_id: str
    status: str


class LitigationCaseDocument(BaseModel):
    type: Literal["litigation_case_document"]
    action_taken: str | None


class Project(BaseModel):
    type: Literal["project"]
    co_financing_usd: float
    fund_spend_usd: float
    url: str
    id: str


DocumentAttributes = Annotated[
    LitigationCase | LitigationCaseDocument | Project,
    Field(discriminator="type"),
]


class Label(BaseModel):
    id: str
    value: str | None
    relationship: str
    mention_count: int | None


class Event(BaseModel):
    timestamp: datetime | None
    value: str


class Attribution(BaseModel):
    provider: str
    text: str
    image_url: str | None
    url: str | None


class Document(BaseModel):
    id: str
    type: Literal["collection", "principal", "document"]
    title: str | None
    description: str | None
    slug: str | None
    published_date: datetime | None
    last_updated_date: datetime | None
    source: DocumentSource | None
    variant: str | None
    attributes: DocumentAttributes | None
    attribution: Attribution | None
    labels: list[Label]
    taxonomy: list[TaxonomyNode] | None
    events: list[Event]
    parents: list[Document] | None
    children: list[Document] | None


