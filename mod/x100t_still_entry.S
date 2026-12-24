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

@ M58 ULTRAFINE: replaces submit's BL of prepare_tables (0x1cb5590). Stock prepares first, with its arguments
@ unchanged (r0 channel, r1 scale, r2 option, r3 kind); then x100t_fx_quality_prepared(channel, scale, kind).
.global x100t_prepare_entry
x100t_prepare_entry:
    push {r0, r1, r3, lr}
    bl STOCK_PREPARE
    pop {r0, r1, r2, lr}
    b x100t_fx_quality_prepared

.global x100t_registers_original
x100t_registers_original:
    .word STOCK_REGISTERS_WORD
    b STOCK_REGISTERS_BACK

@ M57: the mod's setting IDs 0x3e0-0x3ff (M64: 0x3e0-0x40f; M65: 0x3e0-0x45f) are classified by one table, x100t_fx_setting_slots (x100t_fx_settings.c):
@ a value index, FX_SLOT_ACTION (0xfe: the recipe rows, which have no value), FX_SLOT_PAGE (0xfd) or FX_SLOT_STOCK (0xff).
@ SLOT reg, setting: r12 = the entry, or 0xff outside the range; only r12 changes.
.macro SLOT setting
    sub r12, \setting, #0x3e0
    cmp r12, #128           @ M65: 0x3e0-0x45f (FX_SETTING_SPAN; M64: 48)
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
#if defined(X100T_CUSTOM_BKT) || defined(X100T_FILM_ROLL)
    push {r0-r3, r12, lr}   @ M87: a locked roll's film and tone settings take no write
    bl x100t_stock_write
    cmp r0, #0
    pop {r0-r3, r12, lr}
    movne r0, #0
    bxne lr
#endif
    .word STOCK_WRITE_WORD
    b STOCK_WRITE_BACK

.global x100t_apply_entry
x100t_apply_entry:
    movw r12, #0x1a6        @ M72: HIGHLIGHT / SHADOW TONE keys (r1) first go to x100t_fx_tone_chosen(setting, key)
    cmp r0, r12
    addne r12, r12, #1
    cmpne r0, r12
    bne 8f
    push {r0-r3, r12, lr}
    bl x100t_fx_tone_chosen
    pop {r0-r3, r12, lr}
8:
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
#if defined(X100T_CUSTOM_BKT) || defined(X100T_FILM_ROLL)
    push {r0-r3, r12, lr}
    bl x100t_stock_write
    cmp r0, #0
    pop {r0-r3, r12, lr}
    movne r0, #0
    bxne lr
#endif
    .word STOCK_APPLY_WORD
    b STOCK_APPLY_BACK

#if defined(X100T_CUSTOM_BKT) || defined(X100T_FILM_ROLL)
@ M87: every photo's development (the call at 0x117d380, r0 the capture stage, two more arguments on the stack).
.global x100t_develop_entry
x100t_develop_entry:
    push {r0-r3, r12, lr}
    bl x100t_photo_developing
    pop {r0-r3, r12, lr}
    b STOCK_DEVELOP
#endif

@ Stock's setting-to-child-key translation: the cursor and each row's value come from it.
.global x100t_translate_entry
x100t_translate_entry:
    movw r12, #0x189        @ M58: IMAGE QUALITY's key, as stock translates it, then x100t_fx_quality_key
    cmp r2, r12
    beq 7f
    movw r12, #0x184        @ M75: IMAGE SIZE's key, as stock translates it, then x100t_shape_key
    cmp r2, r12
    beq 5f
    movw r12, #0x1a6        @ M72: HIGHLIGHT / SHADOW TONE's key, then x100t_fx_tone_key(key, setting)
    cmp r2, r12
    addne r12, r12, #1
    cmpne r2, r12
    beq 6f
    SLOT r2
    cmp r12, #0xfe
    bne 2f
    push {r4, lr}           @ M73: RECIPES opens on the active recipe's row; every other recipe row on its first row
    mov r0, r2
    bl x100t_fx_action_value
    pop {r4, pc}
