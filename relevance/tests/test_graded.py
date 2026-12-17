from math import log2

from pydantic_evals.evaluators import EvaluationReason

from relevance.evaluators.graded import NDCG, Judgments
from relevance.tests.fakes import context, results

JUDGMENTS = Judgments(three={"a": "A"}, two={"b": "B"}, one={"c": "C"})


def test_the_ideal_order_scores_one() -> None:
    outcome = NDCG(judgments=JUDGMENTS, k=3).evaluate(context(results("a", "b", "c")))
    assert outcome == EvaluationReason(value=1.0, reason=None)


def test_equal_grades_score_the_same_in_any_order() -> None:
    judgments = Judgments(three={"a": "A", "d": "D"})
    outcome = NDCG(judgments=judgments, k=2).evaluate(context(results("d", "a")))
    assert outcome == EvaluationReason(value=1.0, reason=None)


def test_a_worse_order_scores_below_one() -> None:
    outcome = NDCG(judgments=JUDGMENTS, k=2).evaluate(context(results("b", "a")))
    expected = (3 + 7 / log2(3)) / (7 + 3 / log2(3))
    assert outcome == EvaluationReason(value=expected, reason=None)


def test_missing_ideal_results_are_named_by_title_and_grade() -> None:
    outcome = NDCG(judgments=JUDGMENTS, k=2).evaluate(context(results("b", "x")))
    assert outcome.reason == "missing from top 2: ['A (3)']"


def test_the_ideal_is_the_best_k_grades_even_when_more_are_judged() -> None:
    outcome = NDCG(judgments=JUDGMENTS, k=1).evaluate(context(results("a")))
    assert outcome == EvaluationReason(value=1.0, reason=None)
