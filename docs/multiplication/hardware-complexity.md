# Incremental hardware

The baseline is the automatically wired SAP-1 in the experimental computers. The original submissions remain independent. Count the arithmetic core recursively, its architectural R register, extra decode, sequencer gating, ALU routing and result bus driver. Exclude wiring, constants, debug fan-out, the independent bench, signed decimal conversion, and measurement registers. The B and A enable trees each grow by one binary OR equivalent.

One storage bit costs five abstract area units, a two-input gate or buffer costs one, a mux bit costs three, and an n-bit ripple adder costs 5n (two XOR, two AND and one OR per cell). A subtractor adds n inversions. Larger gates use binary trees. This educational index does not predict transistor area. Counters are explicit registers plus adders. Comparator and counter primitives are absent.

## Repeated addition

| Primitive | Width | Inputs / choices | Instances |
|---|---:|---:|---:|
| AND Gate | 1 | 2 | 11 |
| AND Gate | 1 | 3 | 1 |
| AND Gate | 1 | 4 | 1 |
| Adder | 8 | — | 2 |
| Controlled Buffer | 8 | — | 1 |
| Multiplexer | 8 | 2 | 4 |
| NOR Gate | 1 | 2 | 1 |
| NOR Gate | 1 | 7 | 1 |
| NOR Gate | 1 | 8 | 1 |
| NOT Gate | 1 | — | 6 |
| OR Gate | 1 | 2 | 5 |
| Register | 1 | — | 2 |
| Register | 8 | — | 4 |

34 stored bits, equivalent to 34 flip-flops. Estimated area 398 units.

## Binary shift-and-add

| Primitive | Width | Inputs / choices | Instances |
|---|---:|---:|---:|
| AND Gate | 1 | 2 | 10 |
| AND Gate | 1 | 3 | 2 |
| AND Gate | 1 | 4 | 1 |
| Adder | 3 | — | 1 |
| Controlled Buffer | 8 | — | 1 |
| Multiplexer | 8 | 2 | 1 |
| Multiplexer | 9 | 2 | 1 |
| Multiplexer | 16 | 2 | 1 |
| NOR Gate | 1 | 2 | 1 |
| NOT Gate | 1 | — | 6 |
| OR Gate | 1 | 2 | 6 |
| Register | 1 | — | 2 |
| Register | 3 | — | 1 |
| Register | 8 | — | 1 |
| Register | 16 | — | 1 |

29 stored bits, equivalent to 29 flip-flops. Estimated area 298 units.

## Unsigned radix-4 multiplication

| Primitive | Width | Inputs / choices | Instances |
|---|---:|---:|---:|
| AND Gate | 1 | 2 | 10 |
| AND Gate | 1 | 3 | 1 |
| AND Gate | 1 | 4 | 1 |
| Adder | 2 | — | 1 |
| Adder | 10 | — | 2 |
| Controlled Buffer | 8 | — | 1 |
| Multiplexer | 10 | 4 | 1 |
| Multiplexer | 16 | 2 | 1 |
| NOR Gate | 1 | 2 | 1 |
| NOT Gate | 1 | — | 5 |
| OR Gate | 1 | 2 | 6 |
| Register | 1 | — | 2 |
| Register | 2 | — | 1 |
| Register | 8 | — | 1 |
| Register | 16 | — | 1 |

28 stored bits, equivalent to 28 flip-flops. Estimated area 424 units.

## Wallace tree

| Primitive | Width | Inputs / choices | Instances |
|---|---:|---:|---:|
| AND Gate | 1 | 2 | 164 |
| AND Gate | 1 | 3 | 1 |
| AND Gate | 1 | 4 | 1 |
| Adder | 16 | — | 1 |
| Controlled Buffer | 8 | — | 1 |
| NOR Gate | 1 | 2 | 1 |
| NOT Gate | 1 | — | 5 |
| OR Gate | 1 | 2 | 42 |
| Register | 1 | — | 2 |
| Register | 8 | — | 1 |
| Register | 16 | — | 1 |
| XOR Gate | 1 | 2 | 91 |

26 stored bits, equivalent to 26 flip-flops. Estimated area 527 units.


The Wallace compression layers use respectively 12/4, 13/3, 6/4 and 7/4 full/half adders. Total: 38 full and 15 half adders before the final 16-cell carry-propagate adder. These compressors are already counted as gates above. The other multipliers have no carry-save compressors. Their explicit adders contribute respectively 16, 3 and 22 normalized full-adder cells. The eight cells of the shared SAP-1 ALU belong to the baseline.
