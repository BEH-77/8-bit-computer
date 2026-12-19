# Instruction Set

## Encoding and register conventions

The experimental computers interpret IR bits 7–4 as the opcode and bits 3–0 as a RAM address. Addresses range from hexadecimal 0 to F. A, B, R, and OUT_BYTE each hold eight bits. Arithmetic operands are unsigned. Ordinary ADD and SUB retain their low byte. MUL retains both product bytes.

| Mnemonic | Opcode | Architectural effect | Active edges to next fetch |
|---|---|---|---:|
| LDA address | 0000 | A ← RAM[address] | 6 |
| ADD address | 0001 | B ← RAM[address], A ← (A + B) mod 256 | 6 |
| SUB address | 0010 | B ← RAM[address], A ← (A − B) mod 256 | 6 |
| MUL address | 0011 | B ← RAM[address], R:A ← A_original × B | I + 7 |
| DIV address | 0100 | B ← RAM[address], A ← floor(A_original/B), R ← A_original mod B | I + F + 7 |
| OUT | 1110 | OUT_BYTE ← A | 6 |
| HLT | 1111 | Hold sequencer at T4 | Three fetch edges, then halt asserted |

All nine experimental computers support MUL. The four division references and the final shared computer implement DIV. The multiplication-only computers treat 0100 as reserved. Reserved opcodes traverse the six phases without architectural data writes. The tests exercise opcode 0101 as a representative reserved instruction. R changes on successful MUL/DIV write-back or reset. Base instructions retain R. PC increments once at T2 and wraps modulo 16.

## Multiplication execution

| Edge within MUL | Phase | Action |
|---:|---|---|
| 1 | T1 | PC → MAR through W-Bus |
| 2 | T2 | PC ← PC + 1 |
| 3 | T3 | RAM[MAR] → IR |
| 4 | T4 | IR address → MAR |
| 5 | T5 | RAM[MAR] → B |
| 6 | T6 | START initializes selected multiplier |
| 7 through 6 + I | T6 | I arithmetic edges, with the main ring held |
| 7 + I | T6 | DONE qualifies LOW → A and HIGH → R, ring returns to T1 |

I equals A_original for repeated addition, 8 for binary shift-and-add, 4 for radix-4 multiplication, and 1 for Wallace capture. With A_original equal to zero, repeated addition asserts DONE at initialization and retires at edge 7. The other implementations retain their fixed arithmetic edge count.

The instruction preserves A until retirement, B after operand loading, and OUT throughout execution. The next instruction is fetched only after write-back. RESET abandons an in-progress instruction, clears architectural and working registers, and returns the control interface to T1. RAM contents are retained.

## Example memory image

The [demo](multiplication/demo.hex) places `0E 3F E0 F0` at addresses 0–3 and `FE FF` at E–F. It loads 254, multiplies by 255, captures the low byte in OUT, and halts. The final architectural state is A = 2, B = 255, R = 253, OUT_BYTE = 2. The unsigned product is `0xFD02`.

## Original circuit interpretation

The original SAP-1 submissions provide the component arrangements and five labeled instruction targets. Their assembled manual interfaces require their own operating procedure. The table above specifies the integrated experimental copies. Historical subsystem results are recorded in [testing](testing.md), and original implementation details are described in [architecture](architecture.md).

## Division instruction

Opcode 0100 implements `DIV address`. For a nonzero memory operand b and the original accumulator a, the result is A = floor(a/b) and R = a mod b. B retains the divisor. OUT and PC follow the same preservation and increment rules as MUL.

DIV uses the same three fetch, two operand, one initialization and one retirement edge. Total latency is I + F + 7, where I counts arithmetic STEP edges and F counts final CORRECT edges. D1 has floor(a/b)+1 trial edges, D2 has eight, D3 has eight plus zero or one correction, and D4 has four. [Measured division timing](division/performance-comparison.md).

A zero divisor completes at initialization, inhibits both A and R result writes, asserts DIV_ZERO at retirement, and resumes fetch. Total latency is seven edges. A valid DIV clears DIV_ZERO. MUL and base instructions preserve the flag. RESET clears it.

The division demo stores `0E 4F E0 F0` at addresses 0–3, 23 at E, and 5 at F. It halts with A = 4, R = 3, and OUT_BYTE = 4. All division computers retain opcode 0011 for binary shift-and-add MUL. Other reserved opcodes have the base no-write behavior.

The final shared computer takes eight work edges for MUL and valid DIV, hence fifteen total instruction edges. R and DIV_ZERO are observable through simulator pins only; no existing instruction reads them into A, writes RAM, or branches on an error. [Tested complete programs](../programs/README.md).
