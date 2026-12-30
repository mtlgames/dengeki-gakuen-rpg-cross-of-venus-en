@ Replace only the Japanese glyph loop. r4 = page string, sp+48 = linear
@ 4bpp image after the EBP header. Use font15_1 like retail at 02043f08.
@ Calls and the final branch are filled by english.py.
@ The DS is held sideways, so a line runs down the screen and the next
@ one is to its left. english.py stores the glyphs already turned.
ldr r0, [pc, #0x2e0]
bl buffer
mov r8, r0

@ Start at (232, 9). Rows are 128 bytes, a line is 14 pixels, a letter 6.
ldr r5, [sp, #0x48]
add r5, r5, #1152
add r5, r5, #116
mov r6, #0
mov r7, #0
next:
ldrb r0, [r4], #1
cmp r0, #0
beq done
cmp r0, #10
beq newline
cmp r6, #29
bhs done
cmp r0, #32
bls space
cmp r0, #126
bhi done
sub r0, r0, #33
mov r1, #36
mla r0, r1, r0, r8

@ 12x6 turned glyphs, six bytes per scan line.
add r1, r6, r6, lsl #1
add r1, r5, r1, lsl #8
mov r2, #6
scan:
mov r9, #6
pixels:
ldrb r3, [r0], #1
strb r3, [r1], #1
subs r9, r9, #1
bne pixels
add r1, r1, #122
subs r2, r2, #1
bne scan
space:
add r6, r6, #1
b next
newline:
add r7, r7, #1
cmp r7, #16
bhs done
sub r5, r5, #7
mov r6, #0
b next
done:
b finish
