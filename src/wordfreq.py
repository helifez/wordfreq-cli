'''Core word-frequency helpers.'''

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence

TOKEN_RE = re.compile(r'''[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?''')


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
    '''Return rows ordered by count then first appearance.'''
    if limit <= 0:
        return []
    rows = [(word, count) for word, count in counts.items() if count >= min_count]
    rows.sort(key=lambda item: (-item[1], first_seen[item[0]]))
    return rows[:limit]
