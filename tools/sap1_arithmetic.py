"""Common SAP-1 wiring and instrumentation for the arithmetic experiments."""
from arithmetic_circuit import Circuit

CORE_INPUTS = (("CLK", 1), ("RESET", 1), ("START", 1), ("A", 8), ("B", 8))
CORE_OUTPUTS = (("BUSY", 1), ("DONE", 1), ("STEP", 1), ("CORRECT", 1),
                ("LOW", 8), ("HIGH", 8), ("ERROR_ZERO", 1))
ALU_INPUTS = (("SUM", 8), ("CARRY", 1))
ALU_OUTPUTS = (("LEFT", 8), ("SUBTRACT", 1))
BENCH_OUTPUTS = (("ITERATIONS", 9), ("ARITH_CYCLES", 9))


def core(project, name, shared_alu=False):
    return Circuit(project, name,
                   CORE_INPUTS + (ALU_INPUTS if shared_alu else ()),
                   CORE_OUTPUTS + (ALU_OUTPUTS if shared_alu else ()))


def controller(c, finish, early=None, correction=None, step=None):
    """Accept a start while idle. Terminal and early exits each pulse DONE."""
    busy = c.net("BUSY", 1)
    early = early or c.const(1)
    correction = correction or c.const(1)
    c.heading("Arithmetic state  ·  idle → busy → done")
    start = c.gate("AND", "INIT", c.net("START", 1), c.gate("NOT", "IDLE", busy))
    normal_start = c.gate("AND", "BEGIN", start, c.gate("NOT", "NON_EARLY", early))
    early_done = c.gate("AND", "EARLY_DONE", start, early)
    c.register("BUSY", c.gate("OR", "BUSY_D", normal_start,
                             c.gate("AND", "KEEP_BUSY", busy,
                                    c.gate("NOT", "KEEP_RUNNING", finish))))
    c.register("DONE", c.gate("OR", "DONE_D", early_done,
                             c.gate("AND", "FINISHED", busy, finish)))
    c.alias(c.net("STEP", 1), step or busy)
    c.alias(c.net("CORRECT", 1), correction)
    return start


def paired_register(c, output, data, enable):
    lo = c.cut(data, output + "_D_LO", 0, 4)
    hi = c.cut(data, output + "_D_HI", 4, 4)
    return c.join(output, c.register(output + "_LO", lo, enable),
                  c.register(output + "_HI", hi, enable))


def sap_alu(project):
    c = Circuit(project, "SAP-1 ALU", (("LEFT", 8), ("B", 8), ("SUBTRACT", 1)),
                (("SUM", 8), ("CARRY", 1)), caption="SAP-1 ALU  ·  two four-bit adders")
    left, b, sub = c.net("LEFT", 8), c.net("B", 8), c.net("SUBTRACT", 1)
    b_conditioned = c.gate("XOR", "B_XOR_SU", b, c.join("SU_MASK", *([sub] * 8)))
    la, ha = c.net("A_NIBBLE_LO", 4), c.net("A_NIBBLE_HI", 4)
    lb, hb = c.net("B_NIBBLE_LO", 4), c.net("B_NIBBLE_HI", 4)
    c.split(left, la, ha)
    c.split(b_conditioned, lb, hb)
    lo, carry = c.adder("SUM_NIBBLE_LO", la, lb, sub, "CARRY_NIBBLE")
    hi, _ = c.adder("SUM_NIBBLE_HI", ha, hb, carry, "CARRY")
    c.join("SUM", lo, hi)
    c.finish()
    return c


def monitor(project):
    c = Circuit(project, "Measurement", (("CLK", 1), ("RESET", 1), ("START", 1),
                ("STEP", 1), ("CORRECT", 1)), BENCH_OUTPUTS,
                caption="Measurement only  ·  excluded from hardware cost")
    start = c.net("START", 1)
    for name, tick in (("ITERATIONS", c.net("STEP", 1)), (
            "ARITH_CYCLES", c.gate("OR", "ANY_WORK", c.net("STEP", 1), c.net("CORRECT", 1)))):
        next_value = c.adder(name + "_INC", c.net(name, 9), c.const(9, 1))
        data = c.switch(name + "_D", start, next_value, c.const(9))
        c.register(name, data, c.gate("OR", name + "_EN", start, tick))
    c.finish()
    return c


