from pydantic_ai import Agent
from pydantic_ai.models.bedrock import BedrockConverseModel
from pydantic_ai.providers.bedrock import BedrockProvider

from mcp_eval.mcp import create_toolset


def bedrock_model(name: str) -> BedrockConverseModel:
    return BedrockConverseModel(
        name,
        provider=BedrockProvider(region_name="eu-west-1"),
    )


async def ask(question: str, url: str | None) -> str:
    async with create_toolset(url) as toolset:
        agent = Agent(bedrock_model("eu.anthropic.claude-sonnet-5-5"), toolsets=[toolset])
        result = await agent.run(question)
        return result.output
