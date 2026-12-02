import argparse
import os


def get_args(argv=None):
    parser = argparse.ArgumentParser(description="Турнірна таблиця за модифікованим PageRank")
    parser.add_argument("file", help="шлях до CSV-файлу з матчами")
    parser.add_argument("-d", "--damping", type=float, default=0.85,
                        help="коефіцієнт згасання від 0 до 1 (за замовчуванням 0.85)")
    parser.add_argument("-m", "--max-iter", type=int, default=100,
                        help="максимальна кількість ітерацій (за замовчуванням 100)")
    parser.add_argument("-t", "--tol", type=float, default=0.000001,
                        help="точність збіжності (за замовчуванням 0.000001)")
    parser.add_argument("-n", "--top", type=int,
                        help="показати тільки N найкращих команд")
    parser.add_argument("-o", "--output",
                        help="файл, у який зберегти результат")
    args = parser.parse_args(argv)

    if not os.path.isfile(args.file):
        parser.error("файл не знайдено: " + args.file)
    if not 0 < args.damping < 1:
        parser.error("коефіцієнт згасання має бути більше 0 і менше 1")
    if args.max_iter <= 0:
        parser.error("кількість ітерацій має бути більше 0")
    return args
