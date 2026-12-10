"""
Tests that a Vespa failure is surfaced rather than swallowed.

The distinction these pin down is 503 ("we could not answer you") versus
200-with-no-results ("we answered you: nothing matched"). A client that cannot
tell those apart will render a broken backend as a legitimately empty search.

The same applies one layer up, to the request-lifecycle log: an error response
logged as a success hides the outage from whoever is on call.
"""

import logging
from http import HTTPStatus

import pytest
from fastapi.testclient import TestClient

from search.engines import VespaError
from tests.api.search.legacy.storage import StubLegacyDocumentStorage


@pytest.mark.parametrize(
    ("upstream", "expected"),
    [
        (None, HTTPStatus.SERVICE_UNAVAILABLE),
        (500, HTTPStatus.SERVICE_UNAVAILABLE),
        (502, HTTPStatus.SERVICE_UNAVAILABLE),
        (504, HTTPStatus.SERVICE_UNAVAILABLE),
        (400, HTTPStatus.INTERNAL_SERVER_ERROR),
        (401, HTTPStatus.INTERNAL_SERVER_ERROR),
        (403, HTTPStatus.INTERNAL_SERVER_ERROR),
        (499, HTTPStatus.INTERNAL_SERVER_ERROR),
        (404, HTTPStatus.NOT_FOUND),
        (429, HTTPStatus.TOO_MANY_REQUESTS),
        # Not reachable today, but the handler must never answer a failure with
        # a success code if a new raise site ever passes one.
        (200, HTTPStatus.SERVICE_UNAVAILABLE),
        (204, HTTPStatus.SERVICE_UNAVAILABLE),
    ],
)
def test_the_upstream_status_maps_to_the_status_we_return(
    test_client: TestClient,
    legacy_document_storage: StubLegacyDocumentStorage,
    upstream: int | None,
    expected: HTTPStatus,
) -> None:
    """
    Vespa's status is its verdict on our request, not ours on the caller's.

    A 4xx means we built something Vespa refused, which is a 500 to the caller.
    404 and 429 mean the same thing to both, so they pass through.
    """
    legacy_document_storage.fail_with(
        VespaError("Vespa returned status [ctx]: upstream detail", status_code=upstream)
    )

    response = test_client.get("/search/documents", params={"query": "toxic"})

    assert response.status_code == expected
    assert response.json()["detail"] == "Vespa returned status [ctx]: upstream detail"


def test_a_503_is_not_logged_as_a_success(
    test_client: TestClient,
    legacy_document_storage: StubLegacyDocumentStorage,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """
    The request-lifecycle log must not call a handled error a success.

    A 503 logged at INFO as "Success: Request completed" is invisible to log
    grepping and error alerting - the same blind spot, one layer up, as
    answering a failed query with a 200.
    """
    legacy_document_storage.fail_with(VespaError("Vespa is down", status_code=None))

    with caplog.at_level(logging.INFO, logger="api.main"):
        test_client.get("/search/documents", params={"query": "toxic"})

    lifecycle_logs = [
        record for record in caplog.records if "Request completed" in record.message
    ]
    assert len(lifecycle_logs) == 1
    assert lifecycle_logs[0].levelno == logging.ERROR
    assert lifecycle_logs[0].getMessage().startswith("Error: Request completed")


def test_a_400_is_logged_as_rejected_not_as_an_error(
    test_client: TestClient,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """
    A client's bad request warns: neither a success nor our failure.

    WARNING keeps it filterable without putting caller mistakes in the same
    bucket as an outage - a burst of 400s is usually a caller bug worth seeing.
    """
    with caplog.at_level(logging.INFO, logger="api.main"):
        response = test_client.get("/search/passages", params={"filters": "not-json"})

    assert response.status_code == HTTPStatus.BAD_REQUEST
    lifecycle_logs = [
        record for record in caplog.records if "Request completed" in record.message
    ]
    assert len(lifecycle_logs) == 1
    assert lifecycle_logs[0].levelno == logging.WARNING
    assert lifecycle_logs[0].getMessage().startswith("Rejected: Request completed")


def test_a_200_is_still_logged_as_a_success(
    test_client: TestClient,
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.INFO, logger="api.main"):
        response = test_client.get("/search/documents", params={"query": "toxic"})

    assert response.status_code == HTTPStatus.OK
    lifecycle_logs = [
        record for record in caplog.records if "Request completed" in record.message
    ]
    assert len(lifecycle_logs) == 1
    assert lifecycle_logs[0].levelno == logging.INFO
    assert lifecycle_logs[0].getMessage().startswith("Success: Request completed")


def test_no_matches_is_still_a_200(test_client: TestClient) -> None:
    """The counterpart to the above: an empty result set is a successful answer."""
    response = test_client.get("/search/documents", params={"query": "no-such-thing"})

    assert response.status_code == HTTPStatus.OK
    body = response.json()
    assert body["results"] == []
    assert body["total_size"] == 0
