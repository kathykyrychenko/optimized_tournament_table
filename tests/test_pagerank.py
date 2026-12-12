"""Tests for modified_pagerank.py. Run from the repository root:
python -m tests.test_pagerank
"""

from matches_parser import parse_matches
from modified_pagerank import compute_modified_pagerank, rank_teams


def check(condition, message):
    """Stops the tests with an error if the condition is False."""
    if not condition:
        raise ValueError(f"TEST FAILED: {message}")


def test_empty_matches():
    """Checks that empty matches return empty rankings."""
    check(compute_modified_pagerank([]) == {}, "expected empty dict")
    check(rank_teams([]) == [], "expected empty list")


def test_simple_csv():
    """Checks README criteria on tests/data/simple.csv."""
    matches = parse_matches("tests/data/simple.csv")
    ranks = compute_modified_pagerank(matches)
    check(abs(sum(ranks.values()) - 1.0) < 1e-6, "sum of ranks must be 1.0")
    check(all(score > 0 for score in ranks.values()), "all ranks must be positive")
    ordered = [team for team, _ in rank_teams(matches)]
    check(
        ordered == ["динамо", "шахтар", "зоря", "карпати"],
        f"unexpected order on simple.csv: {ordered}",
    )


def test_upset_csv():
    """Checks README criteria on tests/data/upset.csv."""
    matches = parse_matches("tests/data/upset.csv")
    ranks = compute_modified_pagerank(matches)
    check(abs(sum(ranks.values()) - 1.0) < 1e-6, "sum of ranks must be 1.0")
    check(all(score > 0 for score in ranks.values()), "all ranks must be positive")
    check(
        ranks["зоря"] > ranks["карпати"],
        "зоря must rank higher than карпати after beating динамо",
    )
    check(
        ranks["зоря"] > ranks["шахтар"],
        "зоря must rank higher than шахтар on upset.csv",
    )


def test_draws_csv():
    """Checks README criteria on tests/data/draws.csv."""
    matches = parse_matches("tests/data/draws.csv")
    ranks = compute_modified_pagerank(matches)
    check(abs(sum(ranks.values()) - 1.0) < 1e-6, "sum of ranks must be 1.0")
    check(all(score > 0 for score in ranks.values()), "all ranks must be positive")
    check(len(ranks) == 3, "draws.csv must have 3 teams")


def test_disconnected_csv():
    """Checks README criteria on tests/data/disconnected.csv."""
    matches = parse_matches("tests/data/disconnected.csv")
    ranks = compute_modified_pagerank(matches)
    check(abs(sum(ranks.values()) - 1.0) < 1e-6, "sum of ranks must be 1.0")
    check(all(score > 0 for score in ranks.values()), "all ranks must be positive")
    check(
        abs(ranks["динамо"] - ranks["карпати"]) < 1e-9,
        "symmetric winners динамо and карпати must have equal ranks",
    )
    check(
        abs(ranks["шахтар"] - ranks["зоря"]) < 1e-9,
        "symmetric losers шахтар and зоря must have equal ranks",
    )


def test_invalid_params():
    """Checks that invalid PageRank parameters raise ValueError."""
    matches = [("a", "b", 1, 0)]
    for bad_call in [
        lambda: compute_modified_pagerank(matches, damping=0.0),
        lambda: compute_modified_pagerank(matches, damping=1.0),
        lambda: compute_modified_pagerank(matches, max_iter=0),
        lambda: compute_modified_pagerank(matches, tol=0.0),
    ]:
        raised = False
        try:
            bad_call()
        except ValueError:
            raised = True
        check(raised, "invalid parameter must raise ValueError")


if __name__ == "__main__":
    test_empty_matches()
    test_simple_csv()
    test_upset_csv()
    test_draws_csv()
    test_disconnected_csv()
    test_invalid_params()
    print("All pagerank tests passed")
