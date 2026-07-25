# jsondiff-cli

Compare two JSON documents and print the structural differences with paths.

## Quick start

```bash
python -m jsondiff examples/a.json examples/b.json --ignore-keys ts
```

Sample output:

```text
~ $.user.name: "Ada" -> "Grace"
+ $.user.roles[1] = "reviewer"
- $.user.handle = "ada"
```

## How it works

Both documents are decoded with the standard library, then walked in
parallel. Objects are compared by key and arrays by index. Every change
records a JSONPath style location such as `$.user.roles[1]` or `$.meta.count`.

## Options

| Flag | Default | Meaning |
| --- | --- | --- |
| `--ignore-keys` | empty | Comma separated object keys skipped at any depth |
| `--json` | off | Print the change list as JSON instead of text |
| `--quiet` | off | Print nothing and rely on the exit code |

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Documents are structurally equal |
| `1` | At least one difference was found |
| `2` | A file was missing or contained invalid JSON |

## Project layout

```text
src/jsondiff.py   diff engine and CLI
tests/            unittest coverage
examples/         sample documents
```

## Development

```bash
python -m unittest discover -s tests
python -m py_compile src/jsondiff.py
```

## Limitations

Arrays are compared position by position, so an inserted item shows up as a
run of changed entries. Keys are matched by name only; there is no schema
validation or key renaming support.
