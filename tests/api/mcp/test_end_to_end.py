"""
A real tool call through the mounted app, over the stub `State`.

The tool tests use an in-memory client, so they can't catch the wiring between
the lifespan, the mounted MCP and the shared `State`, or the ranking the tools
search with.
"""

import json
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import cast

import httpx2
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.main import MCP_PATH, build_mcp, create_app
from api.passages.storage import DEFAULT_RANKING_PROFILE
from api.settings import settings
from tests.api.passages.storage import StubPassageStorage
from tests.state import stub_state


@pytest.fixture
def mcp_client(
    http_client: httpx2.AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> TestClient:
    monkeypatch.setattr(settings, "mcp_enabled", True)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        async with (
            stub_state(httpx=http_client) as state,
            build_mcp(app=app, state=state),
        ):
            app.state.deps = state
            yield

    return TestClient(create_app(lifespan=lifespan))


def call_tool(client: TestClient, tool: str, arguments: dict) -> dict:
    response = client.post(
        f"{MCP_PATH}/",
        json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": tool, "arguments": arguments},
        },
        headers={"Accept": "application/json, text/event-stream"},
    )
    assert response.status_code == 200, response.text
    # Streamable HTTP answers as server-sent events.
    (data,) = [
        line.removeprefix("data: ")
        for line in response.text.splitlines()
        if line.startswith("data: ")
    ]
    return json.loads(data)


def test_tool_call_reaches_the_shared_state_with_rest_ranking(mcp_client: TestClient) -> None:
    with mcp_client as client:
        message = call_tool(client, "search_passages", {"query": "adaptation"})
        storage = cast(StubPassageStorage, cast(FastAPI, client.app).state.deps.passage_storage)

    assert message["result"]["isError"] is False
    assert message["result"]["structuredContent"]["results"] == []
    assert [request.ranking_profile for request in storage.requests] == [DEFAULT_RANKING_PROFILE]
