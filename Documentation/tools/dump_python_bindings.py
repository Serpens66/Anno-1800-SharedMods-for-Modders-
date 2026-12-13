"""Bounded metadata inventory for the game's existing Python 3.5 interpreter.

Loading this file defines helpers only. Call dump_loaded_bindings explicitly.
Game modules must already be loaded: this never imports Anno6 or invokes getters.
"""

import io
import json
import sys
import types


def _type_dictionary(value):
    return type.__getattribute__(type(value), '__dict__')


def _descriptor(value):
    bases = type.__getattribute__(type(value), '__mro__')
    return any('__get__' in type.__getattribute__(base, '__dict__') for base in bases)


def _class_object(value):
    # isinstance(value, type) may consult a native proxy's __class__ getter.
    return type in type.__getattribute__(type(value), '__mro__')


def inventory_loaded_bindings(module_names=('Anno6',), max_depth=2, max_records=10000):
    """Inspect raw module/class dictionaries, keeping descriptors unevaluated."""
    for label, number, minimum in [('max_depth', max_depth, 0), ('max_records', max_records, 1)]:
        if isinstance(number, bool) or not isinstance(number, int) or number < minimum:
            raise ValueError(label + ' must be an integer >= ' + str(minimum))
    rows = []
    seen = {}
    missing = []
    truncated = [False]

    def walk(value, path, depth, origin):
        if len(rows) >= max_records:
            truncated[0] = True
            return
        kind = type.__getattribute__(type(value), '__name__')
        descriptor = _descriptor(value) and not _class_object(value)
        row = {'path': path, 'type': kind, 'origin': origin,
               'callable': callable(value), 'descriptorNotEvaluated': descriptor}
        rows.append(row)
        if id(value) in seen:
            row['aliasOf'] = seen[id(value)]
            return
        seen[id(value)] = path
        if depth >= max_depth or descriptor:
            return
        if type(value) is types.ModuleType:
            members, next_origin = vars(value), 'module-dictionary'
        elif _class_object(value):
            members = type.__getattribute__(value, '__dict__')
            next_origin = 'class-dictionary'
        elif type(value) is dict:
            members, next_origin = value, 'plain-dictionary'
        elif not callable(value):
            members, next_origin = _type_dictionary(value), 'instance-type-dictionary'
        else:
            return
        for name in sorted(key for key in members if type(key) is str and not key.startswith('_')):
            walk(members[name], path + '.' + name, depth + 1, next_origin)
            if truncated[0]:
                break

    for name in module_names:
        if not isinstance(name, str):
            raise ValueError('Module names must be strings.')
        module = sys.modules.get(name)
        if type(module) is not types.ModuleType:
            missing.append(name)
        else:
            walk(module, name, 0, 'already-loaded-module')
    return {'schemaVersion': 1, 'pythonVersion': sys.version, 'records': rows,
            'missingOrNonstandardModules': missing, 'truncated': truncated[0],
            'limits': {'maxDepth': max_depth, 'maxRecords': max_records,
                       'privateAndInheritedMembersOmitted': True},
            'gameCommandsInvoked': False, 'gettersInvoked': False,
            'interpretation': 'Dictionary presence is not callable signature, runtime acceptance or multiplayer certification.'}


def dump_loaded_bindings(output_path, module_names=('Anno6',), max_depth=2, max_records=10000):
    """Write UTF-8/CRLF metadata to the caller's explicit output file."""
    report = inventory_loaded_bindings(module_names, max_depth, max_records)
    with io.open(output_path, 'w', encoding='utf-8', newline='\r\n') as stream:
        stream.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return report
