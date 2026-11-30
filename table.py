"""Підсумкова турнірна таблиця: рейтинг PageRank у порівнянні з очками"""


def compute_points(matches: list) -> dict:
    """Рахує очки кожної команди: перемога 3, нічия 1, поразка 0.

    >>> compute_points([("a", "b", 2, 0), ("b", "c", 1, 1)])
    {'a': 3, 'b': 1, 'c': 1}
    """

    pass


def rank_by_points(points: dict) -> list:
    """Повертає список (команда, очки), відсортований за спаданням очок.

    >>> rank_by_points({"a": 3, "b": 6})
    [('b', 6), ('a', 3)]
    """

    pass


def get_places(ranking: list) -> dict:
    """Повертає словник {команда: місце} для відсортованого рейтингу.

    >>> get_places([("b", 6), ("a", 3)])
    {'b': 1, 'a': 2}
    """

    pass


def build_table(matches: list, pagerank: list) -> list:
    """Будує рядки таблиці: місце за PageRank, команда, рейтинг,
    очки, місце за очками, зміна позиції."""

    pass


def print_table(rows: list) -> None:
    """Виводить таблицю в консоль."""

    pass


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
