"""Pytest configuration and shared fixtures."""

import os
from collections.abc import AsyncGenerator, Callable, Generator
from contextlib import asynccontextmanager, nullcontext
from typing import cast

import boto3
import httpx2
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from fastmcp import Client
from hypothesis import find
from hypothesis import strategies as st
from moto import mock_aws
from pydantic import AnyHttpUrl

from api.main import create_app
from api.mcp.server import build_server
from api.state import State
from api.utils import documents_engine
from relevance_tests import TestResult
from search import Primitive
from search.engines.vespa_query.client import Settings
from search.identifiers import generate_id
from search.testcase import RecallTestCase
from tests.api.documents.storage import (
    StubDocumentMetadataStorage,
)
from tests.api.passages.storage import StubPassageStorage
from tests.api.search.storage import StubDocumentSearchStorage
from tests.common_strategies import (
    document_strategy,
    label_strategy,
    passage_strategy,
)
from tests.engines.dev_vespa.stub_documents_search_engine import (
    StubDocumentSearchEngine,
)
from tests.engines.dev_vespa.stub_labels_search_engine import StubLabelSearchEngine
from tests.http import MockHandler
from tests.state import stub_state


def override_dependency[T](
    app: FastAPI,
    key: Callable[..., object],
    value: T,
) -> Generator[T]:
    app.dependency_overrides[key] = lambda: value
    try:
        yield value
    finally:
        del app.dependency_overrides[key]


@pytest.fixture(scope="function")
def settings() -> Settings:
    return Settings(
        vespa_endpoint=AnyHttpUrl("http://localhost:8080"),
        vespa_read_token="test-read-token",  # nosec B106
    )


@pytest.fixture(scope="function")
def handler() -> MockHandler:
    return MockHandler()

@pytest.fixture(scope="function")
async def http_client(handler: MockHandler) -> AsyncGenerator[httpx2.AsyncClient, None]:
    transport = httpx2.MockTransport(handler=handler.handle)
    async with httpx2.AsyncClient(transport=transport) as client:
        yield client

@pytest.fixture(scope="function")
async def live_http_client() -> AsyncGenerator[httpx2.AsyncClient, None]:
    """A real (unmocked) client, for tests that hit a live Vespa instance."""
    async with httpx2.AsyncClient() as client:
        yield client

@pytest.fixture(scope="function")
async def state(http_client: httpx2.AsyncClient) -> AsyncGenerator[State, None]:
    """App state wired to stub engines and `http_client`, instead of the network."""
    async with stub_state(httpx=http_client) as state:
        yield state


@pytest.fixture(scope="function")
def labels(state: State) -> StubLabelSearchEngine:
    """The label engine behind the taxonomy, as the stub it is under test."""
    return cast(StubLabelSearchEngine, state.labels)


@pytest.fixture(scope="function")
def documents(state: State) -> StubDocumentSearchEngine:
    """The document engine behind the taxonomy, as the stub it is under test."""
    return cast(StubDocumentSearchEngine, state.documents)


@pytest.fixture(scope="function")
def document_metadata(state: State) -> StubDocumentMetadataStorage:
    """The storage behind the document graph, as the stub it is under test."""
    return cast(StubDocumentMetadataStorage, state.document_metadata)


@pytest.fixture(scope="function")
def document_search(state: State) -> StubDocumentSearchStorage:
    """The storage behind document search, as the stub it is under test."""
    return cast(StubDocumentSearchStorage, state.document_search)


@pytest.fixture(scope="function")
def passage_storage(state: State) -> StubPassageStorage:
    """The storage behind passage search, as the stub it is under test."""
    return cast(StubPassageStorage, state.passage_storage)


@pytest.fixture(scope="function")
def app(state: State) -> FastAPI:
    """
    An app of its own, over `state`.

    `api.main.app` is built once at import and its `app.state` lives for the
    whole process, so a client left there by one test's lifespan is still there
    - closed - for the next. Building one per test keeps that state per test.
    """

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
        app.state.deps = state
        yield

    return create_app(lifespan=lifespan)


@pytest.fixture(scope="function")
def test_client(app: FastAPI) -> Generator[TestClient, None]:
    """
    A client that has entered the app's lifespan.

    The lifespan runs before any request, so `dependency_overrides` cannot
    reach what it builds. Entering it here makes that the default, rather than
    something each test has to remember.
    """
    with TestClient(app=app, base_url="http://localhost") as client:
        yield client


@pytest.fixture(scope="function")
async def mcp(state: State) -> AsyncGenerator[Client, None]:
    """An in-memory client for the search MCP, over `state`."""
    async with Client(build_server(lifespan=lambda _: nullcontext(state))) as client:
        yield client


