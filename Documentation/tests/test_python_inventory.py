"""The optional game-side inventory must leave native descriptors untouched."""

import ast
import importlib.util
import sys
from pathlib import Path
import types
import unittest
from unittest.mock import patch

TOOL = Path(__file__).resolve().parents[1] / 'tools/dump_python_bindings.py'
SPEC = importlib.util.spec_from_file_location('python_inventory', TOOL)
native = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(native)


class PythonInventory(unittest.TestCase):
    def test_descriptors_and_custom_attribute_access_are_not_invoked(self):
        class Guarded:
            def __getattribute__(self, name):
                raise AssertionError('Instance access forbidden: ' + name)

            @property
            def onObjectBuilt(self):
                raise AssertionError('Native getter must not run')

            def append(self, callback):
                raise AssertionError('Native command must not run')

        module = types.ModuleType('Anno6')
        module.GameEvents = Guarded()
        with patch.dict(sys.modules, {'Anno6': module}):
            report = native.inventory_loaded_bindings(max_depth=3)
        rows = {row['path']: row for row in report['records']}
        self.assertTrue(rows['Anno6.GameEvents.onObjectBuilt']['descriptorNotEvaluated'])
        self.assertTrue(rows['Anno6.GameEvents.append']['callable'])
        self.assertFalse(report['gettersInvoked'])

    def test_missing_modules_are_not_imported_and_limits_are_explicit(self):
        with patch.dict(sys.modules, {'Anno6': types.ModuleType('Anno6')}):
            report = native.inventory_loaded_bindings(('Anno6', 'does_not_exist_anno'), max_records=1)
        self.assertEqual(report['missingOrNonstandardModules'], ['does_not_exist_anno'])
        self.assertNotIn('does_not_exist_anno', sys.modules)
        with self.assertRaises(ValueError):
            native.inventory_loaded_bindings(max_records=0)
        module = types.ModuleType('Anno6')
        module.a = 1
        with patch.dict(sys.modules, {'Anno6': module}):
            report = native.inventory_loaded_bindings(max_records=1)
        self.assertTrue(report['truncated'])

    def test_source_has_python35_compatible_syntax(self):
        ast.parse(TOOL.read_text(encoding='utf-8-sig'), feature_version=(3, 5))


if __name__ == '__main__':
    unittest.main()
