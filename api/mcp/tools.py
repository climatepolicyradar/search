from typing import Annotated

import mcp_types
from pydantic import Field, StringConstraints

DEFAULT_LIMIT = 10
MAX_RESULTS = 25
# Capped in the schema, so the model sees the max up front instead of being
# cut off silently.
Limit = Annotated[int, Field(ge=1, le=MAX_RESULTS)]
# Plenty for a search query, and stops anyone sending whole documents to Vespa.
MAX_QUERY_CHARS = 500
# A blank query matches loosely and returns unrelated results.
SearchQuery = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=MAX_QUERY_CHARS),
]
# Each value adds a clause to the Vespa query, and document ids a title lookup.
MAX_FILTER_VALUES = 20
FilterValues = Annotated[list[str], Field(max_length=MAX_FILTER_VALUES)]
# Deep pages are slow for Vespa, and nobody reads past the first few.
MAX_PAGE = 40

READ_ONLY = mcp_types.ToolAnnotations(
    open_world_hint=False,
    idempotent_hint=True,
    read_only_hint=True,
)
