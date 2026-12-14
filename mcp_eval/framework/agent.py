from pydantic_ai import Agent
from pydantic_ai.messages import ModelMessagesTypeAdapter
from pydantic_ai.models.bedrock import BedrockConverseModel
from pydantic_ai.providers.bedrock import BedrockProvider
from pydantic_evals import increment_eval_metric, set_eval_attribute

from mcp_eval.framework.mcp import create_toolset


def bedrock_model(name: str) -> BedrockConverseModel:
    return BedrockConverseModel(
        provider=BedrockProvider(region_name="eu-west-1"),
        model_name=name,
    )


async def ask(question: str, url: str | None) -> str:
    async with create_toolset(url) as toolset:
        agent = Agent(bedrock_model("eu.anthropic.claude-sonnet-5-5"), toolsets=[toolset])
        result = await agent.run(question)

        if (usage := result.usage).cost is None:
            raise LookupError("genai-prices has no price for the agent's model")

        increment_eval_metric("cost_usd", float(usage.cost))
        increment_eval_metric("input_tokens", usage.input_tokens)
        increment_eval_metric("output_tokens", usage.output_tokens)
        increment_eval_metric("tool_calls", usage.tool_calls)

        set_eval_attribute(
            "messages",
            ModelMessagesTypeAdapter.dump_python(
                result.all_messages(),
                mode="json"
            ),
        )
        return result.output
