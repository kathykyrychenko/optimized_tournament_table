"""Parser for the tournament matches CSV file."""


def read_lines(path: str) -> list:
    """Reads a file and returns its lines without surrounding whitespace."""
    lines = []

    try:
        with open(path, 'r', encoding='utf-8-sig') as file:
            for line in file:
                lines.append(line.strip())
    except FileNotFoundError:
        raise ValueError(f"File not found: {path}") from None
    except UnicodeDecodeError:
        raise ValueError("File must be encoded in UTF-8") from None

    return lines


def is_skippable(line: str) -> bool:
    """Checks whether a line should be skipped (blank or comment)."""
    line = line.strip()
    return not line or line.startswith('#')


def check_header(line: str, line_no: int) -> None:
    """Checks whether the header is in the correct format."""
    expected = ["team1", "team2", "score1", "score2"]
    fields = [x.strip().lower() for x in line.split(",")]
    if fields != expected:
        raise ValueError(
            f"Line {line_no}: expected header 'team1,team2,score1,score2'"
        )


def parse_score(raw: str, line_no: int) -> int:
    """Parses a score: must be a non-negative integer."""
    if raw.isdecimal():
        return int(raw)

    raise ValueError(
        f"Line {line_no}: score '{raw}' must be a non-negative integer"
    )


def parse_match_line(line: str, line_no: int) -> tuple:
    """Parses a match line into (team1, team2, score1, score2)."""
    vals = [x.strip() for x in line.split(',')]

    if len(vals) != 4:
        raise ValueError(
            f"Line {line_no}: expected 4 fields, got {len(vals)}"
        )

    team1 = vals[0].lower()
    team2 = vals[1].lower()

    if not team1 or not team2:
        raise ValueError(f"Line {line_no}: empty team name")

    if team1 == team2:
        raise ValueError(f"Line {line_no}: a team cannot play with itself")

    score1 = parse_score(vals[2], line_no)
    score2 = parse_score(vals[3], line_no)

    return team1, team2, score1, score2


def parse_matches(path: str) -> list:
    """Parses the file and returns a list of
    (team1, team2, score1, score2) tuples.
    Team names are converted to lowercase."""
    lines = read_lines(path)
    matches = []
    header_seen = False

    for i, line in enumerate(lines, start=1):
        if is_skippable(line):
            continue

        if not header_seen:
            check_header(line, i)
            header_seen = True
            continue

        matches.append(parse_match_line(line, i))

    if not header_seen:
        raise ValueError("File is empty: header is missing")
    if not matches:
        raise ValueError("File contains no matches")

    return matches
