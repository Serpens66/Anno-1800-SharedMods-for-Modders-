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
                'confidence': dict(Counter(row.get('confidence', 'unknown') for row in functions)),
                'parameterListsUndocumented': sum(not row.get('parameters') for row in functions),
                'parameterInterpretation': 'Empty/missing parameter lists are undocumented, not zero arity.'}
    if command == 'search':
        return {key: [row for row in data.get(key, []) if literal_matches(row, text)]
                for key in ('functions', 'fields', 'edges', 'sources')}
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
                'functions': [{'rva': row['rva'], 'name': row['name'],
                               'parameterContractUndocumented': not bool(row.get('parameters')),
                               'parametersWithUnknowns': [p for p in row.get('parameters', [])
                                                         if p.get('unknown') or any(
                                                             p.get(k) is None for k in ('position', 'location', 'nativeType'))],
                               'returns': row.get('returns'), 'limitations': row.get('limitations', [])}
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

    for edge in data.get('edges', []):
        for key in ('fromRva', 'toRva'):
            try:
                checked(f'edge {key} {edge.get(key)}', address(edge[key]) in ids,
                        f'Edge endpoint has no function dossier: {edge.get(key)}')
            except (KeyError, ValueError, TypeError) as error:
                errors.append(f'Invalid edge endpoint: {error}')
        checked('edge kind', bool(edge.get('kind')), 'Edge kind missing; indirect/dataflow relations must remain distinct.')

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
    for key in ('functions', 'fields', 'edges'):
        for item in data.get(key, []):
            try:
                path = source_file(base, item['source'])
                checked(f'{key} source {item["source"]}', path.is_file() and path in pinned,
                        f'Missing or unpinned {key} source: {item["source"]}')
            except (KeyError, ValueError, TypeError) as error:
                errors.append(f'Invalid {key} source: {error}')

    receipt_path = base / 'semantic-validation.json'
    receipt = None
    try:
        receipt = json.loads(receipt_path.read_text(encoding='utf-8-sig'))
        checked('receipt binaryHash', receipt.get('binaryHash') == data.get('binaryHash'), 'Receipt binaryHash mismatch.')
        assertions = receipt.get('checks', [])
        checked('receipt assertions present', bool(assertions), 'Receipt contains no instruction evidence.')
        checked('receipt assertion count', receipt.get('assertionCount') == len(assertions), 'Receipt assertionCount mismatch.')
        checked('receipt passed', receipt.get('passed') is True and all(x.get('passed') is True for x in assertions),
                'Receipt records missing or failed assertions.')
        for assertion in assertions:
            address(assertion['rva'])
            if not bytes.fromhex(assertion['bytes']):
                raise ValueError('Empty instruction bytes in receipt.')
    except (OSError, ValueError, KeyError, TypeError) as error:
        errors.append(f'Missing or invalid semantic-validation.json evidence: {error}')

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
                if match and receipt is not None:
                    pe = pefile.PE(str(target), fast_load=True)
                    try:
                        for item in receipt.get('checks', []):
                            expected = bytes.fromhex(item['bytes'])
                            checked(f'instruction bytes {item["rva"]}',
                                    pe.get_data(address(item['rva']), len(expected)) == expected,
                                    f'Instruction bytes differ at {item["rva"]}.')
                        result['executableChecked'] = True
                    finally:
                        pe.close()
            except (OSError, ValueError, KeyError, pefile.PEFormatError) as error:
                errors.append(f'Executable verification failed: {error}')

    if vanilla is not None:
        if receipt is None:
            errors.append('Vanilla verification requires the semantic receipt.')
        else:
            prefix = 'vanillaPath/'
            hashes = receipt.get('sourceHashes', {})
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
    for command in ('search', 'function', 'field', 'edges'):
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
