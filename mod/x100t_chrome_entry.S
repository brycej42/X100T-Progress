/* SPDX-License-Identifier: GPL-2.0-or-later */
.syntax unified
.arm
.section .text.entry, "ax"
.global x100t_begin_entry
x100t_begin_entry:
    push {r0-r3, r12, lr}
    bl x100t_begin_body
    pop {r0-r3, r12, lr}
    movw r12, #:lower16:0x1cb57a4
    movt r12, #:upper16:0x1cb57a4
    bx r12
