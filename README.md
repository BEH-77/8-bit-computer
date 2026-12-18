# Hardware Multiplication in an 8-Bit SAP-1 Computer

A Computer Architecture honors project by **Badreddine El Habra** and **Ihab Mahiaoui**.

## Abstract and research objective

This project evaluates how hardware multiplication can extend an unsigned eight-bit SAP-1 computer while balancing instruction latency and additional hardware. Four independent Logisim Evolution computers implement repeated addition, binary shift-and-add, unsigned radix-4 multiplication, and a Wallace tree. Each accepts `MUL address` and stores the complete 16-bit product in `R:A`. All four arithmetic units passed every unsigned eight-bit operand pair. Complete-instruction programs verify integration on selected inputs.

The experiment measures rising clock edges and counts additional hardware. Its central finding is that fewer arithmetic edges can require a deeper combinational path. Binary shift-and-add requires eight arithmetic edges and the smallest modeled hardware extension. The Wallace tree requires one arithmetic edge and a larger reduction network. The project uses SAP-1 as its architectural starting point. [[1]](docs/references.md#ref-1)

## Research questions

1. How much instruction latency does each multiplication architecture add to SAP-1?
2. Which registers and arithmetic resources can the original datapath reuse?
3. How does processing several bits per cycle affect storage, combinational depth, and hardware cost?
4. Which design offers a practical balance between predictable latency and additional hardware?

## Architecture and scope

The original submissions contain a four-bit PC and MAR, 16 × 8 RAM, an eight-bit IR, accumulator A, operand register B, an adder/subtractor, OUT, and signed decimal conversion. Their assembled canvas retains manual control interfaces. The experimental computers connect these logical functions into one clock domain, implement an enabled six-phase instruction ring, and add an arithmetic controller and high-result register R. The experimental PC and ring use registers in place of the archived J-K networks. [Architecture](docs/architecture.md).

Operands range from 0 to 255. Multiplication retains every result bit through 65,025. The circuits use adders, registers, gates, multiplexers, and fixed shift wiring. The Wallace implementation generates 64 partial-product bits and reduces them with explicit carry-save compressors. The signed OUT conversion remains a presentation peripheral. [Instruction specification](docs/instruction-set.md).

## Methodology and principal results

Each design is simulated from its saved `.circ` file in Logisim Evolution 4.1.0. The standalone bench covers all 65,536 pairs per algorithm. The complete computer covers the 22 documented pairs, consecutive instructions, reset during execution, bus ownership, and legacy instruction programs. Instruction latency includes three fetch edges, two operand edges, initialization, arithmetic, and write-back. Area and logic depth use explicit analytical models. [Experimental methodology](docs/multiplication/methodology.md).

| Multiplier | Arithmetic edges, best / mean / worst | Instruction edges, best / mean / worst | Added storage bits | Normalized area units |
|---|---:|---:|---:|---:|
| Repeated addition | 0 / 127.5 / 255 | 7 / 134.5 / 262 | 34 | 398 |
| Binary shift-and-add | 8 / 8 / 8 | 15 / 15 / 15 | 29 | 298 |
| Unsigned radix-4 | 4 / 4 / 4 | 11 / 11 / 11 | 28 | 424 |
| Wallace tree | 1 / 1 / 1 | 8 / 8 / 8 | 26 | 527 |

Means use the uniform grid of all operand pairs. Area excludes the shared SAP-1 baseline and measurement instrumentation. Binary shift-and-add is the recommended balanced implementation under this model. Physical clock frequency remains uncharacterized. [Comparative analysis](docs/multiplication/performance-comparison.md).

## Repository structure

```text
simulations/sap-1/                         Original contributor submissions
simulations/multiplication/badreddine-el-habra/
    01-repeated-addition.circ
    02-shift-and-add.circ
    03-radix-4-multiplier.circ
    04-wallace-tree-multiplier.circ
docs/components/                          Archived SAP-1 component descriptions
docs/multiplication/                      Algorithm reports and methodology
    results/                              Measured CSV distributions and traces
    figures/                              Circuit exports and comparison charts
tests/arithmetic/                         Logisim simulation fixture
tools/                                    Circuit generation and hardware inventory
```

## Open and test a computer

1. Open an experimental `.circ` file with Logisim Evolution 4.1.0 and select `main`.
2. Set `AUTO=0`, `PROGRAM=0`, `WRITE=0`, and `CLK=0`. Load [demo.hex](docs/multiplication/demo.hex) using the RAM component's **Load Image** command.
3. Assert RESET, pulse CLK low–high–low, then release RESET. Advance CLK manually or set AUTO and enable simulation ticks.
4. At HLT, the demo leaves A and OUT equal to 2 and R equal to 253, representing `254 × 255 = 64,770`. Read A and R as unsigned bytes. The decimal OUT peripheral interprets its byte as signed.

For independent arithmetic, select `Arithmetic_Bench`, reset, set A and B, and hold START for one rising edge. Lower START and hold operands until DONE. [Full operating and reproduction instructions](docs/multiplication/testing.md).

Run the documented CPU cases from the repository root with Java 21 or newer and the Logisim 4.1.0 JAR available.

```sh
RESULTS=/tmp/sap1-mul-results tests/arithmetic/run.sh
```

Add `--exhaustive` for the standalone operand sweep. The [test guide](docs/multiplication/testing.md) gives compiler and JAR configuration.

## Technical documentation

- [Multiplication reports](docs/multiplication/README.md), [methodology](docs/multiplication/methodology.md), [performance](docs/multiplication/performance-comparison.md), and [hardware inventory](docs/multiplication/hardware-complexity.md).
- [Architecture](docs/architecture.md), [instruction set](docs/instruction-set.md), [testing record](docs/testing.md), and [design decisions](docs/design-decisions.md).
- [Contributors](docs/contributors.md), [roadmap](docs/roadmap.md), [contribution workflow](CONTRIBUTING.md), and [changelog](CHANGELOG.md).
- [Original circuit operating limits](simulations/sap-1/README.md) and [academic references](docs/references.md).

## Contributors and references

Badreddine El Habra owns the multiplication experiments and SAP-1 PC, memory, instruction, and control work. Ihab Mahiaoui contributed the accumulator, B register, ALU, OUT, and display architecture. Their original reports and assigned responsibilities are recorded in [contributors](docs/contributors.md).

The principal technical sources are Malvino and Brown's *Digital Computer Electronics*, Parhami's *Computer Arithmetic*, Wallace's original multiplier paper, and the official Logisim Evolution documentation. The numbered bibliography supplies complete publication details. [[1]](docs/references.md#ref-1) [[2]](docs/references.md#ref-2) [[3]](docs/references.md#ref-3) [[4]](docs/references.md#ref-4)

The project license remains [undecided](LICENSE).
