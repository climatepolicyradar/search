import asyncio
import csv
from datetime import UTC, datetime

import httpx2
from pydantic import HttpUrl

from api.documents.models import DocumentMetadata
from api.documents.schemas import Label
from api.documents.storage import DocumentMetadataStorage
from api.download.schemas import DEFAULT_COLUMNS, BaseUrlRequired, Column
from api.search.storage import DocumentSearchStorage
from api.taxonomy.service import TaxonomyService
from search.engines import OrderBy
from search.engines.vespa_query.filters import Filter

_URL_COLUMNS = (Column.URL, Column.COLLECTION_URL, Column.BUNDLE_URL)

_COLLECTION_COLUMNS = (
    Column.COLLECTION_TITLE,
    Column.COLLECTION_DESCRIPTION,
    Column.COLLECTION_URL,
    Column.BUNDLE_ID,
    Column.BUNDLE_TITLE,
    Column.BUNDLE_DESCRIPTION,
    Column.BUNDLE_URL,
)


class Echo:
    def write(self, value: str) -> str:
        """No-op file-like write to stream CSVs with"""
        return value


def _published_date(document: DocumentMetadata) -> str:
    if document.published_date is None:
        return ""
    return datetime.fromtimestamp(document.published_date, UTC).date().isoformat()


def _related(labels: list[Label], relationship: str) -> str:
    return "; ".join(label.value for label in labels if label.relationship == relationship)


def _typed(labels: list[Label], label_type: str) -> str:
    return "; ".join(label.value for label in labels if label.type == label_type)


def _page_url(base_url: HttpUrl, page: str, slug: str) -> str:
    return str(httpx2.URL(str(base_url)).copy_with(path=f"/{page}/{slug}"))


def read_column(
    document: DocumentMetadata,
    collection: DocumentMetadata | None,
    labels: list[Label],
    column: Column,
    base_url: HttpUrl | None,
) -> str:
    """
    One cell's text: the field ``column`` names, off ``document``.

    A column name always means the same data wherever it is asked for. Two
    names may read the same source - `COLLECTION_TITLE` and
    `BUNDLE_TITLE` are the same collection field under the name a given app
    uses for it - but a name never changes what it reads depending on who
    is asking.

    Matching on the column rather than looking a reader up in a table means
    a column added to `Column` without a branch here is a type error, not a
    `KeyError` part-way through a download.
    """
    match column:
        case Column.ID:
            return document.id
        case Column.TITLE:
            return document.title or ""
        case Column.DESCRIPTION:
            return document.description or ""
        case Column.GEOGRAPHIES:
            return _related(labels, "geography")
        case Column.PUBLISHED_DATE:
            return _published_date(document)
        case Column.ENTITY_TYPE:
            return _related(labels, "entity_type")
        case Column.CATEGORY:
            return _related(labels, "category")
        case Column.PROVIDER:
            return _related(labels, "provider")
        case Column.COLLECTION_TITLE | Column.BUNDLE_TITLE:
            return collection and collection.title or ""
        case Column.COLLECTION_DESCRIPTION | Column.BUNDLE_DESCRIPTION:
            return collection and collection.description or ""
        case Column.BUNDLE_ID:
            return collection and collection.id or ""
        case Column.CASE_STATUS:
            return document.case_status or ""
        case Column.CASE_NUMBER:
            return document.case_number or ""
        case Column.AT_ISSUE:
            return document.core_object or ""
        case Column.ORIGINAL_CASE_NAME:
            return document.original_case_name or ""
        case Column.PRINCIPAL_LAWS:
            return _typed(labels, "principal_law")
        case Column.CASE_CATEGORIES:
            return _typed(labels, "case_category")
        case Column.JURISDICTIONS:
            return _typed(labels, "jurisdiction")
        case Column.URL:
            return _page_url(base_url, "document", document.slug) if base_url and document.slug else ""
        case Column.COLLECTION_URL | Column.BUNDLE_URL:
            return _page_url(base_url, "collections", collection.slug) if base_url and collection and collection.slug else ""


class DownloadService:
    def __init__(
        self,
        search: DocumentSearchStorage,
        documents: DocumentMetadataStorage,
        taxonomy: TaxonomyService,
    ) -> None:
        self._search = search
        self._documents = documents
        self._taxonomy = taxonomy

    async def csv(
        self,
        columns: list[Column] | None,
        query: str | None,
        filters: Filter | None,
        order_by: list[OrderBy],
        max_results: int,
        base_url: HttpUrl | None,
        msm: float,
    ) -> list[str]:
        """Build the CSV for a search, as a list of rows with the header first."""
        deduped_columns = list(dict.fromkeys(columns or DEFAULT_COLUMNS))

        if base_url is None and any(column in deduped_columns for column in _URL_COLUMNS):
            raise BaseUrlRequired()

        writer = csv.DictWriter(Echo(), fieldnames=[str(column) for column in deduped_columns])
        output = [writer.writeheader()]

        ids = await self._search.ids(
            limit=max_results,
            order_by=order_by,
            filters=filters,
            query=query,
            msm=msm,
        )

        if not ids:
            return output

        fetched = await asyncio.gather(
            self._documents.documents(ids=ids),
            self._collections(
                needed=any(column in deduped_columns for column in _COLLECTION_COLUMNS),
                child_ids=ids,
            ),
        )

        documents = {row.id: row for row in fetched[0]}
        collections = {row.id: row for row in fetched[1]}

        for document_id in ids:
            document = documents.get(document_id)
            if document is None:
                continue

            collection = collections.get(document.parent_ids[0]) if document.parent_ids else None
            labels = self._labels(document)

            output.append(
                writer.writerow({
                    str(column): read_column(
                        document=document,
                        collection=collection,
                        base_url=base_url,
                        labels=labels,
                        column=column,
                    )
                    for column in deduped_columns
                })
            )

        return output

    async def _collections(
        self,
        needed: bool,
        child_ids: list[str],
    ) -> list[DocumentMetadata]:
        return await self._documents.parents(child_ids=child_ids) if needed else []

    def _labels(self, document: DocumentMetadata) -> list[Label]:
        return [
            Label(
                id=link.id,
                type=node.type,
                value=node.value,
                relationship=link.relationship,
            )
            for link in document.labels
            if (node := self._taxonomy.node(link.id))
        ]
