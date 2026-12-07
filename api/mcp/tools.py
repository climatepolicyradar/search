from typing import Annotated

import mcp_types
from pydantic import Field

DEFAULT_LIMIT = 10
MAX_RESULTS = 25
# Capped in the schema, so the model sees the max up front instead of being
# cut off silently.
Limit = Annotated[int, Field(ge=1, le=MAX_RESULTS)]

READ_ONLY = mcp_types.ToolAnnotations(
    open_world_hint=False,
    idempotent_hint=True,
    read_only_hint=True,
)
