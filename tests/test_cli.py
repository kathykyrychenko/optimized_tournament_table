
"""Тести інтерфейсу командного рядка та «склейки» частин програми.

Запуск з кореня репозиторію:  python -m unittest discover -s tests -v
"""
import contextlib
import io
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cli          # noqa: E402
import main as app  # noqa: E402


def parse(argv):
    """Викликає parse_args і повертає (код_завершення, stdout, stderr, args)."""
    out, err = io.StringIO(), io.StringIO()
    code, args = 0, None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            args = cli.parse_args(argv)
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue(), args


class CliTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.matches = self.dir / "matches.csv"
        self.matches.write_text(
            "team1,team2,score1,score2\nДинамо,Шахтар,2,1\n", encoding="utf-8"
        )

    def assert_rejected(self, argv, *fragments):
        code, _, err, _ = parse(argv)
        self.assertEqual(code, 2, msg=f"{argv} мав би бути відхилений")
        for fragment in fragments:
            self.assertIn(fragment, err)


class DefaultsAndOptionsTests(CliTestCase):
    def test_defaults(self):
        code, _, _, args = parse([str(self.matches)])
        self.assertEqual(code, 0)
        self.assertEqual(args.matches_file, str(self.matches))
        self.assertEqual(args.damping, cli.DEFAULT_DAMPING)
        self.assertEqual(args.tol, cli.DEFAULT_TOL)
        self.assertEqual(args.max_iter, cli.DEFAULT_MAX_ITER)
        self.assertIsNone(args.top)
        self.assertIsNone(args.output)
        self.assertEqual(args.format, "table")

    def test_all_options_short_and_long(self):
        out = self.dir / "result.csv"
        for argv in (
            ["-d", "0.9", "-t", "1e-8", "-m", "200", "-n", "3", "-f", "csv", "-o", str(out)],
            ["--damping", "0.9", "--tol", "1e-8", "--max-iter", "200",
             "--top", "3", "--format", "csv", "--output", str(out)],
        ):
            with self.subTest(argv=argv):
                code, _, _, args = parse([str(self.matches), *argv])
                self.assertEqual(code, 0)
                self.assertEqual(args.damping, 0.9)
                self.assertEqual(args.tol, 1e-8)
                self.assertEqual(args.max_iter, 200)
                self.assertEqual(args.top, 3)
                self.assertEqual(args.format, "csv")
                self.assertEqual(args.output, str(out))

    def test_options_may_come_before_the_file(self):
        code, _, _, args = parse(["-n", "2", str(self.matches)])
        self.assertEqual((code, args.top), (0, 2))

    def test_decimal_comma_is_accepted(self):
        _, _, _, args = parse([str(self.matches), "-d", "0,75"])
        self.assertEqual(args.damping, 0.75)


class InvalidArgumentsTests(CliTestCase):
    def test_missing_file_path(self):
        self.assert_rejected([], "не вказано шлях до файлу")

    def test_file_does_not_exist(self):
        self.assert_rejected([str(self.dir / "nope.csv")], "файл не знайдено")

    def test_input_is_a_directory(self):
        self.assert_rejected([str(self.dir)], "це тека")

    def test_invalid_damping(self):
        for bad in ("0", "1", "1.5", "-0.1", "abc", "nan", "inf"):
            with self.subTest(damping=bad):
                self.assert_rejected(
                    [str(self.matches), "-d", bad], "аргумент -d/--damping"
                )

    def test_invalid_tolerance(self):
        for bad in ("0", "-1", "abc", "nan"):
            with self.subTest(tol=bad):
                self.assert_rejected(
                    [str(self.matches), "--tol", bad], "аргумент -t/--tol"
                )

    def test_invalid_max_iter(self):
        for bad in ("0", "-5", "2.5", "abc"):
            with self.subTest(max_iter=bad):
                self.assert_rejected(
                    [str(self.matches), "-m", bad], "аргумент -m/--max-iter"
                )

    def test_invalid_top(self):
        for bad in ("0", "-1", "x"):
            with self.subTest(top=bad):
                self.assert_rejected([str(self.matches), "-n", bad], "аргумент -n/--top")

    def test_invalid_format(self):
        self.assert_rejected(
            [str(self.matches), "-f", "xml"], "недопустиме значення", "table"
        )

    def test_option_without_value(self):
        self.assert_rejected([str(self.matches), "-d"], "потрібне значення")

    def test_unknown_option(self):
        self.assert_rejected([str(self.matches), "--foo"], "невідомі аргументи")

    def test_output_directory_does_not_exist(self):
        self.assert_rejected(
            [str(self.matches), "-o", str(self.dir / "no_such_dir" / "r.csv")],
            "тека для збереження не існує",
        )

    def test_output_is_a_directory(self):
        self.assert_rejected([str(self.matches), "-o", str(self.dir)], "це тека")

    def test_output_must_not_overwrite_input(self):
        self.assert_rejected(
            [str(self.matches), "-o", str(self.matches)], "збігається з вхідним"
        )

    def test_error_message_has_usage_and_exit_code_2(self):
        code, _, err, _ = parse([str(self.matches), "-d", "5"])
        self.assertEqual(code, 2)
        self.assertIn("Використання:", err)
        self.assertIn("помилка:", err)


