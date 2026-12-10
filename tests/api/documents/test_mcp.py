import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from api.documents.models import DocumentMetadata, MentionedLabelLink
from api.documents.schemas import MCPDocument
from api.state import State
from search.engines import VespaError
from tests.api.documents.storage import StubDocumentMetadataStorage


async def _load_taxonomy(state: State) -> None:
    await state.taxonomy._refresh()


async def _get(mcp: Client, document_id: str) -> MCPDocument:
    result = await mcp.call_tool("get_document", {"document_id": document_id})
    return MCPDocument.model_validate(result.structured_content)


async def test_labels_are_split_into_geographies_regions_and_categories(
    document_metadata: StubDocumentMetadataStorage,
    state: State,
    mcp: Client,
) -> None:
    await _load_taxonomy(state)
    links = [
        MentionedLabelLink(id="subdivision::KE-01", relationship="geography"),
        MentionedLabelLink(id="country::KEN", relationship="geography"),
        MentionedLabelLink(id="region::SSF", relationship="geography"),
        MentionedLabelLink(id="category::Law", relationship="category"),
    ]
    document_metadata.add(DocumentMetadata(id="a", root_ids=["a"], type="document", title="An act", published_date=1577836800, labels=links))
    result = await _get(mcp, "a")
    assert result.geographies == ["Baringo", "Kenya"]
    assert result.regions == ["Sub-Saharan Africa"]
    assert result.published_date == "2020-01-01"
    assert result.categories == ["Law"]
    assert result.title == "An act"


async def test_a_country_linked_by_another_relationship_is_not_a_geography(
    document_metadata: StubDocumentMetadataStorage,
    state: State,
    mcp: Client,
) -> None:
    await _load_taxonomy(state)
    link = MentionedLabelLink(id="country::KEN", relationship="concept")
    document_metadata.add(DocumentMetadata(id="a", root_ids=["a"], type="document", labels=[link]))
    assert (await _get(mcp, "a")).geographies == []


async def test_a_principal_is_flagged(document_metadata: StubDocumentMetadataStorage, mcp: Client) -> None:
    document_metadata.add(DocumentMetadata(id="a", root_ids=["a"], type="principal"))
    assert (await _get(mcp, "a")).is_principal is True


async def test_a_version_is_not_flagged_as_a_principal(document_metadata: StubDocumentMetadataStorage, mcp: Client) -> None:
    document_metadata.add(DocumentMetadata(id="a", root_ids=["a"], type="document"))
    assert (await _get(mcp, "a")).is_principal is False


async def test_a_document_without_a_date_or_description_has_neither(document_metadata: StubDocumentMetadataStorage, mcp: Client) -> None:
    document_metadata.add(DocumentMetadata(id="a", root_ids=["a"], type="document"))
    result = await _get(mcp, "a")
    assert result.published_date is None
    assert result.description is None


async def test_a_missing_document_points_the_model_at_search(mcp: Client) -> None:
    with pytest.raises(ToolError, match="No document with id 'missing'") as error:
        await _get(mcp, "missing")
    assert "search_documents" in str(error.value)


async def test_a_vespa_failure_gets_a_fixed_message(document_metadata: StubDocumentMetadataStorage, mcp: Client) -> None:
    document_metadata.fail_with(VespaError("secret upstream detail", status_code=503))
    with pytest.raises(ToolError) as error:
        await _get(mcp, "a")
    assert "unavailable right now" in str(error.value)
    assert "secret" not in str(error.value)
