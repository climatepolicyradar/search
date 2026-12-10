from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager, nullcontext

from pydantic_ai.mcp import MCPToolset


@asynccontextmanager
async def create_toolset(url: str | None) -> AsyncGenerator[MCPToolset[object]]:
    """Connect to either an external (url) or in process (no URL) search MCP"""
    if url:
        yield MCPToolset(
            f"{url}/search/mcp",
            include_instructions=True
        )
    else:
        from api.mcp.server import build_server
        from api.state import State

        async with State.create() as state:
            yield MCPToolset(
                client=build_server(lifespan=lambda _: nullcontext(state)),
                include_instructions=True,
            )
