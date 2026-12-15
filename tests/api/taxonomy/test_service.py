import asyncio

import pytest

from api.labels.models import VespaLabel
from api.labels.service import LabelService
from api.taxonomy.service import TaxonomyNotLoadedError, TaxonomyService
from search.engines import VespaError
from tests.api.labels.storage import StubLabelStorage
from tests.api.search.storage import StubDocumentSearchStorage

KEYWORD = VespaLabel(
    id="keyword::Flood",
    type="keyword",
    value="Flood",
    alternative_labels=["Flooding"],
)

VESPA_DOWN = VespaError("Vespa is down", status_code=None)


def _service(stub: StubLabelStorage) -> TaxonomyService:
    return TaxonomyService(
        labels=LabelService(storage=stub),
        documents=StubDocumentSearchStorage(),
    )


async def _wait_for_fetch(stub: StubLabelStorage, calls: int = 1) -> None:
    async with asyncio.timeout(1):
        while stub.all_calls < calls:
            await asyncio.sleep(0)


def test_roots_raises_before_the_first_fetch() -> None:
    with pytest.raises(TaxonomyNotLoadedError):
        _service(StubLabelStorage()).roots()


async def test_roots_returns_the_fetched_labels() -> None:
    stub = StubLabelStorage()
    stub.add(KEYWORD)
    service = _service(stub)

    await service._refresh()

    assert "keyword::Flood" in {root.id for root in service.roots()}


async def test_the_hardcoded_taxonomy_is_merged_in() -> None:
    service = _service(StubLabelStorage())

    await service._refresh()

    assert service.roots() != []


def test_tagged_topics_raises_before_the_first_fetch() -> None:
    with pytest.raises(TaxonomyNotLoadedError):
        _service(StubLabelStorage()).tagged_topics()


async def test_tagged_topics_are_those_with_documents() -> None:
    documents = StubDocumentSearchStorage()
    documents.count_labels({"concept::Q1343": 3, "concept::Q631": 0})
    service = TaxonomyService(labels=LabelService(storage=StubLabelStorage()), documents=documents)

    await service._refresh()

    assert service.tagged_topics() == {"concept::Q1343"}
    assert documents.label_counts_requests[-1].label_types == ["concept"]


async def test_a_failed_topic_count_still_loads_the_taxonomy() -> None:
    stub = StubLabelStorage()
    stub.add(KEYWORD)
    documents = StubDocumentSearchStorage()
    documents.fail_with(VESPA_DOWN)
    service = TaxonomyService(labels=LabelService(storage=stub), documents=documents)

    await service._poll_once()

    assert "keyword::Flood" in {root.id for root in service.roots()}
    with pytest.raises(TaxonomyNotLoadedError):
        service.tagged_topics()


async def test_a_failed_refresh_keeps_the_last_good_taxonomy() -> None:
    stub = StubLabelStorage()
    stub.add(KEYWORD)
    service = _service(stub)
    await service._refresh()
    before = service.roots()
    stub.fail_with(VESPA_DOWN)

    await service._poll_once()

    assert service.roots() is before


async def test_a_failed_first_refresh_leaves_the_taxonomy_unloaded() -> None:
    stub = StubLabelStorage()
    stub.fail_with(VESPA_DOWN)
    service = _service(stub)

    await service._poll_once()

    with pytest.raises(TaxonomyNotLoadedError):
        service.roots()


async def test_an_unexpected_failure_does_not_escape_the_poller() -> None:
    stub = StubLabelStorage()
    stub.fail_with(RuntimeError("boom"))
    service = _service(stub)

    await service._poll_once()

    with pytest.raises(TaxonomyNotLoadedError):
        service.roots()


async def test_run_fetches_in_the_background() -> None:
    stub = StubLabelStorage()
    stub.add(KEYWORD)
    service = _service(stub)

    async with service.run():
        await _wait_for_fetch(stub)

    assert "keyword::Flood" in {root.id for root in service.roots()}
