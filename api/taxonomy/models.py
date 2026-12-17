import fnmatch
from collections.abc import Sequence
from dataclasses import dataclass
from functools import cached_property
from pathlib import PurePosixPath

from pydantic import BaseModel

from api.geographies_taxonomy import geographies_taxonomy
from api.labels_taxonomy import labels_taxonomy
from search.data_in_models import Label
from search.label import LabelSearchResult


class TaxonomyNode(BaseModel):
    id: str
    type: str
    value: str
    description: str | None
    alternative_labels: list[str]
    count: int
    children: list["TaxonomyNode"]


taxonomy: list[Label] = [
    *geographies_taxonomy,
    *labels_taxonomy,
]



def _as_search_result(label: Label) -> LabelSearchResult:
    return LabelSearchResult(
        id=label.id,
        type=label.type,
        value=label.value,
        labels=label.labels,
    )


def merge(
    hardcoded: Sequence[Label],
    fetched: Sequence[LabelSearchResult],
) -> list[LabelSearchResult]:
    """Combine the hardcoded taxonomy with fetched labels, hardcoded winning an id clash."""
    labels_by_id: dict[str, LabelSearchResult] = {
        label.id: _as_search_result(label) for label in hardcoded
    }

    for label in fetched:
        labels_by_id.setdefault(label.id, label)

    return list(labels_by_id.values())


@dataclass
class LabelNode:
    id: str
    type: str
    value: str
    description: str | None
    is_root: bool
    children: list["LabelNode"]
    alternative_labels: list[str]

    def types(self) -> set[str]:
        """Return every label type in this subtree."""
        return {self.type}.union(*(child.types() for child in self.children))

    def ids(self) -> set[str]:
        """Return every label id in this subtree."""
        return {self.id}.union(*(child.ids() for child in self.children))

    def has_child(self, child_id: str) -> bool:
        """Does a label with the given ID appear anywhere in this subtree?"""
        return self.id == child_id or any(child.has_child(child_id) for child in self.children)

    @cached_property
    def subtree_ids(self) -> frozenset[str]:
        """
        Every label id beneath this node, worked out once per node.

        A copy made by `select` shares its original's set, which may hold ids the copy
        pruned away. That only stops `response` skipping a subtree it could have, never
        makes it skip one with a count, and keeps the sets from being rebuilt per request.
        """
        return frozenset({self.id}).union(*(child.subtree_ids for child in self.children))

    def response(self, counts: dict[str, int], prune: bool = False) -> TaxonomyNode | None:
        """
        Convert this subtree to the API response model, counted from `counts`.

        With `prune`, subtrees with no documents in them are left out, and None
        is returned if that is the whole subtree.
        """
        if prune and counts.keys().isdisjoint(self.subtree_ids):
            return None

        count = counts.get(self.id, 0)
        children = [response for child in self.children if (response := child.response(counts, prune))]

        if prune and count == 0 and not children:
            return None

        return TaxonomyNode(
            id=self.id,
            type=self.type,
            value=self.value,
            count=count,
            alternative_labels=self.alternative_labels,
            children=children,
            description=self.description,
        )



def tree(labels: Sequence[LabelSearchResult]) -> list[LabelNode]:
    """Build the whole label tree, returning its roots."""
    nodes_by_id: dict[str, LabelNode] = {}

    def node_for(label: LabelSearchResult) -> LabelNode:
       if label.id in nodes_by_id:
           existing = nodes_by_id[label.id]
           alternatives = [*existing.alternative_labels, *label.alternative_labels]
           existing.description = existing.description or label.description
           existing.alternative_labels = list(dict.fromkeys(alternatives))
           return existing

       node = LabelNode(
           id=label.id,
           type=label.type,
           value=label.value,
           alternative_labels=list(dict.fromkeys(label.alternative_labels)),
           description=label.description,
           is_root=True,
           children=[],
        )

       nodes_by_id[label.id] = node
       return node

    for label in labels:
        child = node_for(label)
        for parent_label in label.labels:
            if parent_label.type == "subconcept_of" and not child.has_child(parent_label.value.id):
                parent = node_for(_as_search_result(parent_label.value))
                parent.children.append(child)
                child.is_root = False

    return [node for node in nodes_by_id.values() if node.is_root]


type Suffix = tuple[str, ...]


def _advance(node: LabelNode, suffix: Suffix, below: set[Suffix]) -> bool:
    if not suffix:
        return False

    head = suffix[0]
    rest = suffix[1:]

    if head == "**":
        below.add(suffix)
        if not rest:
            return True
        return _advance(node, rest, below)

    if not fnmatch.fnmatchcase(node.id, head):
        return False

    if not rest:
        return True

    if set(rest) == {"**"}:
        return _advance(node, rest, below)

    below.add(rest)
    return False


def _walk(node: LabelNode, suffixes: set[Suffix]) -> LabelNode | None:
    below: set[Suffix] = set()
    matches = [_advance(node, suffix, below) for suffix in suffixes]

    children: list[LabelNode] = []
    if below:
        children = [kept for child in node.children if (kept := _walk(child, below)) is not None]

    if not any(matches) and not children:
        return None

    kept = LabelNode(
        id=node.id,
        type=node.type,
        value=node.value,
        is_root=node.is_root,
        children=children,
        description=node.description,
        alternative_labels=node.alternative_labels,
    )
    kept.subtree_ids = node.subtree_ids
    return kept


def select(
    roots: Sequence[LabelNode],
    patterns: list[str] | None,
) -> list[LabelNode]:
    """Return `roots`, or the smallest tree holding every node matching `patterns`."""
    if patterns is None:
        return list(roots)

    suffixes = {PurePosixPath(pattern).parts for pattern in patterns}
    return [kept for root in roots if (kept := _walk(root, suffixes)) is not None]
