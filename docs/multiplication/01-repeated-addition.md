# Repeated addition

Section owner: Badreddine El Habra. [Open the computer](../../simulations/multiplication/badreddine-el-habra/01-repeated-addition.circ).

Use A as the multiplier and B as the multiplicand. Each accepted edge adds B to the low byte with the shared SAP-1 ALU. Its carry increments the high byte. The down-counter starts at A. A zero count completes on START.

## Datapath and control

```mermaid
flowchart LR
  B --> ADD[SAP-1 low-byte adder]
  PLO[Product low] --> ADD
  ADD --> PLO
  ADD -->|carry| INC[Increment high byte]
  INC --> PHI[Product high]
  A --> COUNT[Down-counter]
  COUNT -->|last addition| DONE
```

```mermaid
stateDiagram-v2
  Idle --> Initialize: START in T6
  Initialize --> Writeback: A equals zero
  Initialize --> Work: A is nonzero
  Work --> Work: more work
  Work --> Writeback: DONE
  Writeback --> Idle: next fetch
```

T1 puts PC into MAR, T2 increments PC, and T3 loads IR. T4 addresses RAM and T5 loads B. At T6 the ring holds while the arithmetic clock continues. START initializes the working state once. DONE permits a single write-back edge and releases the ring. Reset clears the working and architectural registers.

## Measured example

For A=13 and B=11, edges 1–3 fetch the instruction, 4–5 address and load the operand, and 6 initializes the unit. The following 13 edge(s) perform iterations, followed by 0 correction edges. Edge 20 stores A=143 and R=0. The independently clocked bench and full CPU passed all 22 named pairs. See the [per-instruction measurements](results/M1-instructions.csv).

## Cost and timing

The extension uses 34 storage bits and 398 normalized area units. Its estimated arithmetic path runs through low-byte ALU carry → high-byte increment → initialization mux. The model assigns 39 gate levels to that path. Simple recurrence and direct use of ALU carry. Small multipliers finish early. Large multipliers hold the ring for up to 255 additions. Selecting the smaller input would need a comparator and operand routing.

[Component inventory](hardware-complexity.md) · [Testing procedure](testing.md) · [Comparison](performance-comparison.md)

### Register trace

Edge 0 is START. Each subsequent row is sampled after the rising edge settles.

| Edge | Low | High | BUSY | DONE | Iterations | Work edges |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| 1 | 11 | 0 | 1 | 0 | 1 | 1 |
| 2 | 22 | 0 | 1 | 0 | 2 | 2 |
| 3 | 33 | 0 | 1 | 0 | 3 | 3 |
| 4 | 44 | 0 | 1 | 0 | 4 | 4 |
| 5 | 55 | 0 | 1 | 0 | 5 | 5 |
| 6 | 66 | 0 | 1 | 0 | 6 | 6 |
| 7 | 77 | 0 | 1 | 0 | 7 | 7 |
| 8 | 88 | 0 | 1 | 0 | 8 | 8 |
| 9 | 99 | 0 | 1 | 0 | 9 | 9 |
| 10 | 110 | 0 | 1 | 0 | 10 | 10 |
| 11 | 121 | 0 | 1 | 0 | 11 | 11 |
| 12 | 132 | 0 | 1 | 0 | 12 | 12 |
| 13 | 143 | 0 | 0 | 1 | 13 | 13 |

![Logisim circuit export](figures/01-repeated-addition.png)
