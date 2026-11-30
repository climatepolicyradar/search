from collections import Counter
from collections.abc import Iterator
from datetime import UTC, datetime
from typing import Literal

from api.documents import schemas
from api.documents.models import DocumentMetadata
from api.documents.storage import DocumentMetadataStorage
from api.taxonomy.models import LabelNode, TaxonomyNode, select
from api.taxonomy.service import TaxonomyService

type Direction = Literal["parents", "children"]


def _document_and_children(
    row: DocumentMetadata,
    rows_by_id: dict[str, DocumentMetadata],
) -> list[DocumentMetadata]:
    seen: dict[str, DocumentMetadata] = {}
    pending = [row]
    while pending:
        current = pending.pop()
        if current.id in seen:
            continue
        seen[current.id] = current
        pending.extend(rows_by_id[child_id] for child_id in current.child_ids if child_id in rows_by_id)
    return list(seen.values())


def _taxonomy_tree(
    row: DocumentMetadata,
    rows_by_id: dict[str, DocumentMetadata],
    selected: list[LabelNode] | None,
) -> list[TaxonomyNode] | None:
    if selected is None:
        return None

    counts = Counter(
        label_id
        for node in _document_and_children(row=row, rows_by_id=rows_by_id)
        for label_id in {label.id for label in node.labels}
    )

    return [response for node in selected if (response := node.response(counts, prune=True))]


def _datetime(epoch_seconds: int | None) -> datetime | None:
    return None if epoch_seconds is None else datetime.fromtimestamp(epoch_seconds, UTC)


def _source(row: DocumentMetadata) -> schemas.DocumentSource | None:
    if row.cdn_url is not None and row.content_type == "application/pdf":
        return schemas.CDNSource(type="cdn", url=row.cdn_url)
    if row.source_url is not None:
        return schemas.ExternalSource(type="external", url=row.source_url)
    return None


def _attributes(row: DocumentMetadata) -> schemas.DocumentAttributes | None:
    if row.case_status is not None and row.provider_id is not None:
        return schemas.LitigationCase(
            type="litigation_case",
            case_number=row.case_number,
            provider_id=str(row.provider_id),
            status=row.case_status,
        )
    if (
        row.project_id is not None
        and row.project_url is not None
        and row.project_co_financing_usd is not None
        and row.project_fund_spend_usd is not None
    ):
        return schemas.Project(
            type="project",
            id=row.project_id,
            url=row.project_url,
            co_financing_usd=row.project_co_financing_usd,
            fund_spend_usd=row.project_fund_spend_usd,
        )
    if row.action_taken is not None:
        return schemas.LitigationCaseDocument(
            type="litigation_case_document",
            action_taken=row.action_taken,
        )
    return None


def _attribution(row: DocumentMetadata) -> schemas.Attribution | None:
    if row.attribution_provider is None or row.attribution_text is None:
        return None
    return schemas.Attribution(
        provider=row.attribution_provider,
        text=row.attribution_text,
        image_url=row.attribution_image_url,
        url=row.attribution_url,
    )


class DocumentService:
    def __init__(
        self,
        storage: DocumentMetadataStorage,
        taxonomy: TaxonomyService,
    ) -> None:
        self._storage = storage
        self._taxonomy = taxonomy

    async def document(
        self,
        slug: str,
        include: list[list[Direction]],
        taxonomy: list[str],
    ) -> schemas.Document | None:
        """Fetch a document with the relations its include paths reach, or None when it doesn't exist."""
        focus = await self._storage.document(slug)
        if focus is None:
            return None

        selected = select(self._taxonomy.roots(), taxonomy) if taxonomy else None
        rows = await self._storage.graph(focus.root_ids)
        rows_by_id = {row.id: row for row in rows}
        return self._document(
            row=focus,
            paths=include,
            rows_by_id=rows_by_id,
            selected=selected,
        )

    def _related(
        self,
        direction: Direction,
        row: DocumentMetadata,
        paths: list[list[Direction]],
        rows_by_id: dict[str, DocumentMetadata],
        selected: list[LabelNode] | None,
    ) -> list[schemas.Document] | None:
        matching = [path for path in paths if path[0] == direction]
        if not matching:
            return None

        ids = row.parent_ids if direction == "parents" else row.child_ids
        remaining = [path[1:] for path in matching if len(path) > 1]
        return [
            self._document(
                row=rows_by_id[related_id],
                rows_by_id=rows_by_id,
                selected=selected,
                paths=remaining,
            )
            for related_id in ids
            if related_id in rows_by_id
        ]

    def _labels(self, row: DocumentMetadata) -> Iterator[schemas.Label]:
        for label in row.labels:
            yield schemas.Label(
                id=label.id,
                value=self._taxonomy.value(label.id),
                relationship=label.relationship,
                mention_count=label.mention_count,
            )

    def _events(self, row: DocumentMetadata) -> Iterator[schemas.Event]:
        for event in row.events:
            yield schemas.Event(
                timestamp=_datetime(event.timestamp),
                value=event.value,
            )

    def _document(
        self,
        row: DocumentMetadata,
        paths: list[list[Direction]],
        rows_by_id: dict[str, DocumentMetadata],
        selected: list[LabelNode] | None,
    ) -> schemas.Document:
        return schemas.Document(
            id=row.id,
            type=row.type,
            slug=row.slug,
            title=row.title,
            description=row.description,
            published_date=_datetime(row.published_date),
            last_updated_date=_datetime(row.last_updated_date),
            attributes=_attributes(row),
            attribution=_attribution(row),
            source=_source(row),
            variant=row.document_variant,
            labels=list(self._labels(row=row)),
            taxonomy=_taxonomy_tree(
                rows_by_id=rows_by_id,
                selected=selected,
                row=row,
            ),
            events=list(self._events(row=row)),
            parents=self._related(
                rows_by_id=rows_by_id,
                direction="parents",
                selected=selected,
                paths=paths,
                row=row,
            ),
            children=self._related(
                rows_by_id=rows_by_id,
                direction="children",
                selected=selected,
                paths=paths,
                row=row,
            ),
        )
