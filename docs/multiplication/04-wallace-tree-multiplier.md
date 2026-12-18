# Wallace Tree Multiplication

Badreddine El Habra owns this section. The independently openable [computer](../../simulations/multiplication/badreddine-el-habra/04-wallace-tree-multiplier.circ) contains `Wallace_Tree` and `Arithmetic_Bench`.

## Theoretical foundation

For operand bits $a_i,b_j$, the unsigned product is

$$ab=\sum_{i=0}^{7}\sum_{j=0}^{7}(a_i\land b_j)2^{i+j}.$$

The circuit generates all 64 AND terms, aligns them by weight, and compresses three same-weight inputs into a sum and a carry. A full-adder compressor satisfies $x+y+z=s+2c$. A half adder satisfies $x+y=s+2c$. Connecting each carry at weight w+1 preserves the numerical sum across a reduction layer. These identities establish an invariant that the sum of all surviving rows equals ab.

The implemented row schedule is 8 → 6 → 4 → 3 → 2. Each layer compresses independent row triples, so carries enter the following layer rather than propagating across that layer. A final 16-bit carry-propagate adder combines the two surviving rows. This implements Wallace's parallel reduction principle. [[3]](../references.md#ref-3)

## Hardware architecture

Partial_Products creates eight aligned 16-bit rows. Carry_Save_Layer_1 through Carry_Save_Layer_4 expose the intermediate rows as named pins and tunnels. Within each layer, full and half adders are explicit Boolean gates. A bit with no reduction partner passes through by wiring. The final adder drives PRODUCT directly, and BUSY enables a single capture edge. A and B come from stable architectural registers throughout the instruction.

| Register or field | Bits | Role |
|---|---:|---|
| PRODUCT | 16 | Full product, enabled by BUSY |
| BUSY, DONE | 1 + 1 | One computation-edge controller |
| R | 8 | Architectural high-byte capture |

```mermaid
flowchart LR
  A["A 8"] --> PP["64 partial-product AND gates"]
  B["B 8"] --> PP
  PP --> L1["Layer 1: 8 rows to 6"]
  L1 --> L2["Layer 2: 6 rows to 4"]
  L2 --> L3["Layer 3: 4 rows to 3"]
  L3 --> L4["Layer 4: 3 rows to 2"]
  L4 --> CPA["Final carry-propagate adder 16"]
  CPA --> REG["PRODUCT 16, capture on BUSY"]
```

*Figure 1. Implemented arithmetic data path. All feedback crosses working registers.*

| Reduction layer | Input / output rows | Full / half adders |
|---|---|---|
| 1 | 8 / 6 | 12 / 4 |
| 2 | 6 / 4 | 13 / 3 |
| 3 | 4 / 3 | 6 / 4 |
| 4 | 3 / 2 | 7 / 4 |

The final 16-bit adder is counted separately from the 38 compressor full adders. Their gate realizations are included once in the leaf inventory.

## Integration into SAP-1

The opcode minterm 0011 selects MUL. T1–T3 fetch the instruction, T4 loads the low IR nibble into MAR, and T5 transfers RAM[MAR] through W-Bus to B. At T6, START initializes the unit once. A and B retain the operands while BUSY holds the six-phase ring. When DONE is high, COMMIT loads LOW into A and HIGH into R on the same rising edge. PC retains the value established at T2. OUT holds its preceding value. [Common instruction specification](../instruction-set.md).

## Control and timing

START is accepted with BUSY low. BUSY qualifies each working-state update. STEP reports an arithmetic edge and CORRECT is tied low. DONE is registered on the final arithmetic edge and deasserts on the retirement edge. RESET clears the working and architectural registers and the cycle counters. On the bench, START must be lowered after its accepted edge and operands must remain stable through completion.

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Work: accepted START initializes
  Work --> Done: next rising edge captures product
  Done --> Idle: retirement edge
```

*Figure 2. Arithmetic controller states. Work begins after initialization. Done corresponds to BUSY = 0 and DONE = 1, with the result available for CPU retirement. RESET returns the controller to Idle from any state.*

### Clock-by-clock example

The example uses A = 13 and B = 11, giving 143 = 0x008F. CPU edges 1–3 fetch, edge 4 addresses the operand, and edge 5 loads B. The following values are sampled after the observed rising edges. Trace edge 0 maps to CPU edge 6.

| CPU edge | Bench edge | LOW | HIGH | BUSY | DONE | ITERATIONS |
|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 0 | 0 | 1 | 0 | 0 |
| 7 | 1 | 143 | 0 | 0 | 1 | 1 |
| 8 | Retirement | A ← 143 | R ← 0 | 0 | 0 | 1 |

*Table 1. Observed 13×11 register trace and CPU retirement. The [raw trace](results/04-wallace-tree-multiplier-trace.csv) contains both hardware-counter readings. CPU values are cross-checked in the [instruction measurements](results/M4-instructions.csv).*

PRODUCT holds its previous value during initialization. The shown zero is the reset value, and the computation edge captures the new product.

## Hardware requirements

The base ALU remains available for ADD/SUB. MUL adds 64 partial-product AND gates, 38 full-adder compressors, 15 half-adder compressors, a final 16-bit adder, and PRODUCT. BUSY and DONE provide the common interface. No iteration-counter register is required in the functional multiplier. Instrumentation still records its single STEP edge. The counted extension has **26 storage bits** and **527 normalized area units**. Register bits include BUSY, DONE and architectural R. The hardware counters in Measurement are excluded. [Full component inventory and normalization](hardware-complexity.md).

## Experimental validation

The standalone unit passed all **65,536 pairs** in Logisim Evolution 4.1.0. All **22 required pairs** also passed in the complete computer. Observed cases include 0×255 = 0 (HIGH = 0, LOW = 0), 2×128 = 256 (1, 0), and 255×255 = 65,025 (254, 1). The common CPU suite checks reset after START, consecutive MUL, bus ownership, legacy arithmetic, OUT retention, and HLT. [Validation procedure and coverage](testing.md).

## Performance analysis

The measured arithmetic counts are **1 minimum, 1.000 uniform mean, and 1 maximum**. Total instruction counts are **8, 8.000, and 8**, respectively. Initialization costs one edge and write-back costs one edge. Final correction costs zero. These observations agree with the recurrence's expected iteration count. The [distribution](results/M4-distribution.csv) records the observed bins.

The explicit arithmetic path budget is **46 gate levels** under the ripple/mux model. It is an analytical estimate, with the stage sum documented in the [methodology](methodology.md#combinational-depth-model). Whole-CPU frequency also depends on memory and control paths. [Comparative performance](performance-comparison.md).

## Discussion

The Wallace network minimizes computation edges in this comparison, but its final carry-propagate addition and four reduction layers still require combinational settling. Its normalized area is the largest multiplication extension. Pipelining could raise throughput but would change storage, control, and instruction latency. The current CPU serializes instructions, so the one-capture-edge design chiefly reduces latency rather than exploiting overlapped instruction issue.

## Circuit view

![Wallace Tree Multiplication arithmetic subcircuit](figures/04-wallace-tree-multiplier.png)

*Figure 3. Actual Logisim export of Wallace_Tree. The named tunnels expose the connections used in Figure 1. For detailed inspection, open the circuit and select the named subcircuit.*

## Run an experiment

Use the [circuit index and step-by-step guide](../experimentation-guide.md) for bench inputs, CPU programming, manual/automatic clocking, and pulse boundaries. The [demonstration catalogue](../../programs/README.md) supplies tested RAM images.
