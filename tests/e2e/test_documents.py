"""
E2E tests for `GET /search/documents:search` over a local Vespa.

Run with: uv run pytest tests/e2e/test_documents.py
"""

from datetime import datetime
from typing import Literal

import pytest
from fastapi.testclient import TestClient

from api.models import SearchResponse
from api.search.schemas import SearchResult
from search.bolding import bolding_to_labels
from search.engines.dev_vespa import AttributesCondition, FieldFilter, Filter
from tests.e2e.feeder import CandidateLabelLink, CandidateSearchResult, VespaFeeder
from tests.e2e.vespa import rule_cases


def _search(
    client: TestClient,
    query: str | None = None,
    filters: Filter | None = None,
    order_by: str = "relevance desc",
    msm: float = 0.0,
    bolding: bool = False,
) -> SearchResponse[SearchResult]:
    params: dict[str, str | float | bool] = {
        "order_by": order_by,
        "bolding": bolding,
        "page_size": 50,
        "msm": msm,
    }
    if query is not None:
        params["query"] = query
    if filters is not None:
        params["filters"] = filters.model_dump_json()
    response = client.get("/search/documents:search", params=params)
    response.raise_for_status()
    return SearchResponse[SearchResult].model_validate(response.json())


def _ids(
    client: TestClient,
    query: str | None = None,
    filters: Filter | None = None,
    order_by: str = "relevance desc",
    msm: float = 0.0,
) -> set[str]:
    response = _search(
        client=client,
        query=query,
        filters=filters,
        order_by=order_by,
        msm=msm,
    )
    return {result.id for result in response.results}


def _titles(client: TestClient, order_by: str) -> list[str | None]:
    return [result.title for result in _search(client=client, order_by=order_by).results]


def _epoch(iso: str) -> int:
    return int(datetime.fromisoformat(iso).timestamp())


def _only(*ids: str) -> Filter:
    return Filter(
        op="or",
        filters=[FieldFilter(field="id", op="contains", value=doc_id) for doc_id in ids],
    )


def _published(op: Literal["eq", "not_eq", "lt", "lte", "gt", "gte"], iso: str) -> Filter:
    condition = AttributesCondition(
        field="attributes.published_date",
        key="published_date",
        value=iso,
        op=op,
    )
    return Filter(op="and", filters=[condition])


_YEAR_BOUNDARIES = [
    CandidateSearchResult(
        id="before",
        published_date=_epoch("2019-12-31T23:59:59Z"),
    ),
    CandidateSearchResult(
        id="start",
        published_date=_epoch("2020-01-01T00:00:00Z"),
    ),
    CandidateSearchResult(
        id="end",
        published_date=_epoch("2020-12-31T23:59:59Z"),
    ),
    CandidateSearchResult(
        id="after",
        published_date=_epoch("2021-01-01T00:00:00Z"),
    ),
]


def test_published_before_a_year(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_YEAR_BOUNDARIES)
    filters = _published("lt", "2020-01-01T00:00:00Z")
    assert _ids(test_client, filters=filters) == {"before"}


def test_published_up_to_the_end_of_a_year(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_YEAR_BOUNDARIES)
    filters = _published("lte", "2020-12-31T23:59:59Z")
    assert _ids(test_client, filters=filters) == {"before", "start", "end"}


def test_published_after_a_year(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_YEAR_BOUNDARIES)
    filters = _published("gt", "2020-12-31T23:59:59Z")
    assert _ids(test_client, filters=filters) == {"after"}


def test_published_from_the_start_of_a_year(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_YEAR_BOUNDARIES)
    filters = _published("gte", "2020-01-01T00:00:00Z")
    assert _ids(test_client, filters=filters) == {"start", "end", "after"}


def test_published_on_an_exact_timestamp(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_YEAR_BOUNDARIES)
    filters = _published("eq", "2020-12-31T23:59:59Z")
    assert _ids(test_client, filters=filters) == {"end"}


