#include "api.h"

#include <Windows.h>
#include <bcrypt.h>
#include <MinHook.h>

#include <algorithm>
#include <array>
#include <atomic>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <string>
#include <string_view>
#include <vector>

extern "C" {
void LoaderDetour();
void AttackDetour();
void* LoaderOriginal = nullptr;
void* AttackOriginal = nullptr;
const void* AttackCallerReturn = nullptr;
}

namespace {
namespace fs = std::filesystem;

constexpr char ExpectedHash[] = "b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535";
constexpr size_t LoaderRva = 0xA5160;
constexpr size_t AttackDispatchRva = 0x950350;
constexpr size_t AttackCallRva = 0x8B5E29;
constexpr unsigned char LoaderBytes[] = {0x48, 0x8b, 0xc4, 0x4c, 0x89, 0x40, 0x18};
constexpr unsigned char AttackBytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x54, 0x24, 0x10};
constexpr unsigned char AttackCall[] = {0xe8, 0x22, 0xa5, 0x09, 0x00};

struct Observer {
    std::string modId;
    uint32_t hook;
    AnnoHookObserver callback;
};

HANDLE logFile = INVALID_HANDLE_VALUE;
std::vector<Observer> observers;
std::atomic<uint64_t> nextSequence{0};
struct Registration {
    size_t first;
    const char* error = nullptr;

    int Reject(const char* reason) noexcept {
        error = reason;
        return 0;
    }
};

thread_local Registration* registration = nullptr;
thread_local bool notifying = false;

void Log(std::string_view message) {
    if (logFile == INVALID_HANDLE_VALUE) {
        return;
    }
    DWORD written = 0;
    WriteFile(logFile, message.data(), static_cast<DWORD>(message.size()), &written, nullptr);
}

std::string Fingerprint(const fs::path& executable) {
    std::ifstream input(executable, std::ios::binary);
    BCRYPT_HASH_HANDLE hash = nullptr;
    if (!input || BCryptCreateHash(BCRYPT_SHA256_ALG_HANDLE, &hash, nullptr, 0, nullptr, 0, 0) < 0) {
        return {};
    }
    std::array<unsigned char, 65536> buffer{};
    std::array<unsigned char, 32> digest{};
    bool good = true;
    while (input.read(reinterpret_cast<char*>(buffer.data()), buffer.size()) || input.gcount()) {
        if (BCryptHashData(hash, buffer.data(), static_cast<ULONG>(input.gcount()), 0) < 0) {
            good = false;
            break;
        }
    }
    good = good && input.eof() && !input.bad()
        && BCryptFinishHash(hash, digest.data(), static_cast<ULONG>(digest.size()), 0) >= 0;
    BCryptDestroyHash(hash);
    if (!good) {
        return {};
    }

    constexpr char digits[] = "0123456789abcdef";
    std::string result;
    result.reserve(digest.size() * 2);
    for (const auto byte : digest) {
        result.push_back(digits[byte >> 4]);
        result.push_back(digits[byte & 0x0f]);
    }
    return result;
}

int __cdecl Subscribe(const char* id, uint32_t hook, AnnoHookObserver callback) {
    auto* const current = registration;
    if (!current || current->error) {
        return 0;
    }
    if (!id || !callback
        || (hook != ANNO_HOOK_MOD_LOADER_PASS && hook != ANNO_HOOK_ATTACK_NOTIFICATION)) {
        return current->Reject("invalid hook or callback");
    }

    const std::string_view modId(id);
    if (modId.empty() || modId.size() > 64
        || modId.find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789.-_") != modId.npos) {
        return current->Reject("invalid module ID");
    }

    // One ID belongs to one module, which may subscribe to multiple hooks.
    const auto first = observers.begin() + current->first;
    if (first != observers.end() && first->modId != modId) {
        return current->Reject("a module must use one ID for all callbacks");
    }
    if (std::any_of(observers.begin(), first, [&](const Observer& observer) {
            return observer.modId == modId;
        })) {
        return current->Reject("module ID already in use");
    }
    if (std::any_of(first, observers.end(), [&](const Observer& observer) {
            return observer.hook == hook;
        })) {
        return current->Reject("hook already subscribed");
    }

    try {
        observers.push_back({std::string(modId), hook, callback});
        return 1;
    } catch (...) {
        return current->Reject("could not store subscription");
    }
}

void LogRejectedModule(const fs::path& path, std::string_view reason) {
    const auto name = path.filename().u8string();
    auto message = std::string("observer module rejected: ");
    message.append(reinterpret_cast<const char*>(name.data()), name.size());
    message.append(": ").append(reason).append("\r\n");
    Log(message);
}

