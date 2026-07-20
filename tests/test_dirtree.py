import tempfile
import unittest
from pathlib import Path

from dirtree import Limits, format_size, parse_ignore, render, scan


class LimitsTest(unittest.TestCase):
    def test_defaults_are_sensible(self):
        limits = Limits()
        self.assertEqual(limits.depth, 3)
        self.assertIsNone(limits.max_size)

    def test_can_descend_stops_at_depth(self):
        limits = Limits(depth=1)
        self.assertTrue(limits.can_descend(0))
        self.assertFalse(limits.can_descend(1))

    def test_accepts_size_checks_limit(self):
        self.assertTrue(Limits(max_size=10).accepts_size(10))
        self.assertFalse(Limits(max_size=10).accepts_size(11))


class ParseIgnoreTest(unittest.TestCase):
    def test_strips_and_deduplicates(self):
        self.assertEqual(parse_ignore(' .git, dist,.git '), ('.git', 'dist'))

    def test_empty_value_uses_defaults(self):
        self.assertIn('.git', parse_ignore(''))


class FormatSizeTest(unittest.TestCase):
    def test_bytes(self):
        self.assertEqual(format_size(512), '512 B')

    def test_kilobytes(self):
        self.assertEqual(format_size(2048), '2.0 KB')

    def test_megabytes(self):
        self.assertEqual(format_size(3 * 1024 * 1024), '3.0 MB')


class ScanTest(unittest.TestCase):
    def test_depth_limit_keeps_shallow_entries(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / 'one').mkdir()
            (root / 'one' / 'two').mkdir()
            (root / 'one' / 'two' / 'deep.txt').write_text('x')
            entry = scan(root, Limits(depth=1))
            self.assertIsNotNone(entry)
            names = [child.display_name for child in entry.children]
            self.assertEqual(names, ['one'])
            self.assertEqual(entry.children[0].children, [])

    def test_ignore_names_are_skipped(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / '.git').mkdir()
            (root / 'keep.txt').write_text('hello')
            entry = scan(root, Limits(ignores=('.git',)))
            names = [child.display_name for child in entry.children]
            self.assertEqual(names, ['keep.txt'])

    def test_max_size_filters_large_files(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / 'small.txt').write_text('ok')
            (root / 'large.txt').write_text('x' * 20)
            entry = scan(root, Limits(max_size=5))
            names = [child.display_name for child in entry.children]
            self.assertEqual(names, ['small.txt'])

    def test_render_includes_sizes(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / 'note.txt').write_text('hello')
            entry = scan(root, Limits(depth=1))
            lines = list(render(entry))
            self.assertEqual(lines[0], root.name)
            self.assertIn('note.txt [5 B]', lines[1])