def test_published_on_any_other_timestamp(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_YEAR_BOUNDARIES)
    filters = _published("not_eq", "2020-01-01T00:00:00Z")
    assert _ids(test_client, filters=filters) == {"before", "end", "after"}


def test_published_within_an_inclusive_range(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_YEAR_BOUNDARIES)
    filters = Filter(
        op="and",
        filters=[
            _published("gte", "2020-01-01T00:00:00Z"),
            _published("lte", "2020-12-31T23:59:59Z"),
        ],
    )
    assert _ids(test_client, filters=filters) == {"start", "end"}


def test_an_or_of_ids_selects_exactly_those_documents(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*[CandidateSearchResult(id=f"doc-{n}") for n in range(9)])
    wanted = [f"doc-{n}" for n in range(8)]
    assert _ids(test_client, filters=_only(*wanted)) == set(wanted)


_LABELLED = [
    CandidateSearchResult(
        id="romania",
        labels=[CandidateLabelLink(id="geography::ROU", relationship="geography")],
    ),
    CandidateSearchResult(
        id="france",
        labels=[CandidateLabelLink(id="geography::FRA", relationship="geography")],
    ),
    CandidateSearchResult(
        id="law",
        labels=[CandidateLabelLink(id="category::Law", relationship="category")],
    ),
    CandidateSearchResult(
        id="unlabelled",
    ),
]


def _label_filter(field: str, op: Literal["contains", "not_contains"], value: str) -> Filter:
    return Filter(
        op="and",
        filters=[FieldFilter(field=field, op=op, value=value)],
    )


def test_a_label_filter_returns_only_documents_with_that_label(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_LABELLED)
    filters = _label_filter("labels.value.id", "contains", "geography::ROU")
    assert _ids(test_client, filters=filters) == {"romania"}


def test_excluding_a_label_returns_every_other_document(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_LABELLED)
    filters = _label_filter("labels.value.id", "not_contains", "geography::ROU")
    assert _ids(test_client, filters=filters) == {"france", "law", "unlabelled"}


def test_a_label_type_filter_matches_any_label_of_that_type(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_LABELLED)
    filters = _label_filter("labels.value.type", "contains", "geography")
    assert _ids(test_client, filters=filters) == {"romania", "france"}


def test_excluding_a_label_type_returns_every_other_document(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_LABELLED)
    filters = _label_filter("labels.value.type", "not_contains", "geography")
    assert _ids(test_client, filters=filters) == {"law", "unlabelled"}


def test_a_geography_alias_finds_the_geography(test_client: TestClient, feeder: VespaFeeder) -> None:
    uk = CandidateSearchResult(
        id="uk",
        title="Climate policy",
        geography_names=["United Kingdom"],
    )
    us = CandidateSearchResult(
        title="Climate policy",
        geography_names=["United States"],
    )
    feeder.candidate_search_result(uk, us)
    assert _ids(test_client, query="UK") == {"uk"}


def _geographies(**geography_names: str) -> list[CandidateSearchResult]:
    return [
        CandidateSearchResult(
            id=doc_id,
            title="Climate policy",
            geography_names=[name],
        )
        for doc_id, name in geography_names.items()
    ]


def test_an_accented_geography_is_found_by_its_accented_name(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_geographies(turkiye="Türkiye", france="France"))
    assert _ids(test_client, query="Türkiye") == {"turkiye"}


@pytest.mark.xfail(strict=True, reason="Broken by Tom in #810 and #811")
def test_an_accented_geography_is_found_without_the_accent(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_geographies(turkiye="Türkiye", france="France"))
    assert _ids(test_client, query="turkiye") == {"turkiye"}


def test_a_multi_word_geography_alias_finds_the_geography(test_client: TestClient, feeder: VespaFeeder) -> None:
    """Lucene synonyms can't map multi-word aliases on either side of the index (FUS-423)."""
    feeder.candidate_search_result(*_geographies(czechia="Czechia", cabo_verde="Cabo Verde"))
    hits = [_ids(test_client, query=query) for query in ("czech republic", "cape verde")]
    assert hits == [{"czechia"}, {"cabo_verde"}]


