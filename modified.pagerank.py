"""Перша версія алгоритму модифікованого PageRank для турнірної таблиці."""


def collect_teams(matches: list) -> list:
    """Збирає відсортований список унікальних назв команд зі списку матчів.

    >>> collect_teams([("динамо", "шахтар", 2, 0), ("шахтар", "динамо", 1, 1)])
    ['динамо', 'шахтар']
    """
    teams_set = set()
    for team1, team2, _, _ in matches:
        teams_set.add(team1)
        teams_set.add(team2)
    return sorted(teams_set)


def naive_wins(matches: list) -> dict:
    """Рахує звичайну кількість перемог кожної команди для порівняння.

    Ключі у словнику йдуть у порядку першої появи команд у matches.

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


def build_outgoing_weights(matches: list, teams: list) -> dict:
    """Будує вихідні ваги від переможеного до переможця.

    Якщо команда програла, вона "віддає" вагу переможцю.
    За нічиєї кожна команда дає трохи ваги іншим (тут спрощено: по 0.5).

    >>> weights = build_outgoing_weights([("a", "b", 2, 0)], ["a", "b"])
    >>> weights["b"]["a"]
    1.0
    >>> weights["a"]
    {}
    """
    outgoing = {team: {} for team in teams}

    for team1, team2, score1, score2 in matches:
        if score1 > score2:
            # Переміг team1, програв team2 -> вага йде від team2 до team1.
            outgoing[team2][team1] = outgoing[team2].get(team1, 0.0) + 1.0
        elif score2 > score1:
            # Переміг team2, програв team1 -> вага йде від team1 до team2.
            outgoing[team1][team2] = outgoing[team1].get(team2, 0.0) + 1.0
        else:
            # Нічия: кожен передає трохи ваги супернику.
            outgoing[team1][team2] = outgoing[team1].get(team2, 0.0) + 0.5
            outgoing[team2][team1] = outgoing[team2].get(team1, 0.0) + 0.5

    return outgoing


def compute_modified_pagerank(
    matches: list,
    damping: float = 0.85,
    max_iter: int = 100,
    tol: float = 1e-6,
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
    if not matches:
        return {}

    teams = collect_teams(matches)
    n = len(teams)
    outgoing = build_outgoing_weights(matches, teams)

    # Початковий рівномірний рейтинг для кожної команди.
    ranks = {team: 1.0 / n for team in teams}
    base = (1.0 - damping) / n

    for _ in range(max_iter):
        # Сума рейтингів "висячих" вершин (у яких немає вихідних зв'язків).
        dangling_sum = sum(
            ranks[team] for team in teams if sum(outgoing[team].values()) == 0.0
        )
        dangling_share = damping * dangling_sum / n

        new_ranks = {team: base + dangling_share for team in teams}

        for src in teams:
            total_out = sum(outgoing[src].values())
            if total_out == 0.0:
                continue
            for dst, weight in outgoing[src].items():
                share = weight / total_out
                new_ranks[dst] += damping * ranks[src] * share

        # Перевіряємо, чи рейтинги вже зійшлися.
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
) -> list:
    """Повертає список (команда, рейтинг), відсортований за спаданням рейтингу.

    >>> res = rank_teams([("a", "b", 1, 0), ("b", "c", 1, 0)])
    >>> res[0][0]
    'a'
    """
    ranks = compute_modified_pagerank(
        matches, damping=damping, max_iter=max_iter, tol=tol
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