def bench(project, arithmetic, alu, measures):
    c = Circuit(project, "Arithmetic Bench", CORE_INPUTS, CORE_OUTPUTS + BENCH_OUTPUTS,
                caption=f"Standalone test  ·  {arithmetic.name}")
    c.heading("Hold operands steady from START through DONE")
    if "LEFT" in arithmetic.outputs:
        c.instance(alu, c.interface(alu))
    c.instance(arithmetic, c.interface(arithmetic))
    c.instance(measures, c.interface(measures))
    return c


def decoder(project, with_division):
    ops = (("LDA", 0), ("ADD", 1), ("SUB", 2), ("MUL", 3), ("OUT", 14), ("HLT", 15))
    if with_division:
        ops += (("DIV", 4),)
    c = Circuit(project, "Opcode Decoder", (("OPCODE", 4),),
                tuple((op, 1) for op, _ in ops))
    opcode = c.net("OPCODE", 4)
    bits = [c.net(f"OP{i}", 1) for i in range(4)]
    c.split(opcode, *bits)
    negated = [c.gate("NOT", f"NOT_OP{i}", bit) for i, bit in enumerate(bits)]
    for op, number in ops:
        c.gate("AND", op, *[bits[i] if number & (1 << i) else negated[i] for i in range(4)])
    return c


def sequencer(project):
    outputs = tuple((f"T{i}", 1) for i in range(1, 7)) + (("PHASE", 6),)
    c = Circuit(project, "SAP-1 Ring", (("CLK", 1), ("RESET", 1), ("ADVANCE", 1)), outputs,
                caption="SAP-1 six-phase ring  ·  synchronous enable")
    phase = c.net("PHASE", 6)
    raw = [c.net("RING_FIRST", 1)] + [c.net(f"T{i}", 1) for i in range(2, 7)]
    c.split(phase, *raw)
    first = c.gate("OR", "T1", raw[0], c.gate("NOR", "RING_RESET", *raw))
    data = c.join("RING_D", raw[5], first, *raw[1:5])
    c.register("PHASE", data, c.net("ADVANCE", 1))
    return c


def display(project):
    # Retain Ihab's sign, negate and two decimal digit extraction stages.
    c = Circuit(project, "Signed OUT Display", (("OUT_BYTE", 8),),
                (("MINUS", 1), ("HUNDREDS", 4), ("TENS", 4), ("UNITS", 4)),
                caption="Original signed decimal conversion  ·  OUT peripheral")
    value = c.net("OUT_BYTE", 8)
    negative = c.cut(value, "MINUS", 7, 1)
    magnitude = c.switch("MAGNITUDE", negative, value, c.negate("NEGATED", value))
    q, r = c.divider_display("DECIMAL_UNITS", magnitude)
    c.cut(r, "UNITS", 0, 4)
    q, r = c.divider_display("DECIMAL_TENS", q)
    c.cut(r, "TENS", 0, 4)
    c.cut(q, "HUNDREDS", 0, 4)
    c.finish()
    return c


