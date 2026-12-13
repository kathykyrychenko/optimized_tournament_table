"""Підсумкова турнірна таблиця: рейтинг PageRank у порівнянні з очками"""


def compute_points(matches: list) -> dict:
    """Рахує очки кожної команди: перемога 3, нічия 1, поразка 0.

    >>> compute_points([("a", "b", 2, 0), ("b", "c", 1, 1)])
    {'a': 3, 'b': 1, 'c': 1}
    """
    points = {}
    for team1, team2, score1, score2 in matches:
        if team1 not in points:
            points[team1] = 0
        if team2 not in points:
            points[team2] = 0

        if score1 > score2:
            points[team1] += 3
        elif score1 < score2:
            points[team2] += 3
        else:
            points[team1] += 1
            points[team2] += 1
    return points


def rank_by_points(points: dict) -> list:
    """Повертає список (команда, очки), відсортований за спаданням очок.
    При рівних очках команди йдуть за алфавітом.

    >>> rank_by_points({"a": 3, "b": 6})
    [('b', 6), ('a', 3)]
    >>> rank_by_points({"b": 3, "a": 3})
    [('a', 3), ('b', 3)]
    """
    pairs = []
    for team, team_points in points.items():
        pairs.append((-team_points, team))

    pairs.sort()

    result = []
    for negative_points, team in pairs:
        result.append((team, -negative_points))
    return result


def get_places(ranking: list) -> dict:
    """Повертає словник {команда: місце} для відсортованого рейтингу.

    >>> get_places([("b", 6), ("a", 3)])
    {'b': 1, 'a': 2}
    """
    places = {}
    for i, (team, value) in enumerate(ranking):
        if i != 0 and value == ranking[i - 1][1]:
            places[team] = places[ranking[i - 1][0]]
        else:
            places[team] = i + 1
    return places

def build_table(matches: list, pagerank: list) -> list:
    """Будує рядки таблиці: місце за PageRank, команда, рейтинг,
    очки, місце за очками, зміна позиції.

    Зміна > 0: PageRank ставить команду вище, ніж очки.

    >>> build_table([("a", "b", 1, 0)], [("a", 0.6), ("b", 0.4)])
    [(1, 'a', 0.6, 3, 1, 0), (2, 'b', 0.4, 0, 2, 0)]
    """
    points = compute_points(matches)
    points_places = get_places(rank_by_points(points))
    rating_places = get_places(
        [(team, round(rating, 9)) for team, rating in pagerank]
    )

    rows = []
    for team, rating in pagerank:
        place = rating_places[team]
        change = points_places[team] - place
        rows.append((place, team, rating, points[team],
                     points_places[team], change))
    return rows


def print_table(rows: list) -> None:
    """Виводить таблицю в консоль."""
    header = ["Місце", "Команда", "Рейтинг", "Очки", "За оч.", "Зміна"]
    table = [header]
    for place, team, rating, points, points_place, change in rows:
        if change > 0:
            change_text = "+" + str(change)
        else:
            change_text = str(change)
        table.append([str(place), team, f"{rating:.4f}",
                      str(points), str(points_place), change_text])

    widths = [0] * len(header)
    for line in table:
        for col, word in enumerate(line):
            widths[col] = max(widths[col], len(word))

    for line in table:
        text = ""
        for col, word in enumerate(line):
            if col == 1:
                text += word.ljust(widths[col]) + "  "
            else:
                text += word.rjust(widths[col]) + "  "
        print(text)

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
    # rank_teams(simple_matches)
    simple_pagerank = [
        ("динамо", 0.4514),
        ("шахтар", 0.2440),
        ("зоря", 0.1712),
        ("карпати", 0.1334),
    ]
    print("Турнір simple:")
    print_table(build_table(simple_matches, simple_pagerank))

    # олімпік виграв лише раз, але в лідера (динамо)
    sec_matches = [
        ("динамо", "шахтар", 2, 0),
        ("динамо", "зоря", 1, 0),
        ("динамо", "карпати", 3, 1),
        ("олімпік", "динамо", 1, 0),
        ("шахтар", "карпати", 2, 0),
        ("шахтар", "зоря", 1, 0),
        ("шахтар", "олімпік", 2, 1),
        ("зоря", "карпати", 1, 0),
        ("зоря", "олімпік", 2, 0),
        ("карпати", "олімпік", 1, 0),
    ]
    # rank_teams(sec_matches)
    sec_pagerank = [
        ("динамо", 0.2858),
        ("олімпік", 0.2729),
        ("шахтар", 0.1963),
        ("зоря", 0.1377),
        ("карпати", 0.1073),
    ]
    print("\nДругий турнір:")
    print_table(build_table(sec_matches, sec_pagerank))
