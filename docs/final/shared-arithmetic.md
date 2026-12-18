# Final shared multiplication and division computer

The independently openable [sap1-mul-div.circ](../../simulations/final/sap1-mul-div.circ) combines binary shift-and-add MUL and restoring DIV in `Shared_MUL_DIV`. Its `main` CPU and `Arithmetic_Bench` retain the interfaces of the eight reference experiments. This ninth circuit is the implemented shared architecture; the eight reference files remain byte-for-byte unchanged.

## Objective and mathematical basis

The final design targets predictable unsigned eight-bit arithmetic with less additional hardware than separate M2 and D2 units. Both algorithms consume one operand bit per edge. A single 16-bit WORK register, three-bit COUNT, BUSY and DONE are sufficient for their sequential state. Architectural A/B remain stable until retirement, and R captures the upper product byte or remainder. The existing two-nibble SAP-1 ALU performs both conditional addition and trial subtraction.

### Multiplication recurrence

Let WORK = 256P+Q, initially A. With bit q = Q mod 2, form the nine-bit value U=P+qB and update WORK to floor((256U+Q)/2). The ALU's CARRY is retained alongside SUM before fixed right-shift wiring. The invariant

$$C_k=\lfloor a/2^k\rfloor+2^{8-k}b(a\bmod2^k)$$

gives C₈=ab. The maximum result 65,025 fits all sixteen bits. Conditional addition, the shift and register capture occur on one arithmetic edge. [M2 foundation](../multiplication/02-shift-and-add.md).

### Restoring division and the tighter trial bound

For a nonzero divisor b, let Nₖ be the k-bit prefix of the original eight-bit dividend, with N₀=0. The invariant is Nₖ=bQₖ+Rₖ, where Qₖ≥0 and 0≤Rₖ<b. Consequently Rₖ≤Nₖ. At the next step, with dividend bit x,

$$T=2R_k+x\le2N_k+x=N_{k+1}\le2^{k+1}-1\le255,\qquad0\le k<8.$$

Before any executed trial k≤7, Rₖ≤127. Discarding the top stored remainder bit when constructing the shifted eight-bit trial is therefore exact for every reachable valid execution. The general bound T<2b≤510 is conservative and does not establish that nine bits are necessary in this zero-initialized, eight-bit-dividend domain. The original D2 retains its nine-bit subtractor as an experimental reference.

The base ALU computes T+NOT(B)+1. Its final carry c is one exactly when T≥B. Select SUM if c=1 and T otherwise, then append c to the quotient. Eight steps give a=bq+r with 0≤r<b. No ninth-bit acceptance logic or dedicated subtractor is required. The simulation fixture additionally asserts the untruncated value `2*HIGH+(LOW>>7) <= 255` before each shared DIV work edge during the exhaustive bench sweep. The proof does not apply to a wider streamed dividend or a nonzero initial remainder.

## Physical organization

| State or resource | Organization | Sharing |
|---|---|---|
| WORK | One 16-bit register; LOW=bits 7:0, HIGH=bits 15:8 | Product or quotient/remainder |
| COUNT | Three-bit register plus three-bit incrementer | Eight work edges in both modes |
| BUSY/DONE | Two one-bit registers | One controller and terminal decode |
| Base ALU | Two existing four-bit adders, conditioned B and carry | ADD, SUB, MUL, DIV |
| A/B | Existing paired nibble registers | Operands and architectural accumulator |
| R | Eight-bit architectural register | High product or remainder |
| DIV_ZERO | One-bit retained architectural flag | Written only by DIV retirement |
| Measurement | Two nine-bit counters | Observability only, excluded from cost |

DIVISION comes from the stable DIV opcode during CPU execution. It selects HIGH or the fixed left-shifted trial as ALU LEFT, addition/subtraction, and the next WORK value. No additional mode register is required because IR cannot change during held T6. The bench user must keep DIVISION and A/B stable until DONE.

```mermaid
flowchart LR
  W["WORK 16: HIGH / LOW"] --> M["MUL: HIGH; conditional add"]
  W --> D["DIV: fixed left shift; trial <=255"]
  M --> ROUTE["Operand mux 8"]
  D --> ROUTE
  ROUTE --> ALU["Existing SAP-1 ALU 8 + carry"]
  B["Architectural B 8"] --> ALU
  ALU --> MR["Conditional sum and right-shift wiring"]
  ALU --> DR["Carry-selected remainder and left-shift quotient"]
  W --> MR
  W --> DR
  MR --> NEXT["Mode and initialization muxes"]
  DR --> NEXT
  NEXT --> W
  CTRL["Shared COUNT / BUSY / DONE"] --> W
  W --> WB["Retirement: LOW to A, HIGH to R"]
```

*Figure 1. Shared datapath. Every feedback path crosses WORK. Shifts are fixed splitter wiring; the ALU and iteration state are instantiated once in the complete CPU.*

## Controller and architectural integration

The instruction encoding remains MUL=0011 and DIV=0100. Fetch uses three edges, address/operand load two, and initialization one. START is asserted only at T6 while both BUSY and DONE are zero. START initializes WORK to zero:A and clears COUNT. BUSY holds the main six-phase ring; it does not stop the arithmetic clock. COUNT values 0 through 7 identify the eight work edges. The eighth edge clears BUSY and asserts DONE. The following edge commits LOW/HIGH and resumes fetch. DONE suppresses a duplicate start.

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Work: START and not zero-divisor DIV
  Idle --> Done: START and zero-divisor DIV
  Work --> Work: COUNT below 7
  Work --> Done: COUNT equals 7
  Done --> Idle: CPU retirement or next bench edge
