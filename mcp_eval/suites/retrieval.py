from textwrap import dedent

from pydantic_evals import Dataset

from mcp_eval.evaluators.nuggets import Importance, Nugget, Nuggets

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
        Nugget(
            name="Maritime Decarbonisation Strategy",
            importance=Importance.vital,
        ),
        Nugget(
            name="Scottish National Adaptation Plan",
            importance=Importance.vital,
            aliases=["SNAP3"],
        ),
        Nugget(
            name="NAP3",
            importance=Importance.vital,
            aliases=[
                "Third National Adaptation Programme",
                "National Adaptation Plan 3",
                "Third National Adaptation Plan",
            ],
        ),
        Nugget(
            name="Flood and Water Management Act",
            importance=Importance.okay,
        ),
        Nugget(
            name="Well-Adapted UK",
            importance=Importance.okay,
            aliases=["Well Adapted UK"],
        ),
        Nugget(
            name="Environmental Improvement Plan 2023",
            importance=Importance.okay,
        ),
    ],
)


contains_case(
    "enhanced rock weathering",
    question=(
        """
        What do climate policies around the world say about enhanced rock weathering?
        """
    ),
    nuggets=[
        Nugget(
            importance=Importance.vital,
            name="Seventh Carbon Budget",
            aliases=["7th Carbon Budget"],
        ),
        Nugget(
            importance=Importance.vital,
            name="Research and Innovation Framework",
        ),
        Nugget(
            importance=Importance.vital,
            name="Carbon Budget and Growth Delivery Plan",
        ),
        Nugget(
            importance=Importance.vital,
            name="Net Zero Growth Plan",
            aliases=["Powering Up Britain"],
        ),
        Nugget(
            importance=Importance.vital,
            name="Carbon Budget Delivery Plan",
        ),
        Nugget(
            importance=Importance.vital,
            name="New Zealand's Greenhouse Gas Inventory",
            aliases=["National Inventory Report", "National Inventory Document"],
        ),
        Nugget(
            importance=Importance.vital,
            name="China's first Biennial Transparency Report",
            aliases=["China's Biennial Transparency Report", "China's BTR", "China BTR"],
        ),
        Nugget(
            importance=Importance.okay,
            name="Doctrine to Achieve Carbon Neutrality",
            aliases=["Carbon Neutrality Until 2060", "Carbon Neutrality by 2060"],
        ),
        Nugget(
            importance=Importance.okay,
            name="Swiss Long-Term Climate Strategy",
            aliases=["Switzerland's Long-Term Climate Strategy", "Switzerland's long-term strategy"],
        ),
        Nugget(
            importance=Importance.okay,
            name="Mid-Century Strategy",
        ),
        Nugget(
            importance=Importance.okay,
            name="New York State Climate Action Scoping Plan",
            aliases=["New York's Scoping Plan", "New York Scoping Plan"],
        ),
        Nugget(
            importance=Importance.okay,
            name="Carbon Management Strategy",
            aliases=["Capturing the Opportunity"],
        ),
        Nugget(
            importance=Importance.okay,
            name="Canada's 2035 NDC",
            aliases=["Canada's NDC", "NDC 3.0", "third Nationally Determined Contribution"],
        ),
        Nugget(
            importance=Importance.okay,
            name="Clean Growth Strategy",
        ),
        Nugget(
            importance=Importance.okay,
            name="Net Zero Strategy",
            aliases=["Build Back Greener"],
        ),
        Nugget(
            importance=Importance.okay,
            name="Sixth Carbon Budget",
        ),
        Nugget(
            importance=Importance.okay,
            name="GGR Business Model",
            aliases=["Greenhouse Gas Removals Business Model"],
        ),
    ],
)