2:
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
7:
    push {r4, lr}
    bl 1b
    bl x100t_fx_quality_key
    pop {r4, pc}
5:
    push {r4, lr}
    bl 1b
    bl x100t_shape_key
    pop {r4, pc}
6:
    push {r4, lr}
    mov r4, r2
    bl 1b
    mov r1, r4
    bl x100t_fx_tone_key
    pop {r4, pc}

@ M72 half-step tone: replaces each BL of stock's tone grid lookup 0x93b4cc(key, out) (TONE_SITES in still_effects.py).
@ Stock looks the key up as before; then x100t_fx_tone_after(key, out) mixes a half step into out when one is in effect.
.global x100t_tone_lookup_entry
x100t_tone_lookup_entry:
    push {r0, r1, r4, lr}
    bl STOCK_TONE_LOOKUP
    pop {r0, r1}
    bl x100t_fx_tone_after
    pop {r4, pc}

@ M58 ULTRAFINE: replaces the BL of 0x9150a4 at the common exit (0x10836ec) of IMAGE QUALITY's key switch, where
@ r5 is the chosen key: x100t_fx_quality_chosen(key), then stock composes setting 0x189 and returns to the switch.
.global x100t_quality_entry
x100t_quality_entry:
    push {r0-r3, r12, lr}
    mov r0, r5
    bl x100t_fx_quality_chosen
    pop {r0-r3, r12, lr}
    b STOCK_QUALITY_COMPOSE

@ M75 IMAGE SIZE: replace the two setter BLs of stock's IMAGE SIZE case (0x10835d0, r5 = key, r0 = the table's size
@ or aspect word). x100t_shape_size_of / x100t_shape_aspect_of pass stock keys' words through and give an added key's
@ size and stock's 3:2 (and record the choice); then stock's setter runs.
.global x100t_size_entry
x100t_size_entry:
    push {r1-r4, r12, lr}
    mov r1, r0
    mov r0, r5
    bl x100t_shape_size_of
    pop {r1-r4, r12, lr}
    b STOCK_SET_IMAGE_SIZE

@ M75 IMAGE SIZE footer: the join of stock's footer (0x19e7928, r5 width, r4 height, r6 the cursor's key) branches
@ here; x100t_shape_footer gives an added key's crop, then stock's displaced mov and the megapixel call continue.
.global x100t_footer_entry
x100t_footer_entry:
    push {r0-r3, r12, lr}
    mov r0, r6
    mov r1, r5
    mov r2, r4
    bl x100t_shape_footer
    lsr r4, r0, #16
    uxth r5, r0
    pop {r0-r3, r12, lr}
    mov r0, r5
    b STOCK_FOOTER_BACK

.global x100t_aspect_entry
x100t_aspect_entry:
    push {r1-r4, r12, lr}
    mov r1, r0
    mov r0, r5
    bl x100t_shape_aspect_of
    pop {r1-r4, r12, lr}
    b STOCK_SET_ASPECT

@ Stock's custom-profile copy: the original runs from here, with the entry word it displaced.
.global x100t_copy_entry
x100t_copy_entry:
    b x100t_fx_copy
@ M82 (X100T_M82_INTERWORKING_AUDIT.md): typed as an ARM function, so a call from Thumb code (x100t_fx_profiles.c
@ with X100T_THUMB) links as BLX; an untyped label linked as a Thumb BL into ARM code (run m82-tq-thumb-m50-fav-assign).
.global x100t_copy_original
.type x100t_copy_original, %function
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

