from collections import Counter
from collections.abc import Iterator
from datetime import UTC, datetime

from api.documents import schemas
from api.documents.models import Direction, DocumentMetadata
from api.documents.storage import DocumentMetadataStorage
from api.taxonomy.models import LabelNode, TaxonomyNode, select
from api.taxonomy.service import TaxonomyService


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


def _remaining(direction: Direction, paths: list[schemas.Path]) -> list[schemas.Path] | None:
    if not (matching := [path for path in paths if path[0] == direction]):
        return None
    return [path[1:] for path in matching if len(path) > 1]


def _related_rows(
    direction: Direction,
    row: DocumentMetadata,
    rows_by_id: dict[str, DocumentMetadata],
) -> list[DocumentMetadata]:
    ids = row.parent_ids if direction == "parents" else row.child_ids
    return [rows_by_id[related_id] for related_id in ids if related_id in rows_by_id]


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
    match row:
        case DocumentMetadata(cdn_url=str(cdn_url), source_url=str(source_url)):
            source = schemas.ExternalSource(url=source_url, content_type=row.content_type)
            return schemas.CDNSource(url=cdn_url, source=source)
        case DocumentMetadata(source_url=str(source_url)):
            return schemas.ExternalSource(url=source_url, content_type=row.content_type)
        case _:
            return None


def _attributes(row: DocumentMetadata) -> schemas.DocumentAttributes | None:
    match row:
        case DocumentMetadata(case_status=str(status), provider_id=int(provider_id)):
            return schemas.LitigationCase(
                case_number=row.case_number,
                provider_id=str(provider_id),
                status=status,
            )
        case DocumentMetadata(
            project_url=str(url),
            project_id=str(project_id),
            project_co_financing_usd=int(co_financing_usd),
            project_fund_spend_usd=int(fund_spend_usd),
        ):
            return schemas.Project(
                co_financing_usd=co_financing_usd,
                fund_spend_usd=fund_spend_usd,
                id=project_id,
                url=url,
            )
        case DocumentMetadata(action_taken=str(action_taken)):
            return schemas.LitigationCaseDocument(
                action_taken=action_taken,
            )
        case _:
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
        include: list[schemas.Path],
        taxonomy: list[str],
    ) -> schemas.Document | None:
        """Fetch a document with the relations its include paths reach, or None when it doesn't exist."""
        focus = await self._storage.document(slug)
        if focus is None:
            return None

        if not include and not taxonomy:
            return self._document(
                row=focus,
                paths=[],
                rows_by_id={},
                selected=None,
            )

        selected = select(self._taxonomy.roots(), taxonomy) if taxonomy else None
        rows = await self._storage.graph(focus.root_ids)
        rows_by_id = {row.id: row for row in rows}
        return self._document(
            row=focus,
            paths=include,
            rows_by_id=rows_by_id,
            selected=selected,
        )

    async def get(self, document_id: str) -> schemas.Document | None:
        """Fetch a document by id without its relations, or None when it doesn't exist."""
        row = await self._storage.get(document_id)
        if row is None:
            return None

        return self._document(
            row=row,
            paths=[],
            rows_by_id={},
            selected=None,
        )

    def _children(
        self,
        row: DocumentMetadata,
        paths: list[schemas.Path],
        rows_by_id: dict[str, DocumentMetadata],
        selected: list[LabelNode] | None,
    ) -> list[schemas.Document] | None:
        if (remaining := _remaining(direction="children", paths=paths)) is None:
            return None

        return [
            self._document(
                row=related,
                paths=remaining,
                rows_by_id=rows_by_id,
                selected=selected,
            )
            for related in _related_rows(direction="children", row=row, rows_by_id=rows_by_id)
        ]

    def _relatives(
        self,
        direction: Direction,
        row: DocumentMetadata,
        paths: list[schemas.Path],
        rows_by_id: dict[str, DocumentMetadata],
    ) -> list[schemas.Relative] | None:
        if (remaining := _remaining(direction=direction, paths=paths)) is None:
            return None

        return [
            self._relative(
                row=related,
                paths=remaining,
                rows_by_id=rows_by_id,
            )
            for related in _related_rows(direction=direction, row=row, rows_by_id=rows_by_id)
        ]

    def _labels(self, row: DocumentMetadata) -> Iterator[schemas.MentionedLabel]:
        for label in row.labels:
            if node := self._taxonomy.node(label.id):
                yield schemas.MentionedLabel(
                    id=label.id,
                    type=node.type,
                    value=node.value,
                    relationship=label.relationship,
                    mention_count=label.mention_count,
                )

    def _events(self, row: DocumentMetadata) -> Iterator[schemas.Event]:
        for event in row.events:
            yield schemas.Event(
                timestamp=_datetime(event.timestamp),
                value=event.value,
            )

    def _fields(self, row: DocumentMetadata) -> schemas.DocumentFields:
        return schemas.DocumentFields(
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
            events=list(self._events(row=row)),
        )

    def _document(
        self,
        row: DocumentMetadata,
        paths: list[schemas.Path],
        rows_by_id: dict[str, DocumentMetadata],
        selected: list[LabelNode] | None,
    ) -> schemas.Document:
        return schemas.Document(
            **dict(self._fields(row)),
            taxonomy=_taxonomy_tree(
                rows_by_id=rows_by_id,
                selected=selected,
                row=row,
            ),
            parents=self._relatives(
                direction="parents",
                rows_by_id=rows_by_id,
                paths=paths,
                row=row,
            ),
            children=self._children(
                rows_by_id=rows_by_id,
                selected=selected,
                paths=paths,
                row=row,
            ),
        )

    def _relative(
        self,
        row: DocumentMetadata,
        paths: list[schemas.Path],
        rows_by_id: dict[str, DocumentMetadata],
    ) -> schemas.Relative:
        return schemas.Relative(
            **dict(self._fields(row)),
            parents=self._relatives(
                direction="parents",
                rows_by_id=rows_by_id,
                paths=paths,
                row=row,
            ),
            children=self._relatives(
                direction="children",
                rows_by_id=rows_by_id,
                paths=paths,
                row=row,
            ),
        )
