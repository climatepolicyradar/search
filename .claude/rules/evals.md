---
paths: [relevance/**]
---

# Search API relevance evals

Rule of thumb:

- If you want to assert a search property is true, make it an E2E test
- If you want to know how well search works, make it an eval.

## Documents

These evals were put together from:

- Internal bug reports from the programmes team
- Searches made in production, exported through Posthog

This document describes how they were assembled so the process can be repeated
if necessary, and also so you don't ascribe too much importance to the current
eval set.

## Metrics

The goal of these evals is to have one metric (nDCG@10) that covers all of the
cases, so they're directly comparable and we get one score out of the eval
process for simple comparison.

## How the production cases were assembled

All the documents and their weights (i.e. good, okay, bad) were judged solely by
Claude, so if something looks wrong it probably is.

The process to obtain these judgements was as follows:

### Export search terms and filters with Posthog, from old & new search

Searches and clicks (indicating good results) were extracted from $pageview
events, with the following:

- `$host`
- `search_query`
- `filters_applied`
- `date_range`
- `sort`

Principal page views were joined to queries (to estimate clicks) looking at
$sessionId, `q` and `filters` from `$current_url`.

Bot searches were filtered out with the following rules:

- There's at least one `$autocapture` event in the session
- It isn't flagged `$virt_is_bot` by Posthog
- It isn't flagged `is_waf_bot` (see note)

Note that all traffic was flagged as a WAF bot between 2026-10-30 and 2026-11-20
so `is_waf_bot` needs to be ignored between those dates.

### Classify searches by intent and sampling per site

Each session was then classified with Claude sub-agents to its intent:

```text
┌──────────────────────┬──────────┐
│        Intent        │ Searches │
├──────────────────────┼──────────┤
│ Known document       │ 927      │
├──────────────────────┼──────────┤
│ Topic                │ 744      │
├──────────────────────┼──────────┤
│ Collect a set        │ 553      │
├──────────────────────┼──────────┤
│ Actor                │ 378      │
├──────────────────────┼──────────┤
│ Concept in documents │ 308      │
├──────────────────────┼──────────┤
│ Question             │ 2        │
├──────────────────────┼──────────┤
│ Unclear (dropped)    │ 137      │
└──────────────────────┴──────────┘
```

With the goal being to collect a range of search intents per theme. The
bug-report evals were heavily skewed towards known document queries.

To get from ~3,000 searches to the target ~200 evals the results were sampled,
"stratified in nested layers" according to Claude:

- The aim was ~35 searches per intent, sites proportional to prod volume.
- At least four cases per intent per site where possible, for balance.
- Mostly searches with clicks, a few with no clicks for balance.
- Mostly searches without filters, a few with additional filters.
- No search more than twice per site, only twice if different filters.

The sampled labels were then tweaked with an adversarial review where sub-agents
were told to assume all labels were wrong until proven otherwise.

### Find and grade document pools for each question

Document pools (potentially relevant documents) were found for each question by
querying the production API, from these sources:

- top 10 at msm 0.7 to mirror a production search.
- top 30 at msm 0 to select documents we might have missed.
- all documents clicked (in Posthog events) for that search.

These results were given to blind grader agents, which applied a relevance grade
(3, 2, 1) to each result.

Two rubrics were used, one for known documents, one for other intents:

**For known documents:**

- 3 is the document itself or another entry in the same collection.
- 2 is a close version: An appeal, predecessor, successor, etc.
- 1 is loosely related.
- 0 is unrelated.

**For other search intents:**

- 3(core): An expert would put on page 1: landmark cases, current ANDCs etc
- 2 is a legitimate member document or clearly relevant, but not core.
- 1 is marginal: A passing mention or tangential.

Because our pools are obviously very biased towards production each grader also
had access to Snowflake and was encouraged to find candidates in there too.

The following verification passes were then run, all with sub-agents:

#### Adversarial review

Similar to search intents: Each sub-agent given the grades and told to assume
they're wrong unless it can prove they're correct.

#### Counterexample hunt

Each sub-agent given the graded docs and told to find a document _more_ relevant
than the cases already found, in Snowflake.

Each proposed counterexample was then sent to a blind verification agent to
obtain a second grading score (3, 2, 1) for each proposal.

Found documents got whichever score was lower: The initial proposed score, or
the blind verification agent's score.

#### Calibration

Because grading relevance had been farmed out to multiple sub-agents with quite
vague rubrics there were lots of inconsistencies in scoring:

- Some agents e.g. gave 5 random ANDCs grade 3 and the rest 2.
- Some penalised superseded documents, some didn't.
- Some were much more generous than others.

This was cleaned up with a calibration step where sub-agents re-graded according
to the following rules:

- 3 means core only: the documents an expert would put on page one.
- Superseded docs should rank below current docs for these intents:
  - known-document.
  - collect-a-set.
  - topic.

### Expanding candidate pools

Candidate pools were then expanded out from what production served, by querying
a Turbopuffer index, and also doing a plain BM25 lookup, to find cases that
hadn't surfaced either through prod or the counterexamples.

This found 1.4k ungraded documents, only 40 made it into the expected top 10
results for any given searches. These documents were then verified by blindly
grading them two additional times, with one final adversarial review then run on
all the expanded pools.
