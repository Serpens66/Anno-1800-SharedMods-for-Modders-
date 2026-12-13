"""Portable semantic queries must preserve uncertainty and reject evidence drift."""

import copy
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


TOOL = Path(__file__).resolve().parents[1] / 'tools/native_contracts.py'
SPEC = importlib.util.spec_from_file_location('native_contracts', TOOL)
native = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(native)


class ContractQueries(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / 'contracts.json'
        source = self.root / 'audit.md'
        source.write_text('Scoped evidence.\n', encoding='utf-8')
        self.data = {
            'schemaVersion': 1, 'binaryHash': 'a' * 64,
            'sources': [{'path': 'audit.md', 'sha256': hashlib.sha256(source.read_bytes()).hexdigest()}],
            'functions': [
                {'rva': '0x10', 'name': 'parse_[value]', 'source': 'audit.md',
                 'parameters': [{'position': None, 'location': None, 'nativeType': None,
                                 'meaning': 'not reconstructed', 'unit': None, 'transform': None,
                                 'unknown': 'signature missing'}], 'limitations': ['No runtime test.']},
                {'rva': '0x20', 'name': 'consumer', 'source': 'audit.md', 'parameters': []}],
            'fields': [{'owner': 'output', 'offset': '0x1', 'meaning': 'valid byte', 'source': 'audit.md'}],
            'edges': [{'fromRva': '0x10', 'toRva': '0x20', 'kind': 'virtual-target', 'source': 'audit.md'}]}
        receipt = {'binaryHash': 'a' * 64, 'passed': True, 'assertionCount': 1,
                   'checks': [{'rva': '0x10', 'bytes': 'c3', 'passed': True}]}
        (self.root / 'semantic-validation.json').write_text(json.dumps(receipt), encoding='utf-8')
        self.path.write_text(json.dumps(self.data), encoding='utf-8')

    def test_portable_integrity_without_config_or_game(self):
        result = native.verify(self.data, self.path)
        self.assertTrue(result['passed'], result['errors'])
        self.assertFalse(result['executableChecked'])
        self.assertFalse(result['runtimeTested'])

    def test_duplicate_rva_numeric_identity_rejected(self):
        duplicate = copy.deepcopy(self.data['functions'][0])
        duplicate['rva'] = '0x010'
        self.data['functions'].append(duplicate)
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('Duplicate function RVA' in x for x in result['errors']))

    def test_function_query_preserves_unknowns(self):
        found = native.query(self.data, 'function', '0x0010')
        self.assertEqual(found[0]['parameters'][0]['unknown'], 'signature missing')
        self.assertIsNone(found[0]['parameters'][0]['nativeType'])
        stats = native.query(self.data, 'stats')
        self.assertEqual(stats['parameterListsUndocumented'], 1)
        gaps = native.query(self.data, 'gaps')['functions']
        self.assertTrue(next(x for x in gaps if x['rva'] == '0x20')['parameterContractUndocumented'])

    def test_search_is_literal(self):
        self.assertEqual(len(native.query(self.data, 'search', '[value]')['functions']), 1)
        self.assertEqual(native.query(self.data, 'search', '.*')['functions'], [])

    def test_source_drift_rejected_without_repinning(self):
        original = self.data['sources'][0]['sha256']
        (self.root / 'audit.md').write_text('Changed meaning.\n', encoding='utf-8')
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('Source drift' in x for x in result['errors']))
        self.assertEqual(self.data['sources'][0]['sha256'], original)

    def test_missing_receipt_is_unavailable_not_passed(self):
        (self.root / 'semantic-validation.json').unlink()
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('semantic-validation.json' in x for x in result['errors']))

    def test_edge_requires_known_endpoint(self):
        self.data['edges'][0]['toRva'] = '0x30'
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('no function dossier' in x for x in result['errors']))

    def test_field_and_typed_edges_queries(self):
        self.assertEqual(native.query(self.data, 'field', '0x01')[0]['meaning'], 'valid byte')
        self.assertEqual(native.query(self.data, 'edges', 'consumer')[0]['kind'], 'virtual-target')

    def test_missing_parameter_contract_does_not_mean_zero(self):
        del self.data['functions'][0]['parameters']
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('do not assume zero arguments' in x for x in result['errors']))


if __name__ == '__main__':
    unittest.main()
