# Binary Shift-and-Add

Badreddine El Habra owns this section. The independently openable [computer](../../simulations/multiplication/badreddine-el-habra/02-shift-and-add.circ) contains `Binary_Shift_and_Add` and `Arithmetic_Bench`.

## Theoretical foundation

Let $C_k=256P_k+Q_k$ be the combined 16-bit working register, initially $C_0=a$. Read $q=Q_k\bmod2$ and compute $U=P_k+qb$ in nine bits. The next state is

$$C_{k+1}=\left\lfloor\frac{256U+Q_k}{2}\right\rfloor.$$

For $0\le k\le8$, an invariant is

$$C_k=\left\lfloor\frac{a}{2^k}\right\rfloor+2^{8-k}b\,(a\bmod2^k).$$

At k = 8 the first term vanishes and $C_8=ab$. Keeping the ninth sum bit before shifting prevents loss of the upper product. Since $P_k+b\le510$, the nine-bit selection is sufficient. The output after each edge remains sixteen bits. The recurrence and invariant are derived from the implemented splitter wiring.

## Hardware architecture

The eight-bit upper PRODUCT field drives ALU LEFT. B supplies the multiplicand and SUBTRACT remains low. A nine-bit mux selects zero-extended P or CARRY:SUM according to Q bit 0. Splitters concatenate that value with Q and select bits 16 through 1. This combines conditional addition and right shift on one rising edge. The three-bit counter increments only while BUSY and is reset at INIT.

| Register or field | Bits | Role |
|---|---:|---|
| PRODUCT | 16 | HIGH = upper byte, LOW = lower byte |
| COUNT | 3 | Modulo-eight iteration index, terminal value 7 |
| BUSY, DONE | 1 + 1 | Registered status |
| R | 8 | Architectural high-byte capture |

```mermaid
flowchart LR
  P["PRODUCT upper 8"] --> ADD["Shared ALU + B"]
  B["B 8"] --> ADD
  ADD --> SUM["CARRY:SUM 9"]
  P --> MUX["Conditional mux 9"]
  SUM --> MUX
  Q["PRODUCT lower 8"] -->|bit 0| MUX
  MUX --> CAT["Concatenate upper:Q 17"]
  Q --> CAT
  CAT --> SHIFT["Fixed right shift 1"]
  SHIFT --> REG["PRODUCT 16"]
  REG --> P
  REG --> Q
```

*Figure 1. Implemented arithmetic data path. Fixed shifts are splitter wiring, and all feedback crosses working registers.*

## Integration into SAP-1

The opcode minterm 0011 selects MUL. T1–T3 fetch the instruction, T4 loads the low IR nibble into MAR, and T5 transfers RAM[MAR] through W-Bus to B. At T6, START initializes the unit once. A and B retain the operands while BUSY holds the six-phase ring. When DONE is high, COMMIT loads LOW into A and HIGH into R on the same rising edge. PC retains the value established at T2. OUT holds its preceding value. [Common instruction specification](../instruction-set.md).

## Control and timing

START is accepted with BUSY low. BUSY qualifies each working-state update. STEP reports an arithmetic edge and CORRECT is tied low. DONE is registered on the final arithmetic edge and deasserts on the retirement edge. RESET clears the working and architectural registers and the cycle counters. On the bench, START must be lowered after its accepted edge and operands must remain stable through completion.

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Work: accepted START initializes
  Work --> Work: COUNT below 7
  Work --> Done: COUNT equals 7
  Done --> Idle: retirement edge
```

*Figure 2. Arithmetic controller states. Work begins after initialization. Done corresponds to BUSY = 0 and DONE = 1, with the result available for CPU retirement. RESET returns the controller to Idle from any state.*

### Clock-by-clock example

The example uses A = 13 and B = 11, giving 143 = 0x008F. CPU edges 1–3 fetch, edge 4 addresses the operand, and edge 5 loads B. The following values are sampled after the observed rising edges. Trace edge 0 maps to CPU edge 6.

| CPU edge | Bench edge | LOW | HIGH | BUSY | DONE | ITERATIONS |
|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 13 | 0 | 1 | 0 | 0 |
| 7 | 1 | 134 | 5 | 1 | 0 | 1 |
| 8 | 2 | 195 | 2 | 1 | 0 | 2 |
| 9 | 3 | 225 | 6 | 1 | 0 | 3 |
| 10 | 4 | 240 | 8 | 1 | 0 | 4 |
| 11 | 5 | 120 | 4 | 1 | 0 | 5 |
| 12 | 6 | 60 | 2 | 1 | 0 | 6 |
| 13 | 7 | 30 | 1 | 1 | 0 | 7 |
| 14 | 8 | 143 | 0 | 0 | 1 | 8 |
| 15 | Retirement | A ← 143 | R ← 0 | 0 | 0 | 8 |

*Table 1. Observed 13×11 register trace and CPU retirement. The [raw trace](results/02-shift-and-add-trace.csv) contains both hardware-counter readings. CPU values are cross-checked in the [instruction measurements](results/M2-instructions.csv).*

## Hardware requirements

The design reuses A, B, the shared ALU, CARRY, W-Bus and the instruction interface. It adds a 16-bit PRODUCT, three-bit COUNT, a three-bit incrementer, a nine-bit conditional mux, and a 16-bit initialization mux. ALU input routing is an additional eight-bit mux. COUNT and fixed wiring replace a variable shifter or an eight-stage instruction sequencer. The counted extension has **29 storage bits** and **298 normalized area units**. Register bits include BUSY, DONE and architectural R. The hardware counters in Measurement are excluded. [Full component inventory and normalization](hardware-complexity.md).

## Experimental validation

The standalone unit passed all **65,536 pairs** in Logisim Evolution 4.1.0. All **22 required pairs** also passed in the complete computer. Observed cases include 0×255 = 0 (HIGH = 0, LOW = 0), 2×128 = 256 (1, 0), and 255×255 = 65,025 (254, 1). The common CPU suite checks reset after START, consecutive MUL, bus ownership, legacy arithmetic, OUT retention, and HLT. [Validation procedure and coverage](testing.md).

## Performance analysis

The measured arithmetic counts are **8 minimum, 8.000 uniform mean, and 8 maximum**. Total instruction counts are **15, 15.000, and 15**, respectively. Initialization costs one edge and write-back costs one edge. Final correction costs zero. These observations agree with the recurrence's expected iteration count. The [distribution](results/M2-distribution.csv) records the observed bins.

The explicit arithmetic path budget is **24 gate levels** under the ripple/mux model. It is an analytical estimate, with the stage sum documented in the [methodology](methodology.md#combinational-depth-model). Whole-CPU frequency also depends on memory and control paths. [Comparative performance](performance-comparison.md).

## Discussion

The fixed eight-edge recurrence avoids large worst-case variation and has the smallest normalized extension among the four implementations. Eight iterations remain necessary for zero under the implemented control protocol. Early completion could add zero detection, while higher-radix selection could reduce edge count at the cost seen in M3. This design is the recommended balance for the present educational eight-bit CPU.

## Circuit view

![Binary Shift-and-Add arithmetic subcircuit](figures/02-shift-and-add.png)

*Figure 3. Actual Logisim export of Binary_Shift_and_Add. The named tunnels expose the connections used in Figure 1. For detailed inspection, open the circuit and select the named subcircuit.*

## Run an experiment

Use the [circuit index and step-by-step guide](../experimentation-guide.md) for bench inputs, CPU programming, manual/automatic clocking, and pulse boundaries. The [demonstration catalogue](../../programs/README.md) supplies tested RAM images.
