# Research Status and Further Work

## Completed experimental scope

- Four independently openable multiplication computers with full 16-bit results and a common MUL interface.
- Exhaustive standalone validation of every unsigned eight-bit input pair, plus sampled complete CPU programs.
- Cycle distributions, edge traces, hardware inventories, and an explicit combinational-depth model.
- Documentation of the archived SAP-1 contributions and their manual-control boundaries.

## Completed division study

- Four independent DIV computers retaining binary MUL, with quotient/remainder results and a defined zero-divisor exit.
- Exhaustive standalone valid/error input coverage and sampled complete-program integration.
- Comparative analysis of all eight architectures and an implemented shared binary multiplier/restoring divider.

## Final integrated implementation

- A ninth independent shared MUL/DIV computer with 21 fewer stored bits and 225 fewer normalized area units than separate M2+D2.
- Tested demonstration programs, portable runners, version-pinned CI, and byte-identical regeneration of all nine files.
- [Final verification record](final/verification.md) and [experimentation guide](experimentation-guide.md).

## Further engineering evaluation

1. Characterize the common RAM, decode, ring, and write-back paths with a physical technology model before specifying a clock frequency.
2. Synthesize selected datapaths to compare mapped area with the normalized inventory.
3. Evaluate early completion and operand-order selection against their extra gates and routing.
4. Investigate register placement or pipelining in the parallel multiplier if throughput becomes a design objective.
5. Evaluate timing-aware synthesis of the implemented shared arithmetic datapath.
6. Broaden whole-program coverage beyond the present reset, bus, arithmetic, output, and control regressions.

The archived circuits retain their historical operating interfaces. Additional testing of their original manual PC/ring and display arrangements would extend the evidence for those submissions. A more advanced architecture, assembler, and programming interface remain future work. The contributors also need to select a project license.
