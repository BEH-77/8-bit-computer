# Non-Restoring Division

**Division lead · Ihab Mahiaoui** ([@ihab-studies](https://github.com/ihab-studies))

The complete [computer](../../simulations/division/ihab-mahiaoui/03-non-restoring-division.circ) contains `Non_Restoring_Division` and `Arithmetic_Bench`, together with the committed binary MUL implementation.

## Theoretical foundation

The intermediate remainder is signed although the operands are unsigned. With incoming dividend bit x, use the previous sign to select

$$R'=\begin{cases}2R+x-b,&R\ge0,\\2R+x+b,&R<0.\end{cases}$$

Generate the next quotient bit as $q_{\mathrm{bit}}=[R'\ge0]$. The stored remainder stays within $-b\le R<b$. For the consumed dividend prefix $N_k$ and generated quotient prefix $Q_{\mathrm{prefix},k}$, the invariant is

$$N_k=bQ_{\mathrm{prefix},k}+R_k+b[R_k<0].$$

After eight digits, a negative R receives one final addition of b. This correction establishes the unsigned remainder while preserving the generated quotient. The invariant follows from substituting the selected recurrence and sign-derived quotient bit.

A signed nine-bit register covers −255 through +254. Shifting its value and adding a dividend bit requires ten transient bits, since the shifted range can extend below −256. The sign-selected recurrence returns the result to the nine-bit invariant range. All relevant bits are retained before the store.

## Hardware architecture

The ten-bit TRIAL mux selects either the shifted remainder with the next dividend bit or the sign-extended unshifted remainder during final correction. Its low eight bits feed the shared ALU. SUBTRACT is asserted only when the old remainder is nonnegative and FIX_PHASE is low. A two-bit UPPER_SUM adder extends the ALU carry into the signed upper field. NEXT_NEG uses bit 9 of TEN_BIT_SUM. The nine stored result bits retain the sign because the recurrence lies in the invariant range. LOW shifts only during DIGIT_STEP and holds during correction.

| Register or field | Bits | Role |
|---|---:|---|
| LOW | 8 | Dividend/quotient |
| SIGNED_R | 9 | Signed partial remainder, HIGH exposes its low byte |
| DIGIT_INDEX | 3 | Eight-step index |
| BUSY, DONE, FIX_PHASE | 1 + 1 + 1 | Execution and correction state |
| DIV_ZERO | 1 | Architectural error flag |

```mermaid
flowchart LR
  R["SIGNED_R 9"] --> SHIFT["Shift with next dividend bit, 10"]
  Q["LOW 8"] --> SHIFT
  R -->|old sign| CTRL["Add/subtract and correction control"]
  SHIFT --> TRIAL["Trial / correction mux 10"]
  R -->|sign extended| TRIAL
  TRIAL --> ALU["Shared low ALU 8"]
  B["B 8"] --> ALU
  CTRL --> ALU
  ALU -->|CARRY| TOP["Upper adder 2"]
  TRIAL --> TOP
  TOP --> JOIN["TEN_BIT_SUM"]
  ALU --> JOIN
  JOIN --> R
  JOIN -->|new sign| QB["Quotient-bit insertion"]
  QB --> Q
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
  Work --> Work: fewer than eight digits
  Work --> Done: last signed remainder nonnegative
  Work --> Correct: last signed remainder negative
  Correct --> Done: add B once
  Done --> Idle: retirement edge
```

*Figure 2. Divider controller states. Done has BUSY = 0 and DONE = 1. The error path uses the same retirement phase while inhibiting data writes. RESET returns to Idle from any state.*

### Clock-by-clock example

For 23/5, the expected quotient is 4 and remainder 3. CPU edges 1–3 fetch, edge 4 addresses the operand, and edge 5 loads B. Edge 6 is initialization. The following table uses the measured post-edge values.

| CPU edge | Bench edge | LOW | HIGH, raw byte | BUSY | DONE | ITERATIONS | Work edges |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 23 | 0 | 1 | 0 | 0 | 0 |
| 7 | 1 | 46 | 251 | 1 | 0 | 1 | 1 |
| 8 | 2 | 92 | 251 | 1 | 0 | 2 | 2 |
| 9 | 3 | 184 | 251 | 1 | 0 | 3 | 3 |
| 10 | 4 | 112 | 252 | 1 | 0 | 4 | 4 |
| 11 | 5 | 224 | 253 | 1 | 0 | 5 | 5 |
| 12 | 6 | 193 | 0 | 1 | 0 | 6 | 6 |
| 13 | 7 | 130 | 252 | 1 | 0 | 7 | 7 |
| 14 | 8 | 4 | 254 | 1 | 0 | 8 | 8 |
| 15 | 9 | 4 | 3 | 0 | 1 | 8 | 9 |
| 16 | Retirement | A ← 4 | R ← 3 | 0 | 0 | 8 | 9 |

*Table 1. Observed trace for 23/5, from the [bench record](results/03-non-restoring-division-trace.csv), with retirement cross-checked in the [CPU record](results/D3-instructions.csv).*

For divisor 5, the raw HIGH values 251, 252, 253 and 254 correspond to signed remainders −5, −4, −3 and −2 under the recurrence bound. The final raw 254 is corrected to 3 at bench edge 9. These signed interpretations are derived from the trace and invariant. The saved HIGH byte does not expose SIGNED_R bit 8 directly.

## Hardware requirements

D3 adds seventeen working data bits, a three-bit index/incrementer, BUSY/DONE/FIX_PHASE and DIV_ZERO. It reuses the low-byte ALU and adds a two-bit upper adder, sign control and ten-bit trial/correction selection. Correction shares the same arithmetic route. The saved state retains the ninth remainder bit rather than truncating it to the exposed HIGH byte. The divider-only increment is **24 storage bits** and **353 area units** relative to the retained binary-MUL computer. It includes error control and integration routing. [Primitive inventory](hardware-complexity.md).

## Experimental validation

The standalone circuit passed all **65,280 valid pairs** and **256 zero-divisor pairs**. All **24 named pairs** passed in the complete computer. Valid observations include 23/5 = 4 remainder 3, 254/255 = 0 remainder 254, and 255/1 = 255 remainder 0. Zero-divisor tests preserve A and R at CPU retirement, including a nonzero R produced by an earlier MUL. The fixture checks $a=bq+r$ and $0\le r<b$ for each valid standalone result. [Validation details](testing.md).

## Performance analysis

For valid divisors, measured total work is **8 minimum, 8.6530 mean, and 9 maximum**. Total instruction latency is **15, 15.6530, and 16** edges. Every error input takes zero work edges and seven instruction edges. The [histogram](results/D3-distribution.csv) retains correction counts separately.

The observed digit count is eight. A final correction occurs on 42,628 of the 65,280 valid pairs, giving eight or nine work edges. The example above exercises that correction. The modeled selected-operation path is **30 levels**, with the explicit stage budget in the [methodology](methodology.md#arithmetic-path-estimates). This does not characterize the whole computer's maximum frequency. [Performance comparison](performance-comparison.md).

## Discussion

The signed recurrence avoids restoring every failed trial before the next digit. In this optimized comparison, D2 already restores with a mux within one edge, so non-restoring gains no digit-edge advantage. It requires one extra remainder bit, a signed extension, correction control, and sometimes a ninth edge. It nevertheless demonstrates ALU sharing and the distinction between unsigned operands and signed intermediate state.

## Circuit view

![Non-Restoring Division circuit export](figures/03-non-restoring-division.png)

*Figure 3. Actual Logisim export of Non_Restoring_Division. Named tunnels and register widths allow the arithmetic path in Figure 1 to be traced in the saved circuit.*

## Run an experiment

Use the [circuit index and step-by-step guide](../experimentation-guide.md) for bench inputs, CPU programming, manual/automatic clocking, and pulse boundaries. The [demonstration catalogue](../../programs/README.md) supplies tested RAM images.
