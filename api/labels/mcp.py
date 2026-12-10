from typing import Annotated

from fastmcp.tools import tool
from pydantic import Field

from api.labels.deps import LabelServiceDep
from api.mcp import descriptions
from api.mcp.models import TopicHit, TopicResults
from api.mcp.tools import DEFAULT_LIMIT, READ_ONLY, Limit, SearchQuery
from api.taxonomy.deps import TaxonomyServiceDep
from search.engines import Pagination
from search.engines.vespa_query.filters import FieldFilter, Filter


@tool(description=descriptions.SEARCH_TOPICS, annotations=READ_ONLY)
async def search_topics(
    service: LabelServiceDep,
    taxonomy: TaxonomyServiceDep,
    query: Annotated[SearchQuery, Field(description=descriptions.TOPIC_QUERY)],
    limit: Annotated[Limit, Field(description=descriptions.TOPIC_LIMIT)] = DEFAULT_LIMIT,
) -> TopicResults:
    tagged = taxonomy.tagged_topics()
    if not tagged:
        return TopicResults(results=[])
    results = await service.search(
        pagination=Pagination(page_token=1, page_size=limit),
        label_type="concept",
        filters=Filter(
            op="or",
            filters=[FieldFilter(field="id", op="contains", value=topic) for topic in sorted(tagged)],
        ),
        query=query,
    )
    return TopicResults(results=[TopicHit.from_label(label) for label in results.results])
