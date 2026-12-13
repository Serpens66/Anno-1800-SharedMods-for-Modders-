"""Structural native-index tests use a synthetic PE, never the installed game."""

from contextlib import closing, redirect_stderr
import io
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import native_baseline as native

try:
    import capstone
    import pefile
    NATIVE_TOOLS = True
except ImportError:
    NATIVE_TOOLS = False


def tiny_pe():
    """Two unwind ranges, a direct call, unresolved IAT call and string reference."""
    raw = bytearray(0x800)
    raw[:2] = b"MZ"
    struct.pack_into("<I", raw, 0x3C, 0x80)
    raw[0x80:0x84] = b"PE\0\0"
    struct.pack_into("<HHIIIHH", raw, 0x84, 0x8664, 3, 0, 0, 0, 0xF0, 0x22)
    optional = 0x98
    struct.pack_into("<H", raw, optional, 0x20B)
    struct.pack_into("<I", raw, optional + 16, 0x1000)
    struct.pack_into("<Q", raw, optional + 24, 0x140000000)
    struct.pack_into("<II", raw, optional + 32, 0x1000, 0x200)
    struct.pack_into("<II", raw, optional + 56, 0x4000, 0x200)
    struct.pack_into("<H", raw, optional + 68, 3)
    struct.pack_into("<I", raw, optional + 108, 16)
    struct.pack_into("<II", raw, optional + 112 + 3 * 8, 0x2000, 24)
    for index, (name, rva, offset, characteristics) in enumerate((
        (b".text", 0x1000, 0x200, 0x60000020),
        (b".pdata", 0x2000, 0x400, 0x40000040),
        (b".rdata", 0x3000, 0x600, 0x40000040),
    )):
        location = optional + 0xF0 + index * 40
        struct.pack_into("<8sIIIIIIHHI", raw, location, name, 0x200, rva, 0x200, offset, 0, 0, 0, 0, characteristics)
    code = (b"\xe8" + struct.pack("<i", 0x1100 - 0x1005)
            + b"\xff\x15" + struct.pack("<i", 0x3040 - 0x100B)
            + b"\x48\x8d\x0d" + struct.pack("<i", 0x3020 - 0x1012)
            + b"\xe9" + struct.pack("<i", 0x1100 - 0x1017) + b"\xc3")
    raw[0x200:0x200 + len(code)] = code
    raw[0x300] = 0xC3
    struct.pack_into("<IIIIII", raw, 0x400, 0x1000, 0x1018, 0x3000, 0x1100, 0x1101, 0x3000)
    raw[0x600:0x604] = b"\x01\0\0\0"
    raw[0x620:0x62F] = b"Synthetic text\0"
    return bytes(raw)


