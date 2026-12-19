# Division Performance and Architectural Comparison

## Valid-operand latency

The primary comparison uses all 65,280 valid pairs with b greater than zero. Each divider also passed all 256 zero-divisor cases. Work edges include correction when present. Total instruction edges add three fetch, two operand, one initialization, and one retirement edge. [Measurement definitions](methodology.md#pulse-categories-and-error-retirement).

| Divider | Work best | Work mean | Work worst | Instruction best / mean / worst | Verification coverage |
|---|---:|---:|---:|---:|---|
| Repeated subtraction | 1 | 3.6110 | 256 | 8 / 10.6110 / 263 | 65,280 valid + 256 errors, 24 CPU pairs |
| Optimized restoring | 8 | 8.0000 | 8 | 15 / 15.0000 / 15 | 65,280 valid + 256 errors, 24 CPU pairs |
| Non-restoring | 8 | 8.6530 | 9 | 15 / 15.6530 / 16 | 65,280 valid + 256 errors, 24 CPU pairs |
| Unsigned radix-4 | 4 | 4.0000 | 4 | 11 / 11.0000 / 11 | 65,280 valid + 256 errors, 24 CPU pairs |

D1's range includes the final rejected trial. D2 and D4 have fixed valid-input latency. D3's eight iterations require correction on 42,628 valid pairs, or 65.3% of the valid grid. Its valid mean is therefore $8+42628/65280=8.6530$ work edges. These values are calculated directly from the observed histograms.

![Valid-input mean and worst-case DIV latency](figures/cycle-comparison.png)

*Figure 1. Measured valid-input instruction latency, including the seven overhead edges. The 256-trial D1 bound is visible in the worst-case panel.*

## Zero-divisor exits and all-input statistics

Every b = 0 input takes zero arithmetic or correction edges and seven instruction edges. A and R are preserved, DIV_ZERO becomes one, and the next fetch is permitted. Including these error exits changes the mean, so both populations are reported.

| Divider | Mean work over all 65,536 inputs | Mean instruction edges over all inputs | Valid-input mean instruction edges |
|---|---:|---:|---:|
| Repeated subtraction | 3.596863 | 10.596863 | 10.610968 |
| Optimized restoring | 7.968750 | 14.968750 | 15.000000 |
| Non-restoring | 8.619202 | 15.619202 | 15.653002 |
| Unsigned radix-4 | 3.984375 | 10.984375 | 11.000000 |

## Additional hardware and operation-level delay

| Divider | Divider-only added bits | Divider-only area | Selected DIV path budget | Valid mean conditional time | Valid mean area–delay index |
|---|---:|---:|---:|---:|---:|
| Repeated subtraction | 19 | 345 | 22 | 233.44 | 80,537 |
| Optimized restoring | 22 | 343 | 24 | 360.00 | 123,480 |
| Non-restoring | 24 | 353 | 30 | 469.59 | 165,765 |
| Unsigned radix-4 | 21 | 576 | 51 | 561.00 | 323,136 |

Area is the incremental DIV cost above the binary-MUL computer. The arithmetic path budgets follow the same ripple/mux model as multiplication. Conditional time multiplies instruction edges by the selected DIV depth. Its interpretation assumes that depth determines the period. The retained MUL, additional shared-ALU routing, memory, and common control could set a longer period. A physical clock limit has not been measured. [Explicit budgets and limitations](methodology.md#arithmetic-path-estimates).

![Divider-only normalized area and storage](figures/hardware-comparison.png)

*Figure 2. Functional DIV additions beyond the retained binary-MUL baseline. The complete-extension boundary is tabulated in [hardware requirements](hardware-complexity.md).*

![Valid latency against divider-only area](figures/area-latency.png)

*Figure 3. Mean measured valid DIV latency against modeled divider-only area. Labels identify the algorithm IDs D1–D4.*

![Complete-CPU operand sensitivity](figures/operand-variation.png)

*Figure 4. Measured instruction edges for all 24 documented CPU pairs, including error exits. D1 follows the quotient. D3 varies with the final sign. D2/D4 are constant on valid inputs.*

## Arithmetic paths and carry propagation

| Design | Main carry path | Decision following arithmetic |
|---|---|---|
| D1 | Shared eight-bit subtraction | Carry qualifies remainder write and quotient increment enable |
| D2 | Dedicated nine-bit trial subtractor | Borrow selects trial or restored remainder |
| D3 | Shared eight-bit ALU plus two-bit signed extension | New sign supplies quotient bit and final-correction decision |
| D4 | Ten-bit 3B generation followed by one ten-bit trial | Parallel borrow flags feed priority selection and remainder mux |

D4's three trial subtractors operate in parallel. They add area, while the serial dependence through 3B and quotient selection remains on a possible path. D3's nine-bit signed state prevents intermediate sign loss, but its extension and correction logic add cost.

## Discussion and recommendation

Optimized restoring division is the recommended general-purpose choice. It has fixed fifteen-edge valid instruction latency, one trial subtractor, and the smallest divider-only area in this inventory. D1 is only two normalized units larger and uses three fewer storage bits. That small cost difference should not be treated as a technology-independent ranking.

Repeated subtraction has the best uniform valid-input mean of 10.611 instruction edges. Large divisors frequently produce a small quotient, so a uniform operand grid favors it. Its 263-edge worst case can be unfavorable for bounded-latency software. Workloads with many small divisors would produce a different mean.

Radix-4 minimizes the worst-case valid work count at four edges and the worst-case total at eleven. It does not minimize best-case latency over valid inputs, since D1 can finish in eight total edges when a is below b. D4 needs three parallel subtractors and a larger path budget. Its fewer clock pulses establish a cycle-latency advantage, while a time advantage requires physical timing evidence.

Non-restoring division illustrates signed remainder feedback and ALU reuse. Optimized restoring already avoids an extra restoration edge, so D3's correction can make it slower in this comparison. Its larger signed state and control are justified by the recurrence rather than by an observed edge-count improvement.

[Overall recommendation and implemented resource sharing](../arithmetic-performance-comparison.md).

## Reproduction

The [test guide](testing.md) reproduces the histograms and complete-CPU rows. A Python environment with Matplotlib can regenerate Figures 1–4 using `python tools/plot_division_results.py`. Source CSVs remain unchanged.
