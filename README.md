# wordfreq-cli

Count word frequencies across text files. Ties are resolved by first appearance in the input stream, so repeated runs over the same sorted file list produce the same output.

## Quick start

```sh
python src/wordfreq.py notes/*.txt --top 20
```

Sample output:

```text
word    count
the     1842
and     903
release 417
```

## Flags

| Flag | Default | Meaning |
| --- | --- | --- |
| paths | required | Files or glob patterns. Shell expansion and internal globbing both work. |
| --top N | 10 | Maximum rows to print. |
| --min-count N | 1 | Drop words with fewer than N occurrences. |
| --json | off | Emit a JSON array instead of TSV. |
| --version | | Print the version and exit. |

## Input rules

- Tokens are ASCII letters and digits; apostrophes inside a token are kept.
- Matching is case-insensitive; output words are lowercased.
- Files are read as UTF-8 with replacement for invalid bytes.
- Glob matches are sorted before reading, keeping ties stable.
- Empty files and files with no tokens are ignored.

## Output formats

Default output is tab-separated with a header:

```text
word    count
the     1842
and     903
```

`--json` output:

```json
[
  {"word": "the", "count": 1842},
  {"word": "and", "count": 903}
]
```

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Counts printed. |
| 2 | Bad arguments, missing input, or read failure. |

## Tests

```sh
python -m unittest discover -s tests -v
```

Source: https://github.com/helifez/wordfreq-cli