class ContractTests(unittest.TestCase):
    def test_hash_binding_and_unknown_argument_preservation(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "contracts.json"
            value = {"binaryHash": "a" * 64, "functions": [{"rva": "0x1000", "name": "Candidate", "parameters": [{"type": None, "confidence": "unknown"}]}]}
            native.write_json(path, value)
            rows, digest = native.read_contracts(path, "a" * 64)
            self.assertEqual(rows[0]["rva"], 4096)
            self.assertIsNone(rows[0]["parameters"][0]["type"])
            self.assertEqual(digest, native.sha256(path))
            with self.assertRaisesRegex(ValueError, "different binary hash"):
                native.read_contracts(path, "b" * 64)

    def test_pointer_cannot_escape_research_root(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "CURRENT.json"
            native.write_json(path, {"directory": "../other"})
            with self.assertRaisesRegex(ValueError, "escapes"):
                native.resolve_baseline(path)

    def test_existing_writer_lock_is_not_removed(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "writer.lock"
            path.write_text("existing writer", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "writer lock exists"):
                with native.exclusive_lock(path):
                    self.fail("Concurrent writer entered lock.")
            self.assertEqual(path.read_text("utf-8"), "existing writer")

    def test_lua_catalogue_is_hash_bound_and_preserves_weak_leads(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "lua.json"
            native.write_json(path, {"sha256": "a" * 64, "entries": [
                {"name": "callable", "kind": "direct-c-function", "wrapper_rva": "0x1000"},
                {"name": "adjacent", "kind": "field-followed-by-c-closure", "wrapper_rva": "0x1100"},
                {"name": "value", "kind": "field-assignment", "wrapper_rva": None},
            ]})
            rows, _ = native.read_lua_leads(path, "a" * 64)
            self.assertEqual([row["name"] for row in rows], ["callable", "adjacent"])
            self.assertTrue(all(row["confidence"] == "candidate" for row in rows))
            self.assertEqual(rows[1]["registrationKind"], "field-followed-by-c-closure")
            with self.assertRaisesRegex(ValueError, "different binary hash"):
                native.read_lua_leads(path, "b" * 64)

    def test_sqlite_integer_preserves_signed_limits_and_omits_unsigned_overflow(self):
        self.assertEqual(native.sqlite_integer((1 << 63) - 1), (1 << 63) - 1)
        self.assertEqual(native.sqlite_integer(-(1 << 63)), -(1 << 63))
        self.assertIsNone(native.sqlite_integer(0xFFFFFFFFFFFFFFFF))


@unittest.skipUnless(NATIVE_TOOLS, "Optional pefile and Capstone are required for native indexing.")
class DecoderTests(unittest.TestCase):
    def test_unresolved_call_and_external_jump_remain_distinct(self):
        disassembler = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
        code = b"\xe8\x00\x01\x00\x00\xff\xd0\xeb\xf7\xe9\x00\x02\x00\x00"
        decoded, edges, references = native.decode_range(code, 0x1000, 0x1000 + len(code), disassembler)
        self.assertEqual(decoded["undecoded_tail_bytes"], 0)
        self.assertEqual([edge["kind"] for edge in edges], ["direct-call", "indirect-call", "external-jump-candidate"])
        self.assertIsNone(edges[1]["target_rva"])
        self.assertEqual(references, [])

    def test_undecodable_tail_is_reported_without_resynchronization(self):
        disassembler = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
        decoded, _, _ = native.decode_range(b"\xc3\x0f", 0x1000, 0x1002, disassembler)
        self.assertEqual(decoded["decoded_bytes"], 1)
        self.assertEqual(decoded["undecoded_tail_bytes"], 1)

    def test_sign_extended_branch_remains_raw_outside_module_evidence(self):
        disassembler = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
        decoded, edges, _ = native.decode_range(b"\xe8\x00\x00\x00\x80", 0x1000, 0x1005, disassembler)
        self.assertEqual(decoded["decoded_bytes"], 5)
        self.assertGreater(edges[0]["target_rva"], (1 << 63) - 1)
        row = native.classify_target(edges[0], 0x4000, [{"rva": 0x1000, "virtual_size": 0x200}])
        self.assertEqual(row["target_status"], "outside-module")
        self.assertFalse(row["target_is_executable"])
        self.assertIsNone(native.sqlite_integer(row["target_rva"]))


@unittest.skipUnless(NATIVE_TOOLS, "Optional pefile and Capstone are required for native indexing.")
class SyntheticBaselineTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.executable = self.root / "Synthetic.exe"
        self.executable.write_bytes(tiny_pe())
        self.contracts = self.root / "contracts.json"
        native.write_json(self.contracts, {"binaryHash": native.sha256(self.executable), "functions": [{"rva": "0x1000", "name": "SyntheticEntry", "confidence": "candidate"}]})
        self.patcher = patch.object(native, "output_path", lambda relative="": self.root / "out" / relative)
        self.patcher.start()
        self.directory, self.manifest = native.build(self.executable, self.contracts)

    def tearDown(self):
        self.patcher.stop()
        self.temporary.cleanup()

    def test_real_pe_decode_queries_rva_va_and_names(self):
        self.assertEqual(self.manifest["record_files"]["ranges.jsonl"]["records"], 2)
        self.assertEqual(self.manifest["structural_coverage"]["decoded_bytes"], 25)
        for token in ("0x1002", "0x140001002", "SyntheticEntry"):
            result = native.query(self.directory, "function", token)
            self.assertEqual(result["ranges"][0]["range"]["rva"], 0x1000)
        callers = native.query(self.directory, "callers", "0x1100")
        self.assertEqual(len(callers["edges"]), 2)
        self.assertIn("unresolved", callers["coverage"])
        refs = native.query(self.directory, "search", "Synthetic text")
        self.assertEqual(refs["matches"]["refs"][0]["target_rva"], 0x3020)
        missing = native.query(self.directory, "function", "0x1200")
        self.assertEqual(missing["ranges"], [])

    def test_restore_checks_records_and_preserves_manifest(self):
        manifest_hash = native.sha256(self.directory / "manifest.json")
        (self.directory / "index.sqlite").unlink()
        native.create_database(self.directory)
        self.assertEqual(native.sha256(self.directory / "manifest.json"), manifest_hash)
        with (self.directory / "edges.jsonl").open("a", encoding="utf-8") as stream:
            stream.write("{}\n")
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            native.create_database(self.directory)

    def test_repeated_build_reuses_generation_and_changed_semantics_preserve_history(self):
        pointer = self.root / "out/native/CURRENT.json"
        first_manifest = native.sha256(self.directory / "manifest.json")
        repeated, _ = native.build(self.executable, self.contracts)
        self.assertEqual(repeated, self.directory)
        native.write_json(self.contracts, {"binaryHash": native.sha256(self.executable), "functions": [{"rva": "0x1000", "name": "RevisedLabel"}]})
        changed, _ = native.build(self.executable, self.contracts)
        self.assertNotEqual(changed, self.directory)
        self.assertEqual(native.sha256(self.directory / "manifest.json"), first_manifest)
        self.assertEqual(native.resolve_baseline(pointer), changed.resolve())

    def test_limits_report_actual_totals(self):
        result = native.query(self.directory, "function", "0x1000", limit=1)["ranges"][0]
        self.assertEqual(result["outgoing_edges_total"], 3)
        self.assertTrue(result["outgoing_edges_truncated"])
        callers = native.query(self.directory, "callers", "0x1100", limit=1)
        self.assertEqual(callers["total"], 2)
        self.assertTrue(callers["truncated"])

    def test_leaf_without_unwind_keeps_exact_callers_and_unknown_body(self):
        raw = bytearray(tiny_pe())
        # Remove the second unwind entry while keeping its real code and callers.
        struct.pack_into("<I", raw, 0x98 + 112 + 3 * 8 + 4, 12)
        self.executable.write_bytes(raw)
        native.write_json(self.contracts, {"binaryHash": native.sha256(self.executable),
                          "functions": [{"rva": "0x1100", "name": "AuditedLeaf", "parameters": []}]})
        directory, _ = native.build(self.executable, self.contracts)
        for token in ("AuditedLeaf", "0x1100", "0x140001100"):
            result = native.query(directory, "function", token, limit=1)
            self.assertFalse(result["indexed_body"])
            self.assertEqual(len(result["unmapped_contracts"]), 1)
            self.assertEqual(result["incoming_edges_total"], 2)
            self.assertTrue(result["incoming_edges_truncated"])
            callers = native.query(directory, "callers", token)
            self.assertEqual(len(callers["edges"]), 2)
            callees = native.query(directory, "callees", token)
            self.assertIsNone(callees["total"])
            self.assertIn("unavailable", callees["status"])

    def test_verify_rejects_modified_database_with_unchanged_counts(self):
        import sqlite3
        with closing(sqlite3.connect(self.directory / "index.sqlite")) as connection:
            connection.execute("UPDATE contracts SET payload=?", ('{"name":"altered"}',))
            connection.commit()
        with redirect_stderr(io.StringIO()) as errors:
            with self.assertRaises(SystemExit):
                native.main(["verify", "--baseline", str(self.directory)])
        self.assertIn("SQLite content differs", errors.getvalue())

    def test_verify_rejects_a_different_current_executable(self):
        wrong = self.root / "Different.exe"
        wrong.write_bytes(b"not the audited build")
        with redirect_stderr(io.StringIO()) as errors:
            with self.assertRaises(SystemExit):
                native.main(["verify", "--baseline", str(self.directory), "--exe", str(wrong)])
        self.assertIn("Current module hash differs", errors.getvalue())

    def test_restore_preserves_huge_targets_and_nonaddress_import_order(self):
        from contextlib import closing
        import sqlite3
        edges = list(native.jsonl_rows(self.directory / "edges.jsonl"))
        edges[0]["target_rva"] = 0xFFFFFFFF80001005
        edges[0]["target_status"] = "outside-module"
        with (self.directory / "edges.jsonl").open("w", encoding="utf-8", newline="\r\n") as stream:
            for row in edges:
                stream.write(native.canonical(row) + "\n")
        imports = [{"rva": 0x3080, "name": "first"}, {"rva": 0x3040, "name": "second"}]
        with (self.directory / "imports.jsonl").open("w", encoding="utf-8", newline="\r\n") as stream:
            for row in imports:
                stream.write(native.canonical(row) + "\n")
        manifest = self.manifest.copy()
        manifest["record_files"] = {**manifest["record_files"]}
        for name, count in (("edges.jsonl", len(edges)), ("imports.jsonl", len(imports))):
            manifest["record_files"][name] = {"sha256": native.sha256(self.directory / name), "records": count}
        native.write_json(self.directory / "manifest.json", manifest)
        native.create_database(self.directory)
        with closing(sqlite3.connect(self.directory / "index.sqlite")) as connection:
            indexed, payload = connection.execute("SELECT target_rva,payload FROM edges ORDER BY rowid LIMIT 1").fetchone()
            self.assertIsNone(indexed)
            self.assertEqual(json.loads(payload)["target_rva"], 0xFFFFFFFF80001005)
            self.assertEqual([row[0] for row in connection.execute("SELECT name FROM imports ORDER BY rowid")], ["first", "second"])
        self.assertEqual(native.main(["verify", "--baseline", str(self.directory)]), 0)


if __name__ == "__main__":
    unittest.main()
