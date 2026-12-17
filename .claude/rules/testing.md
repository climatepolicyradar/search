---
paths: ["**/tests/**"]
---

# Testing rules

## Unit tests

Given your backend module, organised at the feature level, containing routes, a
service, storage, models etc.

The majority of your tests should be route level, using TestClient to send
entire requests to the in-process application. These tests will generally cover
both routes, services and error handling.

Storage classes that rely on external services (e.g. Vespa, a DB) should be
globally mocked in tests/state.py. Services then don't need to be mocked
themselves.

These storage classes that are mocked will then have their own tests, checking
the shape of HTTP requests (or whatever) that they send using the MockTransport.

Test names should be terse, `i_dont_enjoy_reading_novels_in_snake_case`, but
sufficient to explain precisely what is being tested. Avoid verbose comments
around tests, a one liner above a case can be added if the _why_ is not
intuitive or to link to a ticket number.

General shape:

ROUTE TESTS [Route --> Service --> Mocked external resources]

STORAGE TESTS [Storage --> Mocked HTTPX transport]

## Banned in tests

- patch or monkeypatch: Use parameters.
- Shelling out to subprocesses: Use mocks or e.g. TestClient.
- Making any real network / external service calls: Use E2E tests.

Old tests may use these patterns, factor them out as they are worked on.

## Stub / mock structure

Mocked classes should always be hand-written, we're not using mocking
frameworks. They should live in `tests/path/to/implementation` and there should
be exactly one canonical stub instance per class, with methods to set responses
etc.

## E2E tests

E2E tests operate at the API level but go all the way through to a real, local
Vespa instance to check we've configured it correctly.

E2E tests are interlinked with relevance tests (evals). The rule of thumb is
that if a bug would be fixed by a code change, it is E2E. If it would be fixed
by a weight change, it is relevance.

You should add E2E tests when what you're doing meaningfully touches search.
Examples might be changing which fields the query reads, normalising inputs,
etc.

## Local testing

It is unlikely a backend feature is being developed in isolation. There is
likely a companion frontend repo checked out on this machine you should sweep to
check for API incompatibilities, including subtle data property changes (beyond
shape).

There's no automatic codegen in the frontend so it relies on issues being
flagged.

## Online monitoring

## Opentelemetry

The aim of opentelemetry is to allow us to answer questions about system
performance and diagnose issues with the `gcx` command line tool, and Claude
Code. As such be generous, but not ridiculous when recording diagnostic
information into spans.

Ensure the user is aware you've done this: Encourage debate about what is
useful.

### Data quality metrics

We aim to maintain a list of backend data metrics that give a high level
overview of system health, e.g. number of documents per label. Our documents
arrive from the data-lake through myriad processes, and these metrics are
canaries for when interconnected systems cause unintended data loss.
