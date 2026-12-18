# Hardware Multiplication and Division in an 8-Bit SAP-1 Computer

A Computer Architecture honors project by **Badreddine El Habra** ([@BEH-77](https://github.com/BEH-77)) and **Ihab Mahiaoui** ([@ihab-studies](https://github.com/ihab-studies)).

> **Compatibility: use Logisim Evolution 4.1.0 for all nine experiments.** Download the [official 4.1.0 release](https://github.com/logisim-evolution/logisim-evolution/releases/tag/v4.1.0). Automated tests require **JDK 21** and **Python 3.10+**. Other simulator versions have not been validated; avoid migrating or resaving reference circuits. The archived SAP-1 submissions record **4.1.0 (Badreddine)** and **5.0.0 (Ihab)**. See [installation, Java setup and per-file compatibility](docs/compatibility.md).

Start with the [experimentation guide](docs/experimentation-guide.md), [nine-circuit index](docs/experimentation-guide.md#2-circuit-index), and [tested RAM demonstrations](programs/README.md).

## Abstract and research objective

This project evaluates how hardware multiplication and division can extend an unsigned eight-bit SAP-1 computer while balancing instruction latency and additional hardware. Eight independent Logisim Evolution computers implement four multiplication and four division architectures. A ninth computer combines binary multiplication and restoring division using shared state and the existing ALU. MUL stores the complete product in R:A. DIV stores quotient in A and remainder in R, with an explicit zero-divisor response. Every standalone arithmetic unit passed all unsigned eight-bit input pairs, including the defined division error cases. Complete-instruction programs verify integration on selected inputs.

The experiment measures rising clock edges and counts additional hardware. Its central finding is that fewer arithmetic edges can require a deeper combinational path. Binary shift-and-add requires eight arithmetic edges and the smallest modeled hardware extension. The Wallace tree requires one arithmetic edge and a larger reduction network. The project uses SAP-1 as its architectural starting point. For division, optimized restoring gives a predictable 15 instruction edges with the smallest modeled divider area. Radix-4 reduces that to 11 edges for valid inputs at a higher hardware cost. [[1]](docs/references.md#ref-1)

## Research questions

1. How much instruction latency does each arithmetic architecture add to SAP-1?
2. Which registers and arithmetic resources can the original datapath reuse across multiplication and division?
3. How does processing several bits per cycle affect storage, combinational depth, and hardware cost?
4. Which design offers a practical balance between predictable latency and additional hardware?

## Architecture and scope

The [original SAP-1 submissions](simulations/sap-1/README.md) contain a four-bit PC and MAR, 16 × 8 RAM, an eight-bit IR, accumulator A, operand register B, an adder/subtractor, OUT, and signed decimal conversion. Their assembled canvas retains manual control interfaces. The experimental computers connect these logical functions into one clock domain, implement an enabled six-phase instruction ring, and add an arithmetic controller and high-result register R. The experimental PC and ring use registers in place of the archived J-K networks. [Architecture](docs/architecture.md).

Operands range from 0 to 255. Multiplication retains every result bit through 65,025. The circuits use adders, registers, gates, multiplexers, and fixed shift wiring. The Wallace implementation generates 64 partial-product bits and reduces them with explicit carry-save compressors. The signed OUT conversion remains a presentation peripheral. [Instruction specification](docs/instruction-set.md).

## Methodology

Each design is simulated from its saved `.circ` file in Logisim Evolution 4.1.0. The standalone bench covers all 65,536 pairs per algorithm. Each complete computer runs 22 named operand pairs for a multiplication design or 24 for a division design. Additional programs check consecutive instructions, reset during execution, bus ownership, and legacy instructions. Instruction latency includes three fetch edges, two operand edges, initialization, arithmetic, and write-back. Area and logic depth use explicit analytical models. [Multiplication methodology](docs/multiplication/methodology.md) and [division methodology](docs/division/methodology.md).

## Multiplication findings

| Multiplier | Arithmetic edges, best / mean / worst | Instruction edges, best / mean / worst | Added storage bits | Normalized area units |
|---|---:|---:|---:|---:|
| Repeated addition | 0 / 127.5 / 255 | 7 / 134.5 / 262 | 34 | 398 |
| Binary shift-and-add | 8 / 8 / 8 | 15 / 15 / 15 | 29 | 298 |
| Unsigned radix-4 | 4 / 4 / 4 | 11 / 11 / 11 | 28 | 424 |
| Wallace tree | 1 / 1 / 1 | 8 / 8 / 8 | 26 | 527 |

Means use the uniform grid of all operand pairs. Area excludes the shared SAP-1 baseline and measurement instrumentation. Binary shift-and-add is the recommended balanced implementation under this model. Physical clock frequency remains uncharacterized. [Comparative analysis](docs/multiplication/performance-comparison.md).

## Division findings

| Divider | Valid-input work edges, best / mean / worst | Valid-input instruction edges, best / mean / worst | Divider-only added storage bits | Divider-only area units |
|---|---:|---:|---:|---:|
| Repeated subtraction | 1 / 3.611 / 256 | 8 / 10.611 / 263 | 19 | 345 |
| Optimized restoring | 8 / 8 / 8 | 15 / 15 / 15 | 22 | 343 |
| Non-restoring | 8 / 8.653 / 9 | 15 / 15.653 / 16 | 24 | 353 |
| Unsigned radix-4 | 4 / 4 / 4 | 11 / 11 / 11 | 21 | 576 |

Every divider passed all 65,280 valid pairs and all 256 zero-divisor inputs. Each error exits in seven instruction edges while preserving architectural A/R. Divider-only costs use the retained binary-MUL computer as their baseline. Optimized restoring is recommended for predictable latency and a single trial datapath. [Division methodology](docs/division/methodology.md), [overall comparison and shared architecture](docs/arithmetic-performance-comparison.md).

## Final shared architecture

The [shared MUL/DIV computer](simulations/final/sap1-mul-div.circ) is the recommended combined implementation. Both valid operations require eight arithmetic and fifteen total instruction edges; division by zero takes seven total edges and preserves A/R. The consumed-dividend-prefix bound permits an eight-bit trial subtraction using the existing ALU and no-borrow carry.

| Complete extension above the same SAP-1 | Added storage | Normalized area | MUL / valid DIV total edges |
|---|---:|---:|---:|
| Separate M2 + D2 | 51 bits | 641 units | 15 / 15 |
| Shared MUL/DIV | 30 bits | 416 units | 15 / 15 |
| Achieved reduction | 21 bits (41.18%) | 225 units (35.10%) | No change |

Sharing adds mux depth: its arithmetic budget is 28 levels rather than the separate designs' 24. These are analytical depth/area estimates, not physical time measurements. [Final design and proof](docs/final/shared-arithmetic.md), [verification record](docs/final/verification.md), and [clock-period sensitivity](docs/arithmetic-performance-comparison.md#clock-period-sensitivity).

## Quick start

```sh
git clone https://github.com/BEH-77/8-bit-computer.git
cd 8-bit-computer
java -jar /path/to/logisim-evolution-4.1.0-all.jar
```

Open `simulations/final/sap1-mul-div.circ` and select `main`. Set AUTO, PROGRAM, WRITE and CLK to zero. Load `programs/shared.hex` through the RAM component's **Load Image** command. Assert RESET, pulse CLK low–high–low, then release RESET. Advance CLK manually or select AUTO and enable simulator ticks. The shared demonstration halts with A=124, R=1, OUT=124 and DIV_ZERO=0 after 79 active execution edges. [Detailed procedure and other experiments](docs/experimentation-guide.md).

For standalone arithmetic, select `Arithmetic_Bench`, reset, set A/B and DIVISION (0=MUL, 1=DIV), hold START for one rising edge, then lower it and clock until DONE. R and DIV_ZERO are simulator-visible; the instruction set has no programmatic read access to them. The decimal OUT peripheral is signed, while arithmetic operands/results are unsigned.

## Reproduce the research

```sh
python tools/check_reproducibility.py
python tests/arithmetic/run.py all --jar /path/to/logisim-evolution-4.1.0-all.jar
python tests/arithmetic/run.py shared --jar /path/to/logisim-evolution-4.1.0-all.jar --cpu-exhaustive
```

Quick tests include named operand cases, 128 seeded complete programs per selected mode, oscillator/reset regressions and all applicable demonstration images. New CSVs default to ignored `.results/`. Use `--exhaustive` for standalone sweeps or `--cpu-exhaustive` to include every operand pair through actual CPU instructions. The [reproduction guide](docs/experimentation-guide.md#6-automated-reproduction) covers generation, partitioning, dependencies, evidence updates, inventories and charts. [GitHub Actions](.github/workflows/logisim.yml) runs practical regressions and provides a manual exhaustive shared test.

## Repository structure and navigation

- [Original SAP-1 submissions](simulations/sap-1/README.md): preserved contributor source circuits.
- [Multiplication study](docs/multiplication/README.md): [M1](simulations/multiplication/badreddine-el-habra/01-repeated-addition.circ), [M2](simulations/multiplication/badreddine-el-habra/02-shift-and-add.circ), [M3](simulations/multiplication/badreddine-el-habra/03-radix-4-multiplier.circ), [M4](simulations/multiplication/badreddine-el-habra/04-wallace-tree-multiplier.circ).
- [Division study](docs/division/README.md): [D1](simulations/division/ihab-mahiaoui/01-repeated-subtraction.circ), [D2](simulations/division/ihab-mahiaoui/02-restoring-division.circ), [D3](simulations/division/ihab-mahiaoui/03-non-restoring-division.circ), [D4](simulations/division/ihab-mahiaoui/04-radix-4-divider.circ).
- [Final shared report](docs/final/shared-arithmetic.md) and [complete research comparison](docs/arithmetic-performance-comparison.md).
- [Architecture](docs/architecture.md), [instruction set](docs/instruction-set.md), [testing](docs/testing.md), [contributors](docs/contributors.md), [roadmap](docs/roadmap.md), and [changelog](CHANGELOG.md).
- [Test harnesses](tests/arithmetic/), [generators and analysis](tools/), and [program images](programs/README.md).

## Conclusions and references

Binary shift-and-add balances the smallest reference multiplier area with predictable latency. Restoring division supplies fixed valid latency and a simple shared-ALU implementation. Wallace multiplication and radix-4 division minimize worst-case pulse counts, at greater combinational cost. Repeated subtraction has a favorable uniform valid mean but performs poorly for small divisors. The shared computer achieves measured structural savings with unchanged instruction edge counts; physical frequency remains uncharacterized.

Badreddine leads multiplication and the original PC/memory/control work; Ihab leads division and the original A/B/ALU/output work. The [contributor record](docs/contributors.md) preserves those responsibilities.

The [IEEE-style bibliography](docs/references.md) includes Malvino and Brown, Parhami, Wallace, Robertson and versioned simulator sources. Follow the [contribution workflow](CONTRIBUTING.md). The project license remains [undecided](LICENSE).
