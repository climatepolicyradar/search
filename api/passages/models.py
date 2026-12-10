from typing import Self

from pydantic import BaseModel, model_validator

from api.search.models import SearchTotals
from search.engines.vespa_query.response import VespaHit, VespaRoot
from search.vespa.passage import VespaPassage


class PassageRoot(VespaRoot[VespaHit[VespaPassage]]):
    fields: SearchTotals


class PassageResponse(BaseModel):
    root: PassageRoot


class PassageDocument(BaseModel):
    fields: VespaPassage

    @model_validator(mode="after")
    def _has_a_position(self) -> Self:
        if missing := {"document_id", "idx"} - self.fields.model_fields_set:
            raise ValueError(f"passage has no {sorted(missing)}")
        return self


class PassagePage(BaseModel):
    hits: list[VespaPassage]
    total_size: int
