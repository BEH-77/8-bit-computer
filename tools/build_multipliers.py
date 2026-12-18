"""Generate the four stand-alone SAP-1 multiplication experiments."""
import argparse

from arithmetic_circuit import Circuit, Project, ROOT
from sap1_arithmetic import bench, computer, controller, core, monitor, sap_alu

DESTINATION = ROOT / "simulations/multiplication/badreddine-el-habra"


def mul_io(c, product):
    c.cut(product, "LOW", 0, 8)
    c.cut(product, "HIGH", 8, 8)
    c.alias(c.net("ERROR_ZERO", 1), c.const(1))


def repeated(project):
    c = core(project, "Repeated Addition", shared_alu=True)
    a, busy = c.net("A", 8), c.net("BUSY", 1)
    remaining = c.net("REMAINING", 8)
    c.heading("Remaining additions  ·  initial count = A")
    zero = c.zero("A_ZERO", a)
    low_bit = c.cut(remaining, "FINAL_BIT", 0, 1)
    upper = c.cut(remaining, "REMAINING_UPPER", 1, 7)
    last = c.gate("AND", "LAST", low_bit, c.zero("UPPER_ZERO", upper))
    init = controller(c, last, early=zero)
    c.heading("Count down and add B  ·  low-byte carry increments high byte")
    update = c.gate("OR", "STATE_EN", init, busy)
    decrement = c.adder("REMAINING_DEC", remaining, c.const(8, 255))
    c.register("REMAINING", c.switch("REMAINING_D", init, decrement, a), update)
    low, high = c.net("LOW", 8), c.net("HIGH", 8)
    c.alias(c.net("LEFT", 8), low)
    c.alias(c.net("SUBTRACT", 1), c.const(1))
    high_next = c.adder("HIGH_NEXT", high, c.const(8), c.net("CARRY", 1))
    c.register("HIGH", c.switch("HIGH_D", init, high_next, c.const(8)), update)
    c.register("LOW", c.switch("LOW_D", init, c.net("SUM", 8), c.const(8)), update)
    c.alias(c.net("ERROR_ZERO", 1), c.const(1))
    c.finish()
    return c


def binary(project):
    c = core(project, "Binary Shift and Add", shared_alu=True)
    c.heading("Combined register  ·  multiplier Q and partial product P")
    a, busy = c.net("A", 8), c.net("BUSY", 1)
    initial = c.join("PRODUCT_INITIAL", a, c.const(8))
    p, q = c.net("HIGH", 8), c.net("LOW", 8)
    bit = c.cut(q, "NEXT_BIT", 0, 1)
    c.alias(c.net("LEFT", 8), p)
    c.alias(c.net("SUBTRACT", 1), c.const(1))
    old = c.join("UNADDED", p, c.const(1))
    added = c.join("SUM_CARRY", c.net("SUM", 8), c.net("CARRY", 1))
    upper = c.switch("UPPER_SELECT", bit, old, added)
    before_shift = c.join("BEFORE_SHIFT", q, upper)
    target = c.cut(before_shift, "AFTER_SHIFT", 1, 16)
    c.heading("Sequencer  ·  eight conditional add and shift edges")
    count = c.net("COUNT", 3)
    init = controller(c, c.equals("LAST", count, 7))
    c.register("COUNT", c.adder("COUNT_INC", count, c.const(3, 1)), busy, reset=
               c.gate("OR", "COUNT_RESET", init, c.net("RESET", 1)))
    update = c.gate("OR", "STATE_EN", init, busy)
    result = c.register("PRODUCT", c.switch("PRODUCT_D", init, target, initial), update)
    mul_io(c, result)
    c.finish()
    return c


def radix4(project):
    c = core(project, "Unsigned Radix-4 Multiplier")
    a, b = c.net("A", 8), c.net("B", 8)
    c.heading("Digit multiples  ·  fixed shifts and combinational 3B")
    one = c.join("ONE_B", b, c.const(2))
    two = c.join("TWO_B", c.const(1), b, c.const(1))
    three = c.adder("THREE_B", one, two)
    q, p = c.net("LOW", 8), c.net("HIGH", 8)
    digit = c.cut(q, "RADIX_DIGIT", 0, 2)
    candidate = c.switch("MULTIPLE", digit, c.const(10), one, two, three)
    c.heading("Ten-bit partial sum and fixed two-bit right shift")
    extended = c.join("EXTENDED_P", p, c.const(2))
    added = c.adder("TEN_BIT_SUM", extended, candidate)
    pre_shift = c.join("PRE_SHIFT", q, added)
    target = c.cut(pre_shift, "SHIFTED_PRODUCT", 2, 16)
    c.heading("Sequencer  ·  four radix-4 digits")
    count, busy = c.net("COUNT", 2), c.net("BUSY", 1)
    init = controller(c, c.equals("LAST", count, 3))
    c.register("COUNT", c.adder("COUNT_INC", count, c.const(2, 1)), busy, reset=
               c.gate("OR", "COUNT_RESET", init, c.net("RESET", 1)))
    initial = c.join("INITIAL_PRODUCT", a, c.const(8))
    update = c.gate("OR", "STATE_EN", init, busy)
    result = c.register("PRODUCT", c.switch("PRODUCT_D", init, target, initial), update)
    mul_io(c, result)
    c.finish()
    return c


