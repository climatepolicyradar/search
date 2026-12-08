"""
Tests for the search MCP's tools, through FastMCP's in-memory client.

The engines are mocked: these pin down what each tool sends to its engine and
what reaches the model, not search quality.
"""

import asyncio
import logging
from collections.abc import Iterator
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from api.mcp.middleware import FILTER_ARGS
from api.mcp.server import build_server
from search.engines import ListResponse
from search.label import LabelSearchResult
from tests.api.mcp.test_models import make_document
from tests.state import stub_state

SEARCH_TOOLS = {
    "search_documents",
    "search_passages",
    "get_document",
    "search_topics",
    "get_passage",
}
EXPECTED_TOOLS = SEARCH_TOOLS | {"send_feedback"}


@pytest.fixture
def document_engine() -> Iterator[MagicMock]:
    with patch("api.mcp.server.DevVespaDocumentSearchEngine") as engine_cls:
        engine = MagicMock()
        engine.asearch = AsyncMock(
            return_value=ListResponse(
                results=[make_document()], total_size=1, next_page_token=None
            )
        )
        engine.aget = AsyncMock(return_value=make_document())
        engine_cls.return_value = engine
        yield engine


@pytest.fixture
def label_engine() -> Iterator[MagicMock]:
    with patch("api.mcp.server.DevVespaLabelSearchEngine") as engine_cls:
        engine = MagicMock()
        topic = LabelSearchResult(
            id="concept::Q1343",
            type="concept",
            value="adaptation finance",
            alternative_labels=["climate adaptation funding"],
        )
        engine.asearch = AsyncMock(
            return_value=ListResponse(
                results=[topic], total_size=1, next_page_token=None
            )
        )
        engine_cls.return_value = engine
        yield engine


def server():
    """The MCP with a stand-in client. The engines are mocked, so it's never used."""
    return build_server(lifespan=lambda _: stub_state(httpx=MagicMock()))


def call(tool: str, arguments: dict):
    async def run():
        async with Client(server()) as client:
            return await client.call_tool(tool, arguments)

    return asyncio.run(run())


def list_tools():
    async def run():
        async with Client(server()) as client:
            return await client.list_tools()

    return asyncio.run(run())


def test_exposes_exactly_the_expected_tools():
    # Tool names are a contract with every connected client: renaming one
    # should be a deliberate change to this test.
    assert {tool.name for tool in list_tools()} == EXPECTED_TOOLS


def test_every_search_tool_is_read_only():
    for tool in list_tools():
        if tool.name in SEARCH_TOOLS:
            assert tool.annotations is not None
            assert tool.annotations.read_only_hint is True


def test_send_feedback_is_not_read_only_so_clients_ask_first():
    (tool,) = [tool for tool in list_tools() if tool.name == "send_feedback"]
    assert tool.annotations is not None
    assert tool.annotations.read_only_hint is False
    assert tool.annotations.destructive_hint is False


def test_feedback_tool_filter_lists_every_search_tool():
    (tool,) = [tool for tool in list_tools() if tool.name == "send_feedback"]
    (choices,) = [
        option["enum"]
        for option in tool.input_schema["properties"]["tool"]["anyOf"]
        if "enum" in option
    ]
    assert set(choices) == SEARCH_TOOLS


def test_call_log_filter_fields_match_the_search_tools_filters():
    # FILTER_ARGS is a hand-kept list, so a new filter would otherwise never
    # reach the mcp_filters log field.
    not_filters = {"query", "limit", "page"}
    filters = {
        name
        for tool in list_tools()
        if tool.name in {"search_documents", "search_passages"}
        for name in tool.input_schema["properties"]
        if name not in not_filters
    }
    assert filters == set(FILTER_ARGS)


def test_shared_client_is_injected_not_an_argument_for_the_model():
    for tool in list_tools():
        assert "httpx" not in tool.input_schema["properties"]


def test_get_document_returns_one_hit(document_engine: MagicMock):
    result = call("get_document", {"document_id": "CCLW.document.1.0"})

    assert result.structured_content is not None
    assert result.structured_content["id"] == "CCLW.document.1.0"
    assert result.structured_content["is_principal"] is False


