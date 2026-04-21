'''Word frequency counting for text files.

The CLI keeps ties stable by recording the first position where each
normalized token appears. Inputs are expanded with pathlib and sorted before
reading, so repeated runs over the same arguments produce identical output.
'''

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence

TOKEN_RE = re.compile(r'''[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?''')
DEFAULT_TOP = 10


def tokenize(text: str) -> list[str]:
    '''Return normalized word tokens in source order.'''
    return [match.group(0).casefold() for match in TOKEN_RE.finditer(text)]


def expand_paths(patterns: Sequence[str]) -> list[Path]:
    '''Expand file paths and glob patterns into a sorted list of files.'''
    files: list[Path] = []
    seen: set[Path] = set()
    for pattern in patterns:
        raw = Path(pattern).expanduser()
        if any(char in pattern for char in '*?['):
            base = raw.parent if str(raw.parent) else Path('.')
            matches = sorted(base.glob(raw.name))
        else:
            matches = [raw]
        for path in matches:
            if not path.is_file():
                continue
            resolved = path.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            files.append(path)
    return files


def count_words(paths: Iterable[Path]) -> tuple[Counter[str], dict[str, int]]:
    '''Count tokens across paths and remember first-seen order.'''
    counts: Counter[str] = Counter()
    first_seen: dict[str, int] = {}
    order = 0
    for path in paths:
        text = path.read_text(encoding='utf-8', errors='replace')
        for word in tokenize(text):
            counts[word] += 1
            if word not in first_seen:
                first_seen[word] = order
                order += 1
    return counts, first_seen


def top_words(
    counts: Counter[str],
    first_seen: dict[str, int],
    limit: int,
    min_count: int = 1,
) -> list[tuple[str, int]]:
    '''Return (word, count) rows ordered by count then first appearance.'''
    if limit <= 0:
        return []
    rows = [(word, count) for word, count in counts.items() if count >= min_count]
    rows.sort(key=lambda item: (-item[1], first_seen[item[0]]))
    return rows[:limit]


def format_tsv(rows: Iterable[tuple[str, int]]) -> str:
    '''Format rows as a tab-separated table with a header.'''
    lines = ['word\tcount']
    lines.extend(f'{word}\t{count}' for word, count in rows)
    return '\n'.join(lines)


def format_json(rows: Iterable[tuple[str, int]]) -> str:
    '''Format rows as a JSON array of objects.'''
    payload = [{'word': word, 'count': count} for word, count in rows]
    return json.dumps(payload, ensure_ascii=False, indent=2)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='wordfreq',
        description='Count word frequencies in text files with stable ties.',
    )
    parser.add_argument('paths', nargs='+', help='Text files or glob patterns.')
    parser.add_argument('--top', type=int, default=DEFAULT_TOP, help='Rows to print.')
    parser.add_argument('--min-count', type=int, default=1, help='Minimum count.')
    parser.add_argument('--json', action='store_true', help='Emit JSON output.')
    parser.add_argument('--version', action='version', version='wordfreq 0.1.0')
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    '''Run the CLI and return a process exit code.'''
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.top < 0 or args.min_count < 1:
        parser.error('--top must be >= 0 and --min-count must be >= 1')
    try:
        paths = expand_paths(args.paths)
    except OSError as exc:
        print(f'wordfreq: {exc}', file=sys.stderr)
        return 2
    if not paths:
        print('wordfreq: no input files matched', file=sys.stderr)
        return 2
    try:
        counts, first_seen = count_words(paths)
    except OSError as exc:
        print(f'wordfreq: {exc}', file=sys.stderr)
        return 2
    rows = top_words(counts, first_seen, args.top, args.min_count)
    output = format_json(rows) if args.json else format_tsv(rows)
    print(output)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
