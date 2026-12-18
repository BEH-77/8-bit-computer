# Unsigned Radix-4 Multiplication

Badreddine El Habra owns this section. The independently openable [computer](../../simulations/multiplication/badreddine-el-habra/03-radix-4-multiplier.circ) contains `Unsigned_Radix_4_Multiplier` and `Arithmetic_Bench`.

## Theoretical foundation

Represent the multiplier as four base-four digits. Initialize $C_0=256P_0+Q_0=a$, and at iteration k read $d=Q_k\bmod4$. Compute $U=P_k+db$ and update

$$C_{k+1}=\left\lfloor\frac{256U+Q_k}{4}\right\rfloor.$$

The invariant is

$$C_k=\left\lfloor\frac{a}{4^k}\right\rfloor+4^{4-k}b\,(a\bmod4^k),\qquad0\le k\le4.$$

Thus $C_4=ab$. A ten-bit path accommodates every selected multiple and partial sum. The bound $P_k<b$ for nonzero b gives $U<4b\le1020$. Fixed wiring forms 2B, and a ten-bit addition forms 3B. The implementation is unsigned radix-4 digit selection with digits 0, 1, 2, and 3.

## Hardware architecture

The digit mux is ten bits wide and has four inputs. ONE_B zero-extends B, TWO_B shifts B left by one, and THREE_B adds these two values. TEN_BIT_SUM adds the selected multiple to the zero-extended HIGH field. The 18-bit PRE_SHIFT concatenation preserves all intermediate bits before bits 17 through 2 form the next PRODUCT. All multiples are combinational. The architecture allocates one initialization edge and no separate precomputation edge.

| Register or field | Bits | Role |
|---|---:|---|
| PRODUCT | 16 | HIGH = partial product, LOW = remaining multiplier field |
| COUNT | 2 | Modulo-four digit index, terminal value 3 |
| BUSY, DONE | 1 + 1 | Registered status |
| R | 8 | Architectural high-byte capture |

```mermaid
flowchart LR
  B["B 8"] --> EXT["B extended to 10"]
  B --> TWO["2B fixed wiring"]
  EXT --> THREE["3B adder 10"]
  TWO --> THREE
  EXT --> MUX["4:1 digit mux 10"]
  TWO --> MUX
  THREE --> MUX
  ZERO["0"] --> MUX
  Q["LOW 8"] -->|bits 1:0| MUX
  P["HIGH zero extended to 10"] --> ADD["Partial sum 10"]
  MUX --> ADD
  ADD --> SHIFT["Concatenate with LOW and shift right 2"]
  Q --> SHIFT
  SHIFT --> REG["PRODUCT 16"]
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
  Work --> Work: COUNT below 3
  Work --> Done: COUNT equals 3
  Done --> Idle: retirement edge
```

*Figure 2. Arithmetic controller states. Work begins after initialization. Done corresponds to BUSY = 0 and DONE = 1, with the result available for CPU retirement. RESET returns the controller to Idle from any state.*

### Clock-by-clock example

The example uses A = 13 and B = 11, giving 143 = 0x008F. CPU edges 1–3 fetch, edge 4 addresses the operand, and edge 5 loads B. The following values are sampled after the observed rising edges. Trace edge 0 maps to CPU edge 6.

| CPU edge | Bench edge | LOW | HIGH | BUSY | DONE | ITERATIONS |
|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 13 | 0 | 1 | 0 | 0 |
| 7 | 1 | 195 | 2 | 1 | 0 | 1 |
| 8 | 2 | 240 | 8 | 1 | 0 | 2 |
| 9 | 3 | 60 | 2 | 1 | 0 | 3 |
| 10 | 4 | 143 | 0 | 0 | 1 | 4 |
| 11 | Retirement | A ← 143 | R ← 0 | 0 | 0 | 4 |

*Table 1. Observed 13×11 register trace and CPU retirement. The [raw trace](results/03-radix-4-multiplier-trace.csv) contains both hardware-counter readings. CPU values are cross-checked in the [instruction measurements](results/M3-instructions.csv).*

## Hardware requirements

The base CPU still uses its original-width ALU for ADD/SUB. MUL adds two ten-bit adders, a ten-bit 4:1 digit mux, PRODUCT, COUNT, and an initialization mux. This uses one fewer counter bit than M2 but adds a multiple generator and a wider arithmetic path. No barrel shifter is present. The counted extension has **28 storage bits** and **424 normalized area units**. Register bits include BUSY, DONE and architectural R. The hardware counters in Measurement are excluded. [Full component inventory and normalization](hardware-complexity.md).

## Experimental validation

The standalone unit passed all **65,536 pairs** in Logisim Evolution 4.1.0. All **22 required pairs** also passed in the complete computer. Observed cases include 0×255 = 0 (HIGH = 0, LOW = 0), 2×128 = 256 (1, 0), and 255×255 = 65,025 (254, 1). The common CPU suite checks reset after START, consecutive MUL, bus ownership, legacy arithmetic, OUT retention, and HLT. [Validation procedure and coverage](testing.md).

## Performance analysis

The measured arithmetic counts are **4 minimum, 4.000 uniform mean, and 4 maximum**. Total instruction counts are **11, 11.000, and 11**, respectively. Initialization costs one edge and write-back costs one edge. Final correction costs zero. These observations agree with the recurrence's expected iteration count. The [distribution](results/M3-distribution.csv) records the observed bins.

The explicit arithmetic path budget is **48 gate levels** under the ripple/mux model. It is an analytical estimate, with the stage sum documented in the [methodology](methodology.md#combinational-depth-model). Whole-CPU frequency also depends on memory and control paths. [Comparative performance](performance-comparison.md).

## Discussion

Processing two bits per edge halves arithmetic iterations relative to M2. The digit selector and serial 3B/partial-sum additions increase area and the modeled combinational budget. Consequently, a four-edge arithmetic count does not by itself establish a twofold time improvement. Registering 3B could shorten the arithmetic path but would introduce precomputation state and an additional timing category.

## Circuit view

![Unsigned Radix-4 Multiplication arithmetic subcircuit](figures/03-radix-4-multiplier.png)

*Figure 3. Actual Logisim export of Unsigned_Radix_4_Multiplier. The named tunnels expose the connections used in Figure 1. For detailed inspection, open the circuit and select the named subcircuit.*

## Run an experiment

Use the [circuit index and step-by-step guide](../experimentation-guide.md) for bench inputs, CPU programming, manual/automatic clocking, and pulse boundaries. The [demonstration catalogue](../../programs/README.md) supplies tested RAM images.