```

*Figure 2. Shared controller. RESET returns every state to Idle and clears architectural registers. RAM contents remain intact.*

A zero divisor takes the initialization-to-DONE path. Retirement inhibits A/R writes, sets DIV_ZERO and safely resumes fetch after seven instruction edges. A valid DIV clears DIV_ZERO; MUL and ordinary instructions preserve it. R and DIV_ZERO have simulator outputs but no programmatic read instruction. OUT captures A only, and its decimal peripheral interprets the byte as signed. [Instruction specification](../instruction-set.md).

## Measured timing and examples

| Mode | Fetch | Operand | Init | Work | Correction | Write-back | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| MUL, including zero operands | 3 | 2 | 1 | 8 | 0 | 1 | 15 |
| Valid DIV | 3 | 2 | 1 | 8 | 0 | 1 | 15 |
| DIV by zero | 3 | 2 | 1 | 0 | 0 | 1 | 7 |

For the uniform valid population, best, average and worst total latency are all 15 in both modes. Including 256 DIV error inputs gives an all-input mean of 14.96875 edges; that lower mean reflects error exits, not faster valid division. The [CSV evidence](results/) records instruction categories, aggregate distributions, example traces and tested complete programs. See the [verification record](verification.md) for exact scope.

| Work edge after initialization | 13×11 HIGH:LOW (decimal) | 23/5 HIGH:LOW (decimal) |
|---:|---|---|
| 0 | 0:13 | 0:23 |
| 1 | 5:134 | 0:46 |
| 2 | 2:195 | 0:92 |
| 3 | 6:225 | 0:184 |
| 4 | 8:240 | 1:112 |
| 5 | 4:120 | 2:224 |
| 6 | 2:60 | 0:193 |
| 7 | 1:30 | 1:130 |
| 8, DONE | 0:143 | 3:4 |

*Table 2. Observed shared-bench traces, recorded in [MUL](results/M2-trace.csv) and [DIV](results/D2-trace.csv). Initialization is CPU edge 6; work edges 1–8 are CPU edges 7–14; CPU edge 15 retires.*

## Counted hardware savings

The boundary is the complete arithmetic extension above the same automatic SAP-1 baseline. The original D2 computer contains independent M2 and D2 cores. Measurement counters and their status-selection muxes are excluded. The inventory expands functional hierarchy once and differences the final CPU against that reference, then applies the published primitive normalization. [Recalculation script](../../tools/final_measurements.py).

| Quantity | Separate M2 + D2 | Shared | Reduction |
|---|---:|---:|---:|
| Added storage bits | 51 | 30 | 21 (41.18%) |
| Normalized extension area | 641 | 416 | 225 (35.10%) |
| Dedicated nine-bit trial subtractors | 1 | 0 | 1 |
| Three-bit index incrementers | 2 | 1 | 1 |
| Independent 16-bit working-state sets | 2 | 1 | 1 |
| BUSY/DONE register pairs | 2 | 1 | 1 |
| Two-way mux bits | 77 | 66 | 11 |
| Explicit Boolean gates | 48 | 31 | 17 |
| MUL total edges | 15 | 15 | 0 |
| Valid DIV total edges | 15 | 15 | 0 |

Shared stored bits comprise WORK 16 + COUNT 3 + BUSY/DONE 2 + R 8 + DIV_ZERO 1 = 30. The net area saving accounts for new operand-direction and next-state muxes as well as removed status/result selection. The detailed [inventory](results/inventory.csv) records component types, widths, fan-in and counts, including main control. These are achieved structural reductions in the saved circuit, with an analytical area interpretation.

![Shared versus separate hardware](results/sharing.png)

*Figure 3. Counted storage and normalized complete-extension area. The common SAP-1 and measurement hardware are excluded from both bars.*

## Timing model and limitations

A conservative arithmetic path budget in either mode is 28 levels: core operand selection 2 + CPU ALU routing 2 + B conditioning 1 + eight-bit ripple add 17 + conditional sum/restoration selection 2 + mode selection 2 + initialization selection 2. Fixed shift wiring contributes no levels. This uses the same unsimplified gate model as the reference reports, including the longest carry-propagation chain through the existing eight-bit ALU.

Compared with the separate D2/M2 arithmetic budgets of 24 levels, sharing adds mux depth even though it removes hardware and preserves cycle count. Under a purely arithmetic-limited model, instruction time is 420 versus 360 edge-level units, a 16.67% increase. The corresponding area-delay index is 174,720 versus 230,760, a modeled 24.29% reduction. If common RAM/control paths require at least 28 levels, both can instead have the same modeled period. These are conditional estimates; no physical propagation delay or frequency has been measured. [Sensitivity analysis](../arithmetic-performance-comparison.md#clock-period-sensitivity).

The final design is recommended for this small sequential CPU because it shares state, the ALU and control while retaining bounded valid latency. Wallace multiplication and radix-4 division still minimize worst-case pulse counts in their respective reference experiments. They may be preferable under a different area or timing objective. Sharing does not establish a universally fastest architecture.

## Experiments and circuit view

Follow the [experimentation guide](../experimentation-guide.md), set bench DIVISION to the desired mode, and use the [program images](../../programs/README.md). The `shared.hex` program exercises both modes, an error, ordinary arithmetic and OUT within 16 bytes. The automated suite tests both modes and their transitions using the actual saved circuit.

![Logisim rendering of the shared datapath](figures/shared-datapath.png)

*Figure 4. Actual Logisim 4.1.0 renderer export of Shared_MUL_DIV. Open the PNG or subcircuit at a readable zoom to inspect labelled sections, widths and signals. The reference circuit layout has not been migrated to another simulator version.*
