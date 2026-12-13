# Reverse engineering tools

The local inventory was checked on 2026-12-12. The first six entries were found in the supplied portable tool directory. ILSpy was found on the local command path. The file check establishes presence and the version evidence below. Launch, debugger attachment and graphics capture compatibility with Anno 1800 remain untested.

| Tool | Local evidence | Use |
| --- | --- | --- |
| Ghidra | `ghidra-12.1.3` contains `ghidraRun.bat`. Its application properties declare version 12.1.3 and Java 21 minimum. | Import a copy of the native PE, inspect strings and cross-references, and compare decompiled output with x64 instructions. [Ghidra](https://github.com/NationalSecurityAgency/ghidra) |
| Temurin JDK | `temurin-jdk-21.0.12.1+1` contains `bin/java.exe` under the JDK root. Its release file identifies Eclipse Adoptium and Java 21.0.12.1. | Java runtime for the inspected Ghidra distribution. |
| Cutter | `cutter.exe` in the Windows x86-64 distribution directory labelled 2.4.1. | Rizin-based disassembly, cross-references, graphs and decompiler view. Cutter distributes a Ghidra decompiler integration, so agreement between the two decompiler views should still be checked against instructions and callers. [Cutter](https://cutter.re/) |
| RenderDoc | `RenderDoc_1.46_64/qrenderdoc.exe` reports product version v1.46. | Inspect captured graphics API commands, pipeline state, textures, buffers and shader resources. Use it for rendering-side evidence. [RenderDoc](https://github.com/baldurk/renderdoc) |
| `dotnet-dump` | `dotnet-tools/dotnet-dump.exe` and package directory `10.0.750501`. | Collect and inspect dumps of managed tools such as a .NET converter. [Microsoft documentation](https://learn.microsoft.com/en-us/dotnet/core/diagnostics/dotnet-dump) |
| `dotnet-stack` | `dotnet-tools/dotnet-stack.exe` and package directory `10.0.750501`. | Capture managed .NET thread stacks. [Microsoft documentation](https://learn.microsoft.com/en-us/dotnet/core/diagnostics/dotnet-stack) |
| ILSpy CLI | `ilspycmd.exe` resolved on the command path. Version unverified. | Inspect .NET assemblies when source is unavailable. Use native PE tools for Anno's native executable. [ILSpy](https://github.com/icsharpcode/ILSpy) |

Windows Debugger was also available locally for the 2026-12-12 follow-up. The x64 CDB 10.0.29708.1000 software breakpoint logged a known argument and let the control call return. See the [build-specific logging example](native-call-logging.md).

For a native investigation, use the [retained workspace native references](local-references.md) or another independently identified local copy of the game module and store the decompiler project under the research location selected in [local setup](../setup.md). Record the analyzer version and module identity with the result. For archive and serializer questions, start with the dedicated [Anno format tools](../foundations/identifiers-and-tools.md#filedbreader-conversion-pipeline). For patch selection and verification, return to the [reverse engineering workflow](README.md).

## Executed native baseline tooling (2026-12-13)

The [native baseline](baseline/README.md) extends the presence-only inventory above. Rizin 0.8.1 with its bundled Ghidra/Sleigh decompiler completed five targeted instruction/pseudocode exports against the audited Anno executable. pefile 2023.2.7 and Capstone built the full selected PE-unwind discovery index and checked known instruction anchors. The module reports Capstone 5.0.7 while its installed distribution metadata reports 5.0.9; both identities are preserved in [the compact receipt](baseline/validation.json).

The maintained native_baseline.py tool provides immutable local generations, function/caller/callee/string-lead queries, SQLite restoration and record/source verification. native_contracts.py queries and verifies the portable semantic catalogue without a local executable or database. decompile_native.py invokes separate Rizin commands with process-local SLEIGHHOME and preserves stdout/stderr, timing and fingerprints. See the baseline for exact commands and configuration.

The targeted exports do not constitute a full Ghidra project, whole-module autoanalysis or complete recovered C++ types. Large Rizin string-scan regions were skipped, and variable/prototype recovery warnings were retained. No rendering capture, game debugger attachment, live hook or new multiplayer test was performed during this work.
