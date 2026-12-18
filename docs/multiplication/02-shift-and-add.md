# Binary shift-and-add

Section owner: Badreddine El Habra. [Open the computer](../../simulations/multiplication/badreddine-el-habra/02-shift-and-add.circ).

Load Q with A and clear P. Q₀ selects P or the nine-bit carry and sum of P+B. Wire the selected upper field and Q one position right into the 16-bit register. After eight edges P:Q holds the product.

## Datapath and control

```mermaid
flowchart LR
  B --> ADD[SAP-1 ALU]
  P --> ADD
  ADD -->|carry and sum| MUX
  P -->|unchanged| MUX
  Q -->|bit 0 selects| MUX
  MUX --> SHIFT[Fixed right shift by one]
  Q --> SHIFT
  SHIFT --> P
  SHIFT --> Q
```

```mermaid
stateDiagram-v2
  Idle --> Initialize: START in T6
  Initialize --> Work: operands ready
  Work --> Work: more work
  Work --> Writeback: DONE
  Writeback --> Idle: next fetch
```

T1 puts PC into MAR, T2 increments PC, and T3 loads IR. T4 addresses RAM and T5 loads B. At T6 the ring holds while the arithmetic clock continues. START initializes the working state once. DONE permits a single write-back edge and releases the ring. Reset clears the working and architectural registers.

## Measured example

For A=13 and B=11, edges 1–3 fetch the instruction, 4–5 address and load the operand, and 6 initializes the unit. The following 8 edge(s) perform iterations, followed by 0 correction edges. Edge 15 stores A=143 and R=0. The independently clocked bench and full CPU passed all 22 named pairs. See the [per-instruction measurements](results/M2-instructions.csv).

## Cost and timing

The extension uses 29 storage bits and 298 normalized area units. Its estimated arithmetic path runs through ALU route → two nibble adders → conditional mux → initialization mux. The model assigns 25 gate levels to that path. Fixed latency and the smallest normalized extension here. Eight iterations apply even when one operand is zero. Early exit would add detection and control.

[Component inventory](hardware-complexity.md) · [Testing procedure](testing.md) · [Comparison](performance-comparison.md)

### Register trace

Edge 0 is START. Each subsequent row is sampled after the rising edge settles.

| Edge | Low | High | BUSY | DONE | Iterations | Work edges |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 13 | 0 | 1 | 0 | 0 | 0 |
| 1 | 134 | 5 | 1 | 0 | 1 | 1 |
| 2 | 195 | 2 | 1 | 0 | 2 | 2 |
| 3 | 225 | 6 | 1 | 0 | 3 | 3 |
| 4 | 240 | 8 | 1 | 0 | 4 | 4 |
| 5 | 120 | 4 | 1 | 0 | 5 | 5 |
| 6 | 60 | 2 | 1 | 0 | 6 | 6 |
| 7 | 30 | 1 | 1 | 0 | 7 | 7 |
| 8 | 143 | 0 | 0 | 1 | 8 | 8 |

![Logisim circuit export](figures/02-shift-and-add.png)
