"""Модифікований PageRank для ранжування команд у турнірній таблиці."""

from graph_model import build_tournament_graph


def naive_wins(matches: list) -> dict:
    """Рахує звичайну кількість перемог кожної команди для порівняння.

    >>> simple = [
    ...     ("динамо", "шахтар", 2, 0),
    ...     ("динамо", "карпати", 3, 1),
    ...     ("динамо", "зоря", 1, 0),
    ...     ("шахтар", "карпати", 2, 1),
    ...     ("шахтар", "зоря", 1, 0),
    ...     ("карпати", "зоря", 0, 2),
    ... ]
    >>> naive_wins(simple)
    {'динамо': 3, 'шахтар': 2, 'карпати': 0, 'зоря': 1}
    """
    wins = {}
    for team1, team2, score1, score2 in matches:
        if team1 not in wins:
            wins[team1] = 0
        if team2 not in wins:
            wins[team2] = 0

        if score1 > score2:
            wins[team1] += 1
        elif score2 > score1:
            wins[team2] += 1
    return wins


def compute_modified_pagerank(
    matches: list,
    damping: float = 0.85,
    max_iter: int = 100,
    tol: float = 1e-6,
    win_weight: float = 1.0,
    draw_weight: float = 0.5,
    goal_diff_factor: float = 0.1,
) -> dict:
    """Обчислює модифікований PageRank для команд за списком матчів.

    >>> simple = [
    ...     ("динамо", "шахтар", 2, 0),
    ...     ("динамо", "карпати", 3, 1),
    ...     ("динамо", "зоря", 1, 0),
    ...     ("шахтар", "карпати", 2, 1),
    ...     ("шахтар", "зоря", 1, 0),
    ...     ("карпати", "зоря", 0, 2),
    ... ]
    >>> scores = compute_modified_pagerank(simple)
    >>> round(sum(scores.values()), 6)
    1.0
    >>> scores["динамо"] > scores["шахтар"] > scores["зоря"] > scores["карпати"]
    True
    """
    if not 0.0 < damping < 1.0:
        raise ValueError("damping must be strictly between 0 and 1")
    if max_iter <= 0:
        raise ValueError("max_iter must be positive")
    if tol <= 0.0:
        raise ValueError("tol must be positive")

    if not matches:
        return {}

    graph = build_tournament_graph(
        matches,
        win_weight=win_weight,
        draw_weight=draw_weight,
        goal_diff_factor=goal_diff_factor,
    )
    teams = graph["teams"]
    transitions = graph["transitions"]
    dangling_nodes = graph["dangling_nodes"]
    n = len(teams)

    ranks = {team: 1.0 / n for team in teams}
    base = (1.0 - damping) / n

    for _ in range(max_iter):
        dangling_sum = sum(ranks[team] for team in dangling_nodes)
        dangling_share = damping * dangling_sum / n

        new_ranks = {team: base + dangling_share for team in teams}

        for src, targets in transitions.items():
            for dst, prob in targets.items():
                new_ranks[dst] += damping * ranks[src] * prob

        max_diff = max(abs(new_ranks[team] - ranks[team]) for team in teams)
        ranks = new_ranks
        if max_diff < tol:
            break

    return ranks


def rank_teams(
    matches: list,
    damping: float = 0.85,
    max_iter: int = 100,
    tol: float = 1e-6,
    win_weight: float = 1.0,
    draw_weight: float = 0.5,
    goal_diff_factor: float = 0.1,
) -> list:
    """Повертає список (команда, рейтинг), відсортований за спаданням рейтингу.

    >>> res = rank_teams([("a", "b", 1, 0), ("b", "c", 1, 0)])
    >>> res[0][0]
    'a'
    """
    ranks = compute_modified_pagerank(
        matches,
        damping=damping,
        max_iter=max_iter,
        tol=tol,
        win_weight=win_weight,
        draw_weight=draw_weight,
        goal_diff_factor=goal_diff_factor,
    )
    return sorted(ranks.items(), key=lambda item: (-item[1], item[0]))


if __name__ == "__main__":
    import doctest

    doctest.testmod()

    simple_matches = [
        ("динамо", "шахтар", 2, 0),
        ("динамо", "карпати", 3, 1),
        ("динамо", "зоря", 1, 0),
        ("шахтар", "карпати", 2, 1),
        ("шахтар", "зоря", 1, 0),
        ("карпати", "зоря", 0, 2),
    ]

    print("Звичайні перемоги:", naive_wins(simple_matches))
    print("Рейтинг за модифікованим PageRank:")
    for place, (team, score) in enumerate(rank_teams(simple_matches), start=1):
        print(f"{place}. {team}: {score:.6f}")
