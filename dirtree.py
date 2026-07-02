'''Print a pruned directory tree using a small dataclass model.'''
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator

DEFAULT_IGNORES: tuple[str, ...] = ('.git', 'node_modules', '__pycache__', '.venv')
SIZE_UNITS = ('B', 'KB', 'MB', 'GB')


@dataclass(frozen=True)
class Limits:
    '''Scan limits shared by the CLI and tests.'''

    depth: int = 3
    max_size: int | None = None
    ignores: tuple[str, ...] = DEFAULT_IGNORES

    def is_ignored(self, name: str) -> bool:
        return name in self.ignores

    def accepts_size(self, size: int) -> bool:
        return self.max_size is None or size <= self.max_size

    def can_descend(self, depth: int) -> bool:
        return depth < self.depth


@dataclass
class TreeEntry:
    '''One visible path in the rendered tree.'''

    path: Path
    depth: int
    size: int
    is_dir: bool
    children: list['TreeEntry'] = field(default_factory=list)

    @property
    def display_name(self) -> str:
        return self.path.name or str(self.path)


def parse_ignore(value: str) -> tuple[str, ...]:
    '''Turn a comma separated option into a clean tuple.'''
    names = []
    for part in value.split(','):
        name = part.strip()
        if name and name not in names:
            names.append(name)
    return tuple(names) or DEFAULT_IGNORES


def format_size(size: int) -> str:
    '''Return a compact human readable size.'''
    value = float(size)
    for unit in SIZE_UNITS:
        if value < 1024 or unit == SIZE_UNITS[-1]:
            if unit == 'B':
                return f'{int(value)} {unit}'
            return f'{value:.1f} {unit}'
        value /= 1024
    return f'{size} B'


def scan(path: Path, limits: Limits, depth: int = 0) -> TreeEntry | None:
    '''Build a TreeEntry for path, or None when pruning removes it.'''
    try:
        info = path.stat()
    except OSError:
        return None

    if path.is_dir():
        children: list[TreeEntry] = []
        if limits.can_descend(depth):
            try:
                candidates = sorted(
                    path.iterdir(),
                    key=lambda item: (not item.is_dir(), item.name.lower()),
                )
            except OSError:
                candidates = []
            for child in candidates:
                if limits.is_ignored(child.name):
                    continue
                entry = scan(child, limits, depth + 1)
                if entry is not None:
                    children.append(entry)
        return TreeEntry(path=path, depth=depth, size=0, is_dir=True, children=children)

    if not limits.accepts_size(info.st_size):
        return None
    return TreeEntry(path=path, depth=depth, size=info.st_size, is_dir=False)


def render(entry: TreeEntry, show_size: bool = True) -> Iterator[str]:
    '''Yield rendered lines for entry and its children.'''
    label = entry.display_name
    if show_size and not entry.is_dir:
        label = f'{label} [{format_size(entry.size)}]'
    indent = '  ' * entry.depth
    yield f'{indent}{label}'
    for child in entry.children:
        yield from render(child, show_size=show_size)
