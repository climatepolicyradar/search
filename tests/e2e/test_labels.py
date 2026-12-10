"""
E2E tests for `GET /search/labels` over a local Vespa.

Run with: uv run pytest tests/e2e/test_labels.py
"""

from typing import Literal

from fastapi.testclient import TestClient

from api.models import SearchResponse
from search.engines.dev_vespa import FieldFilter, Filter
from search.label import LabelSearchResult
from tests.e2e.feeder import Label, LabelLabel, VespaFeeder
from tests.e2e.vespa import rule_cases


def _search(
    client: TestClient,
    query: str | None = None,
    filters: Filter | None = None,
) -> list[LabelSearchResult]:
    params: dict[str, str | int] = {"page_size": 50}
    if query is not None:
        params["query"] = query
    if filters is not None:
        params["filters"] = filters.model_dump_json()
    response = client.get("/search/labels", params=params)
    response.raise_for_status()
    return SearchResponse[LabelSearchResult].model_validate(response.json()).results


def _ids(
    client: TestClient,
    query: str | None = None,
    filters: Filter | None = None,
) -> set[str]:
    return {label.id for label in _search(client=client, query=query, filters=filters)}


def _where(field: str, op: Literal["contains", "not_contains"], value: str) -> Filter:
    return Filter(
        op="and",
        filters=[FieldFilter(field=field, op=op, value=value)],
    )


def _subconcept_of(parent_id: str) -> LabelLabel:
    return LabelLabel(
        id=parent_id,
        type="category",
        value=parent_id.removeprefix("category::"),
        relationship="subconcept_of",
    )


def _related_to(parent_id: str) -> LabelLabel:
    return LabelLabel(
        id=parent_id,
        type="category",
        value=parent_id.removeprefix("category::"),
        relationship="related_to",
    )


def _subconcepts_of_un_submission() -> Filter:
    return Filter(
        op="and",
        filters=[
            FieldFilter(field="labels.type", op="contains", value="subconcept_of"),
            FieldFilter(field="labels.value.id", op="contains", value="category::UN Submission"),
        ],
    )


def test_an_exact_match_comes_first(test_client: TestClient, feeder: VespaFeeder) -> None:
    law = Label(
        id="category::Law",
        type="category",
        value="Law",
    )
    policy = Label(
        id="category::Policy",
        type="category",
        value="Policy",
    )
    feeder.label(law, policy)
    assert _search(test_client, query="Law")[0].value == "Law"


def test_inactive_labels_are_not_returned(test_client: TestClient, feeder: VespaFeeder) -> None:
    active = Label(
        id="concept::Active Flood",
        type="concept",
        value="Flood",
    )
    inactive = Label(
        id="concept::Inactive Flood",
        type="concept",
        value="Flood",
        status="inactive",
    )
    feeder.label(active, inactive)
    assert _ids(test_client, query="Flood") == {"concept::Active Flood"}


def test_inactive_labels_are_not_returned_when_filtered(test_client: TestClient, feeder: VespaFeeder) -> None:
    """The status clause must still apply once filters are appended to it."""
    active = Label(
        id="concept::Active Drought",
        type="concept",
        value="Drought",
    )
    inactive = Label(
        id="concept::Inactive Drought",
        type="concept",
        value="Drought",
        status="inactive",
    )
    feeder.label(active, inactive)
    assert _ids(test_client, filters=_where("type", "contains", "concept")) == {"concept::Active Drought"}


def test_excluding_a_type_returns_every_other_type(test_client: TestClient, feeder: VespaFeeder) -> None:
    law = Label(
        id="category::Law",
        type="category",
        value="Law",
    )
    romania = Label(
        id="geography::Romania",
        type="geography",
        value="Romania",
    )
    feeder.label(law, romania)
    assert _ids(test_client, filters=_where("type", "not_contains", "category")) == {"geography::Romania"}


def test_no_rewrite_rule_bypasses_a_filter(test_client: TestClient, feeder: VespaFeeder) -> None:
    """A rule's production must never return a label outside the filter (FUS-588)."""
    cases = rule_cases("labels.sr", "documents.sr")
    for case_id, _, rewrite_text in cases:
        inside = Label(
            id=f"inside-{case_id}",
            type=f"inside-{case_id}",
            value="mangrove restoration",
        )
        outside = Label(
            id=f"outside-{case_id}",
            type=f"outside-{case_id}",
            value=rewrite_text,
        )
        feeder.label(inside, outside)

    leaks = [query for case_id, query, _ in cases if _ids(test_client, query=query, filters=_where("type", "contains", f"inside-{case_id}"))]
    assert leaks == []


def test_a_relationship_filter_needs_the_right_relationship_and_parent(test_client: TestClient, feeder: VespaFeeder) -> None:
    subconcept = Label(
        id="category::Annex I",
        type="category",
        value="Annex I",
        labels=[_subconcept_of("category::UN Submission")],
    )
    wrong_relationship = Label(
        id="category::Related Doc",
        type="category",
        value="Related Doc",
        labels=[_related_to("category::UN Submission")],
    )
    wrong_parent = Label(
        id="category::Other Sub",
        type="category",
        value="Other Sub",
        labels=[_subconcept_of("category::Other Parent")],
    )
    feeder.label(subconcept, wrong_relationship, wrong_parent)
    assert _ids(test_client, filters=_subconcepts_of_un_submission()) == {"category::Annex I"}


def test_a_relationship_filter_needs_both_conditions_on_one_relationship(test_client: TestClient, feeder: VespaFeeder) -> None:
    """`sameElement`: subconcept_of one parent and related_to another must not match subconcept_of the second."""
    split = Label(
        id="category::Split",
        type="category",
        value="Split",
        labels=[
            _subconcept_of("category::Other Parent"),
            _related_to("category::UN Submission"),
        ],
    )
    feeder.label(split)
    assert _ids(test_client, filters=_subconcepts_of_un_submission()) == set()
