"""Local-only binaries may be absent; ordinary documentation links stay strict."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from validate_docs import validate


class LocalBinaryLinks(unittest.TestCase):
    def report(self, content):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'README.md').write_bytes(content.replace('\n', '\r\n').encode())
            return validate(root)

    def test_explicit_optional_binaries_can_be_absent(self):
        report = self.report('[Local-only: EXE](out/native-reference/build/Anno1800.exe)\n')
        self.assertEqual(report['findings'], [])
        self.assertEqual(report['unavailable_optional_local_binaries'], 1)

    def test_ordinary_missing_binary_stays_an_error(self):
        report = self.report('[EXE](out/native-reference/build/Anno1800.exe)\n')
        self.assertEqual(report['findings'][0]['error'], 'missing file')

    def test_label_cannot_hide_missing_docs_or_other_paths(self):
        for target in ('missing.md', 'out/native-reference/missing.md',
                       'out/elsewhere/Anno1800.exe', '../outside.exe'):
            with self.subTest(target=target):
                report = self.report('[Local-only: file](' + target + ')\n')
                self.assertTrue(report['findings'])
