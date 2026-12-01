
"""Інтерфейс командного рядка для проєкту «Оптимізована турнірна таблиця».

Цей модуль нічого не обчислює: він розбирає та перевіряє аргументи запуску
й повертає їх як ``argparse.Namespace``. Усі помилки користувача (немає файлу,
некоректні числа тощо) перетворюються на зрозумілі повідомлення українською
та код завершення 2.

>>> args = parse_args(["--damping", "0,9", __file__])
>>> args.damping
0.9
"""
from __future__ import annotations

import argparse
import math
import os
import sys

DEFAULT_DAMPING = 0.85
DEFAULT_TOL = 1e-6
DEFAULT_MAX_ITER = 100
FORMATS = ("table", "csv")

DESCRIPTION = (
    "Оптимізована турнірна таблиця: рейтинг команд за модифікованим PageRank.\n"
    "Програма читає CSV з результатами матчів, будує граф турніру, обчислює\n"
    "рейтинг і виводить підсумкову таблицю разом зі звичайним підрахунком очок."
)

EXAMPLES = """\
приклади запуску:
  python main.py tests/data/simple.csv
  python main.py matches.csv --top 5
  python main.py matches.csv -d 0.9 -t 1e-8 -m 200
  python main.py matches.csv -f csv -o result.csv
"""


class _UkrainianHelpFormatter(argparse.RawDescriptionHelpFormatter):
    """Те саме, що RawDescriptionHelpFormatter, але з рядком «Використання»."""

    def add_usage(self, usage, actions, groups, prefix=None):
        if prefix is None:
            prefix = "Використання: "
        super().add_usage(usage, actions, groups, prefix)


_TRANSLATIONS = (
    ("expected one argument", "потрібне значення"),
    ("unrecognized arguments:", "невідомі аргументи:"),
    ("invalid choice:", "недопустиме значення:"),
    ("(choose from", "(допустимо:"),
    ("ambiguous option:", "неоднозначна опція:"),
)


def _translate(message: str) -> str:
    """Перекладає стандартні англомовні повідомлення argparse.

    >>> _translate("unrecognized arguments: --foo")
    'невідомі аргументи: --foo'
    >>> _translate("the following arguments are required: ФАЙЛ")
    'не вказано шлях до файлу з матчами (див. --help)'
    """
    if message.startswith("the following arguments are required"):
        return "не вказано шлях до файлу з матчами (див. --help)"
    if message.startswith("argument "):
        message = "аргумент " + message[len("argument "):]
    for english, ukrainian in _TRANSLATIONS:
        message = message.replace(english, ukrainian)
    return message


class _TournamentParser(argparse.ArgumentParser):
    """ArgumentParser, що друкує помилки українською."""

    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, f"{self.prog}: помилка: {_translate(message)}\n")


# --------------------------------------------------------------------------
# Перевірка значень аргументів (type=...)
# --------------------------------------------------------------------------

def _parse_float(text: str) -> float:
    """Читає число; дозволяє і крапку, і кому як десятковий роздільник."""
    try:
        value = float(text.replace(",", "."))
    except ValueError:
        raise argparse.ArgumentTypeError(f"«{text}» — не число") from None
    if not math.isfinite(value):
        raise argparse.ArgumentTypeError(f"«{text}» — не скінченне число")
    return value


def _parse_positive_int(text: str, what: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"«{text}» — {what} має бути цілим числом"
        ) from None
    if value <= 0:
        raise argparse.ArgumentTypeError(
            f"{what} має бути додатним цілим числом, отримано {value}"
        )
    return value


def damping_factor(text: str) -> float:
    """Коефіцієнт згасання: число строго між 0 та 1.

    >>> damping_factor("0,85")
    0.85
    """
    value = _parse_float(text)
    if not 0 < value < 1:
        raise argparse.ArgumentTypeError(
            f"коефіцієнт згасання має бути в інтервалі (0; 1), отримано {value:g}"
        )
    return value


def tolerance(text: str) -> float:
    """Точність збіжності: додатне число."""
    value = _parse_float(text)
    if value <= 0:
        raise argparse.ArgumentTypeError(
            f"точність має бути додатним числом, отримано {value:g}"
        )
    return value


def max_iterations(text: str) -> int:
    """Ліміт ітерацій: додатне ціле."""
    return _parse_positive_int(text, "кількість ітерацій")


