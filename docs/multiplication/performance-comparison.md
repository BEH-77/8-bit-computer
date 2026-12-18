# Multiplication Performance and Architectural Comparison

## Measured edge counts

Every standalone unit passed all 65,536 ordered operand pairs. Each complete CPU passed the 22 named pairs and control regressions. Arithmetic-only measurements count STEP edges. Instruction latency adds three fetch, two operand, one initialization, and one retirement edge. [Measurement procedure](methodology.md#clock-pulse-boundaries).

| Algorithm | Arithmetic best | Arithmetic mean | Arithmetic worst | Instruction best / mean / worst | Coverage |
|---|---:|---:|---:|---:|---|
| Repeated addition | 0 | 127.500 | 255 | 7 / 134.500 / 262 | 65,536 unit pairs, 22 CPU pairs |
| Binary shift-and-add | 8 | 8.000 | 8 | 15 / 15.000 / 15 | 65,536 unit pairs, 22 CPU pairs |
| Unsigned radix-4 | 4 | 4.000 | 4 | 11 / 11.000 / 11 | 65,536 unit pairs, 22 CPU pairs |
| Wallace tree | 1 | 1.000 | 1 | 8 / 8.000 / 8 | 65,536 unit pairs, 22 CPU pairs |

Repeated addition uses A as its count, including when B is zero. Therefore the uniform mean is 127.5 arithmetic edges. The other units have fixed counts. The observations match the theoretical recurrences. Radix-4 has no separate 3B precomputation edge because the multiple generator is combinational. Wallace has one registered computation edge plus the same instruction overhead.

![Mean and worst-case instruction edges](figures/cycle-comparison.png)

*Figure 1. Mean and worst-case MUL latency from the measured distributions. Seven overhead edges are included in each instruction count.*

## Hardware cost and operation-level delay estimates

| Algorithm | Added bits | Added arithmetic | Normalized area | Path budget, gate levels | Mean conditional time, edge-level units | Mean area–delay index |
|---|---:|---|---:|---:|---:|---:|
| Repeated addition | 34 | 2 × 8-bit adders, shared ALU | 398 | 39 | 5,245.5 | 2,087,709 |
| Binary shift-and-add | 29 | 3-bit incrementer, shared ALU | 298 | 24 | 360.0 | 107,280 |
| Unsigned radix-4 | 28 | 2 × 10-bit adders, 2-bit incrementer | 424 | 48 | 528.0 | 223,872 |
| Wallace tree | 26 | 38 FA + 15 HA compressors, 16-bit final adder | 527 | 46 | 368.0 | 193,936 |

The component inventory establishes the physical primitive counts under the stated baseline. Area, depth, conditional time and area–delay are analytical models. Conditional time is total instruction edges multiplied by the selected arithmetic depth. It assumes arithmetic sets the clock period. The model excludes physical wiring, register timing and uncharacterized RAM/control paths. Area–delay uses the incremental extension area, so it measures the cost of the extension under that same assumption. [Derivation of every stage budget](methodology.md#combinational-depth-model).

![Normalized hardware and storage](figures/hardware-comparison.png)

*Figure 2. Added functional area and stored bits. Instrumentation and common SAP-1 hardware are excluded.*

![Latency against extension area](figures/area-latency.png)

*Figure 3. Measured mean instruction edges plotted against modeled extension area. These axes expose the latency/area trade-off without assuming a physical clock frequency.*

## Operand dependence and relative performance

![Measured latency for the documented operand pairs](figures/operand-variation.png)

*Figure 4. CPU edge counts for the 22 documented pairs. M1 follows A, while the other designs remain fixed. These points are individual complete-computer measurements.*

| Algorithm | Mean instruction-edge speedup over M1 | Conditional modeled time speedup over M1 |
|---|---:|---:|
| Binary shift-and-add | 8.97× | 14.57× |
| Unsigned radix-4 | 12.23× | 9.93× |
| Wallace tree | 16.81× | 14.25× |

A zero A gives M1 a seven-edge instruction, while M2, M3 and M4 require 15, 11 and 8. With A = 255, M1 reaches 262 instruction edges regardless of B. A workload concentrated on small A can therefore favor repeated addition. The uniform mean describes the exhaustive operand grid and makes no claim about an application-specific operand distribution.

## Research discussion and recommendation

Binary shift-and-add minimizes the modeled hardware extension at 298 units and takes fifteen instruction edges. Its fixed latency and use of the existing ALU make it the recommended balanced implementation. It adds a 16-bit working register and simple three-bit iteration control. Repeated addition's 398-unit result also includes a separate high-byte incrementer, a decrementer and their routing. A simpler algorithm need not produce the smallest particular hardware implementation.

Wallace minimizes arithmetic and total instruction edges, at one and eight respectively. Its parallel reduction reduces the matrix in four stages but still ends in a 16-bit carry-propagate adder. It trades more gates for fewer registered updates. The absence of a functional iteration counter gives it the fewest added storage bits, despite having the largest multiplication area estimate.

Radix-4 consumes two multiplier bits per edge. Its four iterations halve M2's work count, while the ten-bit multiple generator and partial-sum path require more logic. The two ten-bit adders can occur serially on a path from B. Thus a smaller cycle count can be offset by a longer required period. Under the stated ripple-depth assumptions, M3's conditional time exceeds M2's.

The present results support a recommendation about these eight-bit implementations under one cost model. A mapped technology, a faster final adder, constant simplification, different operand statistics, or a common memory bottleneck could change the time/area ranking. The recorded edge counts remain the functional observations. Physical maximum frequency remains unverified.

## Reproduction

Run the [test suite](testing.md) to reproduce the distributions and CPU measurements. To regenerate Figures 1–4, use a Python environment containing Matplotlib and run `python tools/plot_multiplication_results.py` from the repository root. The plotting script reads the saved CSVs and the circuit inventory. The circuit screenshots in the individual reports are direct Logisim exports.
