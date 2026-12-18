# Experimental Methodology

## Numerical specification and circuit configuration

The inputs are unsigned bytes $a,b\in\{0,\ldots,255\}$. Each MUL computes $p=ab$ with $0\le p\le65025$. LOW contains $p\bmod256$ and HIGH contains $\lfloor p/256\rfloor$. The computer writes LOW to A and HIGH to R. The four implementations use the same six-phase instruction interface and memory organization described in [architecture](../architecture.md).

All experimental files identify Logisim Evolution 4.1.0. They contain a complete `main` computer, an `Arithmetic_Bench`, a `Measurement` subcircuit, and a separately inspectable arithmetic core. The sequential M1 and M2 benches instantiate one SAP_1_ALU. The main computer also instantiates one shared ALU. Opening a bench creates an independent simulation scope. [[4]](../references.md#ref-4) [[5]](../references.md#ref-5)

## Functional experiments and input selection

The standalone sweep visits every ordered pair with A from 0 through 255 and B from 0 through 255. It therefore includes 511 pairs with at least one zero, all single-bit boundaries, byte-carry cases, and the maximum product. The final repeated-addition sweep was partitioned into eight disjoint ranges of 32 A values, each paired with all 256 B values. Every pair was actually evaluated by Logisim. The aggregate distribution retains counts by iteration number.

For each pair, the fixture holds A and B stable, applies one START edge, lowers START, clocks until DONE, and compares both output bytes with an independently calculated integer product. It checks BUSY, termination within the allowed edge count, the two hardware counters, and DONE deassertion on the following edge. The oracle computes an expected value only. State transitions and register outputs are obtained from the loaded Logisim circuit. [[6]](../references.md#ref-6)

The complete CPU tests use the 22 pairs listed in [testing](testing.md), programmed through the RAM interface. Additional programs exercise legacy ADD/SUB wraparound, OUT retention and signed output digits, HLT, PC wraparound, consecutive MUL, reset during arithmetic, and automatic oscillator operation. The fixture checks register stability and single-source W-Bus ownership at the observed instruction phases. Full-CPU coverage is sampled. The bench sweep establishes arithmetic coverage for every pair.

## Clock-pulse boundaries

One pulse means one active rising edge after the combinational network has settled. The fixture sets CLK high, propagates, samples, then sets CLK low and propagates again. A Logisim tick or a low transition is a different event. Automatic-clock regression tests toggle the simulator oscillator, while the latency measurements drive explicit edges.

| Measurement category | Start and end | MUL edges |
|---|---|---:|
| Instruction fetch | T1 PC-to-MAR through T3 IR capture | 3 |
| Operand loading | T4 address transfer through T5 B capture | 2 |
| Initialization | The accepted START edge at T6 | 1 |
| Arithmetic execution | Each STEP-qualified working-state update through the edge asserting DONE | I |
| Final correction | Separate correction after arithmetic | 0 |
| Result write-back | The T6 edge with DONE already high, storing A and R | 1 |
| Total instruction latency | Immediately before T1 through the completed write-back edge | I + 7 |

The three fetch edges of a preceding LDA, RAM programming pulses, reset pulses, and a subsequent OUT/HLT are excluded. M1 can complete at initialization when A is zero. M4 computes combinationally before capture but still receives one initialization edge and one capture edge under the common interface.

`ITERATIONS` and `ARITH_CYCLES` are nine-bit hardware measurements. START clears them. STEP increments ITERATIONS, while STEP OR CORRECT increments ARITH_CYCLES. Every multiplication uses CORRECT = 0. The fixture independently counts work edges and compares the counters. The named CPU CSVs record phase counts. Their `total` field is constructed as observed work plus the fixed overhead after the phase assertions pass.

For a histogram with counts $h_i$, the uniform mean is

$$\bar I=\frac{\sum_i i h_i}{65536}.$$

Best and worst counts are the smallest and largest occupied bins. Total-instruction statistics over the full grid are derived by adding seven to these measured bench counts. The CPU independently verifies that overhead on the documented pairs. No nanosecond measurement is inferred from simulation runtime.

![Measured M2 control timing](figures/control-timing.png)

*Figure 1. Measured binary multiplier control for 13×11. BUSY remains high across eight work edges, DONE rises on edge 8, and the observed counter reaches eight. The following CPU edge retires the result and clears DONE. The source is the [saved trace](results/02-shift-and-add-trace.csv).*

## Hardware counting

The functional baseline is the common automatically controlled SAP-1 before the arithmetic extension. It includes A, B, OUT, memory, PC, MAR, IR, six-phase control, and the two-nibble ALU. This differs structurally from the archived J-K canvas and is held constant across the experiments.

The inventory expands the selected core once, adds architectural R, incremental decode/control, ALU routing, the result bus driver, and the enlarged load-control terms. Parent subcircuit instances and their leaves are counted at one level only. Instrumentation, the independent bench, probes, display conversion, tunnels, splitter wiring, constants, and measurement-only fan-out are excluded. Logical shift wiring has zero modeled area. [Component inventories](hardware-complexity.md).

| Element | Normalized area model |
|---|---:|
| Two-input AND, OR, XOR, or one-bit controlled buffer | 1 unit |
| NOT | 1 unit |
| n-input AND/OR | n − 1 binary gate equivalents |
| n-input NOR | n equivalents, including inversion |
| One stored bit | 5 units |
| w-bit ripple adder | 5w units, one five-gate full-adder cell per bit |
| w-bit subtractor | 6w units, including operand inversion |
| w-bit 2:1 mux | 3w units |
| w-bit 4:1 mux | 9w units, three 2:1 mux equivalents per bit |

Storage includes working data, architectural R and arithmetic control bits. The iteration counters are ordinary registers with explicit incrementers or decrementers, so they appear in both the storage and arithmetic inventories. Counting an adder as full-adder cells is an analytical mapping assumption. Constants and synthesis simplification could produce a different physical circuit.

## Combinational-depth model

The depth model assigns one level to a two-input Boolean gate, two to a 2:1 mux, four to a 4:1 mux, and zero to fixed wiring. A w-bit ripple adder has a conservative data-path budget $2w+1$. The cascaded four-bit SAP-1 adders are treated as one eight-bit ripple path of 17 levels, preceded by one XOR-conditioning level. A full-adder compressor has a three-level maximum path. The model assumes data-dependent control signals have settled only when explicitly included in a budget.

| Multiplier | Arithmetic data-path budget | Levels |
|---|---|---:|
| M1 | ALU input route 2 + operand XOR 1 + low add 17 + high increment 17 + initialization mux 2 | 39 |
| M2 | ALU input route 2 + operand XOR 1 + upper add 17 + conditional mux 2 + initialization mux 2 | 24 |
| M3 | 3B add 21 + digit mux 4 + partial sum 21 + initialization mux 2 | 48 |
| M4 | Partial-product AND 1 + four compressor layers × 3 + final add 33 | 46 |

These are conservative unsimplified arithmetic budgets. The M2 and M3 budgets replace the earlier rounded estimates of 25 and 49 with the explicitly summed values above. A true CPU critical path also requires analysis of RAM, phase decode, register-enable timing, fan-out, wiring, and output selection. Those paths have no technology-specific characterization here. The budgets cannot establish a maximum physical clock frequency.

## Conditional time and area–delay comparison

A normalized arithmetic-limited instruction time can be evaluated as $T^*=N_{\mathrm{instruction}}d$, where $d$ is the modeled arithmetic depth. The corresponding area–delay index is $AD^*=A_{\mathrm{norm}}T^*$. It is meaningful only under the stated assumption that each computer's clock period is set by that arithmetic path. A common slower memory or shared control path could change the ranking. [Comparative results](performance-comparison.md).

## Reproducibility and limitations

Use the saved circuit files, Logisim 4.1.0, the recorded input ordering, and the [test commands](testing.md). Preserve the operands through DONE and allow propagation after each transition. Model-based state initialized in software is confined to programming memory and driving the documented pins.

Exhaustive coverage concerns standalone unsigned arithmetic under the bench protocol. It does not cover every possible program, arbitrary operand changes while BUSY, every reset phase, malformed clock waveforms, signed multiplication, hardware metastability, or physical propagation delay. DONE/START behavior is validated for a single accepted START pulse. Holding START high over several edges is outside that protocol.
