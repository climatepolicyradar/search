from vespa_feeder.stream.operations import Remove, Update, is_update, to_operation

UPDATE: Update = {"update": "id:labels:labels::a", "create": True, "fields": {}}
REMOVE: Remove = {"remove": "id:labels:labels::a"}


def test_operation_column_is_unwrapped() -> None:
    assert to_operation("labels")({"operation": UPDATE}) == UPDATE
    assert to_operation("labels")({"operation": REMOVE}) == REMOVE


def test_vespa_update_column_is_unwrapped() -> None:
    assert to_operation("labels")({"id": "a", "vespa_update": UPDATE}) == UPDATE


def test_operation_row_is_taken_as_is() -> None:
    assert to_operation("labels")(UPDATE) == UPDATE


def test_flat_row_becomes_an_update_assigning_every_column() -> None:
    assert to_operation("documents")({"id": "a", "title": None}) == {
        "update": "id:documents:documents::a",
        "create": True,
        "fields": {"id": {"assign": "a"}, "title": {"assign": None}},
    }


def test_is_update_tells_updates_from_removes() -> None:
    assert is_update(UPDATE)
    assert not is_update(REMOVE)
