/* SPDX-License-Identifier: GPL-2.0-or-later */
.syntax unified
.arm
.section .text.entry, "ax"
.global x100t_begin_entry
x100t_begin_entry:
    push {r0-r3, r12, lr}
    bl x100t_fx_begin
    pop {r0-r3, r12, lr}
    movw r12, #:lower16:0x1cb57a4
    movt r12, #:upper16:0x1cb57a4
    bx r12

.text
.global __aeabi_uldivmod
__aeabi_uldivmod:
    push {r4, lr}
    sub sp, sp, #24
    add r12, sp, #8
    str r12, [sp]
    bl x100t_ud64
    ldrd r0, r1, [sp, #8]
    ldrd r2, r3, [sp, #16]
    add sp, sp, #24
    pop {r4, pc}

.global __aeabi_ldivmod
__aeabi_ldivmod:
    push {r4, lr}
    sub sp, sp, #24
    add r12, sp, #8
    str r12, [sp]
    bl x100t_sd64
    ldrd r0, r1, [sp, #8]
    ldrd r2, r3, [sp, #16]
    add sp, sp, #24
    pop {r4, pc}

.global x100t_registers_entry
x100t_registers_entry:
    push {r4, lr}
    bl x100t_registers_original
    mov r4, r0
    bl x100t_fx_registers_after
    mov r0, r4
    pop {r4, pc}

.global x100t_registers_original
x100t_registers_original:
    .word STOCK_REGISTERS_WORD
    b STOCK_REGISTERS_BACK

@ M57: the mod's setting IDs 0x3e0-0x3ff are classified by one table, x100t_fx_setting_slots (x100t_fx_settings.c):
@ a value index, FX_SLOT_ACTION (0xfe: the recipe rows, which have no value), FX_SLOT_PAGE (0xfd) or FX_SLOT_STOCK (0xff).
@ SLOT reg, setting: r12 = the entry, or 0xff outside the range; only r12 changes.
.macro SLOT setting
    sub r12, \setting, #0x3e0
    cmp r12, #32
    movhs r12, #0xff
    bhs 9f
    push {r3}
    movw r3, #:lower16:x100t_fx_setting_slots
    movt r3, #:upper16:x100t_fx_setting_slots
    ldrb r12, [r3, r12]
    pop {r3}
9:
.endm

@ Stock setting read: IDs in our range answer from the effects table; every other ID is stock's.
.global x100t_read_entry
x100t_read_entry:
    push {r0-r3, r12, lr}
    bl fx_settings_tick
    pop {r0-r3, r12, lr}
    SLOT r0
    cmp r12, #0xfe
    moveq r0, #0            @ M49-M53: the recipe rows have no value
    bxeq lr
    cmp r12, #0xfd
    bhs 1f                  @ pages and stock's IDs
    movw r3, #:lower16:x100t_fx_values
    movt r3, #:upper16:x100t_fx_values
    ldr r0, [r3, r12, lsl #2]
    bx lr
1:
    .word STOCK_READ_WORD
    b STOCK_READ_BACK

@ Stock setting write and apply: the same range goes to the effects table.
.global x100t_write_entry
x100t_write_entry:
    SLOT r0
    cmp r12, #0xfe
    moveq r0, #0            @ M49: RECIPES applies on OK (x100t_fx_commit), never through a write
    bxeq lr
    cmp r12, #0xfd
    bhs 1f
    push {lr}
    mov r0, r12
    bl fx_settings_changed
    mov r0, #0
    pop {pc}
1:
    .word STOCK_WRITE_WORD
    b STOCK_WRITE_BACK

.global x100t_apply_entry
x100t_apply_entry:
    SLOT r0
    cmp r12, #0xfe
    moveq r0, #0
    bxeq lr
    cmp r12, #0xfd
    bhs 1f
    push {lr}
    mov r0, r12
    bl fx_settings_changed
    mov r0, #0
    pop {pc}
1:
    .word STOCK_APPLY_WORD
    b STOCK_APPLY_BACK

@ Stock's setting-to-child-key translation: the cursor and each row's value come from it.
.global x100t_translate_entry
x100t_translate_entry:
    SLOT r2
    cmp r12, #0xfe
    moveq r0, #0            @ M49: the RECIPES list opens on its first row
    bxeq lr
    @ M46: page settings translate as stock's MOVIE SET-UP page setting does (x100t_fx_page_translate).
    cmp r12, #0xfd
    beq x100t_fx_page_translate
    bhi 1f
    movw r3, #:lower16:x100t_fx_values
    movt r3, #:upper16:x100t_fx_values
    ldr r0, [r3, r12, lsl #2]
    bx lr
1:
    .word STOCK_TRANSLATE_WORD
    b STOCK_TRANSLATE_BACK

@ Stock's custom-profile copy: the original runs from here, with the entry word it displaced.
.global x100t_copy_entry
x100t_copy_entry:
    b x100t_fx_copy
.global x100t_copy_original
x100t_copy_original:
    .word STOCK_COPY_WORD
    b STOCK_COPY_BACK

@ Stock routines effects follow: the observer sees the arguments, then stock runs with the word it displaced.
.macro OBSERVE name, observer, word, back
.global \name
\name:
    push {r0-r3, r12, lr}
    bl \observer
    pop {r0-r3, r12, lr}
    .word \word
    b \back
.endm
OBSERVE x100t_kind_entry, x100t_fx_kind, STOCK_KIND_WORD, STOCK_KIND_BACK
OBSERVE x100t_restore_entry, x100t_fx_restore, STOCK_RESTORE_WORD, STOCK_RESTORE_BACK
OBSERVE x100t_mode_entry, x100t_fx_mode, STOCK_APPLY_MODE_WORD, STOCK_APPLY_MODE_BACK
OBSERVE x100t_context_entry, x100t_fx_context, STOCK_CONTEXT_WORD, STOCK_CONTEXT_BACK

@ Status tile. Stock's chain has one block per stock film, so an added film would draw nothing. At the chain's
@ first compare an added film reports as that block's film, and the block then loads the added film's icon.
.global x100t_tile_film
x100t_tile_film:
    push {r4, lr}
    bl STOCK_SETTING_FILM
    movw r2, #:lower16:x100t_fx_tile_icons
    movt r2, #:upper16:x100t_fx_tile_icons
    mov r3, #0
    cmp r0, #64                 @ FX_TILE_ICONS in x100t_fx_recipes.c
    ldrlo r3, [r2, r0, lsl #2]
    movw r2, #:lower16:x100t_fx_tile_pending
    movt r2, #:upper16:x100t_fx_tile_pending
    str r3, [r2]
    cmp r3, #0
    movne r0, #3
    movne r1, #0
    pop {r4, pc}

.global x100t_tile_resource
x100t_tile_resource:
    movt r3, #0xff00
    movw r12, #:lower16:x100t_fx_tile_pending
    movt r12, #:upper16:x100t_fx_tile_pending
    ldr r12, [r12]
    cmp r12, #0
    movne r3, r12
    bx lr

@ Stock's menu event step. r5 and r6 hold the event and its code there.
.global x100t_commit_entry
x100t_commit_entry:
    mov r2, r5
    orr r2, r2, r6, lsl #8
    orr r2, r2, r7, lsl #16
    mov r3, r4
    b x100t_fx_commit

@ M46: the generic OK handler's return choice (0xfdd3c8, `mov r0, #0x11`). On one of our page roots OK continues at
@ stock's open sequence in the same function (STOCK_OK_OPEN, 0xfdd360); everywhere else the original instruction runs.
.global x100t_ok_entry
x100t_ok_entry:
    push {r4, lr}
    bl x100t_fx_ok_reset
    cmp r0, #0
    beq 1f
@ M48: OK on FILM EFFECTS RESET opens stock's RESET confirmation and returns its result from the generic handler,
@ whose every exit is `pop {r4, r5, fp, pc}` with no locals.
    pop {r4, lr}
    bl x100t_fx_reset_dialog
    pop {r4, r5, fp, pc}
1:  bl x100t_fx_ok_opens
    pop {r4, lr}
    cmp r0, #0
    movw r0, #0x11
    bxeq lr
    b STOCK_OK_OPEN

