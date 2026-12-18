# SAP-1 multiplication

Assigned project section: Badreddine El Habra. Each file contains a complete experimental SAP-1. The archived canvases remain available in their original paths. The automatic copies retain 16 × 8 RAM, four-bit addresses, paired nibble registers, a two-adder ALU, signed OUT conversion and the six-phase ring interface. The experimental PC uses a four-bit enabled register and incrementer; the ring rotates a six-bit register. These replace the original J-K implementations. Load controls are active high at the register enables.

Open any linked circuit in Logisim Evolution 4.1.0 and select `main`. Pulse RESET, set PROGRAM and WRITE, choose ADDRESS and DATA, and pulse CLK low–high–low for each byte. Clear PROGRAM and WRITE, pulse RESET, then advance CLK manually. The upper panel shows the instruction state, architectural registers and measurement outputs. For a standalone experiment select Arithmetic_Bench, hold A and B stable, and pulse START for one rising edge. Continue clocking until DONE.

- [Repeated addition](01-repeated-addition.md)
- [Binary shift-and-add](02-shift-and-add.md)
- [Unsigned radix-4 multiplication](03-radix-4-multiplier.md)
- [Wallace tree](04-wallace-tree-multiplier.md)

[Testing](testing.md) · [Performance](performance-comparison.md) · [Hardware counts](hardware-complexity.md)

For automatic operation, select AUTO and enable simulation ticks in Logisim. Return AUTO to zero for manual programming or single-step measurements. The two built-in divide-by-ten components belong exclusively to the signed OUT display.

## Demo program

Load [demo.hex](demo.hex) through the RAM component’s context menu and pulse RESET. The program runs `LDA E`, `MUL F`, `OUT`, and `HLT` with 254 and 255 in the last two memory addresses. At halt, A and OUT contain 2, and R contains 253. The product is 64,770.
