from textwrap import dedent

from pydantic_evals import Dataset

from mcp_eval.nuggets import Nugget, Nuggets, Okay, Vital

dataset = Dataset[str, str, None](
    name="mcp",
    cases=[],
)


def contains_case(name: str, question: str, nuggets: list[Nugget]) -> None:
    dataset.add_case(
        name=name,
        inputs=dedent(question).strip(),
        evaluators=[Nuggets(nuggets)],
    )


contains_case(
    "uk canals",
    question=(
        """
        What do UK laws and policies say about canals and inland waterways?
        """
    ),
    nuggets=[
        Vital(
            name="Maritime Decarbonisation Strategy"
        ),
        Vital(
            name="Scottish National Adaptation Plan",
            aliases=["SNAP3"],
        ),
        Vital(
            name="NAP3",
            aliases=[
                "Third National Adaptation Programme",
                "National Adaptation Plan 3",
                "Third National Adaptation Plan",
            ],
        ),
        Okay(
            name="Flood and Water Management Act"
        ),
        Okay(
            name="Well-Adapted UK",
            aliases=["Well Adapted UK"],
        ),
        Okay(
            name="Environmental Improvement Plan 2023"
        ),
    ],
)
