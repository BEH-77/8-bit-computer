"""Generate independent DIV computers, each retaining binary MUL."""
from arithmetic_circuit import Project, ROOT
from build_multipliers import binary
from sap1_arithmetic import bench, computer, controller, core, monitor, sap_alu


def setup(project, name, share):
    c = core(project, name, shared_alu=share)
    b, a = c.net("B", 8), c.net("A", 8)
    zero = c.zero("ERROR_ZERO", b)
    return c, a, b, zero, c.net("BUSY", 1)


def repeated(project):
    c, a, b, zero, busy = setup(project, "Repeated Subtraction", True)
    c.heading("Unsigned trial  ·  carry means no borrow")
    q, r = c.net("LOW", 8), c.net("HIGH", 8)
    carry = c.net("CARRY", 1)
    init = controller(c, c.gate("NOT", "BORROW", carry), early=zero)
    c.alias(c.net("LEFT", 8), r)
    c.alias(c.net("SUBTRACT", 1), c.const(1, 1))
    en = c.gate("OR", "UPDATE", init, c.gate("AND", "ACCEPT", busy, carry))
    r0 = c.switch("R_INITIAL", zero, a, c.const(8))
    q0 = c.switch("Q_INITIAL", zero, c.const(8), a)
    c.register("HIGH", c.switch("R_D", init, c.net("SUM", 8), r0), en)
    c.register("LOW", c.switch("Q_D", init, c.adder("Q_INC", q, c.const(8, 1)), q0), en)
    c.finish()
    return c


def digits(c, width, busy, init, step):
    count = c.net("DIGIT_INDEX", width)
    clr = c.gate("OR", "INDEX_RESET", init, c.net("RESET", 1))
    c.register("DIGIT_INDEX", c.adder("INDEX_NEXT", count, c.const(width, 1)), step, reset=clr)


def restoring(project):
    c, a, b, zero, busy = setup(project, "Restoring Division", False)
    q, r = c.net("LOW", 8), c.net("HIGH", 8)
    c.heading("Nine-bit trial  ·  restore through a multiplexer")
    trial = c.join("SHIFTED_R", c.cut(q, "IN_BIT", 7, 1), r)
    diff, borrow = c.adder("DIFFERENCE", trial, c.join("EXT_B", b, c.const(1)),
                          carry_out="BORROW", kind="Subtractor")
    remainder = c.switch("SELECT_R", borrow, diff, trial)
    next_q = c.join("SHIFTED_Q", c.gate("NOT", "Q_BIT", borrow), c.cut(q, "Q_SUFFIX", 0, 7))
    init = controller(c, c.equals("LAST", c.net("DIGIT_INDEX", 3), 7), early=zero)
    digits(c, 3, busy, init, busy)
    en = c.gate("OR", "UPDATE", init, busy)
    c.register("LOW", c.switch("Q_D", init, next_q, a), en)
    c.register("HIGH", c.switch("R_D", init, c.cut(remainder, "VALID_R", 0, 8), c.const(8)), en)
    c.finish()
    return c


