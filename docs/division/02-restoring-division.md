# Optimized Restoring Division

**Division lead · Ihab Mahiaoui** ([@ihab-studies](https://github.com/ihab-studies))

The complete [computer](../../simulations/division/ihab-mahiaoui/02-restoring-division.circ) contains `Restoring_Division` and `Arithmetic_Bench`, together with the committed binary MUL implementation.

## Theoretical foundation

At each binary iteration, shift the next dividend bit x into the partial remainder, $T=2R+x$. Compute the nine-bit trial difference $D=T-b$. Select

$$R'=\begin{cases}D,&T\ge b,\\T,&T<b,\end{cases}\qquad q_{\mathrm{bit}}=\begin{cases}1,&T\ge b,\\0,&T<b.\end{cases}$$

Let $N_k=\lfloor a/2^{8-k}\rfloor$ be the k-bit consumed dividend prefix. After k steps, $N_k=bQ_{\mathrm{prefix},k}+R_k$ and $0\le R_k<b$. The combined quotient register stores the unconsumed dividend suffix in its upper positions and the generated quotient prefix in its lower positions. After eight steps the suffix is exhausted and Q is the quotient.

The general bound $T<2b\le510$ motivates the nine-bit trial in this reference implementation. It is conservative: for this eight-bit dividend with zero initial remainder, $R_k\le N_k$ implies $T\le N_{k+1}\le255$. The [final shared design](../final/shared-arithmetic.md#restoring-division-and-the-tighter-trial-bound) uses that stronger reachable-state bound and the existing eight-bit ALU. Both selected remainder candidates satisfy $0\le R'<b\le255$, so an eight-bit stored remainder suffices. Restoration is the selection of T when the trial borrows, within the same combinational step.

## Hardware architecture

LOW begins with A and HIGH begins at zero. Splitters form the nine-bit SHIFTED_R by appending LOW bit 7. A dedicated nine-bit Subtractor emits DIFFERENCE and BORROW. SELECT_R chooses the difference when BORROW is zero and the shifted value otherwise. LOW shifts left through fixed wiring and inserts NOT BORROW at bit 0. DIGIT_INDEX advances for exactly eight edges. The shared base ALU remains available to the retained multiplier and base instructions.

| Register or field | Bits | Role |
|---|---:|---|
| LOW, HIGH | 8 + 8 | Combined dividend/quotient and stored remainder |
| DIGIT_INDEX | 3 | Eight-step index |
| BUSY, DONE | 1 + 1 | Core status |
| DIV_ZERO | 1 | Architectural error flag |

```mermaid
flowchart LR
  Q["LOW dividend / quotient 8"] -->|bit 7| SHIFT["2R plus next bit, 9"]
  R["HIGH remainder 8"] --> SHIFT
  SHIFT --> SUB["Trial subtract B, 9"]
  B["B zero extended to 9"] --> SUB
  SHIFT --> MUX["Restoration mux 9"]
  SUB --> MUX
  SUB -->|BORROW| MUX
  MUX --> R
  SUB -->|NOT BORROW| NEXT["Shift Q and insert bit"]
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
  Work --> Work: DIGIT_INDEX below 7
  Work --> Done: DIGIT_INDEX equals 7
  Done --> Idle: retirement edge
```

*Figure 2. Divider controller states. Done has BUSY = 0 and DONE = 1. The error path uses the same retirement phase while inhibiting data writes. RESET returns to Idle from any state.*

### Clock-by-clock example

For 23/5, the expected quotient is 4 and remainder 3. CPU edges 1–3 fetch, edge 4 addresses the operand, and edge 5 loads B. Edge 6 is initialization. The following table uses the measured post-edge values.

| CPU edge | Bench edge | LOW | HIGH, raw byte | BUSY | DONE | ITERATIONS | Work edges |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 23 | 0 | 1 | 0 | 0 | 0 |
| 7 | 1 | 46 | 0 | 1 | 0 | 1 | 1 |
| 8 | 2 | 92 | 0 | 1 | 0 | 2 | 2 |
| 9 | 3 | 184 | 0 | 1 | 0 | 3 | 3 |
| 10 | 4 | 112 | 1 | 1 | 0 | 4 | 4 |
| 11 | 5 | 224 | 2 | 1 | 0 | 5 | 5 |
| 12 | 6 | 193 | 0 | 1 | 0 | 6 | 6 |
| 13 | 7 | 130 | 1 | 1 | 0 | 7 | 7 |
| 14 | 8 | 4 | 3 | 0 | 1 | 8 | 8 |
| 15 | Retirement | A ← 4 | R ← 3 | 0 | 0 | 8 | 8 |

*Table 1. Observed trace for 23/5, from the [bench record](results/02-restoring-division-trace.csv), with retirement cross-checked in the [CPU record](results/D2-instructions.csv).*

## Hardware requirements

D2 adds two eight-bit working registers, a three-bit index and incrementer, the two status bits, a nine-bit trial subtractor, restoration and initialization muxes, and DIV_ZERO. It reuses A/B, R, memory, bus, clock and instruction control. Restoration by mux saves an additional registered restoration addition. The divider-only increment is **22 storage bits** and **343 area units** relative to the retained binary-MUL computer. It includes error control and integration routing. [Primitive inventory](hardware-complexity.md).

## Experimental validation

The standalone circuit passed all **65,280 valid pairs** and **256 zero-divisor pairs**. All **24 named pairs** passed in the complete computer. Valid observations include 23/5 = 4 remainder 3, 254/255 = 0 remainder 254, and 255/1 = 255 remainder 0. Zero-divisor tests preserve A and R at CPU retirement, including a nonzero R produced by an earlier MUL. The fixture checks $a=bq+r$ and $0\le r<b$ for each valid standalone result. [Validation details](testing.md).

## Performance analysis

For valid divisors, measured total work is **8 minimum, 8.0000 mean, and 8 maximum**. Total instruction latency is **15, 15.0000, and 15** edges. Every error input takes zero work edges and seven instruction edges. The [histogram](results/D2-distribution.csv) retains correction counts separately.

The observed arithmetic count is eight for every valid pair. Restoration needs no additional edge because the mux selects the next remainder before the register capture. The modeled selected-operation path is **24 levels**, with the explicit stage budget in the [methodology](methodology.md#arithmetic-path-estimates). This does not characterize the whole computer's maximum frequency. [Performance comparison](performance-comparison.md).

## Discussion

The eight-edge computation count is fixed for every valid input, and correction is entirely combinational. It has the smallest incremental area in this inventory, although its two-unit advantage over D1 is small relative to model uncertainty. This reference keeps its dedicated nine-bit subtractor. The ninth, shared computer implements the tighter eight-bit trial bound and consolidates its state with binary multiplication. The original D2 remains unchanged for comparison.

## Circuit view

![Optimized Restoring Division circuit export](figures/02-restoring-division.png)

*Figure 3. Actual Logisim export of Restoring_Division. Named tunnels and register widths allow the arithmetic path in Figure 1 to be traced in the saved circuit.*

## Run an experiment

Use the [circuit index and step-by-step guide](../experimentation-guide.md) for bench inputs, CPU programming, manual/automatic clocking, and pulse boundaries. The [demonstration catalogue](../../programs/README.md) supplies tested RAM images.
