from collections.abc import Callable, Mapping
from typing import Any, NotRequired, TypedDict, TypeIs, final


@final
class Update(TypedDict):
    create: NotRequired[bool]
    condition: NotRequired[str]
    fields: dict[str, Any]
    update: str


@final
class Remove(TypedDict):
    condition: NotRequired[str]
    remove: str


type Operation = Update | Remove
type Row = Mapping[str, Any]


class OperationRow(TypedDict):
    """A row of a Fusion export."""

    operation: Operation


class VespaUpdateRow(TypedDict):
    """A row of a passages export from before Fusion exported operations."""

    vespa_update: Update


def is_operation_row(row: Row) -> TypeIs[OperationRow]:
    return "operation" in row


def is_vespa_update_row(row: Row) -> TypeIs[VespaUpdateRow]:
    return "vespa_update" in row


def is_legacy_operation(row: Row) -> TypeIs[Operation]:
    return "update" in row or "remove" in row


def is_update(operation: Operation) -> TypeIs[Update]:
    return "update" in operation


def to_operation(document_type: str) -> Callable[[Row], Operation]:
    """
    Normalise an export row of `document_type` into a Vespa operation.

    Older exports are an operation already, an update in a `vespa_update` column,
    or a flat row of field values, which becomes an update assigning every column.
    """

    def normalise(row: Row) -> Operation:
        if is_operation_row(row):
            return row["operation"]
        if is_vespa_update_row(row):
            return row["vespa_update"]
        if is_legacy_operation(row):
            return row
        if not (document_id := row.get("id")):
            raise ValueError(f"Fusion {document_type} row has no id: columns={sorted(row)}")
        return {
            "update": f"id:{document_type}:{document_type}::{document_id}",
            "fields": {column: {"assign": value} for column, value in row.items()},
            "create": True,
        }

    return normalise
