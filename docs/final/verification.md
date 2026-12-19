# Final verification and reproducibility record

## Simulator and evidence provenance

The final audit began from merged main `2bce1fa` (both contributor studies). Existing uncommitted SAP-1 work was preserved. All eight reference arithmetic circuits regenerate byte for byte after removing two unused constant allocations in the common generator. The ninth shared circuit also regenerates byte for byte.

The installed simulator reports Logisim Evolution **4.1.0**, distribution build dated 2026-11-10, tested with Java 27. A separate official 4.1.0 release JAR, SHA-256 `fe6386a3217a591bcc311a4eda49e1f43a389b499dd3d0f6f40f344fc85f2577`, was tested with **OpenJDK 21.0.13**. It reports build `main/499134ec` dated 2026-02-15. No file migration was performed. [Compatibility](../compatibility.md).

## Functional coverage

| Scope | Observed coverage | Status |
|---|---|---|
| Eight preserved arithmetic benches | Published exhaustive 65,536 input pairs per core; circuits unchanged | VERIFIED IN LOGISIM, retained evidence |
| Four MUL reference CPUs | 22 named pairs each, expanded regressions and 128 seed-2305 programs each | VERIFIED IN LOGISIM, rerun in final audit |
| Four DIV reference CPUs | 24 named pairs each, expanded regressions and 128 seed-2305 programs each | VERIFIED IN LOGISIM, rerun in final audit |
| Shared MUL bench | 65,536 / 65,536 pairs | VERIFIED IN LOGISIM, official JAR + Java 21 |
| Shared DIV bench | 65,280 / 65,280 valid and 256 / 256 errors | VERIFIED IN LOGISIM, official JAR + Java 21 |
| Shared named CPU tests | 22 MUL, 24 DIV; 128 seeded programs per mode | VERIFIED IN LOGISIM, official JAR + Java 21 |
| Shared exhaustive CPU operands | 65,536 MUL pairs; 65,280 valid DIV + 256 error pairs | VERIFIED IN LOGISIM, installed 4.1.0 build |
| Demonstration programs | All six on shared and each DIV computer; two MUL images on each MUL computer | VERIFIED IN LOGISIM, official JAR + Java 21 |

The named regressions include automatic-oscillator MUL/DIV, consecutive instructions, mixed arithmetic, error followed by MUL and valid DIV, ADD/SUB after arithmetic, R/OUT retention, multiple execution-stage resets, D3 correction reset, maximum/zero operands, completion, HLT, PC wraparound, reserved opcode 0x50 and W-Bus ownership. Random programs use at most sixteen RAM bytes, include eight random instructions, and compare all architectural data registers at each retirement. This does not imply coverage of every possible program or malformed clock waveform.

The shared DIV sweep checks the untruncated trial bound before every work edge, independently of the circuit's eight-bit wiring. All observed trials fit within 255. The [mathematical proof](shared-arithmetic.md#restoring-division-and-the-tighter-trial-bound) supplies the invariant explanation. Mathematical equations and cost/depth models are THEORETICALLY ANALYZED; they are not substitutes for the circuit observations.

## Published files and reproduction

[Results](results/) contain observed instruction rows, work histograms, demonstration totals and example traces for the shared design. M2/D2 identify its algorithm modes in these filenames, not separate reference files. Its MUL trace is 13×11 and DIV trace is 23/5. The cost inventory and comparison/sensitivity/workload tables are derived outputs with explicit definitions in the [final report](shared-arithmetic.md) and [comparison](../arithmetic-performance-comparison.md).

Run:

```sh
python tools/check_reproducibility.py
python tests/arithmetic/run.py all --jar /path/to/logisim-4.1.0.jar
python tests/arithmetic/run.py shared --jar /path/to/logisim-4.1.0.jar --exhaustive
python tests/arithmetic/run.py shared --jar /path/to/logisim-4.1.0.jar --cpu-exhaustive
python tools/check_documentation.py
```

The first exhaustive option validates every bench pair. The second adds real CPU instructions for every pair, including memory programming, LDA, MUL/DIV and retirement assertions. Default outputs go to `.results`, so published measurements are not overwritten. Use separate directories for partial A ranges. Aggregate histograms retain counts, not one row per pair. Console records identify the run and population.

## Quality audit

- Original contributor circuit bytes and all eight reference experiment bytes preserved in the task commits.
- All nine generators reproduce saved files byte for byte.
- Actual Logisim loads check widths; propagation rejects oscillation and undefined observed outputs; program tests check bus ownership.
- The final circuit image is an actual Logisim renderer export; the layout was visually inspected.
- Reference figures regenerate from their original CSVs; final figures use the new shared observations and counted hardware.
- Local Markdown links, anchors and fence balance are checked by the repository utility. All 19 Mermaid blocks rendered successfully. Clean-clone execution is recorded below.

## Clean-clone audit

On December 19, 2026, a fresh independent clone of candidate commit `dd1e6b6` passed the documented regeneration, documentation and portable all-suite commands using the official 4.1.0 JAR and OpenJDK 21.0.13. All ten mode runs (four MUL references, four DIV references and two shared modes) passed their named cases, expanded integration regressions, 128 seeded programs per mode and applicable demonstration images. All nine circuit files regenerated byte for byte. All derived final CSVs and figures also reproduced byte for byte using the pinned plotting dependency. The clone contained no tracked modifications after testing; new measurements were confined to ignored `.results/`. [Clean-clone console record](results/clean-clone.txt).

## Limitations

Physical frequency, propagation delays, setup/hold margins, fan-out and transistor-level area are NOT VERIFIED. The archived 5.0.0 submission was not migrated or retested as a 4.1.0 computer. Linux is the verified host; the portable runner supports platform-specific paths but Windows/macOS runs are unverified. Arbitrary programs, asynchronous reset timing, adversarial input changes while BUSY and signed arithmetic are outside the exhaustive operand protocol. R and DIV_ZERO have no programmatic read instruction. The project license remains undecided.

The exhaustive CPU sweep completed both modes successfully. Its original shell process reported a trailing syntax error because that runner file was updated while the long-running shell was active; both Java sweeps had already printed their complete passing populations. The saved final shell files pass `bash -n`; the portable Python runner is used for the final clean-clone regression. This shell event does not invalidate the completed simulator assertions.
