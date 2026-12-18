# Multiplication and Division Architecture Comparison

## Research objective and common basis

The experiment asks how an unsigned eight-bit SAP-1 can implement arithmetic instructions with low latency and limited additional hardware. Four multiplier computers and four divider computers share a 16-byte RAM, byte-wide bus, accumulator and operand registers, base ALU, and six-phase control interface. Every DIV computer also retains the binary multiplier. [Multiplication methodology](multiplication/methodology.md), [division methodology](division/methodology.md).

The analysis distinguishes three quantities. Rising-edge counts are observations from Logisim. Primitive inventories describe the saved circuits within an explicit cost boundary. Normalized area and gate-depth/time indices are analytical estimates. Their assumptions prevent an instruction-edge advantage from being interpreted as a measured physical execution-time advantage.

## Results across eight implementations

The multiplication means use all 65,536 pairs. The division means use all 65,280 valid pairs. All 256 zero-divisor inputs additionally passed on every divider and retire in seven edges. Work includes final correction. Full-grid instruction statistics add seven overhead edges to exhaustive unit measurements, with the overhead independently checked by sampled complete-CPU programs.

| Algorithm | Work best / mean / worst | Instruction best / mean / worst | Added bits above common SAP-1 | Complete-extension area | Selected arithmetic depth | Unit coverage |
|---|---:|---:|---:|---:|---:|---|
| Repeated addition | 0 / 127.500 / 255 | 7 / 134.500 / 262 | 34 | 398 | 39 | 65,536 pairs |
| Binary shift-and-add | 8 / 8.000 / 8 | 15 / 15.000 / 15 | 29 | 298 | 24 | 65,536 pairs |
| Unsigned radix-4 multiplication | 4 / 4.000 / 4 | 11 / 11.000 / 11 | 28 | 424 | 48 | 65,536 pairs |
| Wallace tree | 1 / 1.000 / 1 | 8 / 8.000 / 8 | 26 | 527 | 46 | 65,536 pairs |
| Repeated subtraction | 1 / 3.611 / 256 | 8 / 10.611 / 263 | 48 | 643 | 22 | 65,280 valid + 256 errors |
| Optimized restoring | 8 / 8.000 / 8 | 15 / 15.000 / 15 | 51 | 641 | 24 | 65,280 valid + 256 errors |
| Non-restoring | 8 / 8.653 / 9 | 15 / 15.653 / 16 | 53 | 651 | 30 | 65,280 valid + 256 errors |
| Unsigned radix-4 division | 4 / 4.000 / 4 | 11 / 11.000 / 11 | 50 | 874 | 51 | 65,280 valid + 256 errors |

Complete-extension area uses the common automatic SAP-1 baseline. The divider-only increments are respectively 345, 343, 353 and 576 units above the binary-MUL computer. Adding its 298 units yields the table values. Storage uses the same boundary. The divider-only figures exclude the multiplier already present in each computer. [Hardware inventories](division/hardware-complexity.md).

![Eight-way mean and worst-case instruction latency](arithmetic-figures/cycle-comparison.png)

*Figure 1. Measured instruction edges under the indicated operand populations. Multiplication includes zero operands. Division bars use valid divisors, with error timing reported separately.*

![Eight-way extension area and conditional delay](arithmetic-figures/area-comparison.png)

*Figure 2. Complete extension area above the common SAP-1 baseline and the operation-level conditional area–delay index. The second panel is an analytical scenario, not a measured timing result.*

## Arithmetic units and control complexity

| Design | Additional arithmetic beyond inherited resources | Functional controller |
|---|---|---|
| M1 | Eight-bit high increment and eight-bit decrement, shared low ALU | Eight-bit remaining count, zero/last detection, BUSY/DONE |
| M2 | Three-bit index increment, shared upper-byte ALU | Three-bit index, bit-0 selection, BUSY/DONE |
| M3 | Two ten-bit adders and two-bit increment | Two-bit index, two-bit digit selector, BUSY/DONE |
| M4 | 64 AND terms, 38 full and 15 half compressors, sixteen-bit final adder | BUSY/DONE, one capture edge |
| D1 | Eight-bit quotient increment, shared subtract ALU | Carry acceptance, BUSY/DONE, error flag |
| D2 | Nine-bit trial subtractor and three-bit increment | Restoration mux, three-bit index, BUSY/DONE, error flag |
| D3 | Two-bit high extension and three-bit increment, shared low ALU | Signed state, FIX_PHASE, three-bit index, BUSY/DONE, error flag |
| D4 | Ten-bit 3B adder, three ten-bit subtractors, two-bit increment | Parallel borrow priority, four-way selection, BUSY/DONE, error flag |

