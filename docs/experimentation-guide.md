# Experimentation guide

This guide starts from a fresh checkout and uses the saved hardware circuits. The arithmetic algorithms execute entirely in digital logic. Test programs exercise CPU instructions; Python and Java generate circuits and observe simulated hardware.

## 1. Obtain the project and simulator

```sh
git clone https://github.com/BEH-77/8-bit-computer.git
cd 8-bit-computer
```

Install **Logisim Evolution 4.1.0**, **JDK 21**, and **Python 3.10+** using the [compatibility guide](compatibility.md). Keep the JAR outside the checkout. Do not resave the experimental files in another simulator version. The two archived SAP-1 submissions have distinct saved versions and historical manual interfaces; use the nine experimental computers for the procedures below.

## 2. Circuit index

All entries require Logisim **4.1.0**, use `main` for CPU execution and `Arithmetic_Bench` for independent testing. Bench A/B are unsigned eight-bit inputs. LOW/HIGH are the low/high product bytes for MUL and quotient/remainder for valid DIV. ERROR_ZERO signals a failed division. CPU results are A/R and DIV_ZERO.

| Algorithm and circuit | Arithmetic subcircuit | Work edges | Technical report |
|---|---|---:|---|
| [M1 repeated addition](../simulations/multiplication/badreddine-el-habra/01-repeated-addition.circ) | `Repeated_Addition` | A, 0–255 | [M1](multiplication/01-repeated-addition.md) |
| [M2 binary shift-and-add](../simulations/multiplication/badreddine-el-habra/02-shift-and-add.circ) | `Binary_Shift_and_Add` | 8 | [M2](multiplication/02-shift-and-add.md) |
| [M3 radix-4 multiplication](../simulations/multiplication/badreddine-el-habra/03-radix-4-multiplier.circ) | `Unsigned_Radix_4_Multiplier` | 4 | [M3](multiplication/03-radix-4-multiplier.md) |
| [M4 Wallace tree](../simulations/multiplication/badreddine-el-habra/04-wallace-tree-multiplier.circ) | `Wallace_Tree`; `Partial_Products`; `Carry_Save_Layer_1` … `_4` | 1 | [M4](multiplication/04-wallace-tree-multiplier.md) |
| [D1 repeated subtraction](../simulations/division/ihab-mahiaoui/01-repeated-subtraction.circ) | `Repeated_Subtraction` | floor(A/B)+1 | [D1](division/01-repeated-subtraction.md) |
| [D2 restoring](../simulations/division/ihab-mahiaoui/02-restoring-division.circ) | `Restoring_Division` | 8 | [D2](division/02-restoring-division.md) |
| [D3 non-restoring](../simulations/division/ihab-mahiaoui/03-non-restoring-division.circ) | `Non_Restoring_Division` | 8 + optional correction | [D3](division/03-non-restoring-division.md) |
| [D4 radix-4 division](../simulations/division/ihab-mahiaoui/04-radix-4-divider.circ) | `Radix_Four_Division` | 4 | [D4](division/04-radix-4-divider.md) |
| [Final shared MUL/DIV](../simulations/final/sap1-mul-div.circ) | `Shared_MUL_DIV` | 8 in either valid mode | [Shared design](final/shared-arithmetic.md) |

Division by zero uses zero work edges in every DIV-capable computer. All four DIV reference computers also contain `Binary_Shift_and_Add`. Select any named subcircuit in the project tree to inspect its wiring. Use the Poke tool inside a running subcircuit instance to inspect its live state; selecting a top-level bench creates a separate simulation scope. Named tunnels connect equal signal names within a circuit. Splitters implement fixed shifts and byte/nibble boundaries.

## 3. Independent arithmetic bench

1. Open the desired file and double-click `Arithmetic_Bench` in the project tree. Disable automatic simulator ticks.
2. Choose the Poke tool. Set CLK = 0 and START = 0. Assert RESET = 1, pulse CLK 0 → 1 → 0, and release RESET = 0.
3. Set A and B to the desired bytes. Multi-bit input pins can be edited using the Poke tool; use their hexadecimal radix where convenient. In the shared bench set DIVISION = 0 for MUL or 1 for DIV.
4. Set START = 1 and pulse CLK once. This is initialization, not an arithmetic iteration. Lower START before the next pulse.
5. Keep A, B and DIVISION constant. Pulse CLK low–high–low until DONE = 1. Each rising edge while STEP = 1 counts as one iteration; D3 can also assert CORRECT for one correction edge.
6. Read LOW/HIGH, BUSY, DONE, ITERATIONS and ARITH_CYCLES. Completion has BUSY = 0 and DONE = 1. An extra edge clears DONE. Reset or start another operation only after following this protocol.

The bench CLK is a manual input; automatic execution uses the complete computer's oscillator. Hardware cycle counters exclude initialization and retirement. D3's ARITH_CYCLES includes correction but ITERATIONS does not. The counter width is nine bits, allowing D1's 256 trials.

| Experiment | Input bytes A/B | Final bench LOW/HIGH | Complete CPU result |
|---|---|---|---|
| 13 × 11 = 143 | 0D / 0B | 8F / 00 | A=8F, R=00 |
| 255 × 255 = 65,025 | FF / FF | 01 / FE | A=01, R=FE; product FE01 |
| 23 ÷ 5 | 17 / 05 | 04 / 03 | A=04, R=03 |
| 255 ÷ 1 | FF / 01 | FF / 00 | A=FF, R=00 |
| 23 ÷ 0 | 17 / 00 | 17 / 00, ERROR_ZERO=1 | A remains 17; R retains its previous value; DIV_ZERO=1 |

