# Repeated Subtraction

**Division lead · Ihab Mahiaoui** ([@ihab-studies](https://github.com/ihab-studies))

The complete [computer](../../simulations/division/ihab-mahiaoui/01-repeated-subtraction.circ) contains `Repeated_Subtraction` and `Arithmetic_Bench`, together with the committed binary MUL implementation.

## Theoretical foundation

For nonzero divisor b, initialize $Q_0=0$ and $R_0=a$. A successful trial updates $R'=R-b$ and $Q'=Q+1$. The invariant $a=bQ+R$ is maintained by each accepted trial. The first trial with $R<b$ leaves both registers unchanged and completes the operation, establishing the required remainder bound.

The implementation detects unsigned acceptance with the shared ALU carry from $R+\overline b+1$. Carry = 1 means no borrow. It therefore uses the existing arithmetic comparison signal. The trial count includes the rejected terminal subtraction,

$$I=\lfloor a/b\rfloor+1.$$

The maximum is 256 trials for 255/1. A nine-bit measurement counter represents this value. The quotient register remains eight bits because it increments only on the 255 successful trials.

## Hardware architecture

HIGH drives the shared SAP_1_ALU through DIV_LEFT and SUBTRACT is high. CARRY qualifies ACCEPT and the write enables. A separate eight-bit incrementer updates LOW only after an accepted subtraction. On the first rejected trial, both LOW and HIGH hold. The quotient and remainder use initialization muxes, with extra error-initialization selections for the standalone interface.

| Register or field | Bits | Role |
|---|---:|---|
| LOW | 8 | Working quotient |
| HIGH | 8 | Working remainder |
| BUSY, DONE | 1 + 1 | Core status |
| DIV_ZERO | 1 | Architectural error flag |

```mermaid
flowchart LR
  R["HIGH remainder 8"] --> SUB["Shared ALU: R minus B"]
  B["B divisor 8"] --> SUB
  SUB -->|SUM| RMUX["Accepted-result mux"]
  RMUX --> R
  SUB -->|CARRY no borrow| EN["ACCEPT / terminal control"]
  EN --> RMUX
  Q["LOW quotient 8"] --> INC["Increment on ACCEPT"]
  INC --> Q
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
  Work --> Work: CARRY equals one
  Work --> Done: trial borrows
  Done --> Idle: retirement edge
```

*Figure 2. Divider controller states. Done has BUSY = 0 and DONE = 1. The error path uses the same retirement phase while inhibiting data writes. RESET returns to Idle from any state.*

### Clock-by-clock example

For 23/5, the expected quotient is 4 and remainder 3. CPU edges 1–3 fetch, edge 4 addresses the operand, and edge 5 loads B. Edge 6 is initialization. The following table uses the measured post-edge values.

| CPU edge | Bench edge | LOW | HIGH, raw byte | BUSY | DONE | ITERATIONS | Work edges |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 0 | 23 | 1 | 0 | 0 | 0 |
| 7 | 1 | 1 | 18 | 1 | 0 | 1 | 1 |
| 8 | 2 | 2 | 13 | 1 | 0 | 2 | 2 |
| 9 | 3 | 3 | 8 | 1 | 0 | 3 | 3 |
| 10 | 4 | 4 | 3 | 1 | 0 | 4 | 4 |
| 11 | 5 | 4 | 3 | 0 | 1 | 5 | 5 |
| 12 | Retirement | A ← 4 | R ← 3 | 0 | 0 | 5 | 5 |

*Table 1. Observed trace for 23/5, from the [bench record](results/01-repeated-subtraction-trace.csv), with retirement cross-checked in the [CPU record](results/D1-instructions.csv).*

Four trials succeed and update quotient/remainder. Trial five is rejected, leaves LOW/HIGH at 4/3, and asserts DONE.

## Hardware requirements

D1 reuses A, B, the existing adder/subtractor, CARRY, W-Bus and architectural R. The new core has sixteen data bits and two status bits. DIV_ZERO adds a third control bit. One eight-bit quotient incrementer and result/initialization routing are added. Carry supplies the comparison, so a separate Comparator primitive is unnecessary. The divider-only increment is **19 storage bits** and **345 area units** relative to the retained binary-MUL computer. It includes error control and integration routing. [Primitive inventory](hardware-complexity.md).

## Experimental validation

The standalone circuit passed all **65,280 valid pairs** and **256 zero-divisor pairs**. All **24 named pairs** passed in the complete computer. Valid observations include 23/5 = 4 remainder 3, 254/255 = 0 remainder 254, and 255/1 = 255 remainder 0. Zero-divisor tests preserve A and R at CPU retirement, including a nonzero R produced by an earlier MUL. The fixture checks $a=bq+r$ and $0\le r<b$ for each valid standalone result. [Validation details](testing.md).

## Performance analysis

For valid divisors, measured total work is **1 minimum, 3.6110 mean, and 256 maximum**. Total instruction latency is **8, 10.6110, and 263** edges. Every error input takes zero work edges and seven instruction edges. The [histogram](results/D1-distribution.csv) retains correction counts separately.

The observed 1–256 trial range matches floor(a/b)+1. The final rejected trial accounts for the extra edge beyond the number of successful quotient increments. The modeled selected-operation path is **22 levels**, with the explicit stage budget in the [methodology](methodology.md#arithmetic-path-estimates). This does not characterize the whole computer's maximum frequency. [Performance comparison](performance-comparison.md).

## Discussion

Latency depends on the quotient, so most uniformly distributed operand pairs terminate quickly. For small b and large a, the quotient can be 255 and the algorithm needs 256 trials. The observed maximum includes the final rejected trial and is consistent with the theoretical count. Carry reuse simplifies trial acceptance, but the quotient incrementer and initialization routing keep this implementation slightly above D2 in the chosen area model.

## Circuit view

![Repeated Subtraction circuit export](figures/01-repeated-subtraction.png)

*Figure 3. Actual Logisim export of Repeated_Subtraction. Named tunnels and register widths allow the arithmetic path in Figure 1 to be traced in the saved circuit.*

## Run an experiment

Use the [circuit index and step-by-step guide](../experimentation-guide.md) for bench inputs, CPU programming, manual/automatic clocking, and pulse boundaries. The [demonstration catalogue](../../programs/README.md) supplies tested RAM images.
