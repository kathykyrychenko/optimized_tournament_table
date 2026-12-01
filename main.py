
"""Точка входу: ``python main.py ФАЙЛ [опції]`` (повна довідка: ``--help``).

Тут лише склейка частин програми. Кожна частина живе у своєму модулі,
а домовлений контракт між ними такий (див. також README):

    matches_io.read_matches(path)            -> list[tuple[str, str, int, int]]
    graph.build_graph(matches)               -> dict[str, dict[str, float]]
    pagerank.pagerank(graph, damping, tol, max_iter) -> dict[str, float]
    table.build_table(matches, ratings)      -> rows (відсортовані за рейтингом)
    matches_io.format_table(rows, fmt, top)  -> str

Модулі підключаються лише після розбору аргументів, тому ``--help`` і
повідомлення про помилки в аргументах працюють, навіть якщо якась частина
програми ще не готова.
"""
from __future__ import annotations

import sys

from cli import parse_args

EXIT_OK = 0
EXIT_DATA_ERROR = 1   # проблема з вхідним/вихідним файлом
EXIT_NOT_READY = 3    # частину програми ще не підключено


def run(args) -> int:
    """Виконує весь конвеєр: файл -> граф -> рейтинги -> таблиця -> вивід."""
    try:
        # Якщо в команді інші назви файлів/функцій — цей блок треба буде змінити.
        from matches_io import format_table, read_matches   # людина 1
        from graph import build_graph                       # людина 3
        from pagerank import pagerank                       # людина 4
        from table import build_table                       # людина 5
    except ImportError as exc:
        print(f"помилка: частину програми ще не підключено ({exc})", file=sys.stderr)
        return EXIT_NOT_READY

    try:
        matches = read_matches(args.matches_file)
    except (OSError, ValueError) as exc:
        print(f"помилка у вхідному файлі: {exc}", file=sys.stderr)
        return EXIT_DATA_ERROR

    graph = build_graph(matches)
    ratings = pagerank(
        graph,
        damping=args.damping,
        tol=args.tol,
        max_iter=args.max_iter,
    )
    rows = build_table(matches, ratings)
    text = format_table(rows, fmt=args.format, top=args.top)

    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8", newline="") as file:
                file.write(text + "\n")
        except OSError as exc:
            print(f"помилка запису у файл: {exc}", file=sys.stderr)
            return EXIT_DATA_ERROR
        print(f"Таблицю збережено у файл {args.output}")
    else:
        print(text)
    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    """Розбирає аргументи та запускає програму; повертає код завершення."""
    return run(parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