def computer(project, mul, alu, measures, division=None, shared=False):
    """Rewire the preserved canvases' SAP-1 data transfers as one clock domain."""
    dec, ring, digits = decoder(project, division is not None), sequencer(project), display(project)
    inputs = (("CLK", 1), ("RESET", 1), ("PROGRAM", 1), ("WRITE", 1),
              ("ADDRESS", 4), ("DATA", 8), ("AUTO", 1))
    outputs = (("A", 8), ("B", 8), ("R", 8), ("OUT_BYTE", 8), ("PC", 4),
               ("MAR", 4), ("IR", 8), ("PHASE", 6), ("HALTED", 1), ("DRIVERS", 5),
               ("W_BUS", 8), ("START", 1), ("BUSY", 1), ("DONE", 1),
               ("WORK_LOW", 8), ("WORK_HIGH", 8), ("DIV_ZERO", 1), ("COMMIT", 1),
               ("MINUS", 1), ("HUNDREDS", 4), ("TENS", 4), ("UNITS", 4),
               ("STEP", 1), ("CORRECT", 1)) + BENCH_OUTPUTS
    unit = division or mul
    c = Circuit(project, "main", inputs, outputs, caption=f"SAP-1  /  {unit.name}", columns=5)
    a, b, bus, pc, mar, ir = (c.net(name, width) for name, width in
                             (("A", 8), ("B", 8), ("W_BUS", 8), ("PC", 4),
                              ("MAR", 4), ("IR", 8)))
    program, reset = c.net("PROGRAM", 1), c.net("RESET", 1)
    t1, t2, t3, t4, t5, t6 = [c.net(f"T{i}", 1) for i in range(1, 7)]
    lda, add, sub, op_mul, out, hlt = [c.net(op, 1) for op in ("LDA", "ADD", "SUB", "MUL", "OUT", "HLT")]
    op_div = c.net("DIV", 1) if division else None
    busy, done = c.net("BUSY", 1), c.net("DONE", 1)
    c.heading("Clock source  /  single step or automatic ticks")
    x, y = c.slot()
    c.comp(0, "Clock", x, y)
    c.link(c.net("OSCILLATOR", 1), x, y, "east")
    c.switch("CLK", c.net("AUTO", 1), c.net("MANUAL_CLK", 1), c.net("OSCILLATOR", 1))
    c.heading("Base SAP-1  /  instruction control")
    c.instance(ring, c.interface(ring), x=240, y=c.row + 40)
    c.instance(dec, c.interface(dec), x=680, y=c.row + 40)
    c.row += 280
    active = c.gate("NOR", "RUN", reset, program)
    c.gate("AND", "HALTED", active, t4, hlt)
    proceed = c.gate("AND", "PROCEED", active, c.gate("NOT", "NO_HALT", c.net("HALTED", 1)))
    is_arithmetic = c.gate("OR", "ARITHMETIC_OP", op_mul, op_div) if division else op_mul
    is_alu = c.gate("OR", "ADD_OR_SUB", add, sub)
    loads_b = c.gate("OR", "OPERAND_B_OP", is_alu, is_arithmetic)
    memory_op = c.gate("OR", "MEMORY_OP", lda, loads_b)
    exec_arith = c.gate("AND", "EXTENDED_T6", proceed, t6, is_arithmetic)
    idle = c.gate("NOR", "UNIT_IDLE", busy, done)
    start = c.gate("AND", "START", exec_arith, idle)
    commit = c.gate("AND", "COMMIT", exec_arith, done)
    wait_for_unit = c.gate("AND", "HOLD_RING", exec_arith, c.gate("NOT", "UNFINISHED", done))
    c.gate("AND", "ADVANCE", proceed, c.gate("NOT", "RING_READY", wait_for_unit))
    ep = c.gate("AND", "EP", proceed, t1)
    cp = c.gate("AND", "CP", proceed, t2)
    li = c.gate("AND", "LI", proceed, t3)
    ei = c.gate("AND", "EI", proceed, t4, memory_op)
    lm = c.gate("OR", "LM", ep, ei)
    operand = c.gate("AND", "OPERAND_T5", proceed, t5, memory_op)
    ce = c.gate("OR", "CE", li, operand)
    lb = c.gate("AND", "LB", operand, loads_b)
    load_a = c.gate("AND", "LOAD_A_MEM", operand, lda)
    eu = c.gate("AND", "EU", proceed, t6, is_alu)
    ea = c.gate("AND", "EA", proceed, t4, out)
    error = c.net("UNIT_ERROR", 1) if division else None
    write_result = c.gate("AND", "RESULT_ENABLE", commit,
                          c.gate("NOT", "VALID_RESULT", error)) if division else commit
    la = c.gate("OR", "LA", load_a, eu, write_result)
    c.heading("Base SAP-1  /  program memory and W-Bus")
    c.register("PC", c.adder("PC_INC", pc, c.const(4, 1)), cp)
    c.register("MAR", c.cut(bus, "W_ADDRESS", 0, 4), lm)
    ir_high, ir_low = c.net("OPCODE", 4), c.net("IR_ADDRESS", 4)
    c.split(ir, ir_low, ir_high)
    paired_register(c, "IR", bus, li)
    ram_addr = c.switch("RAM_ADDRESS", program, mar, c.net("ADDRESS", 4))
    we = c.gate("AND", "RAM_WE", program, c.net("WRITE", 1))
    mem = c.ram(ram_addr, c.net("DATA", 8), we)
    c.buffer("W_BUS", c.join("PC_BYTE", pc, c.const(4)), ep)
    c.buffer("W_BUS", c.join("IR_BYTE", ir_low, c.const(4)), ei)
    c.buffer("W_BUS", mem, ce)
    c.buffer("W_BUS", a, ea)
    c.buffer("W_BUS", c.net("SUM", 8), eu)
    c.buffer("W_BUS", c.net("WORK_LOW", 8), write_result)
    # Driver 0 represents either address source, which are mutually exclusive.
    c.join("DRIVERS", c.gate("OR", "ADDRESS_DRIVER", ep, ei), ce, ea, eu, write_result)
    c.heading("Base SAP-1  /  A, B, ALU and output")
    paired_register(c, "A", bus, la)
    paired_register(c, "B", bus, lb)
    paired_register(c, "OUT_BYTE", bus, ea)
    c.instance(digits, c.interface(digits))
    c.heading("Arithmetic extension  /  shared ALU and result register")
    alu_left = a
    alu_sub = sub
    if shared:
        alu_left = c.switch("LEFT_SHARED_ROUTE", is_arithmetic, a, c.net("ARITH_LEFT", 8))
        alu_sub = c.switch("SHARED_SU_ROUTE", is_arithmetic, sub, c.net("ARITH_SUBTRACT", 1))
    if not shared and "LEFT" in mul.outputs:
        mul_left = c.net("MUL_LEFT", 8)
        alu_left = c.switch("LEFT_MUL_ROUTE", op_mul, a, mul_left)
        alu_sub = c.gate("AND", "BASE_SUB", c.gate("NOT", "NOT_MUL", op_mul), sub)
    if not shared and division and "LEFT" in division.outputs:
        alu_left = c.switch("LEFT_DIV_ROUTE", op_div, alu_left, c.net("DIV_LEFT", 8))
        alu_sub = c.switch("DIV_SU_ROUTE", op_div, alu_sub, c.net("DIV_SUBTRACT", 1))
    c.instance(alu, c.interface(alu, LEFT=alu_left, SUBTRACT=alu_sub))
    units = ((mul, is_arithmetic, "ARITH"),) if shared else ((mul, op_mul, "MUL"), (division, op_div, "DIV"))
    for child, opcode, prefix in units:
        if child is None:
            continue
        pins = c.interface(child)
        if shared:
            pins["DIVISION"] = op_div
        if division and not shared:
            pins["START"] = c.gate("AND", prefix + "_START", start, opcode)
        for label, width in child.outputs.items():
            pins[label] = c.net(prefix + "_" + label, width)
        c.instance(child, pins)
    for label, result, width in (("BUSY", "BUSY", 1), ("DONE", "DONE", 1),
            ("STEP", "STEP", 1), ("CORRECT", "CORRECT", 1),
            ("LOW", "WORK_LOW", 8), ("HIGH", "WORK_HIGH", 8), ("ERROR_ZERO", "UNIT_ERROR", 1)):
        mul_out = c.net(("ARITH_" if shared else "MUL_") + label, width)
        if shared:
            c.alias(c.net(result, width), mul_out)
        elif division:
            c.switch(result, op_div, mul_out, c.net("DIV_" + label, width))
        elif label != "ERROR_ZERO":
            c.alias(c.net(result, width), mul_out)
    c.register("R", c.net("WORK_HIGH", 8), write_result)
    if division:
        c.register("DIV_ZERO", error, c.gate("AND", "DIV_FLAG_LOAD", commit, op_div))
    else:
        c.alias(c.net("DIV_ZERO", 1), c.const(1))
    c.heading("Instrumentation  /  iteration and arithmetic-cycle counters")
    c.instance(measures, c.interface(measures))
    c.finish()
    return c
