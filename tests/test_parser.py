"""Tests for parser.py. Run from the repository root:
python -m tests.test_parser
"""
import os
import tempfile

from matches_parser import parse_matches

HEADER = "team1,team2,score1,score2\n"


def check(condition, message):
    """Stops the tests with an error if the condition is False."""
    if not condition:
        raise ValueError(f"TEST FAILED: {message}")


def parse_text(text):
    """Writes text to a temporary file, parses it and returns the result."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False,
                                     encoding='utf-8') as tmp:
        tmp.write(text)
    try:
        return parse_matches(tmp.name)
    finally:
        os.remove(tmp.name)


def has_error(text):
    """Returns True if parsing the text raises ValueError."""
    try:
        parse_text(text)
    except ValueError:
        return True
    return False


def has_error_path(path):
    """Returns True if parsing the file at path raises ValueError."""
    try:
        parse_matches(path)
    except ValueError:
        return True
    return False


def test_simple_file():
    """Checks that tests/data/simple.csv is parsed correctly."""
    matches = parse_matches("tests/data/simple.csv")
    check(len(matches) == 6, "simple.csv must have 6 matches")
    check(matches[0] == ("динамо", "шахтар", 2, 0), "wrong first match")


def test_lowercase_and_spaces():
    """Checks that team names are stripped and lowercased."""
    matches = parse_text(HEADER + " Динамо ,ШАХТАР,1,0\n")
    check(matches == [("динамо", "шахтар", 1, 0)],
          "names must be stripped and lowercase")


def test_comments_and_blank_lines():
    """Checks that comments and blank lines are skipped."""
    matches = parse_text("# comment\n\n" + HEADER + "A,B,1,0\n")
    check(matches == [("a", "b", 1, 0)],
          "comments and blank lines must be skipped")


def test_bad_rows():
    """Checks that invalid match rows raise ValueError."""
    check(has_error(HEADER + "A,B,1\n"), "3 fields must be an error")
    check(has_error(HEADER + ",B,1,0\n"), "empty name must be an error")
    check(has_error(HEADER + "A,a,1,0\n"), "team vs itself must be an error")
    check(has_error(HEADER + "A,B,x,0\n"), "text score must be an error")
    check(has_error(HEADER + "A,B,-1,0\n"), "negative score must be an error")
    check(has_error(HEADER + "A,B,1.5,0\n"), "float score must be an error")


def test_bad_files():
    """Checks that invalid files (no header, empty, no matches) fail."""
    check(has_error("A,B,1,0\n"), "missing header must be an error")
    check(has_error(""), "empty file must be an error")
    check(has_error(HEADER), "header without matches must be an error")
    check(has_error("# only a comment\n"), "only a comment must be an error")


def test_missing_file():
    """Checks that a nonexistent file raises ValueError."""
    check(has_error_path("no_such_file.csv"),
          "missing file must be an error")


if __name__ == "__main__":
    test_simple_file()
    test_lowercase_and_spaces()
    test_comments_and_blank_lines()
    test_bad_rows()
    test_bad_files()
    test_missing_file()
    print("All tests passed")
