option casemap:none

EXTERN Observe:PROC
EXTERN LoaderOriginal:QWORD
EXTERN AttackOriginal:QWORD
EXTERN AttackCallerReturn:QWORD

.code

; Keep the game's complete register argument state, then tail-jump to the
; trampoline with its original return address and stack arguments intact.
SAVE_ARGS MACRO
    sub rsp, 0B8h
    .allocstack 0B8h
    .endprolog
    mov [rsp+20h], rax
    mov [rsp+28h], rcx
    mov [rsp+30h], rdx
    mov [rsp+38h], r8
    mov [rsp+40h], r9
    mov [rsp+48h], r10
    mov [rsp+50h], r11
    movdqu [rsp+58h], xmm0
    movdqu [rsp+68h], xmm1
    movdqu [rsp+78h], xmm2
    movdqu [rsp+88h], xmm3
    movdqu [rsp+98h], xmm4
    movdqu [rsp+0A8h], xmm5
ENDM

RESTORE_ARGS MACRO
    movdqu xmm0, [rsp+58h]
    movdqu xmm1, [rsp+68h]
    movdqu xmm2, [rsp+78h]
    movdqu xmm3, [rsp+88h]
    movdqu xmm4, [rsp+98h]
    movdqu xmm5, [rsp+0A8h]
    mov rax, [rsp+20h]
    mov rcx, [rsp+28h]
    mov rdx, [rsp+30h]
    mov r8, [rsp+38h]
    mov r9, [rsp+40h]
    mov r10, [rsp+48h]
    mov r11, [rsp+50h]
    add rsp, 0B8h
ENDM

LoaderDetour PROC FRAME
    SAVE_ARGS
    mov ecx, 1
    xor edx, edx
    call Observe
    RESTORE_ARGS
    jmp QWORD PTR [LoaderOriginal]
LoaderDetour ENDP

AttackDetour PROC FRAME
    SAVE_ARGS
    ; Only the audited attack-notification caller has this payload contract.
    mov rax, [rsp+0B8h]
    cmp rax, QWORD PTR [AttackCallerReturn]
    jne attack_done
    mov edx, [r9]
    cmp edx, 500694
    je attack_observe
    cmp edx, 501653
    jne attack_done
attack_observe:
    mov ecx, 2
    call Observe
attack_done:
    RESTORE_ARGS
    jmp QWORD PTR [AttackOriginal]
AttackDetour ENDP

END
