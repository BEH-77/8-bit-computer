# Unsigned Radix-4 Division

**Division lead · Ihab Mahiaoui** ([@ihab-studies](https://github.com/ihab-studies))

The complete [computer](../../simulations/division/ihab-mahiaoui/04-radix-4-divider.circ) contains `Radix_Four_Division` and `Arithmetic_Bench`, together with the committed binary MUL implementation.

## Theoretical foundation

Each iteration consumes a base-four dividend digit $x\in\{0,1,2,3\}$. Form $T=4R+x$ and choose

$$d=\max\{j\in\{0,1,2,3\}:T-jb\ge0\},\qquad R'=T-db.$$

Append the two-bit digit d to the quotient. After k iterations, the consumed prefix is $N_k=\lfloor a/4^{4-k}\rfloor=bQ_{\mathrm{prefix},k}+R_k$, with $0\le R_k<b$. Because $T<4b$, one of the digits 0–3 is sufficient. Four iterations exhaust the eight-bit dividend.

The circuit computes the three trial differences in parallel and uses borrow flags to select the largest accepted multiple. B, 2B and 3B are represented in ten bits. The conservative remainder-only bound gives T≤1,019, and the largest 3B is 765, both within ten bits. For this zero-initialized eight-bit dividend, the stronger consumed-prefix bound also implies reachable T≤255; the ten-bit paths still accommodate all three divisor multiples and are retained in this reference design. The selected remainder fits in eight bits.

## Hardware architecture

The ten-bit TRIAL combines the stored remainder with LOW bits 7–6. Fixed wiring generates TWO_B, while a ten-bit adder generates THREE_B. Three ten-bit Subtractor components compute DIFF1–DIFF3 simultaneously. VALID1–VALID3 invert the borrow flags. The digit high bit is VALID2, and the low bit is VALID3 OR (VALID1 AND NOT VALID2). This works because acceptance of a larger multiple implies acceptance of the smaller ones. A ten-bit 4:1 mux selects TRIAL or one of the differences.

| Register or field | Bits | Role |
|---|---:|---|
| LOW, HIGH | 8 + 8 | Dividend/quotient and stored remainder |
| DIGIT_INDEX | 2 | Four-step index |
| BUSY, DONE | 1 + 1 | Core status |
| DIV_ZERO | 1 | Architectural error flag |

```mermaid
flowchart LR
  R["HIGH 8"] --> T["4R plus next two bits, 10"]
  Q["LOW 8"] --> T
  B["B 8"] --> MULT["B, 2B, 3B in 10 bits"]
  MULT --> SUB["Three parallel trial subtractors, 10 each"]
  T --> SUB
  SUB -->|borrow flags| DIG["Priority quotient digit"]
  DIG --> MUX["4:1 remainder mux 10"]
  T --> MUX
  SUB --> MUX
  MUX --> R
  DIG --> NEXT["Shift Q and insert two bits"]
  Q --> NEXT
  NEXT --> Q
```

*Figure 1. Implemented divider datapath. Every loop crosses working registers. The exposed LOW and HIGH pins map to the named working fields.*

## Integration into SAP-1

Opcode 0100 selects DIV. Fetch occupies T1–T3, T4 loads MAR from the IR address, and T5 loads B from RAM. At T6, START is qualified by the DIV minterm and initializes the selected divider. The ring holds while arithmetic runs. A and architectural R retain their previous values until retirement. When DONE is high and ERROR_ZERO is low, LOW passes through the result W-Bus driver into A and HIGH loads R.

On a zero divisor, the core asserts DONE at initialization. At the following retirement edge, result enables remain low and DIV_ZERO is written high. A and R are preserved, PC retains its incremented value, and fetch resumes. A valid DIV writes zero to the flag. MUL and base instructions preserve the flag. [Full instruction specification](../instruction-set.md).

## Control and timing

The bench protocol holds operands stable and pulses START for one rising edge. BUSY qualifies working-state updates. STEP records each trial or digit step, while CORRECT records a final correction. DONE is a registered indication that the result is ready for the following CPU write-back edge. RESET clears architectural and working state and returns the control interface to T1.

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Done: START with B zero
  Idle --> Work: START with B nonzero
  Work --> Work: DIGIT_INDEX below 3
  Work --> Done: DIGIT_INDEX equals 3
  Done --> Idle: retirement edge
```

*Figure 2. Divider controller states. Done has BUSY = 0 and DONE = 1. The error path uses the same retirement phase while inhibiting data writes. RESET returns to Idle from any state.*

### Clock-by-clock example

For 23/5, the expected quotient is 4 and remainder 3. CPU edges 1–3 fetch, edge 4 addresses the operand, and edge 5 loads B. Edge 6 is initialization. The following table uses the measured post-edge values.

| CPU edge | Bench edge | LOW | HIGH, raw byte | BUSY | DONE | ITERATIONS | Work edges |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 23 | 0 | 1 | 0 | 0 | 0 |
| 7 | 1 | 92 | 0 | 1 | 0 | 1 | 1 |
| 8 | 2 | 112 | 1 | 1 | 0 | 2 | 2 |
| 9 | 3 | 193 | 0 | 1 | 0 | 3 | 3 |
| 10 | 4 | 4 | 3 | 0 | 1 | 4 | 4 |
| 11 | Retirement | A ← 4 | R ← 3 | 0 | 0 | 4 | 4 |

*Table 1. Observed trace for 23/5, from the [bench record](results/04-radix-4-divider-trace.csv), with retirement cross-checked in the [CPU record](results/D4-instructions.csv).*

## Hardware requirements

D4 adds two eight-bit working registers, a two-bit index/incrementer, status and error bits, one ten-bit 3B adder, three ten-bit subtractors, priority gates, and the ten-bit four-way remainder selector. Fixed wiring forms 2B and the two-bit shift. Common CPU and retained MUL resources remain available. The divider-only increment is **21 storage bits** and **576 area units** relative to the retained binary-MUL computer. It includes error control and integration routing. [Primitive inventory](hardware-complexity.md).

## Experimental validation

The standalone circuit passed all **65,280 valid pairs** and **256 zero-divisor pairs**. All **24 named pairs** passed in the complete computer. Valid observations include 23/5 = 4 remainder 3, 254/255 = 0 remainder 254, and 255/1 = 255 remainder 0. Zero-divisor tests preserve A and R at CPU retirement, including a nonzero R produced by an earlier MUL. The fixture checks $a=bq+r$ and $0\le r<b$ for each valid standalone result. [Validation details](testing.md).

## Performance analysis

For valid divisors, measured total work is **4 minimum, 4.0000 mean, and 4 maximum**. Total instruction latency is **11, 11.0000, and 11** edges. Every error input takes zero work edges and seven instruction edges. The [histogram](results/D4-distribution.csv) retains correction counts separately.

The observed digit count is four for every valid pair. B, 2B and 3B are combinational multiples, so there is no separate precomputation edge. The modeled selected-operation path is **51 levels**, with the explicit stage budget in the [methodology](methodology.md#arithmetic-path-estimates). This does not characterize the whole computer's maximum frequency. [Performance comparison](performance-comparison.md).

## Discussion

Two dividend bits per edge reduce valid arithmetic from eight steps to four. Parallel trial subtractors and multiple generation cost additional area. The ten-bit 3B-to-trial path and quotient selection require greater combinational depth. The four-edge result is useful where latency in clock pulses is the priority, while its physical time advantage depends on the mapped implementation and common clock constraints.

## Circuit view

![Unsigned Radix-4 Division circuit export](figures/04-radix-4-divider.png)

*Figure 3. Actual Logisim export of Radix_Four_Division. Named tunnels and register widths allow the arithmetic path in Figure 1 to be traced in the saved circuit.*

## Run an experiment

Use the [circuit index and step-by-step guide](../experimentation-guide.md) for bench inputs, CPU programming, manual/automatic clocking, and pulse boundaries. The [demonstration catalogue](../../programs/README.md) supplies tested RAM images.
