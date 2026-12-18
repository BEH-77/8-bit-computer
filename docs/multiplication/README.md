# Multiplication Experiments

Badreddine El Habra owns this project section. Four independently openable SAP-1 computers implement the same `MUL address` behavior, $R:A\leftarrow A\times\mathrm{RAM}[address]$. The study compares operand-dependent repetition, fixed binary and radix-4 iterations, and parallel carry-save reduction.

| ID | Algorithm and report | Complete circuit | Arithmetic subcircuit |
|---|---|---|---|
| M1 | [Repeated addition](01-repeated-addition.md) | [01-repeated-addition.circ](../../simulations/multiplication/badreddine-el-habra/01-repeated-addition.circ) | Repeated_Addition |
| M2 | [Binary shift-and-add](02-shift-and-add.md) | [02-shift-and-add.circ](../../simulations/multiplication/badreddine-el-habra/02-shift-and-add.circ) | Binary_Shift_and_Add |
| M3 | [Unsigned radix-4](03-radix-4-multiplier.md) | [03-radix-4-multiplier.circ](../../simulations/multiplication/badreddine-el-habra/03-radix-4-multiplier.circ) | Unsigned_Radix_4_Multiplier |
| M4 | [Wallace tree](04-wallace-tree-multiplier.md) | [04-wallace-tree-multiplier.circ](../../simulations/multiplication/badreddine-el-habra/04-wallace-tree-multiplier.circ) | Wallace_Tree |

All four standalone units passed all 65,536 input pairs in Logisim Evolution 4.1.0. Each integrated computer also passed the 22 named pairs and complete-program regressions. Binary shift-and-add has the lowest modeled extension area. Wallace has the fewest registered computation edges. [Performance and research discussion](performance-comparison.md).

Read the [methodology](methodology.md) for experiment boundaries and assumptions, [testing guide](testing.md) for reproduction, and [hardware inventory](hardware-complexity.md) for component counts. The [general architecture](../architecture.md) and [instruction specification](../instruction-set.md) define the common SAP-1 interface.

## Observing an implementation

Open a circuit with Logisim Evolution 4.1.0. Select `main` for program execution or `Arithmetic_Bench` for a stable-operand experiment. Load [demo.hex](demo.hex) into RAM to run 254×255 followed by OUT and HLT. The result is A = 2 and R = 253. The [test guide](testing.md#manual-observation) gives programming-pin, reset, and clock settings.