@ M65 MONOCHROMATIC COLOR availability: stock's row state routine (0x10857a0: r0 the page's setting, r1 the row's key;
@ 2 dims the row and the cursor skips it). Rows x100t_fx_row_disabled names answer 2; every other row runs stock's
@ routine with the word displaced here.
.global x100t_row_state_entry
x100t_row_state_entry:
    push {r0, r2, r3, r4, r12, lr}  @ M75: an added IMAGE SIZE key is asked as its size's 3:2 key (x100t_shape_row_key)
    bl x100t_shape_row_key
    mov r1, r0
    pop {r0, r2, r3, r4, r12, lr}
    push {r0-r3, r12, lr}
    bl x100t_fx_row_disabled
    cmp r0, #0
    pop {r0-r3, r12, lr}
    movne r0, #2
    bxne lr
    .word STOCK_ROW_STATE_WORD
    b STOCK_ROW_STATE_BACK

@ M65 RAW CONVERSION added films. The commit routine 0x1074668 (r0 setting, r1 key): an added film's key is stored by
@ x100t_raw_commit; every other commit runs stock's routine with the word displaced here.
.global x100t_raw_commit_entry
x100t_raw_commit_entry:
    push {r0-r3, r12, lr}
    bl x100t_raw_commit
    cmp r0, #0
    pop {r0-r3, r12, lr}
    bxne lr
    .word STOCK_RAW_COMMIT_WORD
    b STOCK_RAW_COMMIT_BACK

@ Development's color-code switch (0x1d2dfbc: ldr r3, [r4, #8], r4 the parameter block): an added film's code writes
@ its film value where stock's cases write theirs (0x1926898 + 0x7cc) and continues at the monochrome switch, as every
@ stock case does; r2 and r3 are set again before any later use. Stock codes continue at the next stock instruction.
.global x100t_raw_develop_entry
x100t_raw_develop_entry:
    push {r0-r3, r12, lr}       @ M66: every development marks one conversion for the still pass (x100t_still_effects.c)
    bl x100t_fx_conversion_developing
    pop {r0-r3, r12, lr}
    ldr r3, [r4, #8]
    lsr r3, r3, #8              @ an added film's code is 0x100-0x1ff; stock's AS SHOT unknown is -1
    cmp r3, #1
    ldr r3, [r4, #8]
    bne STOCK_RAW_DEVELOP_NEXT
    and r3, r3, #0xff
    movw r2, #:lower16:0x1926898
    movt r2, #:upper16:0x1926898
    str r3, [r2, #0x7cc]
    push {r0-r3, r12, lr}
    mov r0, r3
    bl x100t_raw_developed
    pop {r0-r3, r12, lr}
    b STOCK_RAW_DEVELOP_MONO

@ The 0x2d9 case of stock's value lookup (0x108bc04, its jump table slot): an added film's code answers its key, stored
@ where every case stores its answer ([fp, #-0x20]) before the common exit; stock codes run stock's case.
.global x100t_raw_value_entry
x100t_raw_value_entry:
    movw r3, #:lower16:0xcbf34c
    movt r3, #:upper16:0xcbf34c
    ldr r3, [r3, #8]
    lsr r3, r3, #8
    cmp r3, #1
    bne STOCK_RAW_VALUE_CASE
    movw r3, #:lower16:0xcbf34c
    movt r3, #:upper16:0xcbf34c
    ldr r3, [r3, #8]
    push {r0-r3, r12, lr}
    mov r0, r3
    bl x100t_raw_key
    str r0, [fp, #-0x20]
    pop {r0-r3, r12, lr}
    b STOCK_RAW_VALUE_DONE

@ The default case of stock's MakerNote FilmMode map (0x1d0273c: mvn r3, #0, then str r3, [r8, #0xd0]; r3 the tag),
@ which gives AS SHOT its color code: x100t_raw_tag answers an added film's code, otherwise -1 as stock. The
@ continuation (STOCK_RAW_TAG_DONE) sets its own flags.
.global x100t_raw_tag_entry
x100t_raw_tag_entry:
    push {r0-r2, r4, r12, lr}
    mov r0, r3
    bl x100t_raw_tag
    mov r3, r0
    pop {r0-r2, r4, r12, lr}
    str r3, [r8, #0xd0]
    b STOCK_RAW_TAG_DONE
