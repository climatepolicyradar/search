from typing import Annotated

from fastapi import Depends, Query
from fastmcp.dependencies import Depends as McpDepends

from api.passages.service import PassageService
from api.passages.storage import DEFAULT_RANKING_PROFILE
from api.state import StateDep
from api.utils import RankProfile
from search.engines.dev_vespa.documents_search_engine import DocumentSearchEngine


def _passage_service(state: StateDep) -> PassageService:
    return state.passage_service


def _document_search_engine(state: StateDep) -> DocumentSearchEngine:
    return state.documents


def _rank_profile(rank_profile: Annotated[RankProfile | None, Query()] = None) -> str:
    return rank_profile or DEFAULT_RANKING_PROFILE


PassageServiceDep = Annotated[
    PassageService,
    Depends(_passage_service),
    McpDepends(_passage_service),
]

DocumentSearchEngineDep = Annotated[
    DocumentSearchEngine,
    Depends(_document_search_engine),
    McpDepends(_document_search_engine),
]

RankProfileDep = Annotated[str, Depends(_rank_profile)]
