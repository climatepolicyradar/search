from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from api.documents import schemas
from api.documents.deps import DocumentServiceDep
from api.models import ItemResponse
from api.responses import ITEM_RESPONSES

router = APIRouter(tags=["documents"])


@router.get(
    "/documents/{slug}:graph",
    response_model=ItemResponse[schemas.Document],
    responses=ITEM_RESPONSES,
)
async def read_document_graph(
    slug: str,
    query: Annotated[schemas.GraphQuery, Query()],
    service: DocumentServiceDep,
) -> ItemResponse[schemas.Document]:
    """
    Fetches a document by slug.

    `include` adds the parents and children its paths reach,
    and `taxonomy` adds the label trees its patterns match to it and its children.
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
