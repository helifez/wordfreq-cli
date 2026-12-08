import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

import wordfreq


class MinCountGuardTests(unittest.TestCase):
    def test_min_count_can_filter_everything(self):
        counts = {'alpha': 1, 'beta': 2}
        first_seen = {'alpha': 0, 'beta': 1}
        self.assertEqual(wordfreq.top_words(counts, first_seen, 10, min_count=3), [])

    def test_zero_top_returns_no_rows(self):
        counts = {'alpha': 1}
        self.assertEqual(wordfreq.top_words(counts, {'alpha': 0}, 0), [])


if __name__ == '__main__':
    unittest.main()
