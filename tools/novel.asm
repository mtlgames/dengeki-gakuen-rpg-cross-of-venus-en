@ Replace only the Japanese glyph loop. r4 = page string, sp+48 = linear
@ 4bpp image after the EBP header. Use font15_1 like retail at 02043f08.
@ Calls and the final branch are filled by english.py.
ldr r0, [pc, #0x2e0]
bl buffer
mov r8, r0

@ Start at (14, 6). Each row uses 128 bytes, each letter three.
ldr r5, [sp, #0x48]
add r5, r5, #768
add r5, r5, #7
mov r6, #0
mov r7, #0
next:
ldrb r0, [r4], #1
cmp r0, #0
beq done
cmp r0, #10
beq newline
cmp r6, #38
bhs done
cmp r0, #32
bls space
cmp r0, #126
bhi done
sub r0, r0, #33
mov r1, #36
mla r0, r1, r0, r8

@ 6x12 glyphs, three bytes per scan line.
add r1, r6, r6, lsl #1
add r1, r5, r1
mov r2, #12
scan:
ldrb r3, [r0], #1
strb r3, [r1]
ldrb r3, [r0], #1
strb r3, [r1, #1]
ldrb r3, [r0], #1
strb r3, [r1, #2]
add r1, r1, #128
subs r2, r2, #1
bne scan
space:
add r6, r6, #1
b next
newline:
add r7, r7, #1
cmp r7, #13
bhs done
add r5, r5, #1792
mov r6, #0
b next
done:
b finish
