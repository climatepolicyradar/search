from pydantic import BaseModel

from search.label import LabelSearchResult


class LabelResults(BaseModel):
    results: list[LabelSearchResult]
    total_size: int
