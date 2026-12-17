import uuid
from dataclasses import asdict, dataclass, field
from typing import Any
from urllib.parse import quote

import httpx2


@dataclass(frozen=True, kw_only=True)
class CandidateLabelLink:
    id: str
    relationship: str


@dataclass(frozen=True, kw_only=True)
class CandidateSearchResult:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    type: str = "principal"
    slug: str | None = None
    title: str | None = None
    description: str | None = None
    published_date: int | None = None
    created_at: int | None = None
    last_updated_date: int | None = None
    labels: list[CandidateLabelLink] = field(default_factory=list)
    child_titles: list[str] = field(default_factory=list)
    passage_texts: list[str] = field(default_factory=list)
    geography_names: list[str] = field(default_factory=list)
    case_numbers: list[str] = field(default_factory=list)
    project_ids: list[str] = field(default_factory=list)
    concept_counts: dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True, kw_only=True)
class MetadataLabelLink:
    id: str
    relationship: str
    mention_count: int | None = None


@dataclass(frozen=True, kw_only=True)
class Event:
    timestamp: int | None = None
    value: str


@dataclass(frozen=True, kw_only=True)
class DocumentMetadata:
    id: str
    type: str
    title: str | None = None
    description: str | None = None
    slug: str | None = None
    status: str | None = None
    published_date: int | None = None
    last_updated_date: int | None = None
    cdn_url: str | None = None
    content_type: str | None = None
    source_url: str | None = None
    document_variant: str | None = None
    action_taken: str | None = None
    case_number: str | None = None
    case_status: str | None = None
    core_object: str | None = None
    original_case_name: str | None = None
    provider_id: int | None = None
    project_id: str | None = None
    project_url: str | None = None
    project_co_financing_usd: int | None = None
    project_fund_spend_usd: int | None = None
    attribution_provider: str | None = None
    attribution_text: str | None = None
    attribution_image_url: str | None = None
    attribution_url: str | None = None
    parent_ids: list[str] = field(default_factory=list)
    child_ids: list[str] = field(default_factory=list)
    root_ids: list[str] = field(default_factory=list)
    labels: list[MetadataLabelLink] = field(default_factory=list)
    events: list[Event] = field(default_factory=list)


@dataclass(frozen=True, kw_only=True)
class DocumentLabel:
    id: str
    type: str
    value: str
    relationship: str | None = None


@dataclass(frozen=True, kw_only=True)
class Document:
    id: str
    title: str | None = None
    principal_id: str | None = None
    geographies: list[str] = field(default_factory=list)
    labels: list[DocumentLabel] = field(default_factory=list)
    attributes_published_date: int | None = None


@dataclass(frozen=True, kw_only=True)
class Coordinate:
    x: float
    y: float


@dataclass(frozen=True, kw_only=True)
class BoundingBox:
    coordinates: list[Coordinate] = field(default_factory=list)


@dataclass(frozen=True, kw_only=True)
class PageBoxes:
    number: int
    bounding_boxes: list[BoundingBox] = field(default_factory=list)


@dataclass(frozen=True, kw_only=True)
class PassageLabel:
    id: str
    type: str
    value: str
    classifier_id: str | None = None
    end_index: float | None = None
    labelled_text: str | None = None
    labellers: list[str] = field(default_factory=list)
    prediction_probability: float | None = None
    start_index: float | None = None
    timestamps: list[str] = field(default_factory=list)


@dataclass(frozen=True, kw_only=True)
class Passage:
    id: str
    idx: int
    document_id: str
    principal_document_id: str | None = None
    content: str
    language: str = "en"
    looks_like_short_heading: bool = False
    looks_like_table_of_contents: bool = False
    looks_like_reference_list: bool = False
    is_page_header_or_footer: bool = False
    looks_like_demoted_section: bool = False
    content_type: str | None = None
    type_confidence: float | None = None
    pages: list[PageBoxes] = field(default_factory=list)
    heading_id: str | None = None
    heading_text: str | None = None
    labels: list[PassageLabel] = field(default_factory=list)
    concept_counts: dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True, kw_only=True)
class LabelLabel:
    id: str
    type: str
    value: str
    timestamp: int | None = None
    relationship: str | None = None


@dataclass(frozen=True, kw_only=True)
class Label:
    id: str
    type: str
    value: str
    alternative_labels: list[str] = field(default_factory=list)
    subconcept_labels: list[str] = field(default_factory=list)
    description: str | None = None
    negative_labels: list[str] = field(default_factory=list)
    status: str = "active"
    labels: list[LabelLabel] = field(default_factory=list)


@dataclass(frozen=True)
class _Fed:
    schema: str
    id: str


class VespaFeeder:
    def __init__(self, endpoint: str, httpx: httpx2.Client) -> None:
        self._endpoint = endpoint.rstrip("/")
        self._httpx = httpx
        self._fed: list[_Fed] = []

    def _url(self, fed: _Fed) -> str:
        return f"{self._endpoint}/document/v1/{fed.schema}/{fed.schema}/docid/{quote(fed.id, safe='')}"

    def _feed(self, schema: str, id: str, fields: dict[str, Any]) -> None:
        fed = _Fed(schema=schema, id=id)
        response = self._httpx.put(
            url=self._url(fed),
            json={
                "fields": {name: {"assign": value} for name, value in fields.items()},
                "create": True,
            },
        )
        response.raise_for_status()
        self._fed.append(fed)

    def candidate_search_result(self, *rows: CandidateSearchResult) -> None:
        """Feed rows of the `candidate_search_result` schema."""
        for row in rows:
            self._feed(schema="candidate_search_result", id=row.id, fields=asdict(row))

    def document_metadata(self, *rows: DocumentMetadata) -> None:
        """Feed rows of the `document_metadata` schema."""
        for row in rows:
            self._feed(schema="document_metadata", id=row.id, fields=asdict(row))

    def document(self, *rows: Document) -> None:
        """Feed rows of the `documents` schema, which passages import their document's fields from."""
        for row in rows:
            self._feed(schema="documents", id=row.id, fields=asdict(row))

    def passage(self, *rows: Passage) -> None:
        """Feed rows of the `passages` schema, each referencing its document and Principal."""
        for row in rows:
            fields = asdict(row)
            principal_document_id = fields.pop("principal_document_id")
            fields["document_ref"] = f"id:documents:documents::{row.document_id}"
            if principal_document_id is not None:
                fields["principal_document_ref"] = f"id:documents:documents::{principal_document_id}"
            self._feed(schema="passages", id=row.id, fields=fields)

    def label(self, *rows: Label) -> None:
        """Feed rows of the `labels` schema."""
        for row in rows:
            self._feed(schema="labels", id=row.id, fields=asdict(row))

    def remove_fed(self) -> None:
        """Delete everything this feeder fed."""
        for fed in reversed(self._fed):
            response = self._httpx.delete(url=self._url(fed))
            response.raise_for_status()
        self._fed.clear()