void LoadObservers(const fs::path& directory) {
    if (!fs::is_directory(directory)) {
        return;
    }

    std::vector<fs::path> modules;
    for (const auto& entry : fs::directory_iterator(directory)) {
        if (entry.is_regular_file() && entry.path().extension() == L".dll") {
            modules.push_back(entry.path());
        }
    }
    std::ranges::sort(modules);
    static const AnnoHookApi api{ANNO_HOOK_API_VERSION, Subscribe};
    for (const auto& path : modules) {
        const auto module = LoadLibraryExW(path.c_str(), nullptr,
            LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR | LOAD_LIBRARY_SEARCH_SYSTEM32);
        if (!module) {
            const DWORD error = GetLastError();
            LogRejectedModule(path, "LoadLibraryExW error " + std::to_string(error));
            continue;
        }

        const auto init = reinterpret_cast<AnnoHookModInitFn>(GetProcAddress(module, "AnnoHookModInit"));
        Registration attempt{observers.size()};
        if (init) {
            registration = &attempt;
            try {
                if (init(&api) != 1 && !attempt.error) {
                    attempt.Reject("initialization failed");
                }
            } catch (...) {
                attempt.Reject("initialization threw an exception");
            }
            registration = nullptr;
        } else {
            attempt.Reject("missing AnnoHookModInit export");
        }

        if (!attempt.error && observers.size() == attempt.first) {
            attempt.Reject("no subscriptions");
        }
        if (attempt.error) {
            // Callbacks from a rejected module must be erased before its code is unloaded.
            observers.resize(attempt.first);
            FreeLibrary(module);
            LogRejectedModule(path, attempt.error);
        }
        // Keep accepted modules loaded for the entire process.
    }
    std::ranges::sort(observers, {}, &Observer::modId);
}

void Initialize() {
    wchar_t image[32768];
    const auto length = GetModuleFileNameW(nullptr, image, static_cast<DWORD>(std::size(image)));
    if (!length || length >= std::size(image)) {
        return;
    }
    const fs::path executable(image);
    const auto directory = executable.parent_path() / L"NativeModBase";
    fs::create_directories(directory);
    logFile = CreateFileW((directory / L"host.log").c_str(), FILE_APPEND_DATA,
        FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr);
    if (logFile == INVALID_HANDLE_VALUE) {
        OutputDebugStringW(L"NativeModBase: could not open host.log");
        return;
    }
    Log("ASI initialized; pid=" + std::to_string(GetCurrentProcessId()) + "\r\n");
    if (Fingerprint(executable) != ExpectedHash) {
        Log("unsupported executable SHA-256\r\n");
        return;
    }

    auto* const base = reinterpret_cast<unsigned char*>(GetModuleHandleW(nullptr));
    auto* const loader = base + LoaderRva;
    auto* const attack = base + AttackDispatchRva;
    const auto* const attackCall = base + AttackCallRva;
    if (std::memcmp(loader, LoaderBytes, sizeof LoaderBytes)
        || std::memcmp(attack, AttackBytes, sizeof AttackBytes)
        || std::memcmp(attackCall, AttackCall, sizeof AttackCall)) {
        Log("loaded instruction bytes differ\r\n");
        return;
    }

    LoadObservers(directory / L"observers");
    Log("observers=" + std::to_string(observers.size()) + "\r\n");
    if (observers.empty()) {
        return;
    }
    AttackCallerReturn = attackCall + sizeof AttackCall;
    auto status = MH_Initialize();
    const bool ownsMinHook = status == MH_OK;
    if (status == MH_OK) status = MH_CreateHook(loader, LoaderDetour, &LoaderOriginal);
    if (status == MH_OK) status = MH_CreateHook(attack, AttackDetour, &AttackOriginal);
    if (status == MH_OK) status = MH_QueueEnableHook(loader);
    if (status == MH_OK) status = MH_QueueEnableHook(attack);
    if (status == MH_OK) status = MH_ApplyQueued();
    if (status != MH_OK) {
        Log(std::string("hook setup failed: ") + MH_StatusToString(status) + "\r\n");
        if (ownsMinHook) {
            const auto rollback = MH_Uninitialize();
            if (rollback != MH_OK) {
                Log(std::string("hook rollback failed: ") + MH_StatusToString(rollback) + "\r\n");
            }
        }
        return;
    }
    Log("hooks enabled: mod_loader_pass, attack_notification\r\n");
}
} // namespace

extern "C" void Observe(uint32_t hook, uint32_t guid) noexcept {
    if (notifying) {
        return;
    }
    const DWORD lastError = GetLastError();
    notifying = true;
    const AnnoHookEvent event{hook, guid, ++nextSequence};
    for (const auto& observer : observers) {
        if (observer.hook == hook) {
            try {
                observer.callback(&event);
            } catch (...) {
                Log(observer.modId);
                Log(" observer threw\r\n");
            }
        }
    }
    notifying = false;
    SetLastError(lastError);
}

extern "C" __declspec(dllexport) void InitializeASI() noexcept {
    static std::atomic_flag initialized{};
    if (!initialized.test_and_set()) {
        try {
            Initialize();
        } catch (...) {
            Log("host initialization threw\r\n");
        }
    }
}
