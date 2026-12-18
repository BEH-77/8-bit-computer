# Design Decisions

## Complete byte-wide arithmetic results

MUL stores the full product in R:A. Since the maximum unsigned product is 255² = 65,025, sixteen bits suffice. The additional architectural R register preserves the upper byte while A remains compatible with the base W-Bus and OUT transfers.

## One clock domain with synchronous ring enable

The experimental copies use a common selected rising-edge clock and active-high register enables. A six-phase register preserves the SAP-1 timing interface. Its enable holds T6 throughout arithmetic, while the arithmetic controller continues clocking. This bounds the main sequencer at six phases regardless of operand-dependent latency.

## Preserve and document the original submissions

The original J-K PC and ring networks, manual datapath controls, and contributor circuit files remain available under simulations/sap-1. The automatic experiments preserve their architectural functions while implementing a register-based PC and ring. This gives each algorithm a consistent executable baseline. [Architecture comparison](architecture.md).

## Share the ALU when the recurrence permits

Repeated addition reuses the eight-bit sum and carry for its low product byte. Binary shift-and-add uses the same ALU for its upper partial-product byte. Radix-4 requires ten-bit multiple generation and summation, while Wallace requires a parallel partial-product reduction network. Their dedicated arithmetic hardware is included in the incremental cost.

## Use fixed shifts and explicit compressors

Every one- or two-bit shift uses splitter connections. Radix-4 forms 2B by wiring and 3B with an adder. Wallace generates 64 AND terms, reduces them through four carry-save layers, and applies a final adder. This exposes bit weights and carry propagation for inspection. [[3]](references.md#ref-3)

## Keep measurement hardware outside the functional comparison

Nine-bit cycle counters, probes, test benches, and presentation outputs support verification. The area model excludes them and counts the functional hierarchy once. A normalized gate model permits comparison across primitive widths. Its assumptions and the limits of the delay estimates are defined in the [methodology](multiplication/methodology.md).

## Division state and fault handling

DIV reuses architectural A/B/R and the instruction hold/write-back interface. D1 and D3 share the existing low-byte ALU, while D2 and D4 expose dedicated wider trial subtractors. Error handling exits at initialization and inhibits data writes during retirement. A retained DIV_ZERO flag makes the error observable after normal fetch resumes.

D3 preserves a nine-bit signed remainder and ten-bit intermediate arithmetic. D2 restores with a combinational mux. D4 uses nonredundant digits 0–3 and three parallel trial subtractors. These choices expose the cost of sign state, correction, and quotient-digit parallelism. [Division reports](division/README.md).

## Share the final arithmetic state

The ninth design consolidates M2 and restoring DIV into one WORK register, index, controller and ALU path. The consumed-dividend-prefix bound makes an eight-bit trial sufficient; carry gives no-borrow acceptance. This removes the dedicated D2 subtractor while preserving the eight reference designs and unchanged instruction semantics. [Final report](final/shared-arithmetic.md).
