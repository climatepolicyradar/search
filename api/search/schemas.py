from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from api.documents.schemas import Label


class SearchResult(BaseModel):
    id: str
    type: Literal["principal"]
    slug: str | None
    title: str | None
    description: str | None
    published_date: datetime | None
    created_at: datetime | None
    labels: list[Label]
