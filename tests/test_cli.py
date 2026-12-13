
"""Tests for the command line interface. Run from the repository root:
python -m tests.test_cli
"""
import os

from cli_argparse import get_args, main, make_rows, get_warning
from matches_parser import parse_matches

SIMPLE = "tests/data/simple.csv"
UPSET = "tests/data/upset.csv"
DISCONNECTED = "tests/data/disconnected.csv"
RESULT_FILE = "test_cli_result.csv"
BAD_FILE = "test_cli_bad.csv"


def check(condition, message):
    """Stops the tests with an error if the condition is False."""
    if not condition:
        raise ValueError(f"TEST FAILED: {message}")


def remove_file(path):
    """Removes a file if it exists."""
    if os.path.exists(path):
        os.remove(path)


def args_fail(argv):
    """Returns True if get_args stops the program with an error."""
    try:
        get_args(argv)
    except SystemExit:
        return True
    return False


def main_error(argv):
    """Runs main and returns the error message (empty if no error)."""
    try:
        main(argv)
    except SystemExit as error:
        return str(error.code)
    return ""


def get_rows(path, extra_args):
    """Returns the table rows for a file and extra command line options."""
    args = get_args([path] + extra_args)
    return make_rows(parse_matches(path), args)


def test_default_args():
    """Checks the default values of the arguments."""
    args = get_args([SIMPLE])
    check(args.file == SIMPLE, "wrong file")
    check(args.damping == 0.85, "default damping must be 0.85")
    check(args.max_iter == 100, "default max_iter must be 100")
    check(args.tol == 0.000001, "default tol must be 0.000001")
    check(args.top is None, "default top must be None")
    check(args.output is None, "default output must be None")


def test_all_args():
    """Checks that all options are read."""
    args = get_args([SIMPLE, "-d", "0.9", "-m", "50", "-t", "0.001",
                     "-n", "3", "-o", "result.csv"])
    check(args.damping == 0.9, "wrong damping")
    check(args.max_iter == 50, "wrong max_iter")
    check(args.tol == 0.001, "wrong tol")
    check(args.top == 3, "wrong top")
    check(args.output == "result.csv", "wrong output")


def test_bad_args():
    """Checks that wrong arguments stop the program."""
    check(args_fail([]), "missing file must be an error")
    check(args_fail(["no_such_file.csv"]), "unknown file must be an error")
    check(args_fail([SIMPLE, "-d", "0"]), "damping 0 must be an error")
    check(args_fail([SIMPLE, "-d", "1"]), "damping 1 must be an error")
    check(args_fail([SIMPLE, "-d", "1.5"]), "damping 1.5 must be an error")
    check(args_fail([SIMPLE, "-d", "abc"]), "text damping must be an error")
    check(args_fail([SIMPLE, "-m", "0"]), "max_iter 0 must be an error")
    check(args_fail([SIMPLE, "-m", "2.5"]), "float max_iter must be an error")
    check(args_fail([SIMPLE, "-t", "0"]), "tol 0 must be an error")
    check(args_fail([SIMPLE, "-n", "0"]), "top 0 must be an error")
    check(args_fail([SIMPLE, "-o", SIMPLE]), "output = input must be an error")


def test_simple_rows():
    """Checks the table for simple.csv."""
    rows = get_rows(SIMPLE, [])
    check(len(rows) == 4, "simple.csv must have 4 teams")
    check(rows[0][1] == "динамо", "динамо must be first")
    check(rows[0][3] == 9, "динамо must have 9 points")
    check(rows[3][1] == "карпати", "карпати must be last")


def test_top():
    """Checks that --top limits the number of teams."""
    rows = get_rows(SIMPLE, ["-n", "2"])
    check(len(rows) == 2, "must be only 2 teams")
    check(rows[0][1] == "динамо", "динамо must be first")


def test_upset():
    """Checks that the weak team that beat the leader is above карпати."""
    rows = get_rows(UPSET, [])
    places = {}
    total = 0
    for place, team, rating, _, _, _ in rows:
        places[team] = place
        total += rating

    check(places["зоря"] < places["карпати"], "зоря must be above карпати")
    check(abs(total - 1) < 0.000001, "ratings must sum to 1")


def test_warning():
    """Checks the warning for a tournament split into groups."""
    check(get_warning(parse_matches(DISCONNECTED)) != "",
          "disconnected tournament must have a warning")
    check(get_warning(parse_matches(SIMPLE)) == "",
          "connected tournament must not have a warning")


def test_main_saves_file():
    """Runs the whole program and checks the result file."""
    try:
        main([SIMPLE, "-o", RESULT_FILE])
        with open(RESULT_FILE, encoding="utf-8") as file:
            lines = file.read().strip().split("\n")
    finally:
        remove_file(RESULT_FILE)

    check(lines[0] == "place,team,rating,points,points_place,change",
          "wrong header in the result file")
    check(len(lines) == 5, "result must have 4 teams and a header")
    check(lines[1].startswith("1,динамо,"), "динамо must be first")


def test_main_errors():
    """Checks that errors of main are short messages."""
    with open(BAD_FILE, "w", encoding="utf-8") as file:
        file.write("A,B,1,0\n")
    try:
        check(main_error([BAD_FILE]).startswith("Помилка"),
              "file without header must be an error")
    finally:
        remove_file(BAD_FILE)

    check(main_error([SIMPLE, "-o", "no_such_folder/result.csv"]).startswith("Помилка"),
          "unwritable output file must be an error")


if __name__ == "__main__":
    test_default_args()
    test_all_args()
    test_bad_args()
    test_simple_rows()
    test_top()
    test_upset()
    test_warning()
    test_main_saves_file()
    test_main_errors()
    print("All cli tests passed")