class HelpTests(CliTestCase):
    def test_help_exits_with_zero_and_is_informative(self):
        code, out, _, _ = parse(["--help"])
        self.assertEqual(code, 0)
        for fragment in ("Використання:", "приклади запуску:", "--damping",
                         "--tol", "--max-iter", "--top", "--format", "--output"):
            self.assertIn(fragment, out)

    def test_help_works_without_a_file(self):
        code, _, _, _ = parse(["-h"])
        self.assertEqual(code, 0)


def fake_pipeline(calls, *, read_error=None):
    """Підставні модулі з узгодженим контрактом, що фіксують виклики."""
    matches_io = types.ModuleType("matches_io")
    graph = types.ModuleType("graph")
    pagerank = types.ModuleType("pagerank")
    table = types.ModuleType("table")

    def read_matches(path):
        calls.append(("read_matches", path))
        if read_error:
            raise read_error
        return [("A", "B", 1, 0)]

    def build_graph(matches):
        calls.append(("build_graph", matches))
        return {"A": {}, "B": {"A": 1.0}}

    def run_pagerank(graph_, damping, tol, max_iter):
        calls.append(("pagerank", damping, tol, max_iter))
        return {"A": 0.6, "B": 0.4}

    def build_table(matches, ratings):
        calls.append(("build_table", ratings))
        return [("A", 0.6), ("B", 0.4)]

    def format_table(rows, fmt, top):
        calls.append(("format_table", fmt, top))
        return "ТАБЛИЦЯ"

    matches_io.read_matches, matches_io.format_table = read_matches, format_table
    graph.build_graph = build_graph
    pagerank.pagerank = run_pagerank
    table.build_table = build_table
    return {"matches_io": matches_io, "graph": graph, "pagerank": pagerank, "table": table}


class MainWiringTests(CliTestCase):
    def run_main(self, argv, modules):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(sys.modules, modules), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = app.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_pipeline_runs_in_order_and_forwards_options(self):
        calls = []
        code, out, _ = self.run_main(
            [str(self.matches), "-d", "0.9", "-t", "1e-7", "-m", "50", "-n", "2"],
            fake_pipeline(calls),
        )
        self.assertEqual(code, app.EXIT_OK)
        self.assertEqual(out.strip(), "ТАБЛИЦЯ")
        self.assertEqual(
            [call[0] for call in calls],
            ["read_matches", "build_graph", "pagerank", "build_table", "format_table"],
        )
        self.assertEqual(calls[0][1], str(self.matches))
        self.assertEqual(calls[2], ("pagerank", 0.9, 1e-7, 50))
        self.assertEqual(calls[4], ("format_table", "table", 2))

    def test_result_is_saved_to_file(self):
        target = self.dir / "result.csv"
        code, out, _ = self.run_main(
            [str(self.matches), "-f", "csv", "-o", str(target)], fake_pipeline([])
        )
        self.assertEqual(code, app.EXIT_OK)
        self.assertEqual(target.read_text(encoding="utf-8"), "ТАБЛИЦЯ\n")
        self.assertIn("збережено", out)
        self.assertNotIn("ТАБЛИЦЯ", out)

    def test_input_data_error_is_reported_cleanly(self):
        modules = fake_pipeline([], read_error=ValueError("рядок 3: порожня назва команди"))
        code, _, err = self.run_main([str(self.matches)], modules)
        self.assertEqual(code, app.EXIT_DATA_ERROR)
        self.assertIn("рядок 3", err)

    def test_missing_part_of_the_program_is_reported_cleanly(self):
        modules = fake_pipeline([])
        modules["pagerank"] = None  # імпорт такого модуля дає ImportError
        code, _, err = self.run_main([str(self.matches)], modules)
        self.assertEqual(code, app.EXIT_NOT_READY)
        self.assertIn("ще не підключено", err)


if __name__ == "__main__":
    unittest.main()
