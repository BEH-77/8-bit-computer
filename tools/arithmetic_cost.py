"""Count physical instances in an extension, descending through carry-save layers."""
from collections import Counter
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


def count(path):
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
