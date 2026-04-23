import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

import wordfreq


class TokenizeTests(unittest.TestCase):
    def test_tokenize_normalizes_case_and_punctuation(self):
        self.assertEqual(
            wordfreq.tokenize("Don't STOP, stop! 42"),
            ["don't", 'stop', 'stop', '42'],
        )

    def test_tokenize_empty_text(self):
        self.assertEqual(wordfreq.tokenize('... ---'), [])


class CountWordsTests(unittest.TestCase):
    def test_counts_and_first_seen_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'notes.txt'
            path.write_text('beta alpha beta alpha gamma', encoding='utf-8')
            counts, first_seen = wordfreq.count_words([path])
        self.assertEqual(counts['beta'], 2)
        self.assertEqual(first_seen['beta'], 0)
        self.assertEqual(first_seen['alpha'], 1)
        rows = wordfreq.top_words(counts, first_seen, 2)
        self.assertEqual(rows, [('beta', 2), ('alpha', 2)])

    def test_min_count_filters_rows(self):
        counts = {'a': 1, 'b': 3}
        first_seen = {'a': 0, 'b': 1}
        rows = wordfreq.top_words(counts, first_seen, 10, min_count=2)
        self.assertEqual(rows, [('b', 3)])

    def test_zero_top_returns_empty(self):
        self.assertEqual(wordfreq.top_words({'a': 1}, {'a': 0}, 0), [])


class ExpandPathsTests(unittest.TestCase):
    def test_glob_is_sorted_and_deduplicated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'b.txt').write_text('b', encoding='utf-8')
            (root / 'a.txt').write_text('a', encoding='utf-8')
            paths = wordfreq.expand_paths([str(root / '*.txt'), str(root / 'a.txt')])
        self.assertEqual([path.name for path in paths], ['a.txt', 'b.txt'])

    def test_missing_pattern_returns_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = wordfreq.expand_paths([str(Path(tmp) / '*.txt')])
        self.assertEqual(paths, [])


class CliTests(unittest.TestCase):
    def test_cli_prints_tsv(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'notes.txt'
            path.write_text('beta alpha beta', encoding='utf-8')
            out = StringIO()
            with redirect_stdout(out):
                code = wordfreq.main([str(path), '--top', '2'])
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue().splitlines(), ['word\tcount', 'beta\t2', 'alpha\t1'])

    def test_cli_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'notes.txt'
            path.write_text('one two two', encoding='utf-8')
            out = StringIO()
            with redirect_stdout(out):
                code = wordfreq.main([str(path), '--json'])
        self.assertEqual(code, 0)
        payload = json.loads(out.getvalue())
        self.assertEqual(payload, [{'word': 'two', 'count': 2}, {'word': 'one', 'count': 1}])

    def test_cli_missing_input_exits_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            err = StringIO()
            with redirect_stderr(err):
                code = wordfreq.main([str(Path(tmp) / '*.txt')])
        self.assertEqual(code, 2)
        self.assertIn('no input files matched', err.getvalue())


if __name__ == '__main__':
    unittest.main()