def partial_products(project):
    c = Circuit(project, "Partial Products", (("A", 8), ("B", 8)),
                tuple((f"ROW{i}", 16) for i in range(8)))
    a = [c.net(f"A{i}", 1) for i in range(8)]
    b = [c.net(f"B{i}", 1) for i in range(8)]
    c.split(c.net("A", 8), *a)
    c.split(c.net("B", 8), *b)
    active = []
    for i, b_bit in enumerate(b):
        c.heading(f"Row {i}  ·  A AND B{i}, aligned starting at weight {i}")
        row = [c.gate("AND", f"PP{i}_{j}", a_bit, b_bit) for j, a_bit in enumerate(a)]
        c.join(f"ROW{i}", *([c.const(1)] * i), *row, *([c.const(1)] * (8-i)))
        active.append(set(range(i, i + 8)))
    c.finish()
    return c, active


def compress(project, stage, active):
    names = tuple((f"ROW{i}", 16) for i in range(len(active)))
    groups = [active[i:i+3] for i in range(0, len(active), 3)]
    outputs = tuple((f"OUT{i}", 16) for i in range(sum(min(len(g), 2) for g in groups)))
    c = Circuit(project, f"Carry-Save Layer {stage}", names, outputs, caption=
                f"Wallace carry-save layer {stage}  ·  {len(active)} rows → {len(outputs)} rows")
    new_active = []
    for index, group in enumerate(groups):
        start = index * 3
        if len(group) < 3:
            for i, used in enumerate(group):
                c.alias(c.net(f"OUT{len(new_active)}", 16), c.net(f"ROW{start+i}", 16))
                new_active.append(used)
            continue
        c.heading(f"Compress rows {start}, {start+1}, {start+2}")
        rows = []
        for i, mask in enumerate(group):
            bits = [c.net(f"D{start+i}_{weight}", 1) for weight in range(16)]
            c.split(c.net(f"ROW{start+i}", 16), *bits)
            rows.append([bit if weight in mask else None for weight, bit in enumerate(bits)])
        sums, carries = [], [None]
        for weight, column in enumerate(zip(*rows)):
            populated = [bit for bit in column if bit]
            prefix = f"G{index}_W{weight}"
            if len(populated) < 2:
                sums.append(populated[0] if populated else None)
                carries.append(None)
                continue
            a, b = populated[:2]
            xor = c.gate("XOR", prefix + "_P", a, b)
            generate = c.gate("AND", prefix + "_G", a, b)
            if len(populated) == 2:
                sums.append(xor)
                carries.append(generate)
                continue
            carry_in = populated[2]
            sums.append(c.gate("XOR", prefix + "_S", xor, carry_in))
            carries.append(c.gate("OR", prefix + "_C", generate,
                                  c.gate("AND", prefix + "_CP", xor, carry_in)))
        assert carries[-1] is None
        for row in (sums, carries[:-1]):
            c.join(f"OUT{len(new_active)}", *(bit or c.const(1) for bit in row))
            new_active.append({weight for weight, bit in enumerate(row) if bit})
    c.finish()
    return c, new_active


def wallace(project):
    partial, active = partial_products(project)
    layers = []
    while len(active) > 2:
        layer, active = compress(project, len(layers) + 1, active)
        layers.append(layer)
    c = core(project, "Wallace Tree")
    c.heading("Parallel partial products and carry-save reduction")
    wires = c.interface(partial)
    c.instance(partial, wires)
    rows = list(wires.values())[2:]
    for i, layer in enumerate(layers):
        wires = dict(zip(layer.inputs, rows))
        rows = [c.net(f"L{i+1}_{name}", 16) for name in layer.outputs]
        wires.update(zip(layer.outputs, rows))
        c.instance(layer, wires)
    product = c.adder("FINAL_SUM", *rows)
    c.heading("Registered capture  ·  one active computation edge")
    busy = c.net("BUSY", 1)
    controller(c, c.const(1, 1))
    mul_io(c, c.register("PRODUCT", product, busy))
    c.finish()
    return c


DESIGNS = (
    ("01-repeated-addition.circ", repeated),
    ("02-shift-and-add.circ", binary),
    ("03-radix-4-multiplier.circ", radix4),
    ("04-wallace-tree-multiplier.circ", wallace),
)


def generate(destination=DESTINATION):
    for filename, implementation in DESIGNS:
        project = Project()
        arithmetic = implementation(project)
        alu, measures = sap_alu(project), monitor(project)
        bench(project, arithmetic, alu, measures)
        computer(project, arithmetic, alu, measures)
        project.save(destination / filename)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=__import__("pathlib").Path, default=DESTINATION)
    generate(parser.parse_args().output)
