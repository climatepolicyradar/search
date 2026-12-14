from datetime import date

from relevance.api.models import Condition, FieldFilter, Filter, PublishedDateFilter

MSM = 0.7

JUDGED_ON = date(2026, 12, 13)


def _label_id(label_id: str) -> FieldFilter:
    return FieldFilter.contains("labels.value.id", label_id)


def label_filters(*labels: str) -> list[Condition]:
    by_type: dict[str, list[str]] = {}

    for label in labels:
        by_type.setdefault(label.split("::")[0], []).append(label)

    concepts: list[Condition] = [
        _label_id(label_id=label) for label in by_type.pop("concept", [])
    ]

    return concepts + [
        Filter.or_(*(_label_id(label) for label in members))
        for members in by_type.values()
    ]


def published_between(start: date, end: date) -> Filter:
    return Filter.and_(
        PublishedDateFilter(op="gte", value=f"{start.isoformat()}T00:00:00.000Z"),
        PublishedDateFilter(op="lte", value=f"{end.isoformat()}T23:59:59.999Z"),
    )
