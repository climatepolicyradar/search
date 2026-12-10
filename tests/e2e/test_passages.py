"""
E2E tests for `GET /search/passages` and `GET /search/passages:within` over a local Vespa.

Run with: uv run pytest tests/e2e/test_passages.py
"""

from fastapi.testclient import TestClient

import search.passage
from api.models import SearchResponse
from search.engines.dev_vespa import FieldFilter, Filter
from tests.e2e.feeder import Document, Passage, PassageLabel, VespaFeeder
from tests.e2e.vespa import rule_cases


def _search(
    client: TestClient,
    query: str | None = None,
    filters: Filter | None = None,
    order_by: str = "relevance desc",
    bolding: bool = False,
) -> list[search.passage.Passage]:
    params: dict[str, str | int | bool] = {
        "order_by": order_by,
        "bolding": bolding,
        "page_size": 50,
    }
    if query is not None:
        params["query"] = query
    if filters is not None:
        params["filters"] = filters.model_dump_json()
    response = client.get("/search/passages", params=params)
    response.raise_for_status()
    return SearchResponse[search.passage.Passage].model_validate(response.json()).results


def _search_within(
    client: TestClient,
    document_ids: list[str],
    query: str | None = None,
    filters: Filter | None = None,
    order_by: str = "relevance desc",
    msm: float = 0.0,
    bolding: bool = False,
) -> list[search.passage.Passage]:
    params: dict[str, str | float | bool | list[str]] = {
        "document_id": document_ids,
        "order_by": order_by,
        "bolding": bolding,
        "page_size": 50,
        "msm": msm,
    }
    if query is not None:
        params["query"] = query
    if filters is not None:
        params["filters"] = filters.model_dump_json()
    response = client.get("/search/passages:within", params=params)
    response.raise_for_status()
    return SearchResponse[search.passage.Passage].model_validate(response.json()).results


def _ids(
    client: TestClient,
    query: str | None = None,
    filters: Filter | None = None,
) -> set[str]:
    return {passage.text_block_id for passage in _search(client=client, query=query, filters=filters)}


def _passage(id: str, content: str, document_id: str = "doc") -> Passage:
    return Passage(
        id=id,
        idx=0,
        document_id=document_id,
        content=content,
    )


def _in_documents(*document_ids: str) -> Filter:
    return Filter(
        op="or",
        filters=[FieldFilter(field="document_id", op="contains", value=document_id) for document_id in document_ids],
    )


def _topics(*concept_ids: str) -> Filter:
    return Filter(
        op="or",
        filters=[FieldFilter(field="labels.value.id", op="contains", value=concept_id) for concept_id in concept_ids],
    )


def _concept(concept_id: str) -> PassageLabel:
    return PassageLabel(
        id=concept_id,
        type="concept",
        value=concept_id.removeprefix("concept::"),
    )


_CLIMATE_FINANCE = "concept::Q1343"
_FOSSIL_FUEL = "concept::Q638"


def test_a_currency_amount_matches_only_that_amount(test_client: TestClient, feeder: VespaFeeder) -> None:
    hundred = _passage(
        id="100",
        content="The grant of $100 was approved.",
    )
    thousand = _passage(
        id="1000",
        content="The grant of $1000 was approved.",
    )
    feeder.passage(hundred, thousand)
    results = _search(test_client, query="$100")
    assert [(passage.text_block_id, passage.text) for passage in results] == [("100", "The grant of $100 was approved.")]


def test_bolding_marks_matched_terms_only_when_asked(test_client: TestClient, feeder: VespaFeeder) -> None:
    """`text` is tag-free either way; the matched spans come back as `boldings`."""
    feeder.passage(
        _passage(
            id="doc",
            content="The carbon budget for crude emissions.",
        ),
    )
    bolded = _search(test_client, query="carbon", bolding=True)[0]
    plain = _search(test_client, query="carbon")[0]
    assert [bolded.text, plain.text] == ["The carbon budget for crude emissions.", "The carbon budget for crude emissions."]
    assert [(bolding.start_index, bolding.end_index, bolding.labelled_text) for bolding in bolded.boldings] == [(4, 10, "carbon")]
    assert plain.boldings == []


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
    feeder.passage(
        _passage(
            id="doc",
            content=_LONG_TEXT,
        ),
    )
    bolded = _search(client, query=query, bolding=True)[0]
    plain = _search(client, query=query)[0]
    assert [bolded.text, plain.text] == [_LONG_TEXT, _LONG_TEXT]
    return [bolding.labelled_text for bolding in bolded.boldings]


