from api.documents.models import DocumentMetadata


class StubDocumentMetadataStorage:
    def __init__(self) -> None:
        self._rows: list[DocumentMetadata] = []

    def add(self, *rows: DocumentMetadata) -> None:
        self._rows.extend(rows)

    async def document(self, slug: str) -> DocumentMetadata | None:
        return next((row for row in self._rows if row.slug == slug), None)

    async def graph(self, root_ids: list[str]) -> list[DocumentMetadata]:
        return [row for row in self._rows if set(row.root_ids) & set(root_ids)]
