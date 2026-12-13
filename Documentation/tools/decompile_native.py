"""Run targeted Rizin/Ghidra observations without modifying the game or raw evidence."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import uuid

import pefile

from workspace_paths import DOC, configured_path, output_path


def sha256(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def decompilation_observed(text, error_text, exit_code, timed_out=False):
    """Accept reconstructed anonymous or PE-named functions, not disassembly alone."""
    header = re.search(r'^\s*[^\n;{}]*\b(?:fcn|sym)\.[\w.$]+\([^\n]*\)\s*\n\s*\{', text, re.MULTILINE)
    decoder_error = any(word in error_text.casefold() for word in
                        ('error:', 'cannot decompile', 'failed to', 'not found'))
    return exit_code == 0 and not timed_out and bool(header) and '}' in text and not decoder_error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path)
    parser.add_argument('--rizin', type=Path)
    parser.add_argument('--sleigh', type=Path)
    parser.add_argument('--contracts', type=Path, default=DOC / 'reverse-engineering/baseline/contracts.json')
    parser.add_argument('--rva', action='append', required=True, help='Hex RVA; repeat for more targets.')
    parser.add_argument('--timeout', type=int, default=180, help='Per-target seconds; timed out output is retained.')
    args = parser.parse_args()
    if args.timeout < 1:
        parser.error('--timeout must be positive.')
    executable = args.exe or configured_path('gamePath') / 'Bin/Win64/Anno1800.exe'
    rizin = args.rizin or configured_path('tools.rizin')
    sleigh = args.sleigh or configured_path('tools.sleigh')
    if not executable.is_file() or not rizin.is_file() or not (sleigh / 'x86-64.sla').is_file():
        parser.error('Executable, Rizin or x86-64 Sleigh specification is unavailable.')
    contracts = json.loads(args.contracts.read_text('utf-8-sig'))
    binary_hash = sha256(executable)
    if binary_hash != contracts['binaryHash']:
        parser.error('Executable hash differs from the semantic contracts. Re-audit before selecting their targets.')
    rvas = sorted(set(int(value, 16) for value in args.rva))
    with pefile.PE(str(executable), fast_load=True) as pe:
        image_base = pe.OPTIONAL_HEADER.ImageBase
        for rva in rvas:
            section = pe.get_section_by_rva(rva)
            if section is None or not section.Characteristics & 0x20000000:
                parser.error(f'RVA 0x{rva:x} is not in an executable PE section.')
    environment = os.environ.copy()
    environment['SLEIGHHOME'] = str(sleigh.resolve())
    version = subprocess.run([str(rizin), '-v'], capture_output=True, timeout=30, env=environment)
    if version.returncode:
        parser.error('Rizin version check failed.')
    output = output_path(f'native-decompile/{binary_hash}/{uuid.uuid4().hex}')
    output.mkdir(parents=True)
    report = {
        'schemaVersion': 1, 'binaryHash': binary_hash,
        'createdUtc': datetime.now(timezone.utc).isoformat(),
        'contractsSha256': sha256(args.contracts),
        'extractorSha256': sha256(Path(__file__)),
        'pefileVersion': pefile.__version__,
        'rizinVersion': version.stdout.decode('utf-8', errors='replace').strip(),
        'rizinSha256': sha256(rizin), 'sleighX64Sha256': sha256(sleigh / 'x86-64.sla'),
        'imageBase': hex(image_base), 'targets': [],
        'limitations': 'Targeted reconstructed functions only; inferred prototypes and decompiled expressions '
                        'require instruction/caller checks. No full-module autoanalysis, live execution or ABI proof.',
    }
    for rva in rvas:
        # Separate -c arguments avoid Rizin 0.8 command-file and semicolon parsing pitfalls.
        commands = ['iI', f's 0x{image_base + rva:x}', 'af', 'pdr', 'pdg']
        command = [str(rizin), '-q', '-e', 'scr.color=0']
        for item in commands:
            command.extend(['-c', item])
        command.append(str(executable))
        prefix = output / f'{rva:08x}'
        started = datetime.now(timezone.utc)
        timed_out = False
        with prefix.with_suffix('.txt').open('wb') as stdout, prefix.with_suffix('.stderr.txt').open('wb') as stderr:
            try:
                result = subprocess.run(command, stdout=stdout, stderr=stderr, timeout=args.timeout, env=environment)
                exit_code = result.returncode
            except subprocess.TimeoutExpired:
                timed_out, exit_code = True, None
        text = prefix.with_suffix('.txt').read_text('utf-8', errors='replace')
        error_text = prefix.with_suffix('.stderr.txt').read_text('utf-8', errors='replace')
        # Exit status alone does not establish an export. Retain stderr and withhold success on backend errors.
        entry = {
            'rva': hex(rva), 'va': hex(image_base + rva), 'commands': commands,
            'elapsedSeconds': round((datetime.now(timezone.utc) - started).total_seconds(), 3),
            'exitCode': exit_code, 'timedOut': timed_out,
            'exportObserved': decompilation_observed(text, error_text, exit_code, timed_out),
            'stdout': prefix.with_suffix('.txt').name,
            'stdoutSha256': sha256(prefix.with_suffix('.txt')),
            'stderr': prefix.with_suffix('.stderr.txt').name,
            'stderrSha256': sha256(prefix.with_suffix('.stderr.txt')),
            'stderrNonempty': bool(error_text.strip()),
        }
        report['targets'].append(entry)
        print(json.dumps(entry), flush=True)
        (output / 'manifest.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\r\n')
    print(f'Output: {output}', flush=True)
    return 0 if all(entry['exportObserved'] for entry in report['targets']) else 1


if __name__ == '__main__':
    raise SystemExit(main())
