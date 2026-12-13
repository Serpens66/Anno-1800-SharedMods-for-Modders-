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

    def add_receipt(self, name='later.json'):
        receipt = {'binaryHash': self.data['binaryHash'], 'passed': True, 'assertionCount': 1,
                   'checks': [{'rva': '0x20', 'bytes': '90', 'passed': True}]}
        path = self.root / name
        path.write_text(json.dumps(receipt), encoding='utf-8')
        self.data['evidenceReceipts'] = [{'path': name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}]
        return path

    def test_additional_receipt_preserves_initial_evidence(self):
        original = (self.root / 'semantic-validation.json').read_bytes()
        self.add_receipt()
        result = native.verify(self.data, self.path)
        self.assertTrue(result['passed'], result['errors'])
        self.assertEqual(result['evidenceReceiptsChecked'], 2)
        self.assertEqual(result['instructionAssertionsRecorded'], 2)
        self.assertEqual((self.root / 'semantic-validation.json').read_bytes(), original)

    def test_additional_receipt_drift_is_rejected(self):
        path = self.add_receipt()
        path.write_text(path.read_text().replace('90', 'c3'), encoding='utf-8')
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('receipt drift' in x for x in result['errors']))

    def test_additional_receipt_wrong_binary_is_rejected(self):
        path = self.add_receipt()
        value = json.loads(path.read_text())
        value['binaryHash'] = 'b' * 64
        path.write_text(json.dumps(value), encoding='utf-8')
        self.data['evidenceReceipts'][0]['sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('binaryHash mismatch' in x for x in result['errors']))

    def test_native_data_assertions_are_not_counted_as_instructions(self):
        path = self.add_receipt()
        value = json.loads(path.read_text())
        value['checks'][0].update({'bytes': '00000040', 'mnemonic': 'data-float32', 'evidenceKind': 'data'})
        path.write_text(json.dumps(value), encoding='utf-8')
        self.data['evidenceReceipts'][0]['sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        result = native.verify(self.data, self.path)
        self.assertTrue(result['passed'], result['errors'])
        self.assertEqual(result['byteAssertionsRecorded'], 2)
        self.assertEqual(result['instructionAssertionsRecorded'], 1)

    def test_additional_receipt_cannot_escape_or_repeat(self):
        self.add_receipt()
        self.data['evidenceReceipts'].append(copy.deepcopy(self.data['evidenceReceipts'][0]))
        self.data['evidenceReceipts'].append({'path': '../outside.json', 'sha256': 'c' * 64})
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('Duplicate evidence receipt' in x for x in result['errors']))
        self.assertTrue(any('escapes' in x for x in result['errors']))

    def test_additional_receipt_source_conflict_is_rejected(self):
        self.add_receipt()
        initial = self.root / 'semantic-validation.json'
        value = json.loads(initial.read_text())
        value['sourceHashes'] = {'vanillaPath/templates.xml': 'd' * 64}
        initial.write_text(json.dumps(value), encoding='utf-8')
        later = self.root / 'later.json'
        value = json.loads(later.read_text())
        value['sourceHashes'] = {'vanillaPath/templates.xml': 'e' * 64}
        later.write_text(json.dumps(value), encoding='utf-8')
        self.data['evidenceReceipts'][0]['sha256'] = hashlib.sha256(later.read_bytes()).hexdigest()
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('Conflicting Vanilla source fingerprints' in x for x in result['errors']))

    def test_reviewed_leaf_span_is_separate_from_runtime_verification(self):
        self.data['functions'][0]['codeRange'] = {
            'startRva': '0x10', 'endRvaExclusive': '0x11',
            'bytesSha256': hashlib.sha256(b'\xc3').hexdigest()}
        result = native.verify(self.data, self.path)
        self.assertTrue(result['passed'], result['errors'])
        self.assertEqual(result['reviewedCodeRangesRecorded'], 1)
        self.assertFalse(result['executableChecked'])
        self.data['functions'][0]['codeRange']['endRvaExclusive'] = '0x10'
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('Invalid reviewed code span' in x for x in result['errors']))

    def add_chain(self):
        chain = {'id': 'state.[bounded]', 'status': 'closed-static', 'source': 'audit.md',
                 'boundary': 'Only the documented producer-to-consumer boundary.',
                 'phases': [{'functionRva': '0x10', 'role': 'producer'},
                            {'functionRva': '0x20', 'role': 'consumer'}],
                 'remaining': ['Runtime and unexamined upstream initialization.']}
        self.data['stateChains'] = [chain]
        return chain

    def test_chain_query_preserves_scope_and_remaining_unknowns(self):
        self.add_chain()
        before = copy.deepcopy(self.data)
        found = native.query(self.data, 'chain', '[bounded]')
        self.assertEqual(len(found), 1)
        self.assertIn('Runtime', found[0]['remaining'][0])
        self.assertEqual(native.query(self.data, 'chain', '.*'), [])
        self.assertEqual(native.query(self.data, 'stats')['chainStatus'], {'closed-static': 1})
        self.assertEqual(native.query(self.data, 'gaps')['stateChains'], found)
        self.assertEqual(self.data, before)
        self.assertTrue(native.verify(self.data, self.path)['passed'])

    def test_chain_rejects_duplicate_identity_and_missing_function(self):
        chain = self.add_chain()
        self.data['stateChains'].append(copy.deepcopy(chain))
        chain['phases'][0]['functionRva'] = '0x30'
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('duplicate state-chain' in x for x in result['errors']))
        self.assertTrue(any('no function dossier' in x for x in result['errors']))

    def test_chain_does_not_accept_unqualified_completion(self):
        chain = self.add_chain()
        chain['status'] = 'fully-understood'
        del chain['boundary']
        chain['phases'] = []
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('Unknown state-chain status' in x for x in result['errors']))
        self.assertTrue(any('Missing state-chain boundary' in x for x in result['errors']))

    def test_followup_preserves_original_contract_and_requires_source(self):
        original = copy.deepcopy(self.data['functions'][0])
        self.data['functions'][0]['followups'] = [{'source': 'audit.md', 'reason': 'Closed one historical frontier.',
                                                'findings': {'state': 'bounded new consumer'}}]
        result = native.verify(self.data, self.path)
        self.assertTrue(result['passed'], result['errors'])
        found = native.query(self.data, 'function', '0x10')[0]
        for key, value in original.items():
            self.assertEqual(found[key], value)
        self.assertEqual(native.query(self.data, 'gaps')['functions'][0]['followups'], found['followups'])
        found['followups'][0]['source'] = 'unreviewed.md'
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('unpinned follow-up' in x for x in result['errors']))

    def test_chain_refinement_preserves_and_checks_prior_scope(self):
        chain = self.add_chain()
        original = copy.deepcopy(chain)
        chain['history'] = [{'snapshot': original, 'reason': 'New independently audited consumer.',
                             'previousCatalogueSha256': 'd' * 64}]
        chain['boundary'] = 'Extended producer-to-terminal-consumer boundary.'
        result = native.verify(self.data, self.path)
        self.assertTrue(result['passed'], result['errors'])
        found = native.query(self.data, 'chain', '[bounded]')[0]
        self.assertEqual(found['history'][0]['snapshot'], original)
        chain['history'][0]['snapshot']['source'] = 'not-pinned.md'
        chain['history'][0]['snapshot']['phases'][0]['functionRva'] = '0x999'
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('unpinned chain history source' in x for x in result['errors']))
        self.assertTrue(any('Invalid chain history phases' in x for x in result['errors']))

    def test_access_query_preserves_exposure_and_runtime_boundary(self):
        entry = {'id': 'event.[native]', 'source': 'audit.md', 'availability': 'static-wired',
                 'targetRvas': ['0x10'], 'runtimeTested': False,
                 'unknowns': ['Payload lifetime and multiplayer authority.']}
        self.data['accessPoints'] = [entry]
        before = copy.deepcopy(self.data)
        self.assertEqual(native.query(self.data, 'access', '[native]'), [entry])
        self.assertEqual(native.query(self.data, 'access', '.*'), [])
        self.assertEqual(native.query(self.data, 'stats')['accessAvailability'], {'static-wired': 1})
        self.assertEqual(native.query(self.data, 'gaps')['accessPoints'], [entry])
        self.assertEqual(self.data, before)
        result = native.verify(self.data, self.path)
        self.assertTrue(result['passed'], result['errors'])

    def test_access_rejects_missing_dossier_and_unqualified_readiness(self):
        self.data['accessPoints'] = [{'id': 'event.bad', 'source': 'unreviewed.md',
                                     'availability': 'ready-to-call', 'targetRvas': ['0x999']}]
        result = native.verify(self.data, self.path)
        self.assertFalse(result['passed'])
        self.assertTrue(any('accessPoints source' in error for error in result['errors']))
        self.assertTrue(any('audited function dossiers' in error for error in result['errors']))
        self.assertTrue(any('runtime acceptance' in error for error in result['errors']))


if __name__ == '__main__':
    unittest.main()
