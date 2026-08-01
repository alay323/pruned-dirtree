import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from dirtree import main


def capture(argv):
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class CliTest(unittest.TestCase):
    def test_missing_root_returns_one(self):
        code, _, err = capture(['definitely-missing-path'])
        self.assertEqual(code, 1)
        self.assertIn('cannot read', err)

    def test_negative_depth_returns_two(self):
        code, _, err = capture(['--depth', '-1', '.'])
        self.assertEqual(code, 2)
        self.assertIn('depth', err)

    def test_negative_max_size_returns_two(self):
        code, _, err = capture(['--max-size', '-1', '.'])
        self.assertEqual(code, 2)
        self.assertIn('max-size', err)

    def test_tree_output_and_no_size(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / 'alpha.txt').write_text('hello')
            code, out, err = capture([str(root), '--depth', '1', '--no-size'])
            self.assertEqual(code, 0)
            self.assertEqual(err, '')
            self.assertIn('alpha.txt', out)
            self.assertNotIn('[', out)

    def test_ignore_option_is_used(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / 'skip-me').mkdir()
            (root / 'keep.txt').write_text('data')
            code, out, _ = capture([str(root), '--ignore', 'skip-me', '--no-size'])
            self.assertEqual(code, 0)
            self.assertNotIn('skip-me', out)
            self.assertIn('keep.txt', out)
