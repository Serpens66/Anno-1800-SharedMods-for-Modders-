"""Recognize real named/anonymous decompiler output without accepting disassembly."""

import importlib.util
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
try:
    import decompile_native as native
except ImportError:
    native = None


@unittest.skipIf(native is None, 'Optional native exporter dependencies unavailable.')
class ExportRecognition(unittest.TestCase):
    def test_named_and_anonymous_functions(self):
        for name in ['fcn.140001000', 'sym.Anno1800.exe_PyInit_Anno6']:
            text = 'int64_t ' + name + '(void)\n{\n    return 0;\n}\n'
            self.assertTrue(native.decompilation_observed(text, 'warning: strings skipped', 0))

    def test_diagnostics_timeout_and_disassembly_do_not_pass(self):
        text = 'int64_t sym.named(void)\n{\n    return 0;\n}\n'
        self.assertFalse(native.decompilation_observed(text, 'ERROR: failed to decode', 0))
        self.assertFalse(native.decompilation_observed(text, '', 0, True))
        self.assertFalse(native.decompilation_observed(text, '', 1))
        self.assertFalse(native.decompilation_observed('call fcn.123 ; { fake }', '', 0))
        self.assertFalse(native.decompilation_observed('int64_t sym.named(void)\n{', '', 0))


if __name__ == '__main__':
    unittest.main()
