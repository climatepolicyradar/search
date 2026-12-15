from typing import Annotated

from fastapi import Depends
from fastmcp.dependencies import Depends as McpDepends

from api.documents.service import DocumentService
from api.documents.storage import DocumentMetadataStorage
from api.state import StateDep


def _document_service(state: StateDep) -> DocumentService:
    return state.document_service


def _document_metadata_storage(state: StateDep) -> DocumentMetadataStorage:
    return state.document_metadata


DocumentMetadataStorageDep = Annotated[
    DocumentMetadataStorage,
    Depends(_document_metadata_storage),
    McpDepends(_document_metadata_storage),
]


DocumentServiceDep = Annotated[
    DocumentService,
    Depends(_document_service),
    McpDepends(_document_service),
]
