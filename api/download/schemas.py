"""
Column vocabulary for `GET /search/documents:download`.

A download's columns are chosen by the caller, from a closed vocabulary
this module defines. The caller sends the column names it wants, in the
order it wants them; this module owns what each name means.

Column names and their intended per-app sets come from the agreed field
mapping:
@see https://docs.google.com/spreadsheets/d/1nc_0WtsU2syWcX-iB9iqW4hEYJAYduLQhW2pV1r0e3I

They are deliberately not derived from whatever attributes and labels
happen to appear in a result set, as that made the columns vary between
two download datasets on the same app (as `download this search` - which
is what this module contains logic for - is powered by Vespa, but
`download all data` is powered by Snowflake), so downloads could not be
relied on to have a stable shape by our users.

The API does not know which app is asking. A caller that wants a
particular app's column set sends that set; the mapping from app to
columns lives with the caller, not here.
"""

from enum import StrEnum


class Column(StrEnum):
    ID = "ID"
    TITLE = "TITLE"
    DESCRIPTION = "DESCRIPTION"
    GEOGRAPHIES = "GEOGRAPHIES"
    PUBLISHED_DATE = "PUBLISHED_DATE"
    ENTITY_TYPE = "ENTITY_TYPE"
    CATEGORY = "CATEGORY"
    PROVIDER = "PROVIDER"
    COLLECTION_TITLE = "COLLECTION_TITLE"
    COLLECTION_DESCRIPTION = "COLLECTION_DESCRIPTION"
    BUNDLE_ID = "BUNDLE_ID"
    BUNDLE_TITLE = "BUNDLE_TITLE"
    BUNDLE_DESCRIPTION = "BUNDLE_DESCRIPTION"
    CASE_STATUS = "CASE_STATUS"
    CASE_NUMBER = "CASE_NUMBER"
    AT_ISSUE = "AT_ISSUE"
    ORIGINAL_CASE_NAME = "ORIGINAL_CASE_NAME"
    PRINCIPAL_LAWS = "PRINCIPAL_LAWS"
    CASE_CATEGORIES = "CASE_CATEGORIES"
    JURISDICTIONS = "JURISDICTIONS"
    URL = "URL"
    COLLECTION_URL = "COLLECTION_URL"
    BUNDLE_URL = "BUNDLE_URL"


class BaseUrlRequired(Exception):
    pass


# Sent when a caller names no columns. Keeping a default means an ad-hoc
# caller - a person with curl, or an agent reading `llms.txt` - gets a
# usable CSV without first having to discover the column vocabulary.
DEFAULT_COLUMNS: list[Column] = [
    Column.ID,
    Column.TITLE,
    Column.DESCRIPTION,
    Column.GEOGRAPHIES,
    Column.PUBLISHED_DATE,
    Column.ENTITY_TYPE,
    Column.CATEGORY,
    Column.PROVIDER,
    Column.COLLECTION_TITLE,
]
