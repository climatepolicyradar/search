from typing import Literal

from pydantic import Field

from search.engines.vespa_query.response import ByNameModel

type Direction = Literal["parents", "children"]


class LabelLink(ByNameModel):
    id: str
    relationship: str


class MentionedLabelLink(LabelLink):
    mention_count: int | None = None


class Event(ByNameModel):
    timestamp: int | None = None
    value: str


class DocumentMetadata(ByNameModel):
    id: str
    type: Literal["collection", "principal", "document"]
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
    parent_ids: list[str] = Field(default_factory=list)
    child_ids: list[str] = Field(default_factory=list)
    root_ids: list[str]
    labels: list[MentionedLabelLink] = Field(default_factory=list)
    events: list[Event] = Field(default_factory=list)
