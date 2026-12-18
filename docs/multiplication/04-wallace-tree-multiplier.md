# Wallace tree

Section owner: Badreddine El Habra. [Open the computer](../../simulations/multiplication/badreddine-el-habra/04-wallace-tree-multiplier.circ).

Generate eight aligned rows with 64 one-bit AND gates. Compress independent row triples at each layer. Three occupied inputs use two XOR, two AND and one OR gate. Two occupied inputs use an XOR and an AND. Carries move to the next weight in the following layer. The row heights fall from 8 to 6, 4, 3 and 2. A final 16-bit adder resolves the two rows before the capture edge.

## Datapath and control

```mermaid
flowchart LR
  A --> PP[64 AND gates]
  B --> PP
  PP --> L1[8 rows to 6]
  L1 --> L2[6 rows to 4]
  L2 --> L3[4 rows to 3]
  L3 --> L4[3 rows to 2]
  L4 --> CPA[16-bit final adder]
  CPA --> CAP[Product register]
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

For A=13 and B=11, edges 1–3 fetch the instruction, 4–5 address and load the operand, and 6 initializes the unit. The following 1 edge(s) perform iterations, followed by 0 correction edges. Edge 8 stores A=143 and R=0. The independently clocked bench and full CPU passed all 22 named pairs. See the [per-instruction measurements](results/M4-instructions.csv).

## Cost and timing

The extension uses 26 storage bits and 527 normalized area units. Its estimated arithmetic path runs through partial-product AND → four compressor layers → final 16-bit carry propagation. The model assigns 46 gate levels to that path. A single computation edge captures a full product. The reduction tree and final carry chain increase area and limit clock frequency. A pipeline would require additional state and a different instruction-latency comparison.

[Component inventory](hardware-complexity.md) · [Testing procedure](testing.md) · [Comparison](performance-comparison.md)

### Register trace

Edge 0 is START. Each subsequent row is sampled after the rising edge settles.

| Edge | Low | High | BUSY | DONE | Iterations | Work edges |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| 1 | 143 | 0 | 0 | 1 | 1 | 1 |

![Logisim circuit export](figures/04-wallace-tree-multiplier.png)