@pytest.mark.xfail(strict=True, reason="Broken by Tom in #810 and #811")
def test_an_alias_finds_an_accented_geography(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_geographies(ivory_coast="Côte d'Ivoire", france="France"))
    assert _ids(test_client, query="ivory coast") == {"ivory_coast"}


@pytest.mark.xfail(strict=True, reason="Broken by Tom in #810 and #811")
def test_an_alias_finds_a_geography_whose_name_has_a_stop_word(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_geographies(south_korea="Korea, Republic of", france="France"))
    assert _ids(test_client, query="south korea") == {"south_korea"}


def test_no_rewrite_rule_bypasses_a_filter(test_client: TestClient, feeder: VespaFeeder) -> None:
    """A rule's production must never return a document outside the filter (FUS-588)."""
    cases = rule_cases("documents.sr")
    for case_id, _, rewrite_text in cases:
        inside = CandidateSearchResult(
            id=f"inside-{case_id}",
            title="mangrove restoration protects coastlines",
        )
        outside = CandidateSearchResult(
            id=f"outside-{case_id}",
            title=rewrite_text,
        )
        feeder.candidate_search_result(inside, outside)

    leaks = [query for case_id, query, _ in cases if _ids(test_client, query=query, filters=_only(f"inside-{case_id}"))]
    assert leaks == []


def test_every_rewrite_rule_highlights_what_it_matched(test_client: TestClient, feeder: VespaFeeder) -> None:
    """A title and description matched through a rule's production highlight every word of it (FUS-847)."""
    cases = [case for case in rule_cases("documents.sr") if case[1] != "nz"]
    for case_id, _, rewrite_text in cases:
        feeder.candidate_search_result(
            CandidateSearchResult(
                id=case_id,
                title=rewrite_text,
                description=rewrite_text,
            )
        )

    unhighlighted: list[str] = []
    for case_id, query, rewrite_text in cases:
        highlighted = " ".join(f"<hi>{word}</hi>" for word in rewrite_text.split())
        results = _search(test_client, query=query, filters=_only(case_id), bolding=True).results
        if [(result.title, result.description) for result in results] != [(highlighted, highlighted)]:
            unhighlighted.append(query)
    assert unhighlighted == []


