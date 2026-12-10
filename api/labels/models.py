from datetime import datetime

from pydantic import BaseModel

from api.search.models import SearchTotals
from search.engines.vespa_query.response import ByNameModel, VespaHit, VespaRoot


class VespaLabelRelationship(BaseModel):
    relationship: str
    id: str
    type: str
    value: str
    timestamp: datetime | None = None


class VespaLabel(ByNameModel):
    id: str
    type: str
    value: str
    description: str | None = None
    alternative_labels: list[str] = []
    labels: list[VespaLabelRelationship] = []


class LabelRoot(VespaRoot[VespaHit[VespaLabel]]):
    fields: SearchTotals


class LabelResponse(BaseModel):
    root: LabelRoot


class LabelPage(BaseModel):
    hits: list[VespaLabel]
    total_size: int
