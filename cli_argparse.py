
'''optimized tournament table, reads a file with the tournament table,
checks arguments, runs the program '''
import argparse
import os

from matches_parser import parse_matches
from graph_model import build_tournament_graph
from modified_pagerank import rank_teams
from table import build_table, print_table


def get_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Турнірна таблиця за модифікованим PageRank",
        epilog="Формат файлу: перший рядок team1,team2,score1,score2, далі по одному "
               "матчу в рядку. Приклад запуску: "
               "python main.py tests/data/simple.csv -d 0.9 -n 3 -o result.csv")
    parser.add_argument("file", help="шлях до CSV-файлу з матчами")
    parser.add_argument("-d", "--damping", type=float, default=0.85,
                        help="коефіцієнт згасання від 0 до 1 (за замовчуванням 0.85)")
    parser.add_argument("-m", "--max-iter", type=int, default=100,
                        help="максимальна кількість ітерацій (за замовчуванням 100)")
    parser.add_argument("-t", "--tol", type=float, default=0.000001,
                        help="точність збіжності (за замовчуванням 0.000001)")
    parser.add_argument("-n", "--top", type=int, help="показати тільки N найкращих команд")
    parser.add_argument("-o", "--output",
                        help="файл, у який зберегти результат (у форматі CSV)")
    args = parser.parse_args(argv)

    if not os.path.isfile(args.file):
        parser.error("файл не знайдено: " + args.file)
    if not 0 < args.damping < 1:
        parser.error("коефіцієнт згасання має бути більше 0 і менше 1")
    if args.max_iter <= 0:
        parser.error("кількість ітерацій має бути більше 0")
    if args.tol <= 0:
        parser.error("точність має бути більше 0")
    if args.top is not None and args.top <= 0:
        parser.error("кількість команд для показу має бути більше 0")
    if args.output == args.file:
        parser.error("вихідний файл не може збігатися з вхідним")
    return args


def save_table(rows, path):
    with open(path, "w", encoding="utf-8") as file:
        file.write("place,team,rating,points,points_place,change\n")
        for place, team, rating, points, points_place, change in rows:
            file.write(f"{place},{team},{rating:.4f},{points},{points_place},{change}\n")


def make_rows(matches, args):
    ranking = rank_teams(matches, damping=args.damping,
                         max_iter=args.max_iter, tol=args.tol)
    rows = build_table(matches, ranking)
    if args.top is not None:
        rows = rows[:args.top]
    return rows


def get_warning(matches):
    graph = build_tournament_graph(matches)
    if graph["is_disconnected"]:
        return "Увага: турнір розбитий на кілька груп, які не грали між собою."
    return ""


def main(argv=None):
    args = get_args(argv)

    try:
        matches = parse_matches(args.file)
        rows = make_rows(matches, args)
    except ValueError as error:
        raise SystemExit("Помилка: " + str(error))

    if args.output:
        try:
            save_table(rows, args.output)
        except OSError:
            raise SystemExit("Помилка: не вдалося записати файл " + args.output)

    print("Турнірна таблиця за модифікованим PageRank")
    print()
    print_table(rows)

    warning = get_warning(matches)
    if warning:
        print()
        print(warning)

    if args.output:
        print()
        print("Результат збережено у файл:", args.output)


if __name__ == "__main__":
    main()