def test_missing_document_raises(document_engine: MagicMock):
    document_engine.aget.return_value = None

    with pytest.raises(ToolError, match="No document with id") as exc:
        call("get_document", {"document_id": "missing"})

    assert "search_documents" in str(exc.value)


def test_search_topics_searches_concept_labels(label_engine: MagicMock):
    result = call("search_topics", {"query": "adaptation finance"})

    assert label_engine.asearch.await_args.kwargs["label_type"] == "concept"
    assert result.structured_content is not None
    (hit,) = result.structured_content["results"]
    assert hit == {
        "id": "concept::Q1343",
        "name": "adaptation finance",
        "alternative_names": ["climate adaptation funding"],
    }


def test_call_log_records_successes_without_caplog_lowering_the_level():
    # caplog.at_level would hide this: the logger must be at INFO on its own,
    # or every Success line is dropped in the running service.
    server()

    assert logging.getLogger("api.mcp.middleware").isEnabledFor(logging.INFO)


def test_search_passages_has_no_response_areas_filter():
    # Response areas are on a law's Principal, which passages can't see, so the
    # filter would quietly match almost nothing.
    tools = {tool.name: tool for tool in list_tools()}

    assert "response_areas" in tools["search_documents"].input_schema["properties"]
    assert "response_areas" not in tools["search_passages"].input_schema["properties"]


FEEDBACK_LOGGER = "api.mcp.server"
MIDDLEWARE_LOGGER = "api.mcp.middleware"


def feedback_records(caplog: pytest.LogCaptureFixture) -> list[logging.LogRecord]:
    return [
        record
        for record in caplog.records
        if record.name == FEEDBACK_LOGGER
        and record.getMessage().startswith("Feedback:")
    ]


def test_feedback_is_logged_with_its_fields(caplog: pytest.LogCaptureFixture):
    with caplog.at_level(logging.INFO, logger=FEEDBACK_LOGGER):
        result = call(
            "send_feedback",
            {
                "comment": "Missed the 2016 Climate Change Act",
                "search_query": "health in Kenya",
                "tool": "search_passages",
            },
        )

    assert result.structured_content == {
        "message": "Recorded for Climate Policy Radar. Thank you."
    }
    (record,) = feedback_records(caplog)
    assert record.levelno == logging.INFO
    assert vars(record)["mcp_feedback"] == "Missed the 2016 Climate Change Act"
    assert vars(record)["mcp_feedback_query"] == "health in Kenya"
    assert vars(record)["mcp_feedback_tool"] == "search_passages"


def test_feedback_without_a_query_or_tool_leaves_those_fields_out(
    caplog: pytest.LogCaptureFixture,
):
    # OpenTelemetry drops None attributes with a warning.
    with caplog.at_level(logging.INFO, logger=FEEDBACK_LOGGER):
        call("send_feedback", {"comment": "  Really useful, thanks  "})

    (record,) = feedback_records(caplog)
    assert vars(record)["mcp_feedback"] == "Really useful, thanks"
    assert "mcp_feedback_query" not in vars(record)
    assert "mcp_feedback_tool" not in vars(record)


@pytest.mark.parametrize(
    "arguments",
    [
        {"comment": ""},
        {"comment": "   "},
        {"comment": "x" * 2001},
        {"comment": "ok", "search_query": "x" * 2001},
        {"comment": "ok", "tool": "delete_everything"},
    ],
)
def test_bad_feedback_is_rejected(arguments: dict):
    with pytest.raises(ToolError):
        call("send_feedback", arguments)


def test_feedback_is_not_counted_as_a_search_in_the_call_log(
    caplog: pytest.LogCaptureFixture,
):
    with caplog.at_level(logging.INFO, logger=MIDDLEWARE_LOGGER):
        call(
            "send_feedback",
            {"comment": "Missed a law", "search_query": "health in Kenya"},
        )

    (record,) = [
        record for record in caplog.records if record.name == MIDDLEWARE_LOGGER
    ]
    assert vars(record)["mcp_tool"] == "send_feedback"
    assert "mcp_query" not in vars(record)
    assert "Missed a law" not in record.getMessage()
