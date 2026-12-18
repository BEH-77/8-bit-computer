# SAP-1 Architecture and Arithmetic Extensions

## Architectural baseline

The computer follows the SAP-1 register-transfer model with a shared eight-bit W-Bus, four-bit addresses, and a unified 16-byte instruction/data RAM. An instruction contains a four-bit opcode and four-bit address. The experimental MUL instruction writes a 16-bit result through two architectural bytes. [[1]](references.md#ref-1)

| State element | Experimental organization | Function |
|---|---|---|
| PC | Four-bit register and incrementer | Next instruction address, modulo 16 |
| MAR | Four-bit register | Stable RAM address |
| IR | Two four-bit registers | Opcode in bits 7–4 and address in bits 3–0 |
| A | Two four-bit registers | Accumulator, low product byte, or quotient |
| B | Two four-bit registers | Memory operand, retained during arithmetic |
| R | Eight-bit register | High product byte or remainder |
| OUT_BYTE | Two four-bit registers | Retained output byte |
| PHASE | Six-bit register | Rotating instruction phase |
| RAM | 16 × 8, separate data inputs/outputs | Externally programmed instructions and data |

The ALU computes `LEFT + (B XOR SUBTRACT) + SUBTRACT`. Two cascaded four-bit adders provide the eight-bit result and final CARRY. During base ADD/SUB, LEFT comes from A. M1 and M2 route their working low or upper byte into LEFT and reuse CARRY. M3 and M4 have dedicated arithmetic paths. [ALU details](components/alu.md).

## Original submissions and experimental computers

| Property | Original submissions in simulations/sap-1 | Experimental arithmetic computers |
|---|---|---|
| PC and timing storage | J-K flip-flop networks | Four-bit enabled PC and six-bit enabled ring |
| Register loading | Manual active-low load pins on the datapath | Active-high enables from integrated control |
| Datapath clock/reset | Manual CLK and grounded clears on A/B/OUT | Common selected clock and RESET |
| Arithmetic completion | Base eight-bit arithmetic | START, BUSY, DONE and product write-back |
| Display | LEDs and signed decimal conversion | Named output pins and the same signed conversion function |
| Verification scope | Historical contributor subsystem reports | Exhaustive arithmetic benches and sampled complete programs |

Badreddine's archived file identifies version 4.1.0. Ihab's identifies 5.0.0. Both contain PC/memory and datapath regions. Only Badreddine's includes the ring, decoder, and control matrix. Their local coordinates and annotations are described in [simulation notes](../simulations/sap-1/README.md). These files remain the source records for the component contributions.

## Integrated data transfers

```mermaid
flowchart LR
  PC["PC 4"] --> BUS["W-Bus 8"]
  BUS --> MAR["MAR 4"]
  MAR --> RAM["RAM 16 x 8"]
  RAM --> BUS
  BUS --> IR["IR 8"]
  IR --> BUS
  BUS --> A["A 8"]
  BUS --> B["B 8"]
  A --> BUS
  A --> ALU["ALU 8 with carry"]
  B --> ALU
  ALU --> BUS
  A --> MUL["Arithmetic: MUL or DIV"]
  B --> MUL
  MUL -->|LOW| BUS
  MUL -->|HIGH| R["R 8"]
  BUS --> OUT["OUT_BYTE 8"]
```

*Figure 1. Logical datapath of the arithmetic computers. MUL-only variants instantiate one multiplier; DIV references contain separate MUL/DIV cores; the final variant uses one shared core. Controlled buffers qualify the six bus sources. The M1/M2 arithmetic unit also exchanges LEFT, SUM, and CARRY with the shared ALU.*

The PC and IR address drivers zero-extend their nibbles before driving the bus. MAR captures only its low nibble. IR captures the complete instruction byte. RAM uses asynchronous reads, rising-edge programming writes, and nonvolatile simulation storage so that CPU reset retains the uploaded program. CPU instructions read RAM. The programming interface writes it.

## Clock, phase and arithmetic control

AUTO selects the built-in oscillator or manual CLK. Every functional register uses a rising edge. RESET clears registers and arithmetic state. PHASE clears to zero, while the T1 decoder treats all-zero state as the first fetch phase. The first active edge advances PHASE to T2. Subsequent phases rotate one-hot until T6 returns to T1.

| Phase | Active transfer for a memory arithmetic instruction |
|---|---|
| T1 | PC drives W-Bus, MAR loads |
| T2 | PC increments |
| T3 | RAM drives W-Bus, IR loads |
| T4 | IR address drives W-Bus, MAR loads |
| T5 | RAM drives W-Bus, B loads |
| T6, initialization | START accepted once, working state initializes |
| T6, computation | BUSY holds the main ring, arithmetic state advances |
| T6, retirement | DONE permits LOW → A and HIGH → R, then T1 resumes |

The control equations use `E = RUN AND T6 AND ARITHMETIC_OP`, `START = E AND NOT(BUSY OR DONE)`, and `COMMIT = E AND DONE`. The ring advances when the processor is running and `NOT(E AND NOT DONE)`. DONE suppresses a second START during retirement. Architectural A and B hold while the working registers iterate. The [instruction specification](instruction-set.md) gives exact instruction effects.

`DRIVERS[4:0]` reports the result, ALU, A, RAM, and address-driver enables. The PC and IR address enables occupy the same indicator bit and occur in different phases. W-Bus may be undriven during idle phases. The tests require a defined value whenever one driver is active.

## Instrumentation and presentation

`ITERATIONS` and `ARITH_CYCLES` are nine-bit measurement registers. START clears them. STEP increments both counters. In non-restoring division, CORRECT increments only `ARITH_CYCLES`. Nine bits cover the longest runs of 255 multiplication steps and 256 division steps. Hardware comparisons exclude these counters. `WORK_LOW` and `WORK_HIGH` expose intermediate arithmetic bytes.

The OUT conversion interprets its input as an eight-bit two's-complement value and emits MINUS, HUNDREDS, TENS, and UNITS. Its built-in divide-by-ten primitives implement decimal presentation. The multiplier cores contain explicit hardware arithmetic. [Registers and displays](components/registers-and-displays.md).

## Verification boundary

The experimental circuits passed exhaustive arithmetic-unit tests and selected complete instruction programs. This establishes arithmetic values and the exercised control sequences in Logisim. Common RAM timing, wire loading, setup/hold margins, and a physical maximum clock frequency remain uncharacterized. [Methodology](multiplication/methodology.md).

## Division integration

Each DIV computer retains binary MUL and selects one additional divider. The high opcode nibble 0100 activates DIV. ARITHMETIC_OP combines the MUL and DIV minterms. Status and LOW/HIGH result muxes select the active unit. START is separately qualified for MUL_START and DIV_START. The main ring uses the same held T6 protocol for both operations.

D1 and D3 route DIV_LEFT and DIV_SUBTRACT into the shared ALU. D2 and D4 use dedicated trial subtractors. Both units see stable architectural A/B operands. At retirement, RESULT_ENABLE qualifies COMMIT with NOT UNIT_ERROR. A failed DIV retains A/R and writes DIV_ZERO. The flag is retained until reset or another DIV retirement. [DIV specification](instruction-set.md#division-instruction).

The divider-only cost boundary adds its working state, error flag, selection and trial hardware to the retained binary-MUL CPU. The common architectural R register is reused. The delivered circuits contain separate multiplier and divider working registers and controllers. The [final shared architecture](final/shared-arithmetic.md) implements that consolidation in a ninth independent computer.

## Final shared computer

The final `Shared_MUL_DIV` core contains one 16-bit WORK, one three-bit COUNT and one BUSY/DONE pair. The stable DIV opcode selects operand routing, ALU add/subtract, shift direction and result selection. Multiplication retains carry before the right shift; division uses an eight-bit left-shifted trial and no-borrow carry. The consumed-dividend-prefix invariant proves the trial fits eight bits. A/R commit and DIV_ZERO semantics are unchanged. The extension counts 30 bits and 416 normalized area units, compared with 51 bits and 641 units for separate M2+D2. [Implementation, proof and evidence](final/shared-arithmetic.md).

R and DIV_ZERO are simulator-visible outputs. The ISA has no instruction to place either on W-Bus, store them, or branch on the flag. Programs can operate on A and send it to OUT; inspection of full products and remainders uses simulator pins. This limit is preserved deliberately rather than expanding the ISA during the arithmetic comparison.
