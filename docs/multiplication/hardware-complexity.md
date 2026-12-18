# Multiplication Hardware Requirements

## Counting boundary

The inventory counts the arithmetic core once, architectural R, incremental instruction decode, the hold/start/commit network, result-bus drive, and shared-ALU input routing. The common automatic SAP-1 functions form the baseline. The archived J-K implementation has a different physical layout, so these numbers express the cost of extending the experimental baseline. Measurement counters, debug pins, presentation conversion, independent benches, and wiring are excluded. [Counting and normalization definitions](methodology.md#hardware-counting).

Primitive tables below give bit width and input count or mux choices. The two incremental OR equivalents account for enlarged A/B load control. Register bits are equivalent storage cells. Counters are built from a register and an explicit adder, so no Counter primitive appears. Full-adder cells describe an equivalent ripple implementation of Logisim adders. The normalized index counts a register bit as five area units, a full-adder cell as five, a 2:1 mux bit as three, and a 4:1 mux bit as nine.

## Functional summary

| Design | Core data state | Core control state | Architectural R | Added arithmetic | Added primary muxes |
|---|---|---|---:|---|---|
| M1 | LOW/HIGH 16 bits | REMAINING 8, BUSY/DONE 2 | 8 | Two 8-bit adders, shared ALU | Three 8-bit initialization, one 8-bit ALU route |
| M2 | PRODUCT 16 bits | COUNT 3, BUSY/DONE 2 | 8 | One 3-bit incrementer, shared ALU | 9-bit conditional, 16-bit initialization, 8-bit ALU route |
| M3 | PRODUCT 16 bits | COUNT 2, BUSY/DONE 2 | 8 | Two 10-bit adders and 2-bit incrementer | 10-bit 4:1, 16-bit initialization |
| M4 | PRODUCT 16 bits | BUSY/DONE 2 | 8 | 64 AND terms, 38 full and 15 half compressors, final 16-bit adder | No core data mux |

All implementations reuse A, B, RAM, IR, W-Bus, clock selection and the six-phase control interface. M1/M2 also reuse the eight-bit ALU and final carry. The eight equivalent full-adder cells of that shared ALU belong to the baseline. Constants and fixed shift wiring have zero cost in this model.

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

## Unsigned radix-4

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
