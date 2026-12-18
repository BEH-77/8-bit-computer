# Division Experimental Methodology

## Common experimental basis

The simulation environment, rising-edge convention, propagation protocol, storage normalization, primitive area weights, and ripple/mux delay model are inherited from the [multiplication methodology](../multiplication/methodology.md). The division experiments use Logisim Evolution 4.1.0 and the same automatically controlled six-phase SAP-1. Each DIV computer retains the binary multiplier and adds one divider. This controls the memory, register, bus and fetch/retirement interfaces across the four experiments. [[4]](../references.md#ref-4) [[6]](../references.md#ref-6)

For unsigned $a\in[0,255]$ and $b\in[1,255]$, the required output is

$$q=\lfloor a/b\rfloor,\qquad r=a-bq,\qquad0\le r<b.$$

Both output bytes are checked and the identity $a=bq+r$ is asserted for every valid pair. The sample space contains 65,280 valid pairs. The 256 pairs with b = 0 are tested separately for the defined error behavior. The dividend is preserved in architectural A, R holds its preceding value, and DIV_ZERO is asserted when the instruction retires.

## Circuit state and arithmetic widths

D1 uses the shared eight-bit ALU and its no-borrow carry. D2 uses a dedicated nine-bit trial subtractor. D3 retains a signed nine-bit remainder and a ten-bit transient path, with the shared low-byte ALU and a two-bit upper extension. D4 uses ten-bit multiples and three parallel ten-bit subtractors. Shifts use fixed splitter wiring in every implementation.

The architectural B register holds the divisor after T5. The working quotient/remainder registers remain separate from architectural A/R until retirement. Each core has registered BUSY and DONE. D3 also has FIX_PHASE. The main control selects the active MUL or DIV status and results, and prevents result writes when the selected unit's ERROR_ZERO is high.

## Input coverage and executed checks

The standalone sweep visits all 256×256 pairs. It therefore exercises 65,280 valid divisions, 256 zero-divisor exits, quotient boundaries through 255, remainder values through 254, equal operands, dividend below divisor, and one-bit transitions. The test fixture drives a single START edge with stable operands and advances the saved circuit through Logisim's propagator.

The CPU suite covers the 20 required valid pairs and four required zero-divisor pairs. It also runs consecutive DIV, reset after accepted START, legacy instruction regressions, and a mixed MUL/DIV program. That mixed sequence first creates a nonzero R with MUL, then issues a zero-divisor DIV and a valid DIV. It verifies preserved A/R on error and successful clearing of DIV_ZERO. The [test record](testing.md) lists the cases.

## Pulse categories and error retirement

| Category | Observed definition | Edges |
|---|---|---:|
| Fetch | T1 PC → MAR, T2 PC increment, T3 IR capture | 3 |
| Operand | T4 address → MAR, T5 RAM → B | 2 |
| Initialization | Accepted START at held T6 | 1 |
| Arithmetic | STEP-qualified trial or digit update, including D1's rejected final trial | I |
| Correction | CORRECT-qualified final restoration in D3 | F, either 0 or 1 |
| Retirement | DONE-qualified result write, or error-flag update with data writes inhibited | 1 |
| Total | Immediately before T1 through completed retirement | I + F + 7 |

D1 needs $\lfloor a/b\rfloor+1$ trials, including the first rejected subtraction. D2 needs eight trials. D3 needs eight digit iterations and a correction edge exactly when its last signed remainder is negative. D4 needs four digit trials. For b = 0, I = F = 0 and the total is seven edges. The main ring remains at T6 across initialization, work and retirement.

The nine-bit ITERATIONS counter increments on STEP. ARITH_CYCLES increments on STEP OR CORRECT. D1's 256-trial case fits the nine-bit counters. The fixture's independent edge counts must equal both hardware measurements. Aggregate histograms record iterations, correction and pair count. The named CPU CSVs record phase counts and total edges. [Raw evidence](results/).

![Non-restoring measured timing](figures/control-timing.png)

*Figure 1. Measured D3 timing for 23/5. The ninth work edge corrects the remainder, while ITERATIONS holds at eight. DONE asserts on that correction edge. The [raw trace](results/03-non-restoring-division-trace.csv) contains the displayed values.*

## Averages and workload interpretation

Valid-input means divide the weighted histogram sum by 65,280. All-input means divide by 65,536 and include the 256 error exits. Error cases are identified by zero iterations in these four implementations. D3's correction is a separate histogram dimension. The report presents both means so that a fast error exit cannot be mistaken for improved valid arithmetic.

Every total-instruction statistic over the exhaustive grid is the observed standalone work count plus the seven overhead edges. Complete-CPU tests independently establish that overhead on the named pairs. The instruction distribution over every pair is therefore derived from exhaustive unit work and sampled integration measurements.

## Incremental hardware baseline

The first cost boundary is the committed binary-MUL computer. The inventory adds the selected divider core once, differences in the functional main-circuit logic, and the DIV opcode minterm. It excludes two status mux bits used only by STEP and CORRECT instrumentation. Shared A, B, R, RAM, W-Bus, ALU, ring, and the binary multiplier are already present.

To compare complete extensions above the common automatic SAP-1, add 29 storage bits and 298 area units, the binary-MUL extension. This second boundary appears in the [eight-way comparison](../arithmetic-performance-comparison.md). The divider-only tables use the first boundary. [Detailed inventories](hardware-complexity.md).

## Arithmetic-path estimates

The same gate model uses $2w+1$ levels for a w-bit ripple addition and $2w+2$ for a trial subtraction including inversion. A 2:1 mux adds two levels and a 4:1 mux four. The following budgets describe the selected DIV arithmetic paths.

| Design | Conservative stage sum | Levels |
|---|---|---:|
| D1 | DIV ALU route 2 + B conditioning 1 + eight-bit ripple 17 + result selection or write qualification 2 | 22 |
| D2 | Nine-bit trial subtract 20 + restoration mux 2 + initialization mux 2 | 24 |
| D3 | Trial/sign-control budget 2 + DIV ALU route 2 + B conditioning 1 + low add 17 + two-bit extension 5 + sign-to-quotient inversion 1 + initialization mux 2 | 30 |
| D4 | 3B add 21 + ten-bit trial subtract 22 + valid/priority path from trial 3 result 2 + remainder mux 4 + initialization mux 2 | 51 |

These are conservative operation-level estimates, without constant simplification or a characterized physical technology. The DIV computers also contain the binary MUL path, and D1/D3 add routing to the shared ALU. A selected DIV budget alone therefore cannot specify the clock period of the complete machine.

Conditional time and area–delay indices use the same formula $T^*=N d$ and $AD^*=A_{\mathrm{norm}}N d$ as multiplication. They express an arithmetic-limited scenario. Common memory, control, write-back, or retained MUL timing could dominate in a physical implementation.

## Reproducibility and limitations

Use [run-division.sh](../../tests/arithmetic/run-division.sh) with Java 21+ and the Logisim 4.1.0 JAR, as specified in [testing](testing.md). Stable operands, one accepted START pulse, reset initial state, and combinational settling between transitions are required.

Exhaustive standalone coverage applies to unsigned arithmetic and the specified zero-divisor response. Sampled CPU tests establish the exercised instruction sequences. Physical delay, metastability, arbitrary programs, arbitrary reset instants, and signed division are outside the measured coverage. Mathematical signed intermediates in D3 do not change the unsigned input/output specification.
