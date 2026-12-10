from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Query
from fastapi.responses import PlainTextResponse

from api.documents.routes import router as documents_router
from api.download.routes import router as download_router
from api.geographies_taxonomy import geographies_taxonomy
from api.health import router as health_router
from api.labels.routes import router as labels_router
from api.labels_taxonomy import labels_taxonomy
from api.models import SearchResponse
from api.passages.routes import router as passages_router
from api.search.legacy.routes import router as legacy_router
from api.search.routes import router as search_router
from api.sitemap.routes import router as sitemap_router
from api.taxonomy.route import router as taxonomy_router
from search.data_in_models import Label as DataInLabel
from search.log import get_logger

logger = get_logger(__name__)


router = APIRouter(prefix="/search")
router.include_router(health_router)
router.include_router(taxonomy_router)
router.include_router(sitemap_router)
router.include_router(documents_router)
router.include_router(search_router)
router.include_router(download_router)
router.include_router(passages_router)
router.include_router(labels_router)
router.include_router(legacy_router)

LLMS_TXT_PATH = Path(__file__).parent / "llms.txt"


@router.get("/llms.txt", response_class=PlainTextResponse)
def read_llms_txt() -> str:
    """
    Serve the llms.txt spec that tells an agent how to query this API.

    @see: https://llmstxt.org
    """
    return LLMS_TXT_PATH.read_text(encoding="utf-8")


@router.get("/labels-taxonomy", response_model=SearchResponse[DataInLabel])
def read_labels_taxonomy():
    """
    Lists the labels needed for the side filter from a hardcoded list.

    @see: ./labels_taxonomy.py for the reasons why.
    """
    logger.info("Getting labels_taxonomy")

    return SearchResponse[DataInLabel](
        total_size=len(labels_taxonomy),
        page=1,
        page_size=1,
        total_pages=1,
        next_page=None,
        previous_page=None,
        results=labels_taxonomy,
    )


GeographyType = Literal["region", "country", "subdivision"]


@router.get("/geographies-taxonomy", response_model=SearchResponse[DataInLabel])
def read_geographies_taxonomy(
    geography_type: list[GeographyType] | None = Query(None, alias="type"),
):
    """
    Lists the region/country/subdivision hierarchy from a hardcoded list.

    @see: ./geographies_taxonomy.py for the reasons why.
    """
    logger.info("Getting geographies_taxonomy (type=%r)", geography_type)

    results = (
        [label for label in geographies_taxonomy if label.type in geography_type]
        if geography_type
        else geographies_taxonomy
    )

    return SearchResponse[DataInLabel](
        total_size=len(results),
        page=1,
        page_size=1,
        total_pages=1,
        next_page=None,
        previous_page=None,
        results=results,
    )
