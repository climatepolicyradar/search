from pydantic import BaseModel

from search.data_in_models import Document


class LegacySearchResults(BaseModel):
    results: list[Document]
    total_size: int
