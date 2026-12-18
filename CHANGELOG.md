# Changelog

## Final shared arithmetic and reproducibility audit

- Preserve all eight reference experiments; add a shared binary-MUL/restoring-DIV computer using the existing ALU.
- Restore deterministic multiplication generation; regenerate all nine circuits byte for byte.
- Expand program, oscillator, reset and error-flag tests, and add tested RAM demonstrations.
- Add version-pinned CI, portable safe-output runners, compatibility instructions and a full experimentation guide.
- Quantify achieved storage/area reductions and clock-model sensitivity. See [verification](docs/final/verification.md).

## Hardware division and verification — December 18, 2026

- Standardized the four division reports with invariants, exact widths, control states, measured traces, and error behavior.
- Documented valid-input and error-input statistics with explicit divider-only and complete-extension cost boundaries.
- Added measurement-based charts and an eight-way discussion of latency, hardware and a proposed shared arithmetic unit.
- Added four division computers that retain binary multiplication, with automated tests for arithmetic, instruction timing, and divide-by-zero behavior.

## Documentation revision — December 18, 2026

- Reorganized the research entry point, architecture and instruction specification around the executable multiplication computers.
- Added arithmetic invariants, register and control descriptions, edge-by-edge examples, and a reproducible experiment methodology.
- Published measurement-based figures, component inventories, and explicit ripple/mux depth assumptions with revised stage sums.
- Preserved original contributor reports under their archived circuit scope and verified the numbered technical references.

## Experimental multiplication

Added four independent multiplication computers, reproducible simulation tests, cycle measurements, and an incremental hardware comparison. [Circuits and measurements](docs/multiplication/README.md)

## Archived SAP-1 documentation work

- Retained the updated PC/memory/control canvas and added Ihab's datapath/display circuit. Automatic control integration and full-system verification remain pending.
- Updated architecture and component documentation against both current circuit files, including manual control/clock boundaries, RAM defaults, and differing RAM trigger settings.
- Consolidated test-record guidance into `docs/testing.md` and renamed the register/display page for easier navigation.
- Shortened the README, contributor records, roadmap, and review templates; removed obsolete submission instructions and empty artifact directories.

## Initial repository work

- Imported Badreddine's PC, MAR, RAM, IR, ring counter, decoder, and control matrix, preserving his reported individual and combined manual test results.
- Documented Ihab's accumulator, B register, ALU, output register, binary LEDs, and signed decimal display, along with his reported accumulator and basic arithmetic tests.
- Added architecture/component notes, contribution guidance, and an undecided-license notice. Removed the byte-identical root circuit copy after the initial import.
