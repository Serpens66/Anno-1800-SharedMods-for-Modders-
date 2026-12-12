# Log a native Anno 1800 call with WinDbg

The integrated Anno 1800 loader supports the documented data-mod and Lua paths. The audited loader source, metadata and installation documentation provide no entry point for loading a native DLL from a mod folder. The installed executable imports `python35.dll`, but the historical external loader used its own DLL wrapper for startup and left loading additional DLL libraries as a TODO. Compatibility of a separate in-process bootstrap with the inspected build is open. [Integrated loader source](https://github.com/jakobharder/anno-mod-loader/blob/8326b7c5a7648787c52f1252cd6e8ae60e593d1c/README.md) · [Mod metadata](https://jakobharder.github.io/anno-mod-loader/modinfo/) · [Old wrapper](https://github.com/magicalcookie/anno1800-mod-loader/blob/4c48c9a5f3842d821e180182ce9cfbf7e8b07a61/libs/python35/src/main.cc#L462-L463) · [Loader history](../reference/loader-history-and-tests.md)

For a local observation, use a debugger-managed logging breakpoint. WinDbg inserts a temporary breakpoint in process memory, logs the selected argument on a hit, and lets the original instruction run. A persistent native detour needs a separately verified loader and initialization point. [WinDbg attachment](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/windbg-user-mode-preview) · [Software breakpoints](https://learn.microsoft.com/en-us/windows-hardware/drivers/debuggercmds/bp--bu--bm--set-breakpoint-) · [Continue from a conditional breakpoint](https://learn.microsoft.com/en-us/windows-hardware/drivers/debuggercmds/gc--go-from-conditional-breakpoint-)

## Verify the target

This example was derived from the installed Windows x64 `Anno1800.exe` inspected on 2026-12-12. Its SHA-256 is `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`. The PE does not provide a useful file or product version string. Identify the running image by hash even if the launcher displays game update 18.4.

In a local single-player session, identify the process and verify the image before attaching:

```powershell
$gameProcess = @(Get-Process -Name Anno1800 -ErrorAction Stop)
if ($gameProcess.Count -ne 1 -or !$gameProcess[0].Path) {
    throw 'Identify a single running Anno1800.exe first.'
}
$expectedHash = 'b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535'
if ((Get-FileHash -LiteralPath $gameProcess[0].Path).Hash -ne $expectedHash) {
    throw 'This executable has a different hash. Re-audit the call site.'
}
$gameProcess[0] | Select-Object Id, Path
```

Attach the x64 debugger to that PID. In the debugger, confirm the module and inspect the call site before installing the logging command:

```text
lmv m Anno1800
db Anno1800+0x8b5e29 L5
u Anno1800+0x8b5e29 L1
```

The bytes must be `e8 22 a5 09 00` and the instruction must call `Anno1800+0x950350`. The offsets are relative to the loaded module base, so the debugger resolves them under ASLR. Stop the trace setup if the bytes or call target differ.

## Log the attack-notification dispatch

Replace the log path with an absolute file path in your work or output directory. Enter these commands at the debugger prompt:

```text
.logopen "C:\path\to\anno-attack-calls.log"
bp Anno1800+0x8b5e29 ".echo [anno] attack notification dispatch; dd @r9 L1; gc"
bl
g
```

The call passes a pointer in `R9` to a stack record. Its first DWORD is the notification asset GUID. Expect `0007a3d6` for `500694`, the ship warning, or `0007a795` for `501653`, the building warning. A hit records a dispatch attempt after the attack path's local checks. The [attack-notification audit](attack-notification-audit.md) traces what happens before and after the logging point.

Break into the debugger again when the observation is complete. Use `bl` to find the ID of this breakpoint, then run `bc <id>`, `.logclose` and `qd` to remove it and leave the game running. [WinDbg log files](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/keeping-a-log-file-in-windbg) · [Quit and detach](https://learn.microsoft.com/en-us/windows-hardware/drivers/debuggercmds/qd--quit-and-detach-)

**Verification.** Capstone disassembly checked the installed image's call target and the instruction sequence that writes the GUID and initializes `R9`. CDB 10.0.29708.1000 logged `0007a3d6` via the same `bp`, `dd @r9 L1` and `gc` sequence on a local `ReadFile` control call. That call returned success and read the expected eight bytes. Hardware execution breakpoints registered in CDB but produced no hit in the local control tests. The example uses the software breakpoint that hit. Live attachment and a hit in Anno remain unverified.