@pytest.mark.xfail(strict=True, reason="Broken by Tom in #811")
def test_the_nz_rule_highlights_net_zero(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(
        CandidateSearchResult(
            title="net zero",
            description="net zero",
        )
    )
    results = _search(test_client, query="nz", bolding=True).results
    assert [(result.title, result.description) for result in results] == [("<hi>net</hi> <hi>zero</hi>", "<hi>net</hi> <hi>zero</hi>")]


def test_titles_are_stemmed_with_kstem(test_client: TestClient, feeder: VespaFeeder) -> None:
    """KStem reduces "adapting" and "settlements", but must not reduce "informal" to "inform"."""
    feeder.candidate_search_result(
        CandidateSearchResult(
            id="doc",
            title="Adapting informal settlements is beautiful",
        )
    )
    hits = [_ids(test_client, query=query) for query in ("adapt", "settlement", "inform")]
    assert hits == [{"doc"}, {"doc"}, set()]


@pytest.mark.xfail(strict=True, reason="The index profiles keep possessives as part of the word; fixing it needs a reindex")
def test_a_possessive_finds_the_bare_word(test_client: TestClient, feeder: VespaFeeder) -> None:
    doc = CandidateSearchResult(title="Kenya NDC implementation plan")
    feeder.candidate_search_result(doc)
    assert _ids(test_client, query="NDC's") == {doc.id}


def test_a_closed_compound_finds_the_open_one(test_client: TestClient, feeder: VespaFeeder) -> None:
    doc = CandidateSearchResult(title="Coal phase out plan")
    feeder.candidate_search_result(doc)
    assert _ids(test_client, query="phaseout") == {doc.id}


def test_acronyms_expand_to_their_long_forms(test_client: TestClient, feeder: VespaFeeder) -> None:
    long_forms = CandidateSearchResult(
        id="long",
        title="Financial Conduct Authority rules on Task Force on Climate-related Financial Disclosures",
    )
    unrelated = CandidateSearchResult(
        title="Unrelated environmental policy",
    )
    feeder.candidate_search_result(long_forms, unrelated)
    assert _ids(test_client, query="fca rules tcfd") == {"long"}


def test_an_acronym_with_an_ordinal_matches_the_bare_acronym(test_client: TestClient, feeder: VespaFeeder) -> None:
    """UNFCCC titles say "BTR1", "NDC1", "NC3"; searching "BTR" must still find them (FUS-326)."""
    report = CandidateSearchResult(
        id="btr",
        title="Colombia Biennial Transparency Report. BTR1",
    )
    unrelated = CandidateSearchResult(
        title="Unrelated environmental policy",
    )
    feeder.candidate_search_result(report, unrelated)
    hits = [_ids(test_client, query=query) for query in ("BTR", "BTR1")]
    assert hits == [{"btr"}, {"btr"}]


def test_splitting_co2_is_one_way(test_client: TestClient, feeder: VespaFeeder) -> None:
    """A "CO2" title is also indexed as "co", so "CO" over-matches by design, but "CO2" stays exact."""
    co2 = CandidateSearchResult(
        id="co2",
        title="CO2 capture and storage strategy",
    )
    co = CandidateSearchResult(
        id="co",
        title="Carbon monoxide CO exposure limits",
    )
    feeder.candidate_search_result(co2, co)
    hits = [_ids(test_client, query=query) for query in ("CO2", "CO")]
    assert hits == [{"co2"}, {"co2", "co"}]


_TITLED = [
    CandidateSearchResult(
        title="Zebra memo",
    ),
    CandidateSearchResult(
        title="Apple brief",
    ),
    CandidateSearchResult(
        title="Magpie brief",
    ),
    CandidateSearchResult(
        title="Fig brief",
    ),
    CandidateSearchResult(
    ),
]

_DATED = [
    CandidateSearchResult(
        id="old",
        title="Old",
        published_date=_epoch("2020-01-01T00:00:00Z"),
    ),
    CandidateSearchResult(
        id="new",
        title="New",
        published_date=_epoch("2024-06-01T12:00:00Z"),
    ),
    CandidateSearchResult(
        title="Oldest",
        published_date=_epoch("2010-01-01T00:00:00Z"),
    ),
    CandidateSearchResult(
        title="Newest",
        published_date=_epoch("2026-06-01T12:00:00Z"),
    ),
    CandidateSearchResult(
        title="Undated",
    ),
]


def test_title_ascending_puts_untitled_documents_last(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_TITLED)
    titles = _titles(test_client, order_by="title asc")
    assert titles == ["Apple brief", "Fig brief", "Magpie brief", "Zebra memo", None]


def test_title_descending_puts_untitled_documents_last(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_TITLED)
    titles = _titles(test_client, order_by="title desc")
    assert titles == ["Zebra memo", "Magpie brief", "Fig brief", "Apple brief", None]


def test_newest_first_puts_undated_documents_last(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_DATED)
    titles = _titles(test_client, order_by="attributes.published_date desc")
    assert titles == ["Newest", "New", "Old", "Oldest", "Undated"]


def test_oldest_first_puts_undated_documents_last(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_DATED)
    titles = _titles(test_client, order_by="attributes.published_date asc")
    assert titles == ["Oldest", "Old", "New", "Newest", "Undated"]


def test_a_topic_filter_promotes_the_document_that_mentions_it_most(test_client: TestClient, feeder: VespaFeeder) -> None:
    """The text is identical, so only the mention counts can separate them."""
    topic = "concept::Q1343"
    light = CandidateSearchResult(
        id="light",
        title="Climate finance",
        description="climate finance",
        labels=[CandidateLabelLink(id=topic, relationship="concept")],
        concept_counts={topic: 1},
    )
    heavy = CandidateSearchResult(
        id="heavy",
        title="Climate finance",
        description="climate finance",
        labels=[CandidateLabelLink(id=topic, relationship="concept")],
        concept_counts={topic: 200},
    )
    feeder.candidate_search_result(light, heavy)
    filters = Filter(
        op="and",
        filters=[FieldFilter(field="labels.value.id", op="contains", value=topic)],
    )
    results = _search(test_client, query="climate finance", filters=filters).results
    assert [result.id for result in results] == ["heavy", "light"]


def test_a_quoted_phrase_matches_title_and_description_in_order(test_client: TestClient, feeder: VespaFeeder) -> None:
    in_title = CandidateSearchResult(
        id="title",
        title="A just transition framework for coal regions",
    )
    in_description = CandidateSearchResult(
        id="description",
        title="National energy plan",
        description="The plan is built on a just transition.",
    )
    reordered = CandidateSearchResult(
        title="A transition that is just and fair",
    )
    feeder.candidate_search_result(in_title, in_description, reordered)
    assert _ids(test_client, query='"just transition"') == {"title", "description"}


def test_a_quoted_word_is_bolded_only_where_it_occurs_literally(test_client: TestClient, feeder: VespaFeeder) -> None:
    """Vespa's highlighter bolds longer words a term prefixes, unless services.xml turns that off."""
    feeder.candidate_search_result(
        CandidateSearchResult(
            title="Forest and forestry strategy",
            description="Protecting forests and the forest sector.",
        )
    )
    result = _search(test_client, query='"forest"', bolding=True).results[0]
    assert [result.title, result.description] == [
        "<hi>Forest</hi> and forestry strategy",
        "Protecting forests and the <hi>forest</hi> sector.",
    ]


def test_an_unquoted_word_bolds_its_stemmed_forms(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(
        CandidateSearchResult(
            title="Forest strategy",
            description="Protecting forests.",
        )
    )
    result = _search(test_client, query="forest", bolding=True).results[0]
    assert result.description == "Protecting <hi>forests</hi>."


_LONG_TEXT = (
    "The national strategy sets out how the country will manage its land over the "
    "coming decade, including commitments on agriculture, water and urban growth. "
    "It covers the protection of every forest, and all forests and forestry "
    "operations on public land, alongside measures for grasslands and wetlands. "
    "Implementation will be reviewed every five years by an independent panel, "
    "which will report to parliament on progress against each of the targets set "
    "out in this document and recommend changes where targets are being missed."
)


def _bolded_long_text(client: TestClient, feeder: VespaFeeder, query: str) -> list[str]:
    """Juniper returns a 256-byte snippet unless services.xml asks for the whole field."""
    feeder.candidate_search_result(
        CandidateSearchResult(
            title="Land strategy",
            description=_LONG_TEXT,
        )
    )
    plain = _search(client, query=query).results[0].description
    bolded = bolding_to_labels(_search(client, query=query, bolding=True).results[0].description or "")
    assert [plain, bolded.text] == [_LONG_TEXT, _LONG_TEXT]
    return [bolding.labelled_text for bolding in bolded.boldings]


def test_bolding_a_quoted_word_keeps_long_text_whole(test_client: TestClient, feeder: VespaFeeder) -> None:
    assert _bolded_long_text(test_client, feeder, query='"forest"') == ["forest"]


def test_bolding_an_unquoted_word_keeps_long_text_whole(test_client: TestClient, feeder: VespaFeeder) -> None:
    assert _bolded_long_text(test_client, feeder, query="forest") == ["forest", "forests", "forestry"]


def test_a_quoted_amount_keeps_its_currency_symbol(test_client: TestClient, feeder: VespaFeeder) -> None:
    hundred = CandidateSearchResult(
        id="100",
        title="Grant of $100 approved",
    )
    thousand = CandidateSearchResult(
        id="1000",
        title="Grant of $1000 approved",
    )
    feeder.candidate_search_result(hundred, thousand)
    assert _ids(test_client, query='"$100"') == {"100"}


def test_an_unquoted_query_is_still_stemmed(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(
        CandidateSearchResult(
            id="doc",
            title="National strategy for climate change 2050",
        )
    )
    assert _ids(test_client, query="national strategies") == {"doc"}


def test_quoted_and_unquoted_terms_are_both_required(test_client: TestClient, feeder: VespaFeeder) -> None:
    both = CandidateSearchResult(
        id="both",
        title="Peatland strategy for blue carbon",
    )
    free_only = CandidateSearchResult(
        title="Peatland strategy",
        description="Carbon that is blue.",
    )
    phrase_only = CandidateSearchResult(
        title="Seagrass strategy for blue carbon",
    )
    inflected = CandidateSearchResult(
        title="Peatland strategy for blue carbons",
    )
    feeder.candidate_search_result(both, free_only, phrase_only, inflected)
    assert _ids(test_client, query='peatlands "blue carbon"') == {"both"}


def test_a_quoted_phrase_is_bolded_alongside_free_text(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(
        CandidateSearchResult(
            title="A just transition framework",
            description="Delivering a just transition for coal regions.",
        )
    )
    result = _search(test_client, query='framework "just transition"', bolding=True).results[0]
    assert [result.title, result.description] == [
        "A <hi>just</hi> <hi>transition</hi> <hi>framework</hi>",
        "Delivering a <hi>just</hi> <hi>transition</hi> for coal regions.",
    ]


# Typing more words must not return more documents. Coverage is the best of the
# title, the description, or any single passage, so a document whose terms only
# meet across unrelated passages is dropped.

_MSM_CORPUS = [
    CandidateSearchResult(
        id="title",
        title="Parametric Insurance Act 2019",
    ),
    CandidateSearchResult(
        id="split",
        title="National Climate Strategy",
        passage_texts=[
            "A parametric approach to modelling rainfall.",
            "Insurance markets in the region are thin.",
        ],
    ),
    CandidateSearchResult(
        id="passage",
        title="Disaster Risk Finance Report",
        passage_texts=[
            "Nothing to see here.",
            "Parametric insurance schemes pay out on a trigger.",
        ],
    ),
    CandidateSearchResult(
        id="description",
        title="Sixth National Communication",
        description="Establishes parametric insurance for smallholder farmers.",
    ),
]


def test_msm_off_returns_every_partial_match(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_MSM_CORPUS)
    hits = _ids(test_client, query="parametric insurance")
    assert hits == {"title", "split", "passage", "description"}


def test_msm_drops_terms_that_only_meet_across_passages(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_MSM_CORPUS)
    hits = _ids(test_client, query="parametric insurance", msm=0.6)
    assert hits == {"title", "passage", "description"}


def test_msm_lowers_the_total(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_MSM_CORPUS)
    totals = [_search(test_client, query="parametric insurance", msm=msm).total_size for msm in (0.0, 0.6)]
    assert totals == [4, 3]


def test_full_msm_still_counts_the_description(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_MSM_CORPUS)
    hits = _ids(test_client, query="parametric insurance", msm=1.0)
    assert hits == {"title", "passage", "description"}


def test_msm_leaves_browsing_without_a_query_alone(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_MSM_CORPUS)
    assert _ids(test_client, msm=1.0) == {"title", "split", "passage", "description"}


def test_msm_applies_to_a_sorted_listing(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_MSM_CORPUS)
    hits = _ids(
        client=test_client,
        query="parametric insurance",
        order_by="attributes.published_date desc",
        msm=0.6,
    )
    assert "split" not in hits


def test_msm_keeps_a_quoted_only_match(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_MSM_CORPUS)
    assert "passage" in _ids(test_client, query='"parametric insurance"', msm=0.7)


def test_msm_does_not_count_a_quoted_phrase(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_MSM_CORPUS)
    assert "split" in _ids(test_client, query='parametric "insurance"', msm=0.7)


def test_msm_still_applies_to_free_text_beside_a_quoted_phrase(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_MSM_CORPUS)
    assert _ids(test_client, query='parametric rainfall "insurance"', msm=0.7) == {"split"}


# `documents.sr` makes an acronym and its long form ONE query term with `=`.
# As separate terms, a document saying only "TCFD" covered one of seven and MSM
# dropped it (FUS-421).

_TCFD = [
    CandidateSearchResult(
        id="short",
        title="TCFD implementation guidance",
    ),
    CandidateSearchResult(
        id="long",
        title="Task Force on Climate-related Financial Disclosures report",
    ),
]


def test_an_acronym_finds_both_spellings(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_TCFD)
    assert _ids(test_client, query="tcfd") == {"short", "long"}


def test_an_acronym_finds_both_spellings_under_msm(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_TCFD)
    assert _ids(test_client, query="tcfd", msm=0.7) == {"short", "long"}


def test_the_acronym_is_not_ranked_below_its_long_form(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(*_TCFD)
    assert _search(test_client, query="tcfd").results[0].id == "short"


@pytest.mark.xfail(strict=True, reason="Broken by Tom in #811")
def test_a_rewritten_term_beside_another_word(test_client: TestClient, feeder: VespaFeeder) -> None:
    """`climate nz` must still find New Zealand documents, not only net zero ones."""
    new_zealand = CandidateSearchResult(
        id="nz",
        title="NZ climate adaptation plan",
    )
    net_zero = CandidateSearchResult(
        id="net-zero",
        title="Climate pathway to net zero emissions",
    )
    feeder.candidate_search_result(new_zealand, net_zero)
    assert _ids(test_client, query="climate nz", msm=0.7) == {"nz", "net-zero"}


def test_nature_based_solutions_survives_msm(test_client: TestClient, feeder: VespaFeeder) -> None:
    phrase = CandidateSearchResult(
        id="phrase",
        title="Regional adaptation plan",
        passage_texts=["The priorities are: nature-based solutions, improving knowledge."],
    )
    acronym = CandidateSearchResult(
        title="Data standards report",
        passage_texts=["Methods to Create an Open Standard Framework for NbS Data"],
    )
    feeder.candidate_search_result(phrase, acronym)
    assert _ids(test_client, query="nature based solutions", msm=0.7) == {"phrase"}


def test_nature_based_solutions_is_highlighted(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.candidate_search_result(
        CandidateSearchResult(
            title="Federal Action Plan on Nature-Based Solutions",
            description="Scaling up nature-based solutions.",
        )
    )
    result = _search(test_client, query="nature based solutions", bolding=True).results[0]
    assert [result.title, result.description] == [
        "Federal Action Plan on <hi>Nature</hi>-<hi>Based</hi> <hi>Solutions</hi>",
        "Scaling up <hi>nature</hi>-<hi>based</hi> <hi>solutions</hi>.",
    ]




def test_quoting_a_rewritten_term_does_not_match_more(test_client: TestClient, feeder: VespaFeeder) -> None:
    short = CandidateSearchResult(title="Kenya NDC implementation plan")
    long = CandidateSearchResult(title="Nationally determined contribution of Kenya")
    feeder.candidate_search_result(short, long)
    hits = [_ids(test_client, query=query, msm=0.7) for query in ('"ndc"', "ndc")]
    assert hits == [{short.id}, {short.id, long.id}]


def test_quoting_a_phrase_does_not_match_more(test_client: TestClient, feeder: VespaFeeder) -> None:
    doc = CandidateSearchResult(title="Fund for responding to loss and damage")
    feeder.candidate_search_result(doc)
    hits = [_ids(test_client, query=query, msm=0.7) for query in ('"loss and damage"', "loss and damage")]
    assert hits == [{doc.id}, {doc.id}]
