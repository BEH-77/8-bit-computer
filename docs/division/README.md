# Division Experiments

**Division lead · Ihab Mahiaoui** ([@ihab-studies](https://github.com/ihab-studies))

The four SAP-1 computers implement `DIV address`, with quotient in A and remainder in R. Each also retains the binary shift-and-add MUL computer architecture from the committed multiplication baseline.

| ID | Algorithm and report | Complete circuit | Arithmetic subcircuit |
|---|---|---|---|
| D1 | [Repeated subtraction](01-repeated-subtraction.md) | [01-repeated-subtraction.circ](../../simulations/division/ihab-mahiaoui/01-repeated-subtraction.circ) | Repeated_Subtraction |
| D2 | [Restoring division](02-restoring-division.md) | [02-restoring-division.circ](../../simulations/division/ihab-mahiaoui/02-restoring-division.circ) | Restoring_Division |
| D3 | [Non-restoring division](03-non-restoring-division.md) | [03-non-restoring-division.circ](../../simulations/division/ihab-mahiaoui/03-non-restoring-division.circ) | Non_Restoring_Division |
| D4 | [Unsigned radix-4 division](04-radix-4-divider.md) | [04-radix-4-divider.circ](../../simulations/division/ihab-mahiaoui/04-radix-4-divider.circ) | Radix_Four_Division |

Every standalone unit passed 65,280 valid operand pairs and all 256 zero-divisor cases in Logisim Evolution 4.1.0. Each complete computer passed the 24 documented pairs and control regressions. A zero divisor completes at initialization, preserves architectural A and R, and sets DIV_ZERO. A later successful DIV clears the flag. MUL retains it.

The [methodology](methodology.md) defines valid-input and error-input statistics, [testing](testing.md) documents execution and evidence, and the [component inventory](hardware-complexity.md) gives incremental hardware relative to the retained binary multiplier. The [division comparison](performance-comparison.md) and [eight-way research discussion](../arithmetic-performance-comparison.md) explain the recommendations.

Open `main` for a complete program or `Arithmetic_Bench` for stable-operand tests. The [demo image](demo.hex) executes 23÷5 followed by OUT and HLT. At halt, A and OUT are 4 and R is 3. The [test guide](testing.md#manual-observation) gives the clock, reset, and programming-pin procedure.