M2 minimizes the multiplication area model at 298 units. M4 minimizes arithmetic and total MUL edges at one and eight. M4 also has the fewest additional multiplication storage bits, because its combinational tree requires no functional iteration counter. D1 minimizes divider-only storage at 19 bits. D2 has the smallest divider-only area estimate at 343 units, just two below D1. That 0.6% difference is too small to treat as a physical area result.

D4 has the lowest worst-case valid DIV latency, eleven instruction edges. D1 has the best valid best case, eight edges, and the lowest uniform valid mean, approximately 10.611. The choice of a speed criterion therefore changes the answer. D3's final correction gives it an eight- or nine-edge work count. These conclusions concern the delivered implementations.

## Sequential and parallel computation

M1 trades arithmetic hardware reuse for a large operand-dependent count. M2 performs one conditional add and fixed shift per edge, providing bounded eight-step computation. M3 handles two multiplier bits through wider selected multiples. M4 moves the computation into a parallel reduction tree followed by a single registered capture. Its layer invariant preserves the partial-product sum and the weight of every carry. [[3]](references.md#ref-3)

D1's quotient-dependent repetition is efficient on many large-divisor inputs but reaches 256 trials for 255/1. D2 emits one quotient bit per edge while selecting a restored remainder in the same step. D3 uses signed feedback and a possible final correction. D4 emits two bits after three parallel trial subtractions. The results illustrate the relationship between quotient selection, parallel arithmetic and iteration count. The general arithmetic literature supplies context for these architectural choices. [[2]](references.md#ref-2) [[7]](references.md#ref-7)

The original Wallace paper and quotient-selection literature study broader machines and implementation technologies. Their historical timing figures are not used as experimental results for this SAP-1.

## Workload sensitivity

M1 depends on the accumulator operand a. Swapping a and b leaves ab unchanged but changes its work count. A zero a gives it a seven-edge instruction, which is faster in clock pulses than the three fixed-latency alternatives. Under the uniform grid, the average grows to 134.5 total edges. Operand-order selection might improve that mean but would add comparison and multiplexing.

D1 depends on floor(a/b). Uniform pairs often give small quotients, explaining its short mean despite the long worst case. Programs with many small divisors can behave differently. D3's correction depends on the last signed remainder. The measured 42,628 corrections correspond to 65.3% of valid pairs, rather than an assumed probability of one half. M2/M3/M4 and D2/D4 have fixed valid arithmetic counts. [Measured operand variation](division/performance-comparison.md).

## Combinational delay and conditional area–delay

A smaller edge count reduces time only when the clock period does not grow enough to offset it. Under the common gate-depth model, M2 has a 24-level arithmetic budget, M3 has 48, and M4 has 46. M3's 3B formation and partial sum lie in series. M4's reduction layers feed a final 16-bit carry path. D4's wider multiple generation, subtractors and priority selection have a 51-level selected-operation budget.

| Algorithm | Mean conditional instruction time, N × d | Mean complete-extension area–delay index |
|---|---:|---:|
| Repeated addition | 5,245.50 | 2,087,709 |
| Binary shift-and-add | 360.00 | 107,280 |
| Unsigned radix-4 multiplication | 528.00 | 223,872 |
| Wallace tree | 368.00 | 193,936 |
| Repeated subtraction | 233.44 | 150,103 |
| Optimized restoring | 360.00 | 230,760 |
| Non-restoring | 469.59 | 305,703 |
| Unsigned radix-4 division | 561.00 | 490,314 |

These values assume the selected arithmetic path sets the period for every edge of its instruction. The DIV machines also retain MUL, and the shared-ALU designs have additional routing. Consequently the clock must accommodate the longest sensitizable path across the complete machine, including RAM/control and both arithmetic modes. The table is an operation-level scenario for comparing budgets. It does not establish a maximum clock frequency or a physical area–delay product. [Multiplication stage sums](multiplication/methodology.md#combinational-depth-model), [division stage sums](division/methodology.md#arithmetic-path-estimates).

## Proposed shared arithmetic architecture

The recommended final direction combines binary shift-and-add multiplication with optimized restoring division. Both use eight iterations, B as a stable operand, a 16-bit working state, a three-bit index, and the same instruction hold and retirement protocol. Architectural A and R retain their existing byte-wide interface.

```mermaid
flowchart LR
  A["A 8"] --> LOAD["Working-state initialization"]
  LOAD --> W["Shared working upper:lower 16"]
  W --> SHIFT["Fixed left or right wiring"]
  W --> ALU["Existing eight-bit ALU"]
  B["B 8"] --> ALU
  IR["Stable IR opcode"] --> CTRL["Shared eight-step controller"]
  CTRL --> ALU
  CTRL --> SHIFT
  ALU --> MUX["Trial / sum / restore selection"]
  SHIFT --> MUX
  MUX --> W
  W --> RESULT["W-Bus to A and high byte to R"]
  CTRL --> RING["Six-phase hold and retirement"]
```

*Figure 3. Proposed shared datapath. Every feedback loop passes through the shared working register. The delivered independent units supply the measured reference implementations for this proposal.*

| Resource | Shared role | Operation-specific requirement |
|---|---|---|
| A, B and R | Architectural input, operand and result interface | MUL writes product bytes, DIV writes quotient/remainder |
| Working upper/lower pair | Sixteen bits of iterative state | MUL initializes 0:a and shifts right, DIV initializes 0:a and shifts left |
| Existing eight-bit ALU | Add/subtract trial arithmetic | MUL adds B to upper field, DIV subtracts B from shifted remainder |
| Carry-out | Ninth-bit information | MUL retains sum carry, DIV uses carry and shifted high bit for acceptance |
| Three-bit index | Eight-step terminal control | Same iteration count in both modes |
| BUSY/DONE and ring hold | Common execution and retirement | DIV has a zero-divisor exit and flag write |
| Fixed wiring and muxes | Shift and result selection | Direction, restore and conditional-add selection |

For DIV, retain the shifted trial's ninth bit h beside the low byte. If the low-byte subtraction emits no-borrow carry c, the nine-bit trial is accepted when $h\lor c$ is true. When h is zero this is the usual comparison. When h is one the trial exceeds every eight-bit divisor. Under the restoring invariant, the accepted remainder is below B and fits the low SUM byte. A failed trial selects the original shifted byte. The same ALU therefore can support both recurrences with high-bit qualification and muxing.

Sharing a 16-bit working register, three-bit index, and BUSY/DONE can remove 21 duplicated stored bits relative to the current M2+D2 organization. Architectural R and DIV_ZERO remain required. This gives a proposed incremental storage total of 30 bits above the common SAP-1, before any additional implementation-specific control state. The dedicated nine-bit D2 subtractor and duplicate incrementer are candidates for removal, while direction and trial muxes must be added. A net area or clock claim requires implementation and testing of those connections.

## Recommendation and research limitations

M2 offers the strongest balance within the multiplication experiment because it has the smallest extension area and predictable latency while reusing the base ALU. Optimized restoring is recommended for the division mode because it has fixed valid latency, a direct remainder invariant, and one trial path. D1 remains attractive for workloads known to produce small quotients. Wallace and radix-4 division are appropriate candidates when a low worst-case edge count justifies more combinational hardware.

The proposed shared M2/restoring unit preserves those bounded iteration counts and consolidates state and control. It is a design recommendation for a subsequent implementation. The current eight circuits establish functional and cycle-count evidence for the individual architectures. Complete-CPU operand coverage is sampled, aggregate histograms do not retain every pair as a separate row, physical timing is uncharacterized, and the normalized hardware index has no transistor-level validation.