def top_count(text: str) -> int:
    """Кількість рядків у виводі: додатне ціле."""
    return _parse_positive_int(text, "кількість рядків")


def input_file(text: str) -> str:
    """Шлях до вхідного файлу: має існувати, бути файлом і читатися."""
    if not os.path.exists(text):
        raise argparse.ArgumentTypeError(f"файл не знайдено: {text}")
    if os.path.isdir(text):
        raise argparse.ArgumentTypeError(f"це тека, а не файл: {text}")
    if not os.access(text, os.R_OK):
        raise argparse.ArgumentTypeError(f"немає прав на читання файлу: {text}")
    return text


def output_file(text: str) -> str:
    """Шлях до вихідного файлу: тека існує і в неї можна писати."""
    if os.path.isdir(text):
        raise argparse.ArgumentTypeError(f"це тека, а не файл: {text}")
    parent = os.path.dirname(text) or "."
    if not os.path.isdir(parent):
        raise argparse.ArgumentTypeError(f"тека для збереження не існує: {parent}")
    target_ok = os.access(text, os.W_OK) if os.path.exists(text) else os.access(parent, os.W_OK)
    if not target_ok:
        raise argparse.ArgumentTypeError(f"немає прав на запис: {text}")
    return text


def _same_path(first: str, second: str) -> bool:
    def normalize(path: str) -> str:
        return os.path.normcase(os.path.realpath(path))

    return normalize(first) == normalize(second)



def build_parser() -> argparse.ArgumentParser:
    """Створює парсер аргументів командного рядка."""
    parser = _TournamentParser(
        prog="main.py",
        description=DESCRIPTION,
        epilog=EXAMPLES,
        formatter_class=_UkrainianHelpFormatter,
        add_help=False,
    )

    inputs = parser.add_argument_group("вхідні дані")
    inputs.add_argument(
        "matches_file",
        metavar="ФАЙЛ",
        type=input_file,
        help="CSV-файл з матчами: заголовок team1,team2,score1,score2 "
             "(докладніше — у README)",
    )

    algorithm = parser.add_argument_group("параметри алгоритму")
    algorithm.add_argument(
        "-d", "--damping",
        metavar="D",
        type=damping_factor,
        default=DEFAULT_DAMPING,
        help=f"коефіцієнт згасання PageRank, число з інтервалу (0; 1) "
             f"(за замовчуванням {DEFAULT_DAMPING})",
    )
    algorithm.add_argument(
        "-t", "--tol",
        metavar="EPS",
        type=tolerance,
        default=DEFAULT_TOL,
        help=f"точність збіжності: ітерації припиняються, коли рейтинги "
             f"змінюються менше ніж на EPS (за замовчуванням {DEFAULT_TOL:g})",
    )
    algorithm.add_argument(
        "-m", "--max-iter",
        metavar="N",
        type=max_iterations,
        default=DEFAULT_MAX_ITER,
        help=f"максимальна кількість ітерацій (за замовчуванням {DEFAULT_MAX_ITER})",
    )

    output = parser.add_argument_group("вивід")
    output.add_argument(
        "-n", "--top",
        metavar="N",
        type=top_count,
        default=None,
        help="показати лише N найкращих команд (за замовчуванням — усі)",
    )
    output.add_argument(
        "-f", "--format",
        choices=FORMATS,
        default="table",
        help="table — таблиця для терміналу (за замовчуванням), "
             "csv — для обробки іншими програмами",
    )
    output.add_argument(
        "-o", "--output",
        metavar="ФАЙЛ",
        type=output_file,
        default=None,
        help="зберегти результат у файл замість виводу в термінал",
    )

    help_group = parser.add_argument_group("довідка")
    help_group.add_argument(
        "-h", "--help",
        action="help",
        help="показати цю довідку й вийти",
    )
    return parser


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Розбирає та перевіряє аргументи.

    За некоректних аргументів друкує повідомлення в stderr і завершує
    програму з кодом 2 (``SystemExit``).
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.output and _same_path(args.output, args.matches_file):
        parser.error(
            "вихідний файл збігається з вхідним: дані матчів було б перезаписано"
        )
    return args


if __name__ == "__main__":
    import doctest

    print(doctest.testmod())

