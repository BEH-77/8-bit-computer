# Verification Record

## Experimental multiplication

Each multiplication arithmetic bench passed all 65,536 unsigned input pairs in Logisim Evolution 4.1.0. Each complete computer passed the 22 documented operand pairs and program regressions for reset, consecutive MUL, legacy instructions, bus ownership, PC wraparound, and output retention. The [methodology](multiplication/methodology.md) defines coverage and pulse boundaries. The [test guide](multiplication/testing.md) links the saved results and commands.

Standalone correctness and sampled complete programs support different claims. The complete computer has not been exhaustively tested over every possible RAM image or interruption sequence. Circuit timing estimates remain analytical.

## Experimental division

Each divider passed all 65,280 valid unsigned operand pairs and separately all 256 zero-divisor inputs. Every valid result satisfies a = bq + r and 0 ≤ r < b. Each complete computer also passed the 24 named pairs, consecutive arithmetic, reset, bus, base-instruction, and mixed MUL/DIV error-preservation regressions. [Division methodology](division/methodology.md), [test evidence](division/testing.md).

## Final integrated validation

The ninth computer, expanded regressions and clean-clone reproduction are recorded in [final verification](final/verification.md). The [experimentation guide](experimentation-guide.md) documents commands and safe output destinations. New tests include 128 seeded complete programs per mode, arithmetic oscillator execution, multi-stage reset, D3 correction reset, DIV_ZERO preservation across MUL, and ready-to-load demonstration images.

## Historical SAP-1 evidence

The following records preserve the contributors' reports for their original component and subsystem work. Their exact simulation revisions and most input sequences were not supplied. They describe the archived submissions under simulations/sap-1.

## Reported component tests

Badreddine reports that all seven components below passed individual manual tests. Detailed stimuli and expected/observed values were not supplied.

| Component | Reported result |
| --- | --- |
| Program Counter | Passed |
| MAR | Passed |
| RAM | Passed |
| Instruction Register | Passed |
| Ring Counter | Passed |
| Instruction decoder | Passed |
| Control matrix | Passed |

Ihab reported the following results for the original datapath and displays.

| Component | Reported result and limits |
| --- | --- |
| Accumulator A | Storage and bus output passed: `A_HIGH=0x3`, `A_LOW=0x5`, `EA=1`; expected and observed W-Bus value `0x35`. The exact loading/clock sequence is missing. |
| Adder/subtractor | Basic arithmetic worked after correcting low/high nibble wiring. Operand vectors and boundary results were not supplied. |
| B register | Basic operation tested with the ALU; no standalone load/hold result recorded. |
| Output register | Implemented; final capture/hold verification pending confirmation. |
| Binary LEDs | Implemented; final observed output patterns pending confirmation. |
| Signed decimal display | Implemented; comprehensive positive, negative, zero, and boundary checks pending. |

The [decimal-display examples](components/registers-and-displays.md#decimal-display) are expected outputs, not observed results. Missing evidence does not invalidate a reported pass, but it limits reproducibility.

## Subsystems and complete computer

| Scope | Status |
| --- | --- |
| Badreddine's seven components together | Passed manual combined simulation, reported by Badreddine |
| Ihab's B-register/ALU path | Basic combined operation passed, reported by Ihab |
| Original datapath and displays together | End-to-end verification pending |
| Assembled control and datapath | Both sections are present in Badreddine's current file; control and clock interfaces remain incomplete |
| Complete instruction/program execution in archived canvases | Pending in the historical reports |

The reports do not identify the exact circuit revision or Logisim version used for each test. In particular, Badreddine's earlier subsystem result must not be extended to the current assembled canvas without a new run. The files' saved source versions are recorded in [simulation notes](../simulations/sap-1/README.md).


## Evidence interpretation

**VERIFIED IN LOGISIM** denotes arithmetic and program assertions evaluated by the Logisim simulation engine. **THEORETICALLY ANALYZED** denotes recurrence proofs and depth/area assumptions. Physical timing and comprehensive original-display behavior are **NOT VERIFIED**. No present result relies solely on an external arithmetic reference model.

The archived source descriptions were checked against component records and selected wires. The current arithmetic reports also use saved CPU measurements, standalone distributions, and traces. [Original circuit notes](../simulations/sap-1/README.md).
