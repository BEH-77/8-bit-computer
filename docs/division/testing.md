# Division Validation and Reproduction

## Functional coverage

Each divider is **VERIFIED IN LOGISIM** for every valid unsigned eight-bit division and for all 256 zero-divisor inputs. Arithmetic invariants and gate-depth/area assumptions are **THEORETICALLY ANALYZED**. Physical timing and exhaustive whole-program execution remain **NOT VERIFIED**. [Methodology](methodology.md).

| Unit | Valid pairs passed | Zero-divisor pairs passed | Named CPU pairs passed | Evidence |
|---|---:|---:|---:|---|
| D1 | 65,280 / 65,280 | 256 / 256 | 24 / 24 | [Distribution](results/D1-distribution.csv), [CPU measurements](results/D1-instructions.csv) |
| D2 | 65,280 / 65,280 | 256 / 256 | 24 / 24 | [Distribution](results/D2-distribution.csv), [CPU measurements](results/D2-instructions.csv) |
| D3 | 65,280 / 65,280 | 256 / 256 | 24 / 24 | [Distribution](results/D3-distribution.csv), [CPU measurements](results/D3-instructions.csv) |
| D4 | 65,280 / 65,280 | 256 / 256 | 24 / 24 | [Distribution](results/D4-distribution.csv), [CPU measurements](results/D4-instructions.csv) |

Every valid result must match integer quotient and remainder, satisfy $a=bq+r$, and have $0\le r<b$. Tests compare both output bytes and cross-check hardware counters against independently observed work edges.

The 20 valid CPU cases are 0/1, 0/255, 1/1, 1/2, 5/10, 10/2, 23/5, 100/3, 127/7, 128/2, 128/128, 200/15, 254/255, 255/1, 255/2, 255/3, 255/127, 255/128, 255/254, and 255/255. The named error cases are 0/0, 1/0, 128/0, and 255/0.

## Integration and error regressions

| Program or condition | Verified observation |
|---|---|
| Consecutive DIV | 255/3 gives 85 remainder 0, then 85/3 gives 28 remainder 1 |
| Mixed MUL/DIV | MUL 255×3 creates A = 253 and R = 2, DIV by zero preserves both, then MUL by 3 preserves the error flag while producing A = 247 and R = 2; valid DIV by 3 gives A = 82 and R = 1 and clears the flag |
| Reset immediately after START | BUSY/DONE and architectural registers clear, PC returns to zero, counters clear, program reruns |
| Base instruction regression | LDA, ADD/SUB byte wraparound, OUT retention, signed output examples, HLT |
| PC and control | Reserved-opcode traversal, modulo-16 PC wraparound, ring hold during arithmetic |
| Bus and registers | Defined bus with one indicated driver and stable A/B/R/OUT while computing |
| Completion | Expected STEP/CORRECT count, DONE retirement, and resumption at T1 |

The error-flag register updates only on DIV retirement. A valid DIV writes zero, a zero-divisor DIV writes one, and MUL/base instructions retain its current value. Reset clears it. The CPU error regression verifies a preceding nonzero remainder as well as dividend preservation.

## Execute the experiment

Run from the repository root with the local paths configured for JDK 21 and Logisim 4.1.0.

```sh
export LOGISIM_JAR=/usr/share/java/logisim-evolution/logisim-evolution.jar
export JAVAC=/usr/lib/jvm/java-21-openjdk/bin/javac
RESULTS=/tmp/sap1-div-results tests/arithmetic/run-division.sh
RESULTS=/tmp/sap1-div-exhaustive tests/arithmetic/run-division.sh --exhaustive
```

The first command executes named unit vectors and complete-CPU regressions. The second also evaluates all 65,536 input pairs per standalone bench. Use separate RESULTS directories to retain the published evidence. The [Java fixture](../../tests/arithmetic/LogisimArithmetic.java) loads the actual circuit and applies input and clock transitions through the Logisim engine. Its integer arithmetic supplies the expected result, while the circuit computes the observed one.

The multiplication suite is available through `tests/arithmetic/run.sh`. Its documents and saved data remain those of the committed multiplication baseline. [Multiplication testing](../multiplication/testing.md).

## Manual observation

Open a DIV circuit and select `main`. Keep AUTO, PROGRAM, WRITE and CLK low, load [demo.hex](demo.hex) through the RAM component, assert RESET, pulse CLK, then release RESET. Step manually or select AUTO and enable simulator ticks. The demo executes LDA E, DIV F, OUT, HLT with 23 and 5 in addresses E and F. Final A and OUT are 4 and R is 3.

For programming pins, hold AUTO = 0, select PROGRAM = WRITE = 1, set each ADDRESS/DATA pair and pulse CLK once. Clear PROGRAM and WRITE, then reset before executing. The nonvolatile RAM image survives RESET.

For independent arithmetic, select `Arithmetic_Bench`. Set A and B, reset, hold START across one rising edge, then lower it. Keep operands stable until DONE. On b = 0 the bench exposes LOW = original A, HIGH = 0 and ERROR_ZERO = 1. The CPU preserves its architectural R by inhibiting both result writes. A bench error HIGH value therefore does not describe the architectural R after a failed instruction.

## Saved traces and limits

Each report links the measured 23/5 trace. Edge 0 is initialization. For D3, HIGH shows only bits 7–0 of the nine-bit signed remainder. Its signed interpretation in the report is derived from the known remainder bound for divisor 5. The saved CSV remains the observed byte record.

Histograms retain aggregate counts, including the final-correction category. They do not retain a separate row for every pair. Complete-computer CSVs contain the 24 named cases. Critical-path and area–delay figures remain models under the documented assumptions. [Comparative results](performance-comparison.md).

## Final regression expansion

The final audit reruns the named cases and checks 128 complete programs per selected mode with seed 2305. It exercises arithmetic under the automatic oscillator, ADD/SUB after arithmetic, preservation of R and OUT, mixed/error sequences in DIV-capable computers, reset across execution edges, and D3 correction reset. The instruction helper checks that MUL retains the previous DIV_ZERO value. Demonstration RAM images are loaded from their actual files and compared with a program oracle at every retirement. [Final verification](../final/verification.md).

Use the portable runner `python tests/arithmetic/run.py all --jar /path/to/logisim.jar` from the repository root. New measurements default to ignored `.results/`; the legacy shell runners now also use ignored destinations. The [experimentation guide](../experimentation-guide.md#6-automated-reproduction) documents explicit evidence updates, exhaustive options, generation, inventories and figures.
