"""
The search MCP: five read-only search tools, and a feedback tool.

The search tools use the same engines and services as the REST API. Each
checks its args, builds a filter, makes one search and trims the result.
search_documents lives with its domain in `api/search/mcp.py`,
search_passages and get_passage in `api/passages/mcp.py`, and search_topics
in `api/labels/mcp.py`. send_feedback logs what the user wants Climate Policy
Radar to know.
"""

from typing import Annotated, Literal

import mcp_types
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.server import LifespanCallable
from pydantic import Field, StringConstraints

from api.labels.mcp import search_topics
from api.mcp import descriptions
from api.mcp.middleware import CallLogMiddleware, ErrorMessageMiddleware
from api.mcp.models import DocumentDetail, FeedbackSent
from api.mcp.tools import READ_ONLY
from api.passages.mcp import get_passage, search_passages
from api.search.mcp import search_documents
from api.settings import settings
from api.state import HttpxDep
from search.engines.dev_vespa import DevVespaDocumentSearchEngine
from search.log import get_logger

# Not read-only, so Claude apps ask the user to approve sending it.
SENDS_FEEDBACK = mcp_types.ToolAnnotations(
    read_only_hint=False,
    destructive_hint=False,
    idempotent_hint=False,
    open_world_hint=False,
)
SearchTool = Literal[
    "search_documents",
    "search_passages",
    "get_passage",
    "get_document",
    "search_topics",
]
# Long enough for a detailed report, short enough to keep a log line readable.
MAX_FEEDBACK_CHARS = 2000
FeedbackText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=MAX_FEEDBACK_CHARS
    ),
]

logger = get_logger(__name__)


def build_server(lifespan: LifespanCallable) -> FastMCP:
    """
    Build the search MCP.

    :param lifespan: Yields the app's `State`, which tools read with `HttpxDep`.
    """
    mcp = FastMCP(
        "cpr-search",
        instructions=descriptions.INSTRUCTIONS,
        mask_error_details=True,
        lifespan=lifespan,
    )
    # The first one added is the outermost, so the log sees the final message.
    mcp.add_middleware(CallLogMiddleware())
    mcp.add_middleware(ErrorMessageMiddleware())

    mcp.add_tool(search_documents)
    mcp.add_tool(search_passages)
    mcp.add_tool(get_passage)
    mcp.add_tool(search_topics)

    @mcp.tool(description=descriptions.GET_DOCUMENT, annotations=READ_ONLY)
    async def get_document(
        httpx: HttpxDep,
        document_id: Annotated[str, Field(description=descriptions.DOCUMENT_ID)],
    ) -> DocumentDetail:
        engine = DevVespaDocumentSearchEngine(settings=settings, httpx=httpx)
        document = await engine.aget(document_id)
        if document is None:
            raise ToolError(
                f"No document with id {document_id!r}. "
                "Use search_documents to find a document's id."
            )
        return DocumentDetail.from_document(document)

    @mcp.tool(description=descriptions.SEND_FEEDBACK, annotations=SENDS_FEEDBACK)
    async def send_feedback(
        comment: Annotated[
            FeedbackText, Field(description=descriptions.FEEDBACK_COMMENT)
        ],
        search_query: Annotated[
            FeedbackText | None, Field(description=descriptions.FEEDBACK_QUERY)
        ] = None,
        tool: Annotated[
            SearchTool | None, Field(description=descriptions.FEEDBACK_TOOL)
        ] = None,
    ) -> FeedbackSent:
        fields = {"mcp_feedback": comment}
        # OpenTelemetry drops None attributes with a warning.
        if search_query is not None:
            fields["mcp_feedback_query"] = search_query
        if tool is not None:
            fields["mcp_feedback_tool"] = tool
        # Its own line, so feedback can be picked out of the logs.
        logger.info(
            "Feedback: search MCP feedback tool=%s query=%r comment=%r",
            tool,
            search_query,
            comment,
            extra=fields,
        )
        return FeedbackSent(message="Recorded for Climate Policy Radar. Thank you.")

    return mcp
