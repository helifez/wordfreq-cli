import json
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

import wordfreq


class JsonOutputTests(unittest.TestCase):
    def test_json_contains_stable_tie_order(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'notes.txt'
            path.write_text('beta alpha beta alpha', encoding='utf-8')
            out = StringIO()
            with redirect_stdout(out):
                code = wordfreq.main([str(path), '--json'])
        self.assertEqual(code, 0)
        payload = json.loads(out.getvalue())
        self.assertEqual(payload, [
            {'word': 'beta', 'count': 2},
            {'word': 'alpha', 'count': 2},
        ])


if __name__ == '__main__':
    unittest.main()
