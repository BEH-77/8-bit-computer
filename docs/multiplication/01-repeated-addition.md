# Repeated Addition

Badreddine El Habra owns this section. The independently openable [computer](../../simulations/multiplication/badreddine-el-habra/01-repeated-addition.circ) contains `Repeated_Addition` and `Arithmetic_Bench`.

## Theoretical foundation

For multiplicand $b$ and multiplier $a$, initialize $P_0=0$ and $C_0=a$. Each iteration applies

$$P_{k+1}=P_k+b,\qquad C_{k+1}=C_k-1.$$

The invariant $P_k+bC_k=ab$ holds at initialization and after every accepted addition. When $C_k=0$, the complete result is $P_k=ab$. The circuit chooses accumulator A as the iteration count and RAM-loaded B as the multiplicand. This operand order is architecturally valid but makes latency depend on A. With $a=0$, the controller completes at initialization. With $b=0$ and $a>0$, it still performs a additions.

The byte recurrence is $S=L+b$, $L'=S\bmod256$, and $H'=H+\lfloor S/256\rfloor$. Because $S\le510$, one carry bit suffices. The 16-bit H:L pair holds the exact product throughout.

## Hardware architecture

LOW drives LEFT on the existing eight-bit ALU, while B remains at the second ALU input. SUBTRACT is held low. SUM supplies the next low byte and CARRY enters a separate eight-bit high-byte incrementer. An eight-bit adder adds 255 modulo 256 to decrement REMAINING. Initialization muxes clear the product and load REMAINING from A. A zero detector handles initial completion, and the terminal network recognizes REMAINING = 1 before the final addition.

| Register or field | Bits | Role |
|---|---:|---|
| LOW, HIGH | 8 + 8 | Working product bytes, cleared by INIT |
| REMAINING | 8 | Counts A additions down to zero |
| BUSY, DONE | 1 + 1 | Registered arithmetic status |
| R | 8 | Architectural high-byte capture at retirement |

```mermaid
flowchart LR
  B["B 8"] --> ADD["Shared ALU 8"]
  L["LOW 8"] --> ADD
  ADD -->|SUM| L
  ADD -->|CARRY| INC["HIGH + carry"]
  H["HIGH 8"] --> INC
  INC --> H
  A["A 8"] --> COUNT["REMAINING 8"]
  COUNT --> DEC["Decrement and last-count decode"]
  DEC --> COUNT
  DEC --> CTRL["BUSY / DONE"]
```

*Figure 1. Implemented arithmetic data path. All feedback crosses working registers.*

## Integration into SAP-1

The opcode minterm 0011 selects MUL. T1–T3 fetch the instruction, T4 loads the low IR nibble into MAR, and T5 transfers RAM[MAR] through W-Bus to B. At T6, START initializes the unit once. A and B retain the operands while BUSY holds the six-phase ring. When DONE is high, COMMIT loads LOW into A and HIGH into R on the same rising edge. PC retains the value established at T2. OUT holds its preceding value. [Common instruction specification](../instruction-set.md).

## Control and timing

START is accepted with BUSY low. BUSY qualifies each working-state update. STEP reports an arithmetic edge and CORRECT is tied low. DONE is registered on the final arithmetic edge and deasserts on the retirement edge. RESET clears the working and architectural registers and the cycle counters. On the bench, START must be lowered after its accepted edge and operands must remain stable through completion.

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Work: accepted START initializes
  Idle --> Done: START with A zero
  Work --> Work: REMAINING greater than one
  Work --> Done: REMAINING equals one
  Done --> Idle: retirement edge
