from typing import Annotated

from fastmcp.exceptions import ToolError
from fastmcp.tools import tool
from pydantic import Field

from api.documents.deps import DocumentServiceDep
from api.documents.schemas import MCPDocument
from api.mcp import descriptions
from api.mcp.tools import READ_ONLY


@tool(description=descriptions.GET_DOCUMENT, annotations=READ_ONLY)
async def get_document(
    service: DocumentServiceDep,
    document_id: Annotated[str, Field(description=descriptions.DOCUMENT_ID)],
) -> MCPDocument:
    if not (document := await service.get(document_id)):
        raise ToolError(f"No document with id {document_id!r}. Use search_documents to find a document's id.")
    return MCPDocument.from_document(document)
