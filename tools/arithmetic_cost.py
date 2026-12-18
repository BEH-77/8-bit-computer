"""Count physical instances in an extension, descending through carry-save layers."""
from collections import Counter
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


def count(path):
    if Path(path).parent.name == "final":
        root_dir = Path(__file__).resolve().parents[1]
        mul = next((root_dir / "simulations/multiplication").glob("*/02*.circ"))
        div = next((root_dir / "simulations/division").glob("*/02*.circ"))
        result = count(mul)
        result.update(count(div))
        result.update(functional_inventory(path))
        result.subtract(functional_inventory(div))
        return Counter({key: value for key, value in result.items() if value})
    root = ET.parse(path)
    circuits = {c.get("name"): c for c in root.findall("circuit")}
    counts = Counter()
    wiring = {"Constant", "Splitter", "Tunnel", "Text", "Pin"}

    def add(comp):
        kind = comp.get("name")
        if kind in circuits:
            for item in circuits[kind].findall("comp"):
                add(item)
        elif kind not in wiring:
            a = {v.get("name"): v.get("val") for v in comp}
            counts[kind, int(a.get("width", 1)), int(a.get("inputs", 2)),
                   int(a.get("select", 1))] += 1

    bench = circuits["Arithmetic_Bench"]
    arithmetic = next(x for x in bench.findall("comp") if x.get("lib") is None
                      and x.get("name") not in {"SAP_1_ALU", "Measurement"})
    add(arithmetic)
    if "division" in Path(path).parts:
        # Compare complete physical main-circuit inventories with the retained
        # binary-MUL CPU. Subcircuits shared between the two cancel exactly.
        base = next((Path(__file__).resolve().parents[1] / "simulations/multiplication").glob("*/02*.circ"))
        baseline = ET.parse(base).find("circuit[@name='main']")
        def main_logic(main):
            tally = Counter()
            for comp in main.findall("comp"):
                if comp.get("lib") not in {"1", "2", "3", "5"}:
                    continue
                a = {v.get("name"): v.get("val") for v in comp}
                tally[comp.get("name"), int(a.get("width", 1)), int(a.get("inputs", 2)),
                      int(a.get("select", 1))] += 1
            return tally
        counts.update(main_logic(circuits["main"]))
        counts.subtract(main_logic(baseline))
        counts["AND Gate", 1, 4, 1] += 1
        counts["Multiplexer", 1, 2, 1] -= 2  # STEP and CORRECT feed only measurement.
        return Counter({key: value for key, value in counts.items() if value})
    # Incremental elements in main and the one additional opcode minterm.
    main = circuits["main"]
    tunnels = {}
    for item in main.findall("comp"):
        if item.get("name") == "Tunnel":
            tunnels[item.get("loc")] = item.find("a[@name='label']").get("val")
    extended = {"EXTENDED_T6", "UNIT_IDLE", "START", "COMMIT", "HOLD_RING", "UNFINISHED",
                "ADVANCE", "RING_READY", "LEFT_MUL_ROUTE", "NOT_MUL", "BASE_SUB", "R",
                "ARITHMETIC_OP", "VALID_RESULT", "RESULT_ENABLE", "DIV_FLAG_LOAD", "DIV_ZERO",
                "LEFT_DIV_ROUTE", "DIV_SU_ROUTE", "MUL_START", "DIV_START", "WORK_LOW",
                "WORK_HIGH", "BUSY", "DONE", "UNIT_ERROR"}
    for item in main.findall("comp"):
        if item.get("lib") not in {"1", "2", "5"}:
            continue
        x, y = map(int, item.get("loc")[1:-1].split(","))
        out = tunnels.get(f"({x+20},{y})")
        if out in extended:
            add(item)
        if item.get("name") == "Controlled Buffer" and tunnels.get(f"({x-40},{y})") == "WORK_LOW":
            add(item)
    counts["AND Gate", 1, 4, 1] += 1
    # Two enlarged base OR gates (B operand selection and A load enable).
    counts["OR Gate", 1, 2, 1] += 2
    return counts


def functional_inventory(path):
    """Flatten main once; exclude measurement hierarchy and its two status muxes.

    Absolute baseline primitives cancel in differences. Decoder and shared ALU
    are expanded, not counted again as parent instances.
    """
    circuits = {c.get("name"): c for c in ET.parse(path).findall("circuit")}
    counts = Counter()
    def descend(name):
        if name == "Measurement":
            return
        circuit = circuits[name]
        tunnels = {c.get("loc"): c.find("a[@name='label']").get("val")
                   for c in circuit.findall("comp[@name='Tunnel']")}
        for comp in circuit.findall("comp"):
            kind = comp.get("name")
            if kind in circuits:
                descend(kind)
                continue
            if kind in {"Constant", "Splitter", "Tunnel", "Text", "Pin"}:
                continue
            x, y = map(int, comp.get("loc")[1:-1].split(","))
            if name == "main" and kind == "Multiplexer" and tunnels.get(f"({x+20},{y})") in {"STEP", "CORRECT"}:
                continue
            a = {v.get("name"): v.get("val") for v in comp}
            counts[kind, int(a.get("width", 1)), int(a.get("inputs", 2)), int(a.get("select", 1))] += 1
    descend("main")
    return counts


def estimate(counts):
    area = storage = 0
    for (kind, width, inputs, select), number in counts.items():
        bits = width * number
        if kind == "Register":
            storage += bits
            area += 5 * bits
        elif kind in ("Adder", "Subtractor"):
            area += (6 if kind == "Subtractor" else 5) * bits
        elif kind == "Multiplexer":
            area += 3 * (2**select - 1) * bits
        elif kind == "Controlled Buffer":
            area += bits
        else:
            area += bits * (1 if kind == "NOT Gate" else inputs - 1 + int(kind == "NOR Gate"))
    return storage, area


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        costs = count(Path(arg))
        print(arg, estimate(costs), sorted(costs.items()))
