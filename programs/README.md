# Tested SAP-1 demonstration programs

Each `v2.0 raw` image contains exactly sixteen bytes. Load it into the RAM in `main`, then reset and run as described in the [experimentation guide](../docs/experimentation-guide.md#4-complete-cpu-execution-and-ram-images). Addresses and machine bytes below are hexadecimal. A/R and OUT values in the result tables are unsigned decimal; the decimal display interprets OUT as signed.

All six images were simulated through actual RAM-programmed instructions in the shared computer and all four DIV reference computers. The two multiplication-only images were also tested on every MUL reference. The Java fixture reads these image files, checks architectural state at every instruction retirement, and records total active edges through HALTED. Reset/programming edges are excluded.

## multiply

[Load multiply.hex](multiply.hex).

| Address | Machine byte | Instruction or data |
|---|---|---|
| 0 | 0E | LDA E |
| 1 | 3F | MUL F |
| 2 | E0 | OUT |
| 3 | F0 | HLT |
| 4 | 00 | Data 0 (or unused zero) |
| 5 | 00 | Data 0 (or unused zero) |
| 6 | 00 | Data 0 (or unused zero) |
| 7 | 00 | Data 0 (or unused zero) |
| 8 | 00 | Data 0 (or unused zero) |
| 9 | 00 | Data 0 (or unused zero) |
| A | 00 | Data 0 (or unused zero) |
| B | 00 | Data 0 (or unused zero) |
| C | 00 | Data 0 (or unused zero) |
| D | 00 | Data 0 (or unused zero) |
| E | 0D | Data 13 (or unused zero) |
| F | 0B | Data 11 (or unused zero) |

Shared final state: **A=143, B=11, R=0, OUT=143, DIV_ZERO=0**. Total: **30 rising edges** through HLT. PC is 4; MAR points to the HLT instruction and IR is F0.

| Computer | Measured whole-program edges |
|---|---:|
| D1 | 30 |
| D2 | 30 |
| D3 | 30 |
| D4 | 30 |
| M1 | 35 |
| M2 | 30 |
| M3 | 26 |
| M4 | 23 |
| Shared | 30 |

13×11 = 143 = 008F. OUT_BYTE=8F corresponds to −113 on the signed decimal peripheral.
## divide

[Load divide.hex](divide.hex).

| Address | Machine byte | Instruction or data |
|---|---|---|
| 0 | 0E | LDA E |
| 1 | 4F | DIV F |
| 2 | E0 | OUT |
| 3 | F0 | HLT |
| 4 | 00 | Data 0 (or unused zero) |
| 5 | 00 | Data 0 (or unused zero) |
| 6 | 00 | Data 0 (or unused zero) |
| 7 | 00 | Data 0 (or unused zero) |
| 8 | 00 | Data 0 (or unused zero) |
| 9 | 00 | Data 0 (or unused zero) |
| A | 00 | Data 0 (or unused zero) |
| B | 00 | Data 0 (or unused zero) |
| C | 00 | Data 0 (or unused zero) |
| D | 00 | Data 0 (or unused zero) |
| E | 17 | Data 23 (or unused zero) |
| F | 05 | Data 5 (or unused zero) |

Shared final state: **A=4, B=5, R=3, OUT=4, DIV_ZERO=0**. Total: **30 rising edges** through HLT. PC is 4; MAR points to the HLT instruction and IR is F0.

| Computer | Measured whole-program edges |
|---|---:|
| D1 | 27 |
| D2 | 30 |
| D3 | 31 |
| D4 | 26 |
| Shared | 30 |
## multiply-high

[Load multiply-high.hex](multiply-high.hex).

| Address | Machine byte | Instruction or data |
|---|---|---|
| 0 | 0E | LDA E |
| 1 | 3F | MUL F |
| 2 | E0 | OUT |
| 3 | F0 | HLT |
| 4 | 00 | Data 0 (or unused zero) |
| 5 | 00 | Data 0 (or unused zero) |
| 6 | 00 | Data 0 (or unused zero) |
| 7 | 00 | Data 0 (or unused zero) |
| 8 | 00 | Data 0 (or unused zero) |
| 9 | 00 | Data 0 (or unused zero) |
| A | 00 | Data 0 (or unused zero) |
| B | 00 | Data 0 (or unused zero) |
| C | 00 | Data 0 (or unused zero) |
| D | 00 | Data 0 (or unused zero) |
| E | FF | Data 255 (or unused zero) |
| F | FF | Data 255 (or unused zero) |

Shared final state: **A=1, B=255, R=254, OUT=1, DIV_ZERO=0**. Total: **30 rising edges** through HLT. PC is 4; MAR points to the HLT instruction and IR is F0.

| Computer | Measured whole-program edges |
|---|---:|
| D1 | 30 |
| D2 | 30 |
| D3 | 30 |
| D4 | 30 |
| M1 | 277 |
| M2 | 30 |
| M3 | 26 |
| M4 | 23 |
| Shared | 30 |

R:A = FE01 = 65,025. OUT shows the low byte 01; R must be read at its simulator pin.
## divide-zero

[Load divide-zero.hex](divide-zero.hex).

| Address | Machine byte | Instruction or data |
|---|---|---|
| 0 | 0E | LDA E |
| 1 | 4F | DIV F |
| 2 | E0 | OUT |
| 3 | F0 | HLT |
| 4 | 00 | Data 0 (or unused zero) |
| 5 | 00 | Data 0 (or unused zero) |
| 6 | 00 | Data 0 (or unused zero) |
| 7 | 00 | Data 0 (or unused zero) |
| 8 | 00 | Data 0 (or unused zero) |
| 9 | 00 | Data 0 (or unused zero) |
| A | 00 | Data 0 (or unused zero) |
| B | 00 | Data 0 (or unused zero) |
| C | 00 | Data 0 (or unused zero) |
| D | 00 | Data 0 (or unused zero) |
| E | 17 | Data 23 (or unused zero) |
| F | 00 | Data 0 (or unused zero) |

Shared final state: **A=23, B=0, R=0, OUT=23, DIV_ZERO=1**. Total: **22 rising edges** through HLT. PC is 4; MAR points to the HLT instruction and IR is F0.

| Computer | Measured whole-program edges |
|---|---:|
| D1 | 22 |
| D2 | 22 |
| D3 | 22 |
| D4 | 22 |
| Shared | 22 |

The error preserves A=23 and the reset R=0, sets the flag, and terminates. The shared program below also tests preservation of a nonzero R.
## mixed

[Load mixed.hex](mixed.hex).

| Address | Machine byte | Instruction or data |
|---|---|---|
| 0 | 0C | LDA C |
| 1 | 3D | MUL D |
| 2 | 4E | DIV E |
| 3 | E0 | OUT |
| 4 | F0 | HLT |
| 5 | 00 | Data 0 (or unused zero) |
| 6 | 00 | Data 0 (or unused zero) |
| 7 | 00 | Data 0 (or unused zero) |
| 8 | 00 | Data 0 (or unused zero) |
| 9 | 00 | Data 0 (or unused zero) |
| A | 00 | Data 0 (or unused zero) |
| B | 00 | Data 0 (or unused zero) |
| C | 0D | Data 13 (or unused zero) |
| D | 0B | Data 11 (or unused zero) |
| E | 05 | Data 5 (or unused zero) |
| F | 00 | Data 0 (or unused zero) |

Shared final state: **A=28, B=5, R=3, OUT=28, DIV_ZERO=0**. Total: **45 rising edges** through HLT. PC is 5; MAR points to the HLT instruction and IR is F0.

| Computer | Measured whole-program edges |
|---|---:|
| D1 | 66 |
| D2 | 45 |
| D3 | 46 |
| D4 | 41 |
| Shared | 45 |

13×11 produces A=143 and R=0; 143/5 then produces quotient 28 and remainder 3.
## shared

[Load shared.hex](shared.hex).

| Address | Machine byte | Instruction or data |
|---|---|---|
| 0 | 0C | LDA C |
| 1 | 3D | MUL D |
| 2 | 4F | DIV F |
| 3 | 3D | MUL D |
| 4 | 4E | DIV E |
| 5 | 1D | ADD D |
| 6 | 2E | SUB E |
| 7 | E0 | OUT |
| 8 | F0 | HLT |
| 9 | 00 | Data 0 (or unused zero) |
| A | 00 | Data 0 (or unused zero) |
| B | 00 | Data 0 (or unused zero) |
| C | FF | Data 255 (or unused zero) |
| D | 03 | Data 3 (or unused zero) |
| E | 02 | Data 2 (or unused zero) |
| F | 00 | Data 0 (or unused zero) |

Shared final state: **A=124, B=2, R=1, OUT=124, DIV_ZERO=0**. Total: **79 rising edges** through HLT. PC is 9; MAR points to the HLT instruction and IR is F0.

| Computer | Measured whole-program edges |
|---|---:|
| D1 | 195 |
| D2 | 79 |
| D3 | 79 |
| D4 | 75 |
| Shared | 79 |

255×3 gives A=253/R=2. DIV by zero retains those bytes and sets the flag. MUL by 3 gives A=247/R=2 while retaining the flag. DIV by 2 gives A=123/R=1 and clears it. ADD 3 and SUB 2 leave A=124 while preserving R=1, then OUT captures 124.

## Instruction timing and modifications

LDA, ADD, SUB and OUT each occupy six rising edges; final HLT asserts after three fetch edges. Every arithmetic instruction uses three fetch, two operand, one initialization and one retirement edge plus its measured work/correction count. For `multiply.hex`, totals are 15 + MUL latency: M1 35, M2 30, M3 26, M4 23. For shared valid arithmetic, LDA+MUL/DIV+OUT+HLT is 6+15+6+3=30. A failed DIV gives 6+7+6+3=22. The mixed shared image is 6+15+15+6+3=45. The full shared image is 6+15+7+15+15+6+6+6+3=79.

The table measurements for the original DIV references include their own division latency while retaining binary MUL. Detailed per-instruction timing is specified in the [ISA](../docs/instruction-set.md). The runner writes `<algorithm>-demonstrations.csv` with observed totals and final state. The final shared [record](../docs/final/results/D2-demonstrations.csv) is published.

To change an experiment, edit only the data bytes referenced by the instruction operands. To change an operation, use opcode 3 for MUL or 4 for DIV. Keep instructions before HLT separate from data and stay within addresses 0–F. Unused bytes should be zero. The ISA has no store, jump or read-R instruction; R/error observations use simulator pins. DIV images are not valid division tests in multiplication-only computers, where opcode 4 is reserved.
