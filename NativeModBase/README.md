# NativeModBase

Windows x64 observation host for Anno 1800 18.4.1412158.165275. The build is identified by the Anno1800.exe
SHA-256 recorded in host.cpp. The host checks both target prologues and the attack call site before installing either
detour. An unsupported executable or unexpected loaded bytes disable both hooks.

## Build and installation

Build with Visual Studio 2022 C++ Build Tools, the Windows SDK and CMake 3.24 or newer. From this directory:

    cmake -S . -B ../Documentation/out/native-mod-base/host-build -G "Visual Studio 17 2022" -A x64
    cmake --build ../Documentation/out/native-mod-base/host-build --config Release

CMake obtains a pinned MinHook v1.3.4 source archive and checks its SHA-256. A verified local source tree can be
supplied through FETCHCONTENT_SOURCE_DIR_MINHOOK. The result is Release/NativeModBase.asi in the build directory.

[Ultimate ASI Loader v10.1.2](https://github.com/ThirteenAG/Ultimate-ASI-Loader/releases/tag/v10.1.2) supplies the
Win64 loader. Its archive's dinput8.dll supports the version.dll proxy name. For a test with no preexisting proxy,
place that loader as version.dll next to Anno1800.exe and put NativeModBase.asi in scripts/ beside the executable.
The integrated Anno mod loader still loads normal data mods. Close the game before adding or removing the host.
If another tool already owns the proxy, keep it and use its configured ASI-loading route.

## Observer modules

Put trusted x64 observer DLLs in NativeModBase/observers/ beside the executable. An observer exports AnnoHookModInit,
takes a pointer to AnnoHookApi from api.h, checks its version and uses subscribe during initialization. Return 1 after
all required registrations succeed. Use one unique module ID per DLL and register each event at most once. A failed registration rejects
the entire module. Rejections are recorded in host.log. Observers initialize at startup and run in module-ID order. They are expected to return promptly on the invoking game thread. Event values are
read-only and valid only during the callback. The sequence identifies one original call across all observers.
The host suppresses nested observer delivery on the same thread while still passing the nested call to the original.

An observer registers through the C ABI in [api.h](api.h):

```cpp
#include "api.h"

void __cdecl ObserveLoaderPass(const AnnoHookEvent* event);

extern "C" __declspec(dllexport) int __cdecl AnnoHookModInit(const AnnoHookApi* api) {
    if (api->version != ANNO_HOOK_API_VERSION) {
        return 0;
    }
    return api->subscribe("yourname.example", ANNO_HOOK_MOD_LOADER_PASS, ObserveLoaderPass);
}
```

Build the module as an x64 DLL and implement the callback in that DLL.

| Event | When it is sent |
| --- | --- |
| ANNO_HOOK_MOD_LOADER_PASS | Before the integrated loader enters the audited patch pass. The event precedes the loader's completion message. |
| ANNO_HOOK_ATTACK_NOTIFICATION | Before the audited damage path dispatches the ship or building warning, identified by GUID. This measures dispatch attempts. |

The detours preserve the register arguments and tail-jump to the original MinHook trampolines. They expose no API for
altering arguments or suppressing calls. NativeModBase/host.log includes the process ID, observer count and activation
result. Changes to observers take effect at the next start. The prototype is designed for local single-player tests.

[Anno startup audit](../Documentation/reverse-engineering/modloader-startup.md) ·
[Attack notification audit](../Documentation/reverse-engineering/attack-notification-audit.md)

## Development and review requirements

Read [AGENTS.md](AGENTS.md) and the maintained [native safety and release gates](../Documentation/reverse-engineering/native-safety.md) before extending this host or adding native modules. They cover build identity, ABI/layout, hook failure handling, initialization, lifecycle and evidence requirements. The checklist identifies pending checks; it is not a claim that the current host has passed them.