```

*Figure 2. Arithmetic controller states. Work begins after initialization. Done corresponds to BUSY = 0 and DONE = 1, with the result available for CPU retirement. RESET returns the controller to Idle from any state.*

### Clock-by-clock example

The example uses A = 13 and B = 11, giving 143 = 0x008F. CPU edges 1–3 fetch, edge 4 addresses the operand, and edge 5 loads B. The following values are sampled after the observed rising edges. Trace edge 0 maps to CPU edge 6.

| CPU edge | Bench edge | LOW | HIGH | BUSY | DONE | ITERATIONS |
|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 0 | 0 | 1 | 0 | 0 |
| 7 | 1 | 11 | 0 | 1 | 0 | 1 |
| 8 | 2 | 22 | 0 | 1 | 0 | 2 |
| 9 | 3 | 33 | 0 | 1 | 0 | 3 |
| 10 | 4 | 44 | 0 | 1 | 0 | 4 |
| 11 | 5 | 55 | 0 | 1 | 0 | 5 |
| 12 | 6 | 66 | 0 | 1 | 0 | 6 |
| 13 | 7 | 77 | 0 | 1 | 0 | 7 |
| 14 | 8 | 88 | 0 | 1 | 0 | 8 |
| 15 | 9 | 99 | 0 | 1 | 0 | 9 |
| 16 | 10 | 110 | 0 | 1 | 0 | 10 |
| 17 | 11 | 121 | 0 | 1 | 0 | 11 |
| 18 | 12 | 132 | 0 | 1 | 0 | 12 |
| 19 | 13 | 143 | 0 | 0 | 1 | 13 |
| 20 | Retirement | A ← 143 | R ← 0 | 0 | 0 | 13 |

*Table 1. Observed 13×11 register trace and CPU retirement. The [raw trace](results/01-repeated-addition-trace.csv) contains both hardware-counter readings. CPU values are cross-checked in the [instruction measurements](results/M1-instructions.csv).*

## Hardware requirements

The design reuses A, B, the eight-bit ALU and its previously unused final carry, W-Bus, memory, and the instruction interface. Its new working state is LOW/HIGH plus REMAINING. Two explicit eight-bit adders implement decrement and high-byte accumulation. The total inventory includes R and arithmetic control. Fixed byte connections avoid a wider dedicated low-product adder. The counted extension has **34 storage bits** and **398 normalized area units**. Register bits include BUSY, DONE and architectural R. The hardware counters in Measurement are excluded. [Full component inventory and normalization](hardware-complexity.md).

## Experimental validation

The standalone unit passed all **65,536 pairs** in Logisim Evolution 4.1.0. All **22 required pairs** also passed in the complete computer. Observed cases include 0×255 = 0 (HIGH = 0, LOW = 0), 2×128 = 256 (1, 0), and 255×255 = 65,025 (254, 1). The common CPU suite checks reset after START, consecutive MUL, bus ownership, legacy arithmetic, OUT retention, and HLT. [Validation procedure and coverage](testing.md).

## Performance analysis

The measured arithmetic counts are **0 minimum, 127.500 uniform mean, and 255 maximum**. Total instruction counts are **7, 134.500, and 262**, respectively. Initialization costs one edge and write-back costs one edge. Final correction costs zero. These observations agree with the recurrence's expected iteration count. The [distribution](results/M1-distribution.csv) records the observed bins.

The explicit arithmetic path budget is **39 gate levels** under the ripple/mux model. It is an analytical estimate, with the stage sum documented in the [methodology](methodology.md#combinational-depth-model). Whole-CPU frequency also depends on memory and control paths. [Comparative performance](performance-comparison.md).

## Discussion

The recurrence has a simple invariant and uses the shared ALU carry directly. It exposes the cost of operand-dependent iteration. Small A values are competitive, while A = 255 holds the ring for 255 additions. Interchanging the operands changes latency even though the product is unchanged. Selecting the smaller operand would reduce the average count but would add comparison and operand-routing hardware. That optimization is outside the delivered baseline.

## Circuit view

![Repeated Addition arithmetic subcircuit](figures/01-repeated-addition.png)

*Figure 3. Actual Logisim export of Repeated_Addition. The named tunnels expose the connections used in Figure 1. For detailed inspection, open the circuit and select the named subcircuit.*

## Run an experiment

Use the [circuit index and step-by-step guide](../experimentation-guide.md) for bench inputs, CPU programming, manual/automatic clocking, and pulse boundaries. The [demonstration catalogue](../../programs/README.md) supplies tested RAM images.
