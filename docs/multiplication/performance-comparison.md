# Performance comparison

| Algorithm | Unit pairs passed | Work edges min / mean / max | Instruction edges min / mean / max | Storage bits | Area units | Depth | Mean area × time |
|---|---:|---|---|---:|---:|---:|---:|
| Repeated addition | 65,536 | 0 / 127.500 / 255 | 7 / 134.500 / 262 | 34 | 398 | 39 | 2,087,709 |
| Binary shift-and-add | 65,536 | 8 / 8.000 / 8 | 15 / 15.000 / 15 | 29 | 298 | 25 | 111,750 |
| Unsigned radix-4 multiplication | 65,536 | 4 / 4.000 / 4 | 11 / 11.000 / 11 | 28 | 424 | 49 | 228,536 |
| Wallace tree | 65,536 | 1 / 1.000 / 1 | 8 / 8.000 / 8 | 26 | 527 | 46 | 193,936 |

The distributions cover every input pair when the unit-pair count is 65,536. Other means use the documented sample. Full-instruction bounds and means add the seven overhead edges observed in CPU traces to the unit distribution.

Depth and area-delay are engineering estimates. A ripple carry crosses about two gate levels per bit, a mux level adds two, a compressor about three and a four-way mux four. Path values allow for input conditioning and capture selection. Mean time is total edges times estimated arithmetic depth. The common fetch, RAM, setup, routing, fan-out and physical delay are uncharacterized, so this is an arithmetic-limited comparison. No physical clock frequency was measured.

Shift-and-add is the preferred teaching implementation. It reuses the nibble adders, completes in 15 instruction edges and has the lowest normalized cost. Against the uniform repeated-addition mean of 134.5 edges it needs about 8.97 times fewer instruction edges.

## Speedup over repeated addition

Use the uniform mean for repeated addition, which has a 134.5-edge instruction and a 39-level path estimate.

| Multiplier | Average instruction-edge speedup | Average estimated time speedup | Longest modeled carry chain |
|---|---:|---:|---|
| Binary shift-and-add | 8.97× | 13.99× | One 8-bit addition |
| Unsigned radix-4 | 12.23× | 9.73× | Two serial 10-bit additions through the digit selector |
| Wallace tree | 16.81× | 14.25× | One 16-bit final addition after four carry-save layers |

Repeated addition can propagate from the low-byte ALU through the high-byte increment, for up to two cascaded eight-bit paths. The binary multiplier adds route and selection stages around one ALU pass. Radix-4 has a serial path through the digit-multiple generation. The Wallace compressors move a carry to the next weight at the next reduction layer. They avoid a full-width carry chain until the final adder. The speedup based on gate levels assumes each design runs at a clock period set by its estimated arithmetic path.
