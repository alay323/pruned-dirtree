# pruned-dirtree

`pruned-dirtree` prints a readable directory tree while pruning paths you do not care about. It is a small Python utility built around a dataclass model, so the scan result is easy to test and reuse.

## Quick start

Run it from the repository root:

```bash
python dirtree.py . --depth 3 --ignore .git,node_modules
```

Sample output:

```text
.
  README.md [1.9 KB]
  dirtree.py [5.6 KB]
  pyproject.toml [350 B]
  tests
    test_cli.py [1.2 KB]
    test_dirtree.py [2.4 KB]
```

The scan stops at the requested depth and skips ignored names at every level. File sizes are shown in bytes, kilobytes, or megabytes.

## How it works

The scanner returns a `TreeEntry` dataclass for each visible file or directory. `Limits` keeps the depth, size, and ignore settings in one immutable object. Rendering walks the dataclass tree and produces plain text, which keeps output stable enough for tests and shell scripts.

The CLI reads the same limits object. It returns exit code `2` for invalid arguments and `1` when the requested root cannot be read.

## Options

| Option | Default | Meaning |
| --- | --- | --- |
| `--depth` | `3` | Maximum directory depth to scan. |
| `--ignore` | `.git,node_modules,__pycache__,.venv` | Comma-separated names skipped anywhere in the tree. |
| `--max-size` | unset | Skip files larger than this many bytes. |
| `--no-size` | off | Hide file sizes in the output. |

Examples:

```bash
python dirtree.py . --depth 1 --no-size
python dirtree.py . --max-size 4096 --ignore .git,dist
```

## Output format

Directories are printed without a size. Files show their size unless `--no-size` is passed. Entries are sorted with directories first, then by lowercase name, so repeated runs produce the same text.

## Project layout

- `dirtree.py` contains the dataclasses, scanner, renderer, and CLI.
- `tests/test_dirtree.py` covers depth, ignore, and size filtering.
- `tests/test_cli.py` covers argument handling and exit codes.
- `pyproject.toml` stores project metadata.

## Development and tests

The project uses only the Python standard library.

```bash
python -m unittest discover -s tests -v
python -m py_compile dirtree.py
```

## Limitations and license

Symlinks are followed only as ordinary path entries and are not expanded specially. The size limit applies to files, not to the total size of a directory. This project is released under the MIT license; see `LICENSE`.