@pytest.fixture(scope="function")
def stub_engine(app: FastAPI) -> Generator[StubDocumentSearchEngine]:
    yield from override_dependency(
        app=app,
        key=documents_engine,
        value=StubDocumentSearchEngine(),
    )


@pytest.fixture(scope="function")
def mock_aws_creds():
    """Mocked AWS Credentials for moto."""
    os.environ["AWS_ACCESS_KEY_ID"] = "test"  # nosec B105
    os.environ["AWS_SECRET_ACCESS_KEY"] = "test"  # nosec B105
    os.environ["AWS_SECURITY_TOKEN"] = "test"  # nosec B105
    os.environ["AWS_SESSION_TOKEN"] = "test"  # nosec B105


@pytest.fixture
def s3_client(mock_aws_creds):
    """Fixture providing a mocked S3 client using moto."""
    with mock_aws():
        yield boto3.client("s3", region_name="eu-west-1")


@pytest.fixture
def ssm_client(mock_aws_creds):
    """Fixture providing a mocked SSM client using moto."""
    with mock_aws():
        yield boto3.client("ssm", region_name="eu-west-1")


_test_data_cache = {}


def _generate_items(strategy, count: int) -> list[Primitive]:
    """Generate a specific number of items using a Hypothesis strategy."""
    return find(
        st.lists(strategy(), min_size=count, max_size=count),
        lambda _: True,
    )


@pytest.fixture(scope="session")
def _generate_test_data() -> dict[str, list[Primitive]]:
    """Generate default test data once per test session (7 items each)."""

    n_test_items = 7

    if "documents" not in _test_data_cache:
        _test_data_cache["documents"] = _generate_items(document_strategy, n_test_items)
    if "passages" not in _test_data_cache:
        _test_data_cache["passages"] = _generate_items(passage_strategy, n_test_items)
    if "labels" not in _test_data_cache:
        _test_data_cache["labels"] = _generate_items(label_strategy, n_test_items)
    return _test_data_cache


@pytest.fixture
def test_documents(_generate_test_data):
    """Generate a list of Document objects for testing using strategies (default: 7 items)."""
    return _test_data_cache["documents"]


@pytest.fixture
def test_passages(_generate_test_data):
    """Generate a list of Passage objects for testing using strategies (default: 7 items)."""
    return _test_data_cache["passages"]


@pytest.fixture
def test_labels(_generate_test_data):
    """Generate a list of Label objects for testing using strategies (default: 7 items)."""
    return _test_data_cache["labels"]


# Parametrizable fixtures for generating specific numbers of items
@pytest.fixture
def generate_documents():
    """
    Factory fixture to generate a specific number of documents.

    Usage:
        def test_something(generate_documents):
            docs = generate_documents(100)  # Generate 100 documents
    """

    def _generate(count: int):
        return _generate_items(document_strategy, count)

    return _generate


@pytest.fixture
def generate_passages():
    """
    Factory fixture to generate a specific number of passages.

    Usage:
        def test_something(generate_passages):
            passages = generate_passages(100)  # Generate 100 passages
    """

    def _generate(count: int):
        return _generate_items(passage_strategy, count)

    return _generate


@pytest.fixture
def generate_labels():
    """
    Factory fixture to generate a specific number of labels.

    Usage:
        def test_something(generate_labels):
            labels = generate_labels(100)  # Generate 100 labels
    """

    def _generate(count: int):
        return _generate_items(label_strategy, count)

    return _generate


@pytest.fixture
def simple_test_case():
    """
    Create a simple TestCase for testing.

    :return: A TestCase instance with basic search parameters
    :rtype: TestCase
    """
    return RecallTestCase(
        search_terms="climate change",
        expected_result_ids=["pdhcqueu"],
        description="Test case for climate change search",
    )


@pytest.fixture
def another_test_case():
    """
    Create a different TestCase for testing comparisons.

    :return: A TestCase instance with different parameters than simple_test_case
    :rtype: TestCase
    """
    return RecallTestCase(
        search_terms="flood risk",
        expected_result_ids=["abcdwxyz"],
        description="Test case for flood risk search",
    )


@pytest.fixture
def simple_test_result(simple_test_case, test_labels):
    """
    Create a simple TestResult for testing.

    Uses a fixed search engine ID and test labels for consistent test behavior.

    :param simple_test_case: A simple test case fixture
    :type simple_test_case: TestCase
    :param test_labels: List of test label objects
    :type test_labels: list[Label]
    :return: A TestResult instance
    :rtype: TestResult[Label]
    """
    # Create a deterministic engine ID for testing
    engine_id = generate_id("JSONLabelSearchEngine")

    return TestResult(
        test_case=simple_test_case,
        status="passed",
        search_engine_id=engine_id,
        search_results=test_labels[:3],  # Use first 3 labels
    )
