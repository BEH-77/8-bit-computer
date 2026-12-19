# Contributors

Badreddine El Habra and Ihab Mahiaoui share responsibility for this Computer Architecture honors project. Each leads one of the two arithmetic studies.

| Contributor | Arithmetic experiments and reports | Original SAP-1 components |
|---|---|---|
| **Badreddine El Habra** ([@BEH-77](https://github.com/BEH-77)) | [Multiplication](multiplication/README.md) — repeated addition, binary shift-and-add, radix-4, and Wallace tree. [Performance comparison](multiplication/performance-comparison.md). | [Program counter, MAR, RAM, instruction register, ring counter, decoder, and control matrix](../simulations/sap-1/badreddine-el-habra/sap1-pc-memory-control.circ). |
| **Ihab Mahiaoui** ([@ihab-studies](https://github.com/ihab-studies)) | [Division](division/README.md) — repeated subtraction, restoring, non-restoring, and radix-4. [Performance comparison](division/performance-comparison.md). | [Accumulator, B register, adder/subtractor, output register, binary LEDs, and signed decimal display](../simulations/sap-1/ihab-mahiaoui/Our_8Bit_Computer.circ). |

Both [original circuits](../simulations/sap-1/README.md) contain shared components. The table records each contributor’s responsibilities. The [verification record](testing.md) distinguishes the original manual tests from the automated Logisim tests of the arithmetic experiments.

The final shared arithmetic computer integrates the two assigned studies. Its implementation and automated verification are recorded in the [final report](final/shared-arithmetic.md); no additional personal manual-testing activity is inferred from those automated results.
