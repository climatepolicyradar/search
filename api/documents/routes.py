from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, BeforeValidator, Field, PlainSerializer

from api.documents import schemas
from api.documents.deps import DocumentServiceDep
from api.documents.service import Direction
from api.models import ItemResponse
from api.responses import ITEM_RESPONSES


def _split(value: str | list[str]) -> list[str]:
    match value:
        case str():
            return value.split(".")
        case _:
            return value


def _join(value: list[Direction]) -> str:
    return ".".join(value)


class GraphQuery(BaseModel):
    include: list[Annotated[list[Direction], BeforeValidator(_split), PlainSerializer(_join)]] = Field(
        default_factory=list,
        description=(
            "Relations to return with the document, as `.`-separated `parents` and "
            "`children`. Repeatable.\n\n"
            "- `parents` — the document's parents\n"
            "- `parents.children` — its parents and their children (its siblings, and itself)\n"
            "- `children.children` — its children and their children"
        ),
    )
    taxonomy: list[str] = Field(
        default_factory=list,
        description=(
            "Glob patterns over label paths, as for `labels:taxonomy`'s `include`. Each "
            "returned document gets the matching label trees, counted over itself and every "
            "document beneath it whether or not `include` reaches them, and pruned to labels "
            "with a count. Repeatable.\n\n"
            "- `**/jurisdiction::*` — the courts a case was heard in\n"
            "- `**/concept::*` — on a family, its concepts counted over its documents"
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
    """
    Fetches a document by slug.

    `include` adds the parents and children its paths reach,
    and `taxonomy` adds the label trees its patterns match.
    """
    document = await service.document(
        taxonomy=query.taxonomy,
        include=query.include,
        slug=slug,
    )
    if document is None:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail="Document not found",
        )
    return ItemResponse(data=document)
