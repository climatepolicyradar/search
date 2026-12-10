from pydantic import BaseModel, Field, Json

from api.search.models import SearchTotals
from search.data_in_models import Document
from search.engines.vespa_query.response import VespaHit, VespaRoot


class Concept(BaseModel):
    id: str
    value: str
    count: int | None = None
    document_id: str | None = None


class LegacyHit(BaseModel):
    document_source: Json[Document]
    title: str
    description: str | None = None
    title_not_stemmed: str | None = None
    description_not_stemmed: str | None = None
    concepts: list[Concept] = Field(default_factory=list)


class LegacyRoot(VespaRoot[VespaHit[LegacyHit]]):
    fields: SearchTotals


class LegacySearchResponse(BaseModel):
    root: LegacyRoot


class LegacyPage(BaseModel):
    hits: list[LegacyHit]
    total_size: int


class LegacyDocumentFields(BaseModel):
    document_source: Json[Document]
    concepts: list[Concept] = Field(default_factory=list)


class LegacyDocumentResponse(BaseModel):
    fields: LegacyDocumentFields
