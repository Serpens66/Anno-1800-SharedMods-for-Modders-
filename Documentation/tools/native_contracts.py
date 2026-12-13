"""Read-only queries for the portable, curated Anno native contracts.

Normal queries use only the standard library and published JSON/Markdown.
Executable verification additionally requires pefile; it never loads native code.
An empty parameters list means an undocumented argument contract, not zero arity.
"""

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path


DEFAULT_CONTRACTS = Path(__file__).resolve().parents[1] / 'reverse-engineering/baseline/contracts.json'
PARAMETER_KEYS = {'position', 'location', 'nativeType', 'meaning', 'unit', 'transform', 'unknown'}
HEX_HASH = re.compile(r'[0-9a-fA-F]{64}')
ACCESS_AVAILABILITY = {'observed-lua', 'static-wired', 'shipped-script-use', 'static-native',
                       'parallel-native-binding', 'native-only-candidate', 'candidate'}


def load_contracts(path=DEFAULT_CONTRACTS):
    """Return source data unchanged, including explicit nulls and unknowns."""
    value = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    if not isinstance(value, dict):
        raise ValueError('Contract root must be an object.')
    return value


def address(value):
    if not isinstance(value, str) or not re.fullmatch(r'0x[0-9a-fA-F]+', value):
        raise ValueError(f'Expected hexadecimal RVA, got {value!r}.')
    return int(value, 16)


def literal_matches(value, query):
    # Search is intentionally literal: punctuation never becomes a regex.
    return query.casefold() in json.dumps(value, ensure_ascii=False).casefold()


def find_functions(data, query):
    try:
        target = address(query)
    except ValueError:
        target = None
    if target is not None:
        return [row for row in data.get('functions', []) if address(row['rva']) == target]
    return [row for row in data.get('functions', [])
            if query.casefold() in row.get('name', '').casefold()]


def query(data, command, text=None):
    functions = data.get('functions', [])
    fields = data.get('fields', [])
    if command == 'stats':
        return {'binaryHash': data.get('binaryHash'), 'scope': data.get('scope'),
                'functions': len(functions), 'fields': len(fields),
                'edges': len(data.get('edges', [])),
                'stateChains': len(data.get('stateChains', [])),
                'chainStatus': dict(Counter(x.get('status', 'unknown') for x in data.get('stateChains', []))),
                'accessPoints': len(data.get('accessPoints', [])),
                'accessAvailability': dict(Counter(x.get('availability', 'unknown') for x in data.get('accessPoints', []))),
                'accessInterpretation': 'Exposure evidence is not runtime acceptance, full callable ABI or multiplayer authority.',
                'confidence': dict(Counter(row.get('confidence', 'unknown') for row in functions)),
                'parameterListsUndocumented': sum(not row.get('parameters') for row in functions),
                'parameterInterpretation': 'Empty/missing parameter lists are undocumented, not zero arity.'}
    if command == 'search':
        return {key: [row for row in data.get(key, []) if literal_matches(row, text)]
                for key in ('functions', 'fields', 'edges', 'sources', 'stateChains', 'accessPoints')}
    if command == 'access':
        return [row for row in data.get('accessPoints', []) if literal_matches(row, text)]
    if command == 'chain':
        return [row for row in data.get('stateChains', []) if literal_matches(row, text)]
    if command == 'function':
        return find_functions(data, text)
    if command == 'field':
        try:
            offset = address(text)
        except ValueError:
            offset = None
        return [row for row in fields if
                (offset is not None and address(row['offset']) == offset) or
                (offset is None and literal_matches(row, text))]
    if command == 'edges':
        selected = {address(row['rva']) for row in find_functions(data, text)}
        return [row for row in data.get('edges', []) if
                address(row['fromRva']) in selected or address(row['toRva']) in selected]
    if command == 'gaps':
        return {'limitations': data.get('limitations', []),
                'accessPoints': data.get('accessPoints', []),
                'stateChains': data.get('stateChains', []),
                'chainInterpretation': 'Closed-static applies only to the recorded boundary. Historical function limitations remain visible beside follow-up findings.',
                'functions': [{'rva': row['rva'], 'name': row['name'],
                               'parameterContractUndocumented': not bool(row.get('parameters')),
                               'parametersWithUnknowns': [p for p in row.get('parameters', [])
                                                         if p.get('unknown') or any(
                                                             p.get(k) is None for k in ('position', 'location', 'nativeType'))],
                               'returns': row.get('returns'), 'limitations': row.get('limitations', []),
                               'followups': row.get('followups', [])}
                              for row in functions if not row.get('parameters') or
                              row.get('limitations') or any(p.get('unknown') for p in row.get('parameters', []))]}
    raise ValueError(f'Unknown command: {command}')


