from datetime import datetime
from typing import Literal, Self

from pydantic import BaseModel

from api.documents.schemas import Label
from api.mcp.text import ShortText


class SearchResult(BaseModel):
    id: str
    type: Literal["principal"]
    slug: str | None
    title: str | None
    description: str | None
    published_date: datetime | None
    created_at: datetime | None
    labels: list[Label]


class SearchResults(BaseModel):
    results: list[SearchResult]
    total_size: int


class MCPSearchResult(BaseModel):
    id: str
    title: str | None
    description: ShortText | None
    geographies: list[str]
    regions: list[str]
    categories: list[str]
    published_date: str | None

    @classmethod
    def from_result(cls, result: SearchResult) -> Self:
        """Trim a search result to what a model needs to pick it and look it up again."""
        return cls(
            published_date=None if result.published_date is None else result.published_date.date().isoformat(),
            geographies=[label.value for label in result.labels if label.type in ("country", "subdivision")],
            categories=[label.value for label in result.labels if label.type == "category"],
            regions=[label.value for label in result.labels if label.type == "region"],
            description=result.description,
            title=result.title,
            id=result.id,
        )


class MCPSearchResults(BaseModel):
    results: list[MCPSearchResult]
    has_more: bool
