#pragma once

#include <stdint.h>

enum {
    ANNO_HOOK_API_VERSION = 1,
    ANNO_HOOK_MOD_LOADER_PASS = 1,
    ANNO_HOOK_ATTACK_NOTIFICATION = 2,
};

typedef struct AnnoHookEvent {
    uint32_t hook;
    uint32_t notification_guid; /* Zero for the mod loader event. */
    uint64_t sequence;          /* Shared by all subscribers to the same call. */
} AnnoHookEvent;

/* Called on the game's calling thread. Copy event data if it is needed later. */
typedef void (__cdecl *AnnoHookObserver)(const AnnoHookEvent* event);

typedef struct AnnoHookApi {
    uint32_t version;
    /* Register synchronously during AnnoHookModInit. Use the same ID for all
       hooks in this module. Any failed subscription rejects the module. */
    int (__cdecl *subscribe)(const char* mod_id, uint32_t hook, AnnoHookObserver observer);
} AnnoHookApi;

/* A plugin DLL exports an undecorated AnnoHookModInit of this type. */
typedef int (__cdecl *AnnoHookModInitFn)(const AnnoHookApi* api);
