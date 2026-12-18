# Multiplication Validation and Reproduction

## Evidence and coverage

All four cores are **VERIFIED IN LOGISIM** for every ordered unsigned eight-bit input pair. The full computers are verified on the named cases and regression programs below. Mathematical invariants and normalized hardware/delay estimates are **THEORETICALLY ANALYZED**. Physical timing and arbitrary whole-program behavior are **NOT VERIFIED**. [Methodology and measurement boundaries](methodology.md).

| Design | Standalone pairs passed | Named pairs passed in complete CPU | Arithmetic work distribution |
|---|---:|---:|---|
| M1 repeated addition | 65,536 / 65,536 | 22 / 22 | [M1 distribution](results/M1-distribution.csv) |
| M2 binary shift-and-add | 65,536 / 65,536 | 22 / 22 | [M2 distribution](results/M2-distribution.csv) |
| M3 unsigned radix-4 | 65,536 / 65,536 | 22 / 22 | [M3 distribution](results/M3-distribution.csv) |
| M4 Wallace tree | 65,536 / 65,536 | 22 / 22 | [M4 distribution](results/M4-distribution.csv) |

The named cases are 0×0, 0×1, 0×255, 1×0, 1×1, 1×255, 2×128, 3×7, 6×4, 13×11, 15×15, 16×16, 25×10, 50×50, 64×64, 100×100, 127×127, 128×128, 170×85, 200×200, 254×255, and 255×255. Every case checks both result bytes. Full CPU phase measurements are recorded in [M1](results/M1-instructions.csv), [M2](results/M2-instructions.csv), [M3](results/M3-instructions.csv), and [M4](results/M4-instructions.csv).

## Program and control regressions

| Experiment | Stimulus and asserted observation |
|---|---|
| Legacy arithmetic | LDA 255, ADD 2 gives 1, SUB 2 gives 255 |
| OUT and presentation | Captured values 1, 255 and 128, with retained OUT and corresponding signed digits |
| Halt | HLT holds PC and the instruction phase |
| Reserved opcode and PC wrap | Sixteen 0x50 instructions, 96 edges, PC returns to zero with A and R preserved |
| Automatic oscillator | LDA 42, OUT, HLT produces OUT = 42 with AUTO selected |
| Consecutive MUL | 255×3, then its low byte 253×3, followed by OUT and HLT |
| Reset during arithmetic | Reset immediately after accepted START, verify cleared state, then rerun from address zero |
| Register preservation | A, B, R and OUT checked across held T6 computation edges |
| Bus ownership | At most one indicated source at sampled phases, with defined W-Bus when enabled |
| Completion | BUSY terminates, DONE permits one retirement edge, and the next instruction resumes at T1 |

The two consecutive products are 765 (`R:A = 2:253`) and 759 (`2:247`). These checks demonstrate the exercised integration paths. Exhaustive operand coverage uses the standalone bench, with stable inputs and a single START edge.

## Execute the suite

Use JDK 21 (verified baseline) and the Logisim Evolution 4.1.0 JAR. Configure the JAR and compiler for the local installation, then run from the repository root.

```sh
export LOGISIM_JAR=/usr/share/java/logisim-evolution/logisim-evolution.jar
export JAVAC=/usr/lib/jvm/java-21-openjdk/bin/javac
RESULTS=/tmp/sap1-mul-results tests/arithmetic/run.sh
RESULTS=/tmp/sap1-mul-exhaustive tests/arithmetic/run.sh --exhaustive
```

The first command runs the documented vectors and complete-CPU regressions. The second adds all 65,536 pairs per bench. Separate RESULTS directories retain the published measurement files. Compilation uses a temporary directory which the runner removes on exit.

For partitioned sweeps, append the inclusive first A and exclusive end A after `--exhaustive`, and use one results directory per partition. The recorded M1 sweep combined ranges [0,32), [32,64), …, [224,256). The aggregate histogram contains exactly 256 observations for each iteration count from 0 to 255.

The [Java fixture](../../tests/arithmetic/LogisimArithmetic.java) loads each saved circuit through Logisim's loader, propagates after every input transition, compares observed LOW/HIGH with the oracle, and checks the two hardware counters. The [trace exporter](../../tests/arithmetic/Trace.java) records settled bench state. The [circuit renderer](../../tests/arithmetic/RenderCircuit.java) exports actual Logisim views. These functions support the experiments. [[6]](../references.md#ref-6)

## Manual observation

Load the [demonstration image](demo.hex) into the RAM component, set AUTO, PROGRAM and WRITE to zero, and reset the CPU. Pulse CLK low–high–low. For automatic observation, set AUTO after initialization and enable simulator ticks. The program computes 254×255 and halts with A = 2 and R = 253.

To program through pins, select AUTO = 0 and PROGRAM = WRITE = 1. Set ADDRESS and DATA, settle, and pulse CLK once per byte. Set WRITE = PROGRAM = 0 and reset before execution. RESET retains the nonvolatile RAM image.

On `Arithmetic_Bench`, set A and B, reset, hold START across one rising edge, then lower it. Hold operands constant until DONE. Counter values exclude START and retirement. A previous Wallace result can remain visible at its initialization edge because PRODUCT loads only on the computation edge.

## Saved evidence and limits

Each algorithm report includes the measured 13×11 trace and a named circuit export. The trace's edge 0 is initialization and its edge k maps to CPU instruction edge 6+k. The nine-bit measurement counters and phase assertions cross-check edge counts. Distribution CSVs preserve aggregate coverage rather than a row for every pair. The complete test suite is reproducible from the saved files.

## Final regression expansion

The final audit reruns the named cases and checks 128 complete programs per selected mode with seed 2305. It exercises arithmetic under the automatic oscillator, ADD/SUB after arithmetic, preservation of R and OUT, mixed/error sequences in DIV-capable computers, reset across execution edges, and D3 correction reset. The instruction helper checks that MUL retains the previous DIV_ZERO value. Demonstration RAM images are loaded from their actual files and compared with a program oracle at every retirement. [Final verification](../final/verification.md).

Use the portable runner `python tests/arithmetic/run.py all --jar /path/to/logisim.jar` from the repository root. New measurements default to ignored `.results/`; the legacy shell runners now also use ignored destinations. The [experimentation guide](../experimentation-guide.md#6-automated-reproduction) documents explicit evidence updates, exhaustive options, generation, inventories and figures.
