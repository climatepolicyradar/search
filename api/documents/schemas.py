from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import Annotated, Literal, Self

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    PlainSerializer,
    WithJsonSchema,
)

from api.documents.models import Direction
from api.mcp.text import ShortText
from api.taxonomy.models import TaxonomyNode


def _split(value: str | list[str]) -> list[str]:
    match value:
        case str():
            return value.split(".")
        case _:
            return value


def _join(value: list[Direction]) -> str:
    return ".".join(value)


def _parents_first(value: list[Direction]) -> list[Direction]:
    if "children.parents" in _join(value):
        raise ValueError("`parents` cannot follow `children`")
    return value


Path = Annotated[
    list[Direction],
    BeforeValidator(_split),
    AfterValidator(_parents_first),
    PlainSerializer(_join),
    Field(max_length=3),
    WithJsonSchema(
        {
            "type": "string",
            "pattern": r"^(?!.*children\.parents)(parents|children)(\.(parents|children)){0,2}$",
        }
    ),
]


class GraphQuery(BaseModel):
    include: list[Path] = Field(
        default_factory=list,
        description=(
            "Relations to return with the document, as `.`-separated `parents` and "
            "`children`. Repeatable. A path has at most three steps, and `parents` "
            "cannot follow `children`.\n\n"
            "- `parents` — the document's parents\n"
            "- `parents.children` — its parents and their children (its siblings, and itself)\n"
            "- `children.children` — its children and their children"
        ),
    )
    taxonomy: list[str] = Field(
        default_factory=list,
        description=(
            "Glob patterns over label paths, as for `labels:taxonomy`'s `include`. The "
            "document, and every document reached from it through `children`, gets the "
            "matching label trees, counted over itself and every document beneath it whether "
            "or not `include` reaches them, and pruned to labels with a count. Documents "
            "reached through `parents` have no `taxonomy`. Repeatable.\n\n"
            "- `**/jurisdiction::*` — the courts a case was heard in\n"
            "- `**/concept::*` — on a family, its concepts counted over its documents"
        ),
    )


class Tagged(BaseModel):
    model_config = ConfigDict(json_schema_serialization_defaults_required=True)


class ExternalSource(Tagged):
    type: Literal["external"] = "external"
    content_type: str | None
    url: str


class CDNSource(Tagged):
    type: Literal["cdn"] = "cdn"
    source: ExternalSource
    url: str


DocumentSource = Annotated[
    CDNSource | ExternalSource,
    Field(discriminator="type"),
]


class LitigationCase(Tagged):
    type: Literal["litigation_case"] = "litigation_case"
    case_number: str | None
    provider_id: str
    status: str


class LitigationCaseDocument(Tagged):
    type: Literal["litigation_case_document"] = "litigation_case_document"
    action_taken: str


class Project(Tagged):
    type: Literal["project"] = "project"
    co_financing_usd: float
    fund_spend_usd: float
    url: str
    id: str


DocumentAttributes = Annotated[
    LitigationCase | LitigationCaseDocument | Project,
    Field(discriminator="type"),
]


class Label(BaseModel):
    id: str
    type: str
    value: str
    relationship: str


def label_values(labels: Sequence[Label], relationship: str, types: set[str]) -> list[str]:
    return [label.value for label in labels if label.relationship == relationship and label.type in types]


class MentionedLabel(Label):
    mention_count: int | None


class Event(BaseModel):
    timestamp: datetime | None
    value: str


class Attribution(BaseModel):
    provider: str
    text: str
    image_url: str | None
    url: str | None


class DocumentFields(BaseModel):
    id: str
    type: Literal["collection", "principal", "document"]
    title: str | None
    description: str | None
    slug: str | None
    published_date: datetime | None
    last_updated_date: datetime | None
    source: DocumentSource | None
    variant: str | None
    attributes: DocumentAttributes | None
    attribution: Attribution | None
    labels: list[MentionedLabel]
    events: list[Event]


class Relative(DocumentFields):
    parents: list[Relative] | None
    children: list[Relative] | None


class Document(DocumentFields):
    taxonomy: list[TaxonomyNode] | None
    parents: list[Relative] | None
    children: list[Document] | None


class MCPDocument(BaseModel):
    id: str
    title: str | None
    description: ShortText | None
    geographies: list[str]
    regions: list[str]
    categories: list[str]
    published_date: str | None
    is_principal: bool

    @classmethod
    def from_document(cls, document: Document) -> Self:
        """Trim a document to what a model needs, and say whether it's a Principal."""
        return cls(
            published_date=None if document.published_date is None else document.published_date.date().isoformat(),
            geographies=label_values(document.labels, "geography", {"country", "subdivision"}),
            categories=label_values(document.labels, "category", {"category"}),
            regions=label_values(document.labels, "geography", {"region"}),
            is_principal=document.type == "principal",
            description=document.description,
            title=document.title,
            id=document.id,
        )