def test_bolding_a_quoted_word_keeps_long_text_whole(test_client: TestClient, feeder: VespaFeeder) -> None:
    assert _bolded_long_text(test_client, feeder, query='"forest"') == ["forest"]


def test_bolding_an_unquoted_word_keeps_long_text_whole(test_client: TestClient, feeder: VespaFeeder) -> None:
    assert _bolded_long_text(test_client, feeder, query="forest") == ["forest", "forests", "forestry"]


def _bolded(client: TestClient, query: str) -> dict[str, list[str]]:
    return {
        passage.text_block_id: [bolding.labelled_text for bolding in passage.boldings]
        for passage in _search(client, query=query, bolding=True)
    }


def test_a_quoted_phrase_is_bolded(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.passage(
        _passage(
            id="doc",
            content="Brazil plans a carbon tax on crude emissions.",
        ),
    )
    assert _bolded(test_client, query='"carbon tax"') == {"doc": ["carbon", "tax"]}


def test_a_quoted_phrase_is_bolded_alongside_free_text(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.passage(
        _passage(
            id="doc",
            content="Brazil plans a carbon tax on crude emissions.",
        ),
    )
    assert _bolded(test_client, query='brazil "carbon tax"') == {"doc": ["Brazil", "carbon", "tax"]}


def test_a_quoted_phrase_bolds_its_stop_words(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.passage(
        _passage(
            id="doc",
            content="A loss and damage fund, not damage and losses.",
        ),
    )
    assert _bolded(test_client, query='"loss and damage"') == {"doc": ["loss", "and", "damage"]}


def test_a_quoted_word_is_bolded_only_where_it_occurs_literally(test_client: TestClient, feeder: VespaFeeder) -> None:
    """Vespa's highlighter bolds longer words a term prefixes, unless services.xml turns that off."""
    feeder.passage(
        _passage(
            id="doc",
            content="Forest and forestry policy for national forests.",
        ),
    )
    assert _bolded(test_client, query='"forest"') == {"doc": ["Forest"]}


def test_an_acronym_bolds_its_expansion_across_a_stop_word(test_client: TestClient, feeder: VespaFeeder) -> None:
    """Vespa matches rule expansions but cannot bold them - see search/query_rewrites.py."""
    with_and = _passage(
        id="and",
        content="Chapter 7: Fostering the Carbon Capture and Storage Industry",
    )
    plain = _passage(
        id="plain",
        content="The Carbon Capture Storage programme was funded.",
    )
    feeder.passage(with_and, plain)
    assert _bolded(test_client, query="ccs") == {
        "and": ["Carbon", "Capture", "Storage"],
        "plain": ["Carbon", "Capture", "Storage"],
    }


def test_a_document_id_filter_returns_exactly_those_documents(test_client: TestClient, feeder: VespaFeeder) -> None:
    """The frontend sends one clause per document in a family on every passage search."""
    for document_id in ("a", "b", "c"):
        feeder.passage(
            _passage(
                id=document_id,
                content="Mangrove restoration protects coastlines.",
                document_id=document_id,
            ),
        )
    assert _ids(test_client, query="mangrove", filters=_in_documents("a", "c")) == {"a", "c"}


def test_no_rewrite_rule_bypasses_a_filter(test_client: TestClient, feeder: VespaFeeder) -> None:
    """A rule's production must never return a passage outside the filter (FUS-588)."""
    cases = rule_cases("documents.sr", "passages.sr")
    for case_id, _, rewrite_text in cases:
        inside = _passage(
            id=f"inside-{case_id}",
            content="mangrove restoration protects coastlines",
            document_id=f"inside-{case_id}",
        )
        outside = _passage(
            id=f"outside-{case_id}",
            content=rewrite_text,
            document_id=f"outside-{case_id}",
        )
        feeder.passage(inside, outside)

    leaks = [query for case_id, query, _ in cases if _ids(test_client, query=query, filters=_in_documents(f"inside-{case_id}"))]
    assert leaks == []


def test_every_rewrite_rule_highlights_what_it_matched(test_client: TestClient, feeder: VespaFeeder) -> None:
    """A passage matched through a rule's production highlights every word of it (FUS-847)."""
    cases = rule_cases("documents.sr", "passages.sr")
    for case_id, _, rewrite_text in cases:
        feeder.passage(
            _passage(
                id=case_id,
                content=rewrite_text,
                document_id=case_id,
            ),
        )

    unhighlighted: list[str] = []
    for case_id, query, rewrite_text in cases:
        results = _search(test_client, query=query, filters=_in_documents(case_id), bolding=True)
        if [[bolding.labelled_text for bolding in passage.boldings] for passage in results] != [rewrite_text.split()]:
            unhighlighted.append(query)
    assert unhighlighted == []


def test_an_acronym_matches_its_expansion(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.passage(
        _passage(
            id="doc",
            content="The nationally determined contribution was submitted in 2021.",
        ),
    )
    assert _ids(test_client, query="ndc test") == {"doc"}


def test_an_acronym_expansion_must_be_in_order(test_client: TestClient, feeder: VespaFeeder) -> None:
    in_order = _passage(
        id="in-order",
        content="Progress on the global goal on adaptation was reviewed.",
    )
    out_of_order = _passage(
        id="out-of-order",
        content="Progress on the global goal was reviewed against adaptation.",
    )
    feeder.passage(in_order, out_of_order)
    assert "out-of-order" not in _ids(test_client, query="gga test")


def test_an_acronym_can_expand_to_several_phrases(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.passage(
        _passage(
            id="doc",
            content="Subsidies for electric car purchases were extended.",
        ),
    )
    assert _ids(test_client, query="evs test") == {"doc"}


_EXPANSIONS = [
    _passage(
        id="ets",
        content="A global emissions trading system was proposed.",
    ),
    _passage(
        id="nds",
        content="The national development strategy was adopted.",
    ),
    _passage(
        id="pes",
        content="Payment for ecosystem services was piloted.",
    ),
    _passage(
        id="sids",
        content="Small island developing states face rising seas.",
    ),
    _passage(
        id="ndc",
        content="The nationally determined contribution was submitted.",
    ),
    _passage(
        id="ev",
        content="Subsidies for electric car purchases were extended.",
    ),
]


def test_a_trigger_fires_in_any_case_or_inflection(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.passage(*_EXPANSIONS)
    queries = ["ETS", "NDS", "PES", "SIDS", "NDC", "NDCs", "NDC's", "EV", "EVs", "EV's"]  # spellchecker:disable-line
    missed = [query for query in queries if not _ids(test_client, query=query)]
    assert missed == []


def test_a_stem_of_a_trigger_does_not_fire_it(test_client: TestClient, feeder: VespaFeeder) -> None:
    """Porter stems of real triggers must not be rewritten into their expansions."""
    feeder.passage(*_EXPANSIONS)
    stems = ["et", "nd", "cc", "gi", "ei", "ep", "aw", "ni"]  # spellchecker:disable-line
    fired = [stem for stem in stems if _ids(test_client, query=stem)]
    assert fired == []


_REWRITE_PASSAGES = [
    _passage(
        id="nb",
        content=(
            "Opportunities for change have been indicated, particularly to reduce CH4 emissions per kg of meat "
            "produced (NB: the criterion of emissions per kg of meat is useful, but must absolutely be accompanied "
            "by an analysis of emissions per hectare)."
        ),
    ),
    _passage(
        id="nbs-only",
        content="4. Methods to Create an Open Standard Framework for NbS Data",
    ),
    _passage(
        id="phrase",
        content=(
            "It will take into account the priorities set out in the European Adaptation Strategy (2021), namely: "
            "nature-based solutions, improving knowledge."
        ),
    ),
    _passage(
        id="words-apart",
        content="Solutions based on the best evidence will protect nature.",
    ),
    _passage(
        id="et-al",
        content="Roy et al., Sustainable Development, Poverty Eradication and Reducing Inequalities.",
    ),
    _passage(
        id="ets-only",
        content=(
            "None of the proposed regulations on cross-border cooperation and a global emissions trading system "
            "seem capable of achieving consensus."
        ),
    ),
]


def test_nature_based_solutions_does_not_match_nota_bene(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.passage(*_REWRITE_PASSAGES)
    hits = _ids(test_client, query="nature-based solutions")
    assert ["phrase" in hits, "nb" in hits] == [True, False]


def test_nature_based_solutions_is_searched_as_a_phrase(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.passage(*_REWRITE_PASSAGES)
    hits = [_ids(test_client, query=query) for query in ("nature based solutions", "Nature-Based Solution's")]
    assert [("phrase" in found, "words-apart" in found) for found in hits] == [(True, False), (True, False)]


def test_nature_based_solutions_is_not_expanded_to_nbs(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.passage(*_REWRITE_PASSAGES)
    hits = [_ids(test_client, query=query) for query in ("nature-based solutions", "nbs")]
    assert ["nbs-only" in found for found in hits] == [False, True]


def test_nature_based_solutions_highlights_the_phrase(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.passage(*_REWRITE_PASSAGES)
    bolded = [_bolded(test_client, query=query)["phrase"] for query in ("nature based solutions", "Nature-Based Solution's")]
    assert bolded == [["nature", "based", "solutions"], ["nature", "based", "solutions"]]


def test_et_al_does_not_fire_the_ets_rule(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.passage(*_REWRITE_PASSAGES)
    hits = _ids(test_client, query="et al")
    assert ["et-al" in hits, "ets-only" in hits] == [True, False]


def test_labels_are_returned_and_filterable(test_client: TestClient, feeder: VespaFeeder) -> None:
    labelled = Passage(
        id="labelled",
        idx=0,
        document_id="doc",
        content="some passage text",
        labels=[
            PassageLabel(
                id="concept::finance flow",
                type="concept",
                value="finance flow",
                classifier_id="classifier-1",
                prediction_probability=0.5,
            )
        ],
    )
    feeder.passage(
        labelled,
        _passage(
            id="unlabelled",
            content="some passage text",
        ),
    )
    results = _search(test_client, filters=_topics("concept::finance flow"))
    labels = [
        (label.value.id, label.value.type, label.value.value, label.classifier_id, label.prediction_probability)
        for passage in results
        for label in passage.labels
    ]
    assert [[passage.text_block_id for passage in results], labels] == [
        ["labelled"],
        [("concept::finance flow", "concept", "finance flow", "classifier-1", 0.5)],
    ]


def test_without_a_query_the_passage_carrying_more_filtered_topics_leads(test_client: TestClient, feeder: VespaFeeder) -> None:
    """With no query text the topic score is the only signal, so it must be added, not multiplied, in."""
    one_topic = Passage(
        id="one-topic",
        idx=0,
        document_id="doc",
        content="Climate finance commitments were reviewed, and climate finance delivery is reported here.",
        labels=[_concept(_CLIMATE_FINANCE)],
        concept_counts={_CLIMATE_FINANCE: 1},
    )
    both_topics = Passage(
        id="both-topics",
        idx=1,
        document_id="doc",
        content="The subsidy regime is described below, alongside a note on climate finance.",
        labels=[_concept(_CLIMATE_FINANCE), _concept(_FOSSIL_FUEL)],
        concept_counts={_CLIMATE_FINANCE: 1, _FOSSIL_FUEL: 1},
    )
    feeder.passage(one_topic, both_topics)
    results = _search(test_client, filters=_topics(_CLIMATE_FINANCE, _FOSSIL_FUEL))
    assert [passage.text_block_id for passage in results] == ["both-topics", "one-topic"]


def _topic_prose() -> Passage:
    return Passage(
        id="prose",
        idx=0,
        document_id="doc",
        content="Climate finance is discussed at length in this section.",
        labels=[_concept(_CLIMATE_FINANCE)],
        concept_counts={_CLIMATE_FINANCE: 1},
    )


def test_a_table_of_contents_ranks_below_prose_on_the_same_topic(test_client: TestClient, feeder: VespaFeeder) -> None:
    contents = Passage(
        id="contents",
        idx=1,
        document_id="doc",
        content="1. Introduction 3\n2. National circumstances 12\n3. Greenhouse gas inventory 24",
        labels=[_concept(_CLIMATE_FINANCE)],
        concept_counts={_CLIMATE_FINANCE: 1},
        looks_like_table_of_contents=True,
    )
    feeder.passage(contents, _topic_prose())
    results = _search(test_client, filters=_topics(_CLIMATE_FINANCE))
    assert [passage.text_block_id for passage in results] == ["prose", "contents"]


def test_a_page_header_ranks_below_prose_on_the_same_topic(test_client: TestClient, feeder: VespaFeeder) -> None:
    header = Passage(
        id="header",
        idx=1,
        document_id="doc",
        content="Climate Finance Report | Page 4 of 20",
        labels=[_concept(_CLIMATE_FINANCE)],
        concept_counts={_CLIMATE_FINANCE: 1},
        is_page_header_or_footer=True,
    )
    feeder.passage(header, _topic_prose())
    results = _search(test_client, filters=_topics(_CLIMATE_FINANCE))
    assert [passage.text_block_id for passage in results] == ["prose", "header"]


def test_a_quoted_query_matches_only_the_literal_phrase(test_client: TestClient, feeder: VespaFeeder) -> None:
    exact = _passage(
        id="exact",
        content="The National Strategy for Climate Change 2050 sets the target.",
    )
    stop_word = _passage(
        id="stop-word",
        content="The National Strategy on Climate Change 2050 sets the target.",
    )
    stemmed = _passage(
        id="stemmed",
        content="The National Strategies for Climate Changes 2050 set the targets.",
    )
    feeder.passage(exact, stop_word, stemmed)
    assert _ids(test_client, query='"national strategy for climate change 2050"') == {"exact"}


def test_a_quoted_amount_keeps_its_currency_symbol(test_client: TestClient, feeder: VespaFeeder) -> None:
    """The exact field maps "$100" to one token, so "$1000", "$ 100" and "100 dollars" are all different."""
    hundred = _passage(
        id="100",
        content="The grant of $100 was approved.",
    )
    thousand = _passage(
        id="1000",
        content="The grant of $1000 was approved.",
    )
    spaced = _passage(
        id="spaced",
        content="The grant of $ 100 was approved.",
    )
    words = _passage(
        id="words",
        content="The grant of 100 dollars was approved.",
    )
    feeder.passage(hundred, thousand, spaced, words)
    hits = [_ids(test_client, query=query) for query in ('"$100"', '"grant of $100"')]
    assert hits == [{"100"}, {"100"}]


def test_a_quoted_phrase_ignores_punctuation_but_not_inflection(test_client: TestClient, feeder: VespaFeeder) -> None:
    """Only $, € and £ survive the tokenizer, so a hyphen or % can't separate two passages."""
    hyphen = _passage(
        id="hyphen",
        content="We fund nature-based solutions widely.",
    )
    space = _passage(
        id="space",
        content="We fund nature based solutions widely.",
    )
    singular = _passage(
        id="singular",
        content="We fund nature-based solution widely.",
    )
    percent = _passage(
        id="percent",
        content="Emissions fell 40% last year.",
    )
    percent_words = _passage(
        id="percent-words",
        content="Emissions fell 40 percent last year.",
    )
    feeder.passage(hyphen, space, singular, percent, percent_words)
    queries = ['"nature-based solutions"', '"nature based solutions"', '"nature-based solution"', '"fell 40%"']
    assert [_ids(test_client, query=query) for query in queries] == [
        {"hyphen", "space"},
        {"hyphen", "space"},
        {"singular"},
        {"percent", "percent-words"},
    ]


def test_a_quoted_phrase_needs_its_words_adjacent_and_in_order(test_client: TestClient, feeder: VespaFeeder) -> None:
    phrase = _passage(
        id="phrase",
        content="A just transition for coal regions is required.",
    )
    reordered = _passage(
        id="reordered",
        content="A transition just for coal regions is required.",
    )
    split = _passage(
        id="split",
        content="A just and equitable transition for coal regions is required.",
    )
    feeder.passage(phrase, reordered, split)
    assert _ids(test_client, query='"just transition"') == {"phrase"}


def test_quoted_and_unquoted_terms_are_both_required(test_client: TestClient, feeder: VespaFeeder) -> None:
    both = _passage(
        id="both",
        content="Peatland and seagrass projects store blue carbon.",
    )
    free_only = _passage(
        id="free-only",
        content="Peatland projects store carbon that is blue.",
    )
    phrase_only = _passage(
        id="phrase-only",
        content="Seagrass projects store blue carbon.",
    )
    inflected = _passage(
        id="inflected",
        content="Peatland projects store blue carbons.",
    )
    feeder.passage(both, free_only, phrase_only, inflected)
    assert _ids(test_client, query='peatlands "blue carbon"') == {"both"}


def test_an_unquoted_query_is_still_stemmed(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.passage(
        _passage(
            id="doc",
            content="The National Strategy for Climate Change 2050.",
        ),
    )
    assert _ids(test_client, query="national strategies") == {"doc"}


_PRINCIPALS_AND_MEMBERS = [
    Document(
        id="p-a",
        principal_id="p-a",
    ),
    Document(
        id="p-b",
        principal_id="p-b",
    ),
    Document(
        id="m-a1",
        principal_id="p-a",
    ),
    Document(
        id="m-a2",
        principal_id="p-a",
    ),
    Document(
        id="m-b1",
        principal_id="p-b",
    ),
]


def _scoped(id: str, document_id: str, content: str, on_topic: bool) -> Passage:
    return Passage(
        id=id,
        idx=0,
        document_id=document_id,
        content=content,
        labels=[_concept(_CLIMATE_FINANCE)] if on_topic else [],
    )


_SCOPE_PASSAGES = [
    _scoped(
        id="text",
        document_id="m-a1",
        content="Nature-based solutions restore wetlands.",
        on_topic=False,
    ),
    _scoped(
        id="topic",
        document_id="m-a2",
        content="Targets for twenty thirty.",
        on_topic=True,
    ),
    _scoped(
        id="neither",
        document_id="m-a1",
        content="Unrelated budget tables.",
        on_topic=False,
    ),
    _scoped(
        id="other",
        document_id="m-b1",
        content="Nature-based solutions abroad.",
        on_topic=True,
    ),
]


def _within_ids(client: TestClient, document_ids: list[str]) -> set[str]:
    results = _search_within(
        client=client,
        document_ids=document_ids,
        query="nature-based solutions",
        filters=_topics(_CLIMATE_FINANCE),
    )
    return {passage.text_block_id for passage in results}


def test_within_a_principal_matches_the_query_or_the_filters(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.document(*_PRINCIPALS_AND_MEMBERS)
    feeder.passage(*_SCOPE_PASSAGES)
    assert _within_ids(test_client, ["p-a"]) == {"text", "topic"}


def test_within_a_member_covers_only_its_own_passages(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.document(*_PRINCIPALS_AND_MEMBERS)
    feeder.passage(*_SCOPE_PASSAGES)
    assert [_within_ids(test_client, ["m-a1"]), _within_ids(test_client, ["m-a2"])] == [{"text"}, {"topic"}]


def test_within_several_documents_covers_each_of_them(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.document(*_PRINCIPALS_AND_MEMBERS)
    feeder.passage(*_SCOPE_PASSAGES)
    assert _within_ids(test_client, ["m-a1", "m-b1"]) == {"text", "other"}


def test_within_reports_the_principal_a_passage_belongs_to(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.document(*_PRINCIPALS_AND_MEMBERS)
    feeder.passage(*_SCOPE_PASSAGES)
    results = _search_within(test_client, document_ids=["p-a"], query="nature-based solutions")
    assert [(passage.text_block_id, passage.principal_id) for passage in results] == [("text", "p-a")]


_MSM_PASSAGES = [
    _scoped(
        id="full",
        document_id="m-a1",
        content="Coastal wetland restoration protects towns.",
        on_topic=False,
    ),
    _scoped(
        id="partial",
        document_id="m-a1",
        content="Coastal towns keep growing.",
        on_topic=False,
    ),
    _scoped(
        id="topic",
        document_id="m-a2",
        content="Budget tables for the year.",
        on_topic=True,
    ),
    _scoped(
        id="topic-partial",
        document_id="m-a2",
        content="Coastal budget lines.",
        on_topic=True,
    ),
]


def _msm_ids(
    client: TestClient,
    query: str,
    msm: float,
    order_by: str = "relevance desc",
    filters: Filter | None = None,
) -> set[str]:
    results = _search_within(
        client=client,
        document_ids=["p-a"],
        order_by=order_by,
        filters=filters,
        query=query,
        msm=msm,
    )
    return {passage.text_block_id for passage in results}


def test_msm_drops_low_coverage_text_but_keeps_filter_matches(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.document(*_PRINCIPALS_AND_MEMBERS)
    feeder.passage(*_MSM_PASSAGES)
    hits = _msm_ids(test_client, query="coastal wetland restoration", msm=0.9, filters=_topics(_CLIMATE_FINANCE))
    assert hits == {"full", "topic", "topic-partial"}


def test_msm_off_keeps_every_partial_match(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.document(*_PRINCIPALS_AND_MEMBERS)
    feeder.passage(*_MSM_PASSAGES)
    hits = _msm_ids(test_client, query="coastal wetland restoration", msm=0.0, filters=_topics(_CLIMATE_FINANCE))
    assert hits == {"full", "partial", "topic", "topic-partial"}


def test_msm_applies_in_reading_order_too(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.document(*_PRINCIPALS_AND_MEMBERS)
    feeder.passage(*_MSM_PASSAGES)
    hits = _msm_ids(
        client=test_client,
        query="coastal wetland restoration",
        filters=_topics(_CLIMATE_FINANCE),
        order_by="idx asc",
        msm=0.9,
    )
    assert hits == {"full", "topic", "topic-partial"}


def test_msm_counts_a_quoted_phrase_beside_free_text(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.document(*_PRINCIPALS_AND_MEMBERS)
    feeder.passage(*_MSM_PASSAGES)
    hits = _msm_ids(test_client, query='"coastal wetland" restoration', msm=0.9, filters=_topics(_CLIMATE_FINANCE))
    assert hits == {"full", "topic", "topic-partial"}


def test_msm_without_filters_applies_to_the_text_alone(test_client: TestClient, feeder: VespaFeeder) -> None:
    feeder.document(*_PRINCIPALS_AND_MEMBERS)
    feeder.passage(*_MSM_PASSAGES)
    assert _msm_ids(test_client, query="coastal wetland restoration", msm=0.9) == {"full"}


def test_a_filter_only_match_is_not_bolded(test_client: TestClient, feeder: VespaFeeder) -> None:
    """A passage kept for its topic, below msm on the text, must not show text bolding."""
    feeder.document(*_PRINCIPALS_AND_MEMBERS)
    topic_match = _scoped(
        id="topic-match",
        document_id="m-a1",
        content="Insurance is fairly relevant.",
        on_topic=True,
    )
    query_match = _scoped(
        id="query-match",
        document_id="m-a2",
        content="Parametric insurance is very relevant.",
        on_topic=False,
    )
    feeder.passage(topic_match, query_match)
    results = _search_within(
        client=test_client,
        document_ids=["p-a"],
        query="parametric insurance",
        filters=_topics(_CLIMATE_FINANCE),
        bolding=True,
        msm=0.7,
    )
    bolded = {passage.text_block_id: [bolding.labelled_text for bolding in passage.boldings] for passage in results}
    assert bolded == {"topic-match": [], "query-match": ["Parametric", "insurance"]}
