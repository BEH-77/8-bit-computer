# Unsigned radix-4 multiplication

Section owner: Badreddine El Habra. [Open the computer](../../simulations/multiplication/badreddine-el-habra/03-radix-4-multiplier.circ).

Initialize P:Q to 0:A. The two low Q bits select 0, B, 2B or 3B. Wiring doubles B and a ten-bit adder forms 3B. Add the selected multiple to zero-extended P, then shift the 18-bit concatenation right by two. Four edges consume the byte.

## Datapath and control

```mermaid
flowchart LR
  B --> TWO[Wire 2B]
  TWO --> THREE[Add B for 3B]
  B --> THREE
  B --> MUX[Digit mux]
  TWO --> MUX
  THREE --> MUX
  Q -->|low two bits| MUX
  MUX --> ADD[Ten-bit adder]
  P --> ADD
  ADD --> SHIFT[Fixed right shift by two]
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

For A=13 and B=11, edges 1–3 fetch the instruction, 4–5 address and load the operand, and 6 initializes the unit. The following 4 edge(s) perform iterations, followed by 0 correction edges. Edge 11 stores A=143 and R=0. The independently clocked bench and full CPU passed all 22 named pairs. See the [per-instruction measurements](results/M3-instructions.csv).

## Cost and timing

The extension uses 28 storage bits and 424 normalized area units. Its estimated arithmetic path runs through 3B adder → four-way selector → partial-sum adder → initialization mux. The model assigns 49 gate levels to that path. Two multiplier bits per edge halve the iteration count. Both ten-bit additions can lie on the same path. Registering 3B would shorten that path at the cost of initialization time.

[Component inventory](hardware-complexity.md) · [Testing procedure](testing.md) · [Comparison](performance-comparison.md)

### Register trace

Edge 0 is START. Each subsequent row is sampled after the rising edge settles.

| Edge | Low | High | BUSY | DONE | Iterations | Work edges |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 13 | 0 | 1 | 0 | 0 | 0 |
| 1 | 195 | 2 | 1 | 0 | 1 | 1 |
| 2 | 240 | 8 | 1 | 0 | 2 | 2 |
| 3 | 60 | 2 | 1 | 0 | 3 | 3 |
| 4 | 143 | 0 | 0 | 1 | 4 | 4 |

![Logisim circuit export](figures/03-radix-4-multiplier.png)
