from typing import Any

import pytest
from vespa_feeder.stream.operations import Update, is_update, to_operation


def document_metadata_update(row: dict[str, Any]) -> Update:
    operation = to_operation("document_metadata")(row)
    assert is_update(operation)
    return operation


def _row(**overrides: Any) -> dict[str, Any]:
    row: dict[str, Any] = {
        "id": "Sabin.family.6777.0",
        "type": "principal",
        "title": "Sierra Club v. County of San Diego",
        "description": None,
        "slug": "sierra-club-v-county-of-san-diego_9496",
        "status": "published",
        "published_date": 1521504000,
        "last_updated_date": 1535673600,
        "cdn_url": None,
        "content_type": None,
        "source_url": None,
        "document_variant": None,
        "action_taken": None,
        "case_number": "37-2018-00014081-CU-TT-CTL",
        "case_status": "Pending",
        "provider_id": 6777,
        "project_id": None,
        "project_url": None,
        "project_co_financing_usd": None,
        "project_fund_spend_usd": None,
        "parent_ids": ["Sabin.collection.6779.0"],
        "child_ids": ["Sabin.event.6777.n0001"],
        "root_ids": ["Sabin.collection.6779.0"],
        "labels": [{"id": "concept::Q1", "relationship": "concept", "mention_count": 3}],
        "events": [{"timestamp": 1521504000, "value": "Filed"}],
    }
    row.update(overrides)
    return row


def test_row_becomes_a_vespa_update_that_creates_the_document() -> None:
    record = document_metadata_update(_row())

    assert record["update"] == "id:document_metadata:document_metadata::Sabin.family.6777.0"
    assert record.get("create") is True


def test_each_column_is_assigned_as_is_to_the_field_of_the_same_name() -> None:
    row = _row()

    record = document_metadata_update(row)

    assert record["fields"] == {column: {"assign": value} for column, value in row.items()}


def test_row_without_an_id_is_an_error() -> None:
    row = _row()
    del row["id"]

    with pytest.raises(ValueError):
        document_metadata_update(row)
