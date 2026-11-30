from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, BeforeValidator, Field

from api.documents import schemas
from api.documents.deps import DocumentServiceDep
from api.documents.service import Direction
from api.models import ItemResponse
from api.responses import ITEM_RESPONSES


def _split(value: str) -> list[str]:
    return value.split(".")


class GraphQuery(BaseModel):
    include: list[Annotated[list[Direction], BeforeValidator(_split)]] = Field(
        default_factory=list,
        description=(
            "Relations to return with the document, as `.`-separated `parents` and "
            "`children`. Repeatable.\n\n"
            "- `parents` — the document's parents\n"
            "- `parents.children` — its parents and their children (its siblings, and itself)\n"
            "- `children.children` — its children and their children"
        ),
    )


router = APIRouter(tags=["documents"])


@router.get(
    "/documents/{slug}:graph",
    response_model=ItemResponse[schemas.Document],
    responses=ITEM_RESPONSES,
)
async def read_document_graph(
    slug: str,
    query: Annotated[GraphQuery, Query()],
    service: DocumentServiceDep,
) -> ItemResponse[schemas.Document]:
    """Fetches a document by slug with the parents and children its `include` paths reach."""
    document = await service.document(
        include=query.include,
        slug=slug,
    )
    if document is None:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail="Document not found",
        )
    return ItemResponse(data=document)