def source_file(base, link):
    """Resolve a local evidence link; fragments do not change its source file."""
    if not isinstance(link, str) or not link or '://' in link:
        raise ValueError(f'Expected local relative source document link, got {link!r}.')
    name = link.split('#', 1)[0]
    if Path(name).is_absolute() or re.match(r'^[A-Za-z]:', name):
        raise ValueError(f'Absolute source link is not portable: {link!r}.')
    return (base / name).resolve()


def verify(data, contracts_path, exe=None, vanilla=None):
    """Check evidence integrity, never refresh pins or write receipts."""
    contracts_path = Path(contracts_path)
    base = contracts_path.resolve().parent
    errors = []
    result = {'passed': False, 'errors': errors, 'checks': [],
              'runtimeTested': False, 'executableChecked': False, 'vanillaChecked': False}

    def checked(label, condition, failure):
        result['checks'].append({'check': label, 'passed': bool(condition)})
        if not condition:
            errors.append(failure)

    checked('schemaVersion', data.get('schemaVersion') == 1, 'Unsupported or absent schemaVersion.')
    checked('binaryHash', bool(HEX_HASH.fullmatch(str(data.get('binaryHash', '')))), 'Invalid binaryHash.')
    rows = data.get('functions', [])
    ids = set()
    reviewed_ranges = []
    for row in rows:
        try:
            rva = address(row['rva'])
        except (ValueError, KeyError, TypeError) as error:
            errors.append(f'Invalid function RVA: {error}')
            continue
        checked(f'unique function {row["rva"]}', rva not in ids, f'Duplicate function RVA: {row["rva"]}')
        ids.add(rva)
        checked(f'function name {row["rva"]}', bool(row.get('name')), f'Missing function name at {row["rva"]}')
        params = row.get('parameters')
        checked(f'parameter list {row["rva"]}', isinstance(params, list), f'Missing parameter list at {row["rva"]}; do not assume zero arguments.')
        for index, parameter in enumerate(params if isinstance(params, list) else []):
            checked(f'parameter schema {row["rva"]}/{index}',
                    isinstance(parameter, dict) and PARAMETER_KEYS <= parameter.keys(),
                    f'Incomplete parameter/unknown schema at {row["rva"]}/{index}.')

    for row in rows:
        span = row.get('codeRange')
        if span is None:
            continue
        try:
            start = address(span['startRva'])
            end = address(span['endRvaExclusive'])
            valid = start == address(row['rva']) and end > start and bool(HEX_HASH.fullmatch(str(span.get('bytesSha256', ''))))
            checked(f'reviewed code range {row["rva"]}', valid, f'Invalid reviewed code span at {row["rva"]}.')
            if valid:
                reviewed_ranges.append((start, end, span['bytesSha256']))
        except (KeyError, ValueError, TypeError) as error:
            errors.append(f'Invalid reviewed code span: {error}')
    result['reviewedCodeRangesRecorded'] = len(reviewed_ranges)

    for edge in data.get('edges', []):
        for key in ('fromRva', 'toRva'):
            try:
                checked(f'edge {key} {edge.get(key)}', address(edge[key]) in ids,
                        f'Edge endpoint has no function dossier: {edge.get(key)}')
            except (KeyError, ValueError, TypeError) as error:
                errors.append(f'Invalid edge endpoint: {error}')
        checked('edge kind', bool(edge.get('kind')), 'Edge kind missing; indirect/dataflow relations must remain distinct.')

    chain_ids = set()
    for chain in data.get('stateChains', []):
        identity = chain.get('id')
        checked(f'state chain identity {identity}', isinstance(identity, str) and bool(identity) and identity not in chain_ids,
                'Missing or duplicate state-chain identity.')
        if isinstance(identity, str):
            chain_ids.add(identity)
        checked(f'state chain status {identity}', chain.get('status') in {'closed-static', 'partial-static', 'pending'},
                f'Unknown state-chain status: {identity}')
        checked(f'state chain boundary {identity}', bool(chain.get('boundary')), f'Missing state-chain boundary: {identity}')
        phases = chain.get('phases', [])
        checked(f'state chain phases {identity}', isinstance(phases, list) and len(phases) >= 2,
                f'State chain needs at least two recorded phases: {identity}')
        for phase in phases if isinstance(phases, list) else []:
            try:
                checked(f'state chain function {identity}/{phase.get("functionRva")}', address(phase['functionRva']) in ids,
                        f'State-chain phase has no function dossier: {identity}')
            except (KeyError, ValueError, TypeError) as error:
                errors.append(f'Invalid state-chain phase: {error}')

    pinned = {}
    for item in data.get('sources', []):
        try:
            path = source_file(base, item['path'])
            pinned[path] = item['sha256']
            checked(f'source {item["path"]}', path.is_file(), f'Missing source evidence: {item["path"]}')
            if path.is_file():
                checked(f'source hash {item["path"]}', hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256'],
                        f'Source drift: {item["path"]}; review the finding rather than refreshing the pin automatically.')
        except (KeyError, ValueError, TypeError, OSError) as error:
            errors.append(f'Invalid source pin: {error}')
    checked('source pins present', bool(pinned), 'No pinned source evidence is present.')
    for key in ('functions', 'fields', 'edges', 'stateChains', 'accessPoints'):
        for item in data.get(key, []):
            try:
                path = source_file(base, item['source'])
                checked(f'{key} source {item["source"]}', path.is_file() and path in pinned,
                        f'Missing or unpinned {key} source: {item["source"]}')
            except (KeyError, ValueError, TypeError) as error:
                errors.append(f'Invalid {key} source: {error}')

    access_ids = set()
    for access in data.get('accessPoints', []):
        try:
            identity = access['id']
            checked(f'access identity {identity}', isinstance(identity, str) and bool(identity) and identity not in access_ids,
                    'Missing or duplicate access-point identity.')
            access_ids.add(identity)
            checked(f'access availability {identity}', access.get('availability') in ACCESS_AVAILABILITY,
                    f'Unknown access evidence classification: {identity}')
            targets = access.get('targetRvas', [])
            checked(f'access targets {identity}', isinstance(targets, list) and bool(targets)
                    and all(address(target) in ids for target in targets),
                    f'Access point needs audited function dossiers: {identity}')
            checked(f'access limits {identity}', bool(access.get('limitations') or access.get('unknowns')),
                    f'Access point needs explicit limitations/unknowns: {identity}')
            checked(f'access runtime evidence {identity}', isinstance(access.get('runtimeTested'), bool),
                    f'Access point must separate runtime acceptance from exposure: {identity}')
        except (KeyError, ValueError, TypeError) as error:
            errors.append(f'Invalid access point: {error}')

    for row in rows:
        for followup in row.get('followups', []):
            try:
                path = source_file(base, followup['source'])
                checked(f'followup source {row["rva"]}', path.is_file() and path in pinned,
                        f'Missing or unpinned follow-up source: {row["rva"]}')
                checked(f'followup reason {row["rva"]}', bool(followup.get('reason')),
                        f'Follow-up needs an explicit reason: {row["rva"]}')
            except (KeyError, ValueError, TypeError) as error:
                errors.append(f'Invalid function follow-up: {error}')

    # A refined chain keeps its earlier scope queryable instead of rewriting history.
    for chain in data.get('stateChains', []):
        history = chain.get('history', [])
        checked(f'chain history list {chain.get("id")}', isinstance(history, list),
                'State-chain history must be a list.')
        for revision in history if isinstance(history, list) else []:
            try:
                prior = revision['snapshot']
                path = source_file(base, prior['source'])
                checked(f'chain history source {chain["id"]}', path.is_file() and path in pinned,
                        f'Missing or unpinned chain history source: {chain["id"]}')
                valid = (prior['id'] == chain['id'] and bool(prior.get('boundary'))
                         and prior.get('status') in {'closed-static', 'partial-static', 'pending'}
                         and bool(revision.get('reason'))
                         and bool(HEX_HASH.fullmatch(str(revision.get('previousCatalogueSha256', '')))))
                checked(f'chain history scope {chain["id"]}', valid,
                        f'Invalid chain history identity, scope or provenance: {chain["id"]}')
                phases = prior.get('phases', [])
                valid = (isinstance(phases, list) and len(phases) >= 2
                         and all(address(phase['functionRva']) in ids for phase in phases))
                checked(f'chain history phases {chain["id"]}', valid,
                        f'Invalid chain history phases: {chain["id"]}')
            except (KeyError, ValueError, TypeError) as error:
                errors.append(f'Invalid chain history: {error}')

    # Keep the initial dated receipt immutable; later audits add separately pinned evidence.
    receipt_specs = [('semantic-validation.json', None)]
    for item in data.get('evidenceReceipts', []):
        if not isinstance(item, dict) or not HEX_HASH.fullmatch(str(item.get('sha256', ''))):
            errors.append('Invalid additional evidence receipt specification.')
            continue
        receipt_specs.append((item.get('path'), item['sha256']))
    receipts = []
    receipt_paths = set()
    all_assertions = []
    source_hashes = {}
    for link, expected_hash in receipt_specs:
        try:
            receipt_path = source_file(base, link)
            if not receipt_path.is_relative_to(base):
                raise ValueError('Evidence receipt escapes its baseline directory.')
            if receipt_path in receipt_paths:
                raise ValueError('Duplicate evidence receipt.')
            receipt_paths.add(receipt_path)
            content = receipt_path.read_bytes()
            if expected_hash is not None:
                checked(f'receipt hash {link}', hashlib.sha256(content).hexdigest() == expected_hash,
                        f'Evidence receipt drift: {link}; preserve original evidence and review changes.')
            receipt = json.loads(content.decode('utf-8-sig'))
            checked(f'receipt binaryHash {link}', receipt.get('binaryHash') == data.get('binaryHash'), 'Receipt binaryHash mismatch.')
            assertions = receipt.get('checks', [])
            checked(f'receipt assertions present {link}', bool(assertions), 'Receipt contains no native byte evidence.')
            checked(f'receipt assertion count {link}', receipt.get('assertionCount') == len(assertions), 'Receipt assertionCount mismatch.')
            checked(f'receipt passed {link}', receipt.get('passed') is True and all(x.get('passed') is True for x in assertions),
                    'Receipt records missing or failed assertions.')
            for assertion in assertions:
                address(assertion['rva'])
                if not bytes.fromhex(assertion['bytes']):
                    raise ValueError('Empty instruction bytes in receipt.')
            for identity, digest in receipt.get('sourceHashes', {}).items():
                if identity in source_hashes and source_hashes[identity] != digest:
                    errors.append(f'Conflicting Vanilla source fingerprints: {identity}')
                source_hashes[identity] = digest
            receipts.append(receipt)
            all_assertions.extend(assertions)
        except (OSError, ValueError, KeyError, TypeError) as error:
            errors.append(f'Missing or invalid {link} evidence: {error}')
    result['evidenceReceiptsChecked'] = len(receipts)
    result['byteAssertionsRecorded'] = len(all_assertions)
    result['instructionAssertionsRecorded'] = sum(
        item.get('evidenceKind') != 'data' and not item.get('mnemonic', '').startswith('data-')
        for item in all_assertions)

    if exe is not None:
        try:
            import pefile
        except ImportError:
            errors.append('--exe requires pefile; executable checks were unavailable, not passed.')
        else:
            try:
                target = Path(exe)
                match = hashlib.sha256(target.read_bytes()).hexdigest() == data.get('binaryHash')
                checked('executable hash', match, 'Executable hash differs; do not apply old RVA assertions.')
                if match and receipts:
                    pe = pefile.PE(str(target), fast_load=True)
                    try:
                        for item in all_assertions:
                            expected = bytes.fromhex(item['bytes'])
                            checked(f'native bytes {item["rva"]}',
                                    pe.get_data(address(item['rva']), len(expected)) == expected,
                                    f'Native bytes differ at {item["rva"]}.')
                        for start, end, digest in reviewed_ranges:
                            checked(f'reviewed code bytes {hex(start)}',
                                    hashlib.sha256(pe.get_data(start, end - start)).hexdigest() == digest,
                                    f'Reviewed code span differs at {hex(start)}.')
                        result['executableChecked'] = True
                    finally:
                        pe.close()
            except (OSError, ValueError, KeyError, pefile.PEFormatError) as error:
                errors.append(f'Executable verification failed: {error}')

    if vanilla is not None:
        if not receipts:
            errors.append('Vanilla verification requires the semantic receipt.')
        else:
            prefix = 'vanillaPath/'
            hashes = source_hashes
            checked('Vanilla hash evidence present', bool(hashes), 'No Vanilla source hash evidence present.')
            for identity, expected in hashes.items():
                if not identity.startswith(prefix) or '..' in Path(identity).parts:
                    errors.append(f'Unsupported Vanilla source identity: {identity}')
                    continue
                path = Path(vanilla) / identity[len(prefix):]
                checked(f'Vanilla source {identity}', path.is_file(), f'Missing Vanilla source: {identity}')
                if path.is_file():
                    checked(f'Vanilla hash {identity}', hashlib.sha256(path.read_bytes()).hexdigest() == expected,
                            f'Vanilla source hash differs: {identity}')
            result['vanillaChecked'] = bool(hashes)
    result['passed'] = not errors
    result['limitations'] = ['Integrity checks preserve historical evidence; they do not complete a feature audit.',
                             'Exact byte comparison does not execute instructions or repeat a runtime test.']
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contracts', type=Path, default=DEFAULT_CONTRACTS)
    commands = parser.add_subparsers(dest='command', required=True)
    for command in ('stats', 'gaps'):
        commands.add_parser(command)
    for command in ('search', 'function', 'field', 'edges', 'chain', 'access'):
        commands.add_parser(command).add_argument('text')
    check = commands.add_parser('verify')
    check.add_argument('--exe', type=Path, help='Also compare module hash and recorded RVA instruction bytes (requires pefile).')
    check.add_argument('--vanilla', type=Path, help='Also compare recorded schema/default/dataset hashes under this extraction root.')
    args = parser.parse_args(argv)
    try:
        data = load_contracts(args.contracts)
        value = verify(data, args.contracts, args.exe, args.vanilla) if args.command == 'verify' else query(data, args.command, getattr(args, 'text', None))
        print(json.dumps(value, ensure_ascii=False, indent=2))
        return 1 if args.command == 'verify' and not value['passed'] else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({'error': str(error)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