def nonrestoring(project):
    c, a, b, zero, busy = setup(project, "Non Restoring Division", True)
    q, r = c.net("LOW", 8), c.net("SIGNED_R", 9)
    fix = c.net("FIX_PHASE", 1)
    sign = c.cut(r, "NEGATIVE", 8, 1)
    c.heading("Signed trial  ·  ten-bit shift with low-byte SAP-1 ALU")
    shifted = c.join("SHIFTED_R", c.cut(q, "IN_BIT", 7, 1), r)
    trial = c.switch("TRIAL", fix, shifted, c.join("SIGNED_EXT", r, sign))
    c.cut(trial, "LEFT", 0, 8)
    su = c.gate("NOR", "SUBTRACT", sign, fix)
    upper_b = c.join("UPPER_B", su, su)
    upper = c.adder("UPPER_SUM", c.cut(trial, "TOP_TWO", 8, 2), upper_b, c.net("CARRY", 1))
    result = c.join("TEN_BIT_SUM", c.net("SUM", 8), upper)
    minus = c.cut(result, "NEXT_NEG", 9, 1)
    next_q = c.join("SHIFTED_Q", c.gate("NOT", "Q_BIT", minus), c.cut(q, "Q_SUFFIX", 0, 7))
    c.heading("Eight digits followed by conditional correction")
    last = c.equals("LAST", c.net("DIGIT_INDEX", 3), 7)
    step = c.gate("AND", "DIGIT_STEP", busy, c.gate("NOT", "DIGIT_PHASE", fix))
    correcting = c.gate("AND", "FIX_EDGE", busy, fix)
    finish = c.gate("OR", "TERMINAL", fix, c.gate("AND", "LAST_VALID", last,
                    c.gate("NOT", "NONNEGATIVE", minus)))
    init = controller(c, finish, early=zero, correction=correcting, step=step)
    c.register("FIX_PHASE", c.gate("AND", "NEED_FIX", step, last, minus))
    digits(c, 3, busy, init, step)
    c.register("LOW", c.switch("Q_D", init, next_q, a), c.gate("OR", "Q_EN", init, step))
    c.register("SIGNED_R", c.switch("R_D", init, c.cut(result, "NEXT_R", 0, 9), c.const(9)),
               c.gate("OR", "R_EN", init, busy))
    c.cut(r, "HIGH", 0, 8)
    c.finish()
    return c


def radix4(project):
    c, a, b, zero, busy = setup(project, "Radix Four Division", False)
    q, r = c.net("LOW", 8), c.net("HIGH", 8)
    c.heading("Ten-bit trial and three parallel subtractors")
    trial = c.join("TRIAL", c.cut(q, "IN_DIGIT", 6, 2), r)
    one = c.join("ONE_B", b, c.const(2))
    two = c.join("TWO_B", c.const(1), b, c.const(1))
    three = c.adder("THREE_B", one, two)
    candidates, valid = [trial], []
    for i, multiple in enumerate((one, two, three), 1):
        diff, borrow = c.adder(f"DIFF{i}", trial, multiple, carry_out=f"BORROW{i}", kind="Subtractor")
        candidates.append(diff)
        valid.append(c.gate("NOT", f"VALID{i}", borrow))
    c.heading("Priority digit and next remainder")
    lower = c.gate("OR", "DIGIT_LO", valid[2], c.gate("AND", "EXACTLY_ONE", valid[0],
                                        c.gate("NOT", "BELOW_TWO", valid[1])))
    digit = c.join("Q_DIGIT", lower, valid[1])
    rem = c.switch("SELECT_R", digit, *candidates)
    next_q = c.join("SHIFTED_Q", digit, c.cut(q, "Q_SUFFIX", 0, 6))
    init = controller(c, c.equals("LAST", c.net("DIGIT_INDEX", 2), 3), early=zero)
    digits(c, 2, busy, init, busy)
    en = c.gate("OR", "UPDATE", init, busy)
    c.register("LOW", c.switch("Q_D", init, next_q, a), en)
    c.register("HIGH", c.switch("R_D", init, c.cut(rem, "VALID_R", 0, 8), c.const(8)), en)
    c.finish()
    return c


def generate(destination=ROOT / "simulations/division/ihab-mahiaoui"):
    for file, fn in (("01-repeated-subtraction", repeated), ("02-restoring-division", restoring),
                     ("03-non-restoring-division", nonrestoring), ("04-radix-4-divider", radix4)):
        project = Project()
        div, mul = fn(project), binary(project)
        alu, measures = sap_alu(project), monitor(project)
        bench(project, div, alu, measures)
        computer(project, mul, alu, measures, division=div)
        project.save(destination / (file + ".circ"))


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "simulations/division/ihab-mahiaoui")
    generate(parser.parse_args().output)
