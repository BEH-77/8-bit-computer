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

## Implemented shared arithmetic architecture

The [ninth computer](final/shared-arithmetic.md) implements binary MUL and restoring DIV with one 16-bit working register, three-bit index, BUSY/DONE controller and the existing eight-bit ALU. Both valid modes take eight work edges and fifteen total instruction edges. The eight independent reference files remain unchanged.

For division, the stronger consumed-prefix invariant gives $R_k\le N_k$ and $2R_k+x\le N_{k+1}\le255$. Therefore the next trial fits eight bits throughout every reachable execution in the specified domain. The final ALU carry alone supplies unsigned acceptance. The former proposed ninth-bit qualification is unnecessary here. The [proof and exhaustive checks](final/shared-arithmetic.md#restoring-division-and-the-tighter-trial-bound) explain the domain restriction.

| Complete extension quantity | Separate M2+D2 | Shared MUL/DIV | Saving |
|---|---:|---:|---:|
| Stored bits | 51 | 30 | 21 |
| Register primitives | 11 | 6 | 5 |
| Three-bit incrementers | 2 | 1 | 1 |
| Dedicated nine-bit subtractor | 1 | 0 | 1 |
| Two-way mux bits | 77 | 66 | 11 |
| Explicit Boolean gates (mixed fan-in) | 48 | 31 | 17 |
| Boolean gate normalization | 63 | 45 | 18 units |
| Complete normalized area | 641 | 416 | 225 units |
| MUL / valid DIV instruction edges | 15 / 15 | 15 / 15 | 0 |

The 225-unit reduction decomposes into 105 from storage, 69 from dedicated arithmetic, 33 from mux bits and 18 from gates. One shared eight-bit result buffer remains. Gate counts include decoder/control terms and the published incremental base-load equivalents; they are not a transistor inventory. Full-adder equivalents for dedicated arithmetic fall from fifteen (two three-bit incrementers plus the nine-bit subtractor) to three. The base eight-bit ALU is unchanged and excluded from both extension totals.

![Counted sharing savings](final/results/sharing.png)

*Figure 3. Achieved circuit storage reduction and modeled area reduction, with the same complete-extension baseline. Measurements/inventory are reproducible using the final analysis script.*

Shared MUL and valid DIV have best/mean/worst instruction latency 15/15/15. Their arithmetic depth budgets are 28 levels in both modes, versus 24 for the separate M2 and D2 paths. Mode and operand muxes contribute that additional depth. Division errors still take seven instruction edges. [Ten operating-mode rows for nine circuits](final/results/comparison.csv).

## Clock-period sensitivity

A shared clock must accommodate common RAM, control, write-back and both arithmetic modes. Let $C$ be an assumed common-path depth and $d_j$ the relevant arithmetic clock budget. The sensitivity model is

$$P_j(C)=\max(C,d_j),\qquad T_j(C)=N_jP_j(C).$$

These variables are dimensionless gate-level budgets. They do not assign nanosecond delays. D1 uses a 26-level retained-MUL budget in this whole-computer scenario: M2's 24 levels plus the added DIV routing mux. D3 uses max(26,30)=30. D2 uses 24, D4 uses 51, and the shared computer uses 28. This improves upon the selected-operation-only table above without claiming a characterized physical critical path.

| Mode | Mean time index at C=0 | C=32 | C=64 |
|---|---:|---:|---:|
| M1 | 5,245.5 | 5,245.5 | 8,608 |
| M2 | 360 | 480 | 960 |
| M3 | 528 | 528 | 704 |
| M4 | 368 | 368 | 512 |
| D1, uniform valid | 275.885 | 339.551 | 679.102 |
| D2 | 360 | 480 | 960 |
| D3, uniform valid | 469.590 | 500.896 | 1,001.792 |
| D4 | 561 | 561 | 704 |
| Shared MUL or valid DIV | 420 | 480 | 960 |

![Sensitivity to common-path depth](final/results/sensitivity.png)

*Figure 4. Conditional mean instruction time versus assumed common-path depth. Multiplication uses a logarithmic vertical axis to include M1. Exact values and area-delay indices are in [sensitivity.csv](final/results/sensitivity.csv).*

At C=0, M2 narrowly precedes Wallace in this model (360 versus 368), although it uses more edges. Wallace becomes faster once C exceeds about 24.53 levels because its period initially remains limited by its own 46-level path. Radix-4 multiplication overtakes M2 above C=35.2. At sufficiently large C, the ranking follows pulse counts alone. D4 overtakes fixed-latency D2 above C=37.4, despite the slower arithmetic-only scenario. Shared and separate M2/D2 have equal modeled periods when C≥28; below that, the shared mux overhead can increase the period.

The shared area-delay index is 174,720 at C=0, compared with 230,760 for separate M2+D2: a modeled reduction of 24.29%. Once C≥28, equal latencies make the area-delay reduction equal to the 35.10% modeled area saving. The model excludes common baseline area, technology mapping, setup/hold margins and wire/fan-out effects. It establishes sensitivity, not physical performance.

## Division workload sensitivity

The uniform valid population favors D1 because many divisors exceed the dividend. Conditioning the workload on small divisors changes that conclusion. The following are **derived** means from the verified cycle equations, with A uniform over 0–255 and B uniform over the stated nonzero range; they are not new measured histograms.

| Divisor population | D1 mean instruction edges | D2/shared | D3 mean | D4 |
|---|---:|---:|---:|---:|
| B=1 | 135.500 | 15 | 15.500 | 11 |
| B=1–4 | 74.167 | 15 | 15.501 | 11 |
| B=1–16 | 34.548 | 15 | 15.507 | 11 |
| B=1–255 | 10.611 | 15 | 15.653 | 11 |

D1 retains the lowest uniform valid mean but the worst valid latency is 263. D2 and the shared unit offer predictable fifteen-edge valid latency, while D4 offers predictable eleven-edge latency. D3 requires a correction according to the final remainder sign. Zero-divisor cases always retire in seven edges and are excluded from these valid-input comparisons. [Workload calculations](final/results/workloads.csv).

## Final research conclusion and limitations

Binary shift-and-add offers the smallest reference multiplier extension and fixed latency. Restoring division offers predictable execution and a straightforward no-borrow decision. Wallace multiplication and radix-4 division minimize worst-case pulse counts, while their parallel networks cost more hardware and can lengthen the period. Operand distributions are essential when interpreting repeated arithmetic: a favorable uniform average is not a worst-case guarantee.

The final shared computer is recommended for this educational sequential SAP-1. It achieves 21 fewer stored bits and 225 fewer normalized area units than separate M2+D2 without adding instruction edges. This is an implemented structural saving, not a proposed one. Its extra mux depth remains a timing trade-off. The eight original experiments remain available as the research foundation.

The [verification record](final/verification.md) distinguishes exhaustive standalone and CPU operand tests from sampled complete programs. Exhaustive input-pair coverage does not cover every RAM image or arbitrary asynchronous intervention. Histograms aggregate observations rather than retain each pair separately. Physical timing and transistor-level area remain uncharacterized; no hardware frequency, nanosecond delay or physical area-delay product is claimed.
