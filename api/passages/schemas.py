from pydantic import BaseModel

from search.passage import Passage


class PassageResults(BaseModel):
    results: list[Passage]
    total_size: int