For 143, the byte is `10001111`; the OUT peripheral displays its signed interpretation −113. Read unsigned A/R pins to interpret multiplication. For FE01, compute `256 × 254 + 1 = 65025`. The error bench's HIGH=0 is initialization state, whereas CPU R is preserved on an error.

## 4. Complete CPU execution and RAM images

Select `main`. Set AUTO=0, PROGRAM=0, WRITE=0, CLK=0. Find the RAM component in the labelled memory section, right-click it and choose **Load Image**. Load a [program image](../programs/README.md), then assert RESET, pulse CLK low–high–low and release RESET. Do not save the reference circuit to preserve a transient RAM experiment.

A manual clock pulse is one low–high–low operation of CLK. Use the PHASE output and named T signals to follow fetch, operand load, initialization, computation and retirement. A and R change only at successful arithmetic retirement; WORK_LOW/WORK_HIGH show intermediate values. B holds the memory operand. OUT_BYTE changes only on OUT. HALTED becomes 1 when HLT reaches T4.

For automatic execution, begin from reset with manual CLK low, set AUTO=1 and enable **Simulate → Ticks Enabled**. Choose a slow tick frequency for observation. One tick is a clock transition; two transitions normally make one complete cycle. Disable ticks before changing clock source. HLT holds the instruction sequencer even if oscillator ticks continue. The bench has no AUTO input.

To program without the RAM context menu, set AUTO=0, PROGRAM=WRITE=1. Set ADDRESS and DATA for each of the sixteen bytes and apply one CLK pulse. Then set WRITE=PROGRAM=0 and reset. The experimental RAM retains its program through reset. All 16 bytes should be initialized to avoid executing leftover data.

Use `multiply.hex` for 13×11, `multiply-high.hex` for 255×255, `divide.hex` for 23/5, `divide-zero.hex` for 23/0, and `mixed.hex` or `shared.hex` for both instructions. Division images require a DIV-capable computer. The [program catalogue](../programs/README.md) gives all byte layouts, mnemonics, final registers and measured edge counts.

## 5. Counting pulses and writing programs

Count total instruction latency immediately before its T1 fetch edge through the edge returning the ring to T1 after retirement. Each arithmetic instruction includes 3 fetch + 2 operand + 1 initialization + I work + F correction + 1 write-back edges. Thus MUL/DIV total = I+F+7. The shared unit uses 15 edges for MUL and valid DIV, or 7 for a zero divisor. A preceding LDA, following OUT and HLT fetch are separate instructions.

For a complete demonstration from reset through HALTED, count six edges for each LDA, ADD, SUB or OUT, the measured MUL/DIV totals, and three final HLT fetch edges. Reset and RAM-programming pulses are excluded. The shared simple valid arithmetic demos take 30 active edges; its error demo takes 22.

An instruction is one byte: high nibble opcode, low nibble address. For example `3F` is MUL F and `4E` is DIV E. Keep code and data in disjoint locations within the same 16-byte memory. End with `F0` (HLT). Modify data bytes rather than the code when changing operands. There are no jumps, stores, or instructions to read R or DIV_ZERO into A. Those outputs are observable in the simulator only. [Instruction set](instruction-set.md).

## 6. Automated reproduction

The following commands work from the checkout root. Replace `/path/to/logisim.jar` with the official 4.1.0 JAR. The portable Python runner is preferred on all platforms.

```sh
python tools/check_reproducibility.py
python tests/arithmetic/run.py all --jar /path/to/logisim.jar
python tests/arithmetic/run.py multiplication --jar /path/to/logisim.jar --exhaustive
python tests/arithmetic/run.py division --jar /path/to/logisim.jar --exhaustive
python tests/arithmetic/run.py shared --jar /path/to/logisim.jar --cpu-exhaustive
```

Quick runs include named bench/CPU cases, deterministic complete programs (seed 2305), oscillator and reset regressions, demonstrations and example traces. `--exhaustive` adds every standalone pair. `--cpu-exhaustive` additionally runs every pair as an actual RAM-programmed instruction. Exhaustive CPU runs are substantially longer than quick runs. For independent partitions use `--first-a 0 --end-a 32` and a distinct `--results` directory for each disjoint A range. B always spans 0–255.

New output defaults to ignored `.results/<suite>/`. Published CSVs are never overwritten by default. To refresh evidence deliberately, use `--results PATH` and review generated CSV differences before copying them into documentation. Each suite creates its own subdirectory below PATH. The older shell wrappers accept RESULTS as the exact suite output directory; they also default to ignored output. Do not interpret sample/partition histograms as a full sweep.

Generate independently without replacing reference files:

```sh
python tools/build_multipliers.py --output .results/generated/multiplication
python tools/build_dividers.py --output .results/generated/division
python tools/build_shared.py --output .results/generated/final/sap1-mul-div.circ
python tools/final_measurements.py --output .results/analysis
python tools/check_documentation.py
```

The reproducibility checker generates all nine circuits in temporary directories and compares their bytes. The inventory counts functional components and excludes measurement hardware, displays, and test benches. [Cost model](multiplication/methodology.md#hardware-counting).

For figures, install the pinned optional plotting dependency in a virtual environment:

```sh
python -m venv .results/venv
# Linux/macOS: source .results/venv/bin/activate
# PowerShell: .results/venv/Scripts/Activate.ps1
python -m pip install -r requirements-plots.txt
python tools/plot_multiplication_results.py
python tools/plot_division_results.py
python tools/final_measurements.py --output .results/analysis --plot
```

The first two plotting scripts deliberately regenerate published reference figures from published CSVs. The final script defaults to a separate destination; pass `--output docs/final/results --plot` only when intentionally refreshing final tables/figures. The CI workflow runs quick tests on pull requests and main, with exhaustive shared CPU validation as a manual option. [Final validation record](final/verification.md).
