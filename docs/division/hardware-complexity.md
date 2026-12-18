# Division Hardware Requirements

## Incremental boundary and normalization

The primary baseline is the committed binary-MUL computer. Each DIV circuit adds one divider core, its integration muxes and gates, and the error flag. The inventory expands that core once, subtracts the shared main-circuit inventory, adds the DIV decoder minterm, and excludes the STEP/CORRECT instrumentation selectors. [Full methodology](methodology.md#incremental-hardware-baseline).

A storage bit costs five units. A two-input logic gate or buffer costs one, a mux bit costs three, and a w-bit ripple adder costs 5w. A subtractor adds w inversion gates. A 4:1 mux uses three 2:1 mux equivalents per bit. The same [normalization table](../multiplication/methodology.md#hardware-counting) applies to both sections. Constants, fixed wiring, test scopes, probes, signed presentation and measurement counters are excluded.

## Functional summary

| Design | Working data bits | Core status/index bits | DIV_ZERO | Extra arithmetic | Principal control/data selection |
|---|---:|---:|---:|---|---|
| D1 | 16 | 2 | 1 | 8-bit quotient incrementer, shared ALU | Carry-qualified acceptance, quotient/remainder initialization |
| D2 | 16 | 5 | 1 | 9-bit subtractor, 3-bit incrementer | Borrow-based restoration, quotient-bit insertion |
| D3 | 17 | 6 | 1 | 2-bit upper adder, 3-bit incrementer, shared ALU | Signed trial/correction selection, FIX_PHASE |
| D4 | 16 | 4 | 1 | Three 10-bit subtractors, 10-bit 3B adder, 2-bit incrementer | Priority digit encoding and 10-bit 4:1 selector |

The existing architectural R register is reused and is already included in the binary-MUL baseline. The new state totals are 19, 22, 24, and 21 bits. No dedicated Counter or Comparator primitive is used. Index counters are register-plus-adder structures. D1 uses the shared ALU carry for comparison. D2/D4 use subtractor borrow outputs.

| Design | Divider-only area / storage | Complete extension area / storage above automatic SAP-1 |
|---|---:|---:|
| D1 | 345 / 19 bits | 643 / 48 bits |
| D2 | 343 / 22 bits | 641 / 51 bits |
| D3 | 353 / 24 bits | 651 / 53 bits |
| D4 | 576 / 21 bits | 874 / 50 bits |

The second boundary adds the retained M2 extension, 298 units and 29 bits. D2's two-unit advantage over D1 is approximately 0.6% and should be interpreted within the uncertainty of this analytical area model. D1 stores the fewest divider-only bits. The detailed primitive inventories follow.

## Repeated subtraction

| Primitive | Width | Inputs / choices | Instances |
|---|---:|---:|---:|
| AND Gate | 1 | 2 | 10 |
| AND Gate | 1 | 4 | 1 |
| Adder | 8 | — | 1 |
| Multiplexer | 1 | 2 | 4 |
| Multiplexer | 8 | 2 | 7 |
| NOR Gate | 1 | 8 | 1 |
| NOT Gate | 1 | — | 5 |
| OR Gate | 1 | 2 | 4 |
| Register | 1 | — | 3 |
| Register | 8 | — | 2 |

19 stored bits, equivalent to 19 flip-flops. Estimated area 345 units.

## Restoring division

| Primitive | Width | Inputs / choices | Instances |
|---|---:|---:|---:|
| AND Gate | 1 | 2 | 9 |
| AND Gate | 1 | 3 | 1 |
| AND Gate | 1 | 4 | 1 |
| Adder | 3 | — | 1 |
| Multiplexer | 1 | 2 | 3 |
| Multiplexer | 8 | 2 | 4 |
| Multiplexer | 9 | 2 | 1 |
| NOR Gate | 1 | 8 | 1 |
| NOT Gate | 1 | — | 5 |
| OR Gate | 1 | 2 | 5 |
| Register | 1 | — | 3 |
| Register | 3 | — | 1 |
| Register | 8 | — | 2 |
| Subtractor | 9 | — | 1 |

22 stored bits, equivalent to 22 flip-flops. Estimated area 343 units.

## Non-restoring division

| Primitive | Width | Inputs / choices | Instances |
|---|---:|---:|---:|
| AND Gate | 1 | 2 | 12 |
| AND Gate | 1 | 3 | 2 |
| AND Gate | 1 | 4 | 1 |
| Adder | 2 | — | 1 |
| Adder | 3 | — | 1 |
| Multiplexer | 1 | 2 | 4 |
| Multiplexer | 8 | 2 | 4 |
| Multiplexer | 9 | 2 | 1 |
| Multiplexer | 10 | 2 | 1 |
| NOR Gate | 1 | 2 | 1 |
| NOR Gate | 1 | 8 | 1 |
| NOT Gate | 1 | — | 7 |
| OR Gate | 1 | 2 | 7 |
| Register | 1 | — | 4 |
| Register | 3 | — | 1 |
| Register | 8 | — | 1 |
| Register | 9 | — | 1 |

24 stored bits, equivalent to 24 flip-flops. Estimated area 353 units.

## Unsigned radix-4 division

| Primitive | Width | Inputs / choices | Instances |
|---|---:|---:|---:|
| AND Gate | 1 | 2 | 11 |
| AND Gate | 1 | 4 | 1 |
| Adder | 2 | — | 1 |
| Adder | 10 | — | 1 |
| Multiplexer | 1 | 2 | 3 |
| Multiplexer | 8 | 2 | 4 |
| Multiplexer | 10 | 4 | 1 |
| NOR Gate | 1 | 8 | 1 |
| NOT Gate | 1 | — | 8 |
| OR Gate | 1 | 2 | 6 |
| Register | 1 | — | 3 |
| Register | 2 | — | 1 |
| Register | 8 | — | 2 |
| Subtractor | 10 | — | 3 |

21 stored bits, equivalent to 21 flip-flops. Estimated area 576 units.
