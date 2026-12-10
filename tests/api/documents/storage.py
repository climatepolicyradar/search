from api.documents.models import DocumentMetadata


class StubDocumentMetadataStorage:
    def __init__(self) -> None:
        self._rows: list[DocumentMetadata] = []
        self._error: Exception | None = None
        self.documents_requests: list[list[str]] = []
        self.parents_requests: list[list[str]] = []

    def add(self, *rows: DocumentMetadata) -> None:
        self._rows.extend(rows)

    def fail_with(self, error: Exception) -> None:
        self._error = error

    async def get(self, document_id: str) -> DocumentMetadata | None:
        if self._error is not None:
            raise self._error
        return next((row for row in self._rows if row.id == document_id), None)

    async def document(self, slug: str) -> DocumentMetadata | None:
        return next((row for row in self._rows if row.slug == slug), None)

    async def graph(self, root_ids: list[str]) -> list[DocumentMetadata]:
        return [row for row in self._rows if set(row.root_ids) & set(root_ids)]

    async def documents(self, ids: list[str]) -> list[DocumentMetadata]:
        self.documents_requests.append(ids)
        if self._error is not None:
            raise self._error
        return [row for row in self._rows if row.id in ids]

    async def parents(self, child_ids: list[str]) -> list[DocumentMetadata]:
        self.parents_requests.append(child_ids)
        if self._error is not None:
            raise self._error
        return [row for row in self._rows if set(row.child_ids) & set(child_ids)]
